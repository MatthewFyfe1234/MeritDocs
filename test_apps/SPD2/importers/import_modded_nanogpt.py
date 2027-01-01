"""Imports the NanoGPT speedrun (2026-12-23; rebuilt the same day after a review): the short track's records and the
attempts at them, from the repository downloaded to data/llm-training/source/modded-nanogpt and its pull requests
and their comments in data/llm-training/source/modded-nanogpt-prs (data/modded-nanogpt/RATIONALE.md). Writes the
model's JSON files to data/modded-nanogpt/.

A project is the production of a record: an attempt to train a GPT-2 small model to 3.28 validation loss on FineWeb,
on 8 H100s, faster than the record it builds on. The README's records ("r<n>") are the accepted ones; the pull
requests claiming a short-track record that no README record matches ("pr<n>") the others, closed unaccepted or still
open. A README record is matched to its pull request by the words its description and folder share with the request's
title and first lines, within a fortnight (MATCH the exceptions, read by hand); the records before the pull requests
(pushed by the maintainer) have none.

The steps, each of a skillset (a lane):
   Devise     Research               an attempt bringing a technique of the model or the optimiser
   Optimise   Systems engineering    one bringing a kernel, a precision or a communication scheme
   Tune       Research               one only setting again what was there
   Train      Research               the runs, each seed a run of the step (business.analysis.trace run): its minutes
                                     at its last step and its validation loss there
   Review     Review                 the pull request, from its opening to its merge or close, and whether accepted
Devise, Optimise and Tune run side by side from the record built on, each in days from that record's date to the
attempt's (its pull request's opening, or the README's date where none): a span that mixes waiting and work,
kept as the hub's take-up of a base is (MODELLING.md), as several attempts race on one record.

Which of the three an attempt necessitates follows from what it brings: for a record with runs, the techniques its
code has that the record before's had not (TECHNIQUES, read from the runs' logs, which hold the code), a part or an
optimiser to Devise, a kernel or a precision to Optimise; where the code shows none, the README's change (TUNING,
SOFTWARE) and its description's words (SYSTEMS); for an attempt with no runs here, its title's. The parts of the
model the code has are nodes, each selected from its record on; the optimisers and kernels are tools at Train, with
the PyTorch release. The record built on is the material, named by its project's id, with no product arc from
outside; and a node, Record built on, its id and its runs' mean minutes and final loss descriptors, read by Train's
metrics (2026-12-29, as llm-training's bases). The agents: the contributors
(the README's for a record, the request's author otherwise) at Devise, Optimise, Tune and Train, and those commenting
on the request, its author aside, at Review; numbered. The request's author, where there is a request, also a
descriptor of the model (2026-12-29), read by no metric, so a test can ask whether who opened it bears on acceptance;
and whether a request of theirs was merged before this one was opened (merged before), their standing as it then was.

Left out, counted: a README row marking no new record (a re-timing); a run whose log lists other than 8 GPUs; a merged
request matching no record (a fix, the docs, the medium track's); the medium and other tracks' requests.

Usage:
    py -m importers.import_modded_nanogpt        (re)import data/modded-nanogpt/ from its sources
"""

import json
import re
import statistics as st
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from business import DATA
from importers.common import build, declare_uses, instance, numbered, record, records_as, slug

DATASET_ID = "modded-nanogpt"
SOURCE = DATA / "llm" / "llm-training" / "source" / "modded-nanogpt"
PRS = DATA / "llm" / "llm-training" / "source" / "modded-nanogpt-prs"
TRACK = "records/track_1_short/"
RECORDS = records_as("start", "days", 24)
ROW = re.compile(r"^(\d+)\s*\|\s*([^|]*)\|\s*(.*?)\s*\|\s*(\d\d/\d\d/\d\d)\s*\|\s*([^|]*)\|\s*(.*)$")
STEP = re.compile(r"step:(\d+)/(\d+) val_loss:([\d.]+) train_time:(\d+)ms")
TORCH = re.compile(r"Running PyTorch (\d+\.\d+)", re.I)
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
GPU = re.compile(r"^\|\s+\d+\s+NVIDIA", re.M)            # a GPU's row in the log's nvidia-smi table
NUM, CAT = "numerical", "categorical"
# Each record's kind of change, read from its description (2026-12-23, reasoned, for review): tuning where it only
# sets again what was there (a schedule, a size, a count, a value, an init); software where it only upgrades PyTorch.
# The rest new method.
TUNING = {4, 13, 18, 21, 42, 45, 46, 64, 70, 72, 78}
SOFTWARE = {7, 25, 66}
# What the runs' code shows (2026-12-23, read by hand over every record's first log, for review). The model's
# components, nodes (COMPONENTS: the node, the pattern its presence is read by, None where every model has it), each
# alternative of one a descriptor (FORMS: the component, the descriptor, its values by pattern, the first that matches,
# the last the rest), named as the README names them; how the run is done, tools, an optimiser or the systems (a
# kernel, a precision). Whether the embedding is tied to the head is not read: later records untie and retie it
# partway through training.
SEEN = {"rotary": r"[Rr]otary", "yarn": r"[Yy]a[Rr][Nn]\b|yarn", "window": r"sliding_window|window_size|ws_schedule|window_blocks|window_mask",
        "relu2": r"relu\(.{0,40}\)\s*\.square\(\)|relu\($|[Rr]elu_?[Ss]quare|relu2", "mudd": r"[Mm]udd",
        "skip": r"skip_weights|skip_connection|skip_gate|skip_lambda"}
COMPONENTS = {"token embedding": None, "attention": None, "MLP": None, "output head": None,
              "position encoding": SEEN["rotary"], "value embeddings": r"value_embed|ValueEmbedding|\bvte\b|\bve\b",
              "bigram hash embedding": r"bigram", "skip connections": SEEN["skip"] + "|" + SEEN["mudd"]}
# smear and backout are operations, not components (2026-12-23, after a review): smear shifts the token embedding a
# position forward, backout takes an early layer's output away before the head, so each a descriptor of what it acts on
FORMS = [("token embedding", "smear", [("yes", r"smear"), ("no", None)]),
         ("output head", "backout", [("yes", r"backout"), ("no", None)]),
         ("position encoding", "kind", [("rotary with YaRN", SEEN["yarn"]), ("rotary", None)]),
         ("attention", "kind", [("sliding window", SEEN["window"]), ("dense", None)]),
         ("attention", "QK-norm", [("yes", r"norm\(q\b|q, k = norm|QKNorm|qk_norm|QK norm"), ("no", None)]),
         ("attention", "gate", [("yes", r"attn_gate"), ("no", None)]),
         ("attention", "paired heads", [("yes", r"paired"), ("no", None)]),
         ("attention", "XSA", [("yes", r"\bxsa|XSA"), ("no", None)]),
         ("MLP", "activation", [("ReLU²", SEEN["relu2"]), ("GELU", None)]),
         ("skip connections", "form", [("MUDD", SEEN["mudd"]), ("U-net", None)]),
         ("output head", "logit softcap", [("yes", r"tanh\(logits|softcap|soft_cap"), ("no", None)]),
         ("output head", "multi-token prediction", [("yes", r"multi_token|\bmtp"), ("no", None)])]
OPTIMISERS = {"muon": r"Muon", "normuon": r"NorMuon", "polar express": r"[Pp]olar", "cautious weight decay": r"[Cc]autious"}
SYSTEMS_TOOLS = {"flex attention": r"flex_attention", "flash attention 3": r"flash_attn|FlashAttention",
                 "triton kernels": r"import triton|@triton\.jit", "low precision": r"float8_e4m3|float8_e5m2|\bfp8\b|\bFP8\b"}
SYSTEMS = re.compile(r"kernel|fuse|fused|triton|fp8|bf16|bfloat16|precision|all.?reduce|reduce|async|h2d|transpose|"
                     r"compile|overlap|shard|comm|gpu|cuda|torch|faster|speed|memory|dataload|fetch|pytorch", re.I)
TUNE = re.compile(r"\btun|hyperparam|\blr\b|learning rate|schedule|batch size|init\b|warmup|steps?\b.*\bfewer", re.I)
ATTEMPT = re.compile(r"record|\bwr\b|world|new best|\d+(\.\d+)?\s*(s|sec|seconds|min|minutes)\b|-\d+ ?steps", re.I)
OTHER = re.compile(r"medium|gpt-2-medium|track[ _]?[23]|optimi[sz]ation track", re.I)
STOP = set("the a an and of to in on for with by from new record wr world s sec seconds min minute minutes steps step "
           "track short via at is as".split())
# The README records whose request the words do not find (read by hand, 2026-12-23): None, pushed with no request
MATCH = {3: None, 14: None, 17: None, 44: 149, 64: 214, 66: None, 68: 216, 70: 218}
# A GitHub login the README credits under another handle, the same person (read by hand from the records whose request
# the login opened, 2026-12-23, after a review): the login read as the handle, so one person is one agent
SAME = {"classiclarry": "classiclarryd", "shenberg": "roeeshenberg", "photomz": "photon_mz",
        "andrewbriand": "andrewbriand8", "kellerjordan": "kellerjordan0", "zichongli5": "li_zichong",
        "sorendunn": "soren_dunn_", "sulrash": "srashedll", "dhruvji": "dhrvji", "emmett-bicker": "emmettbicker",
        "djdumpling": "_djdumpling", "trianxy": "trianx", "msisovic": "sisovicm", "glitchfix": "theonlyglitch_"}
BULK = 5                     # merges on one day from which a day's merges are a batch: their Review days left out
BASIS = "modded-nanogpt: its README's records, the runs' logs, and the repository's pull requests and their comments"


def change(n):
    return "tuning" if n in TUNING else "software" if n in SOFTWARE else "new method"


def day(text):
    return date.fromisoformat(text[:10])


def person(login):
    """The person a GitHub login is, by the README's handle where it credits them under another (SAME)."""
    return SAME.get(login.lower(), login.lower())


def table():
    """The short track's records, [(number, date, description, linked log or folder, contributors)], in order."""
    text = (SOURCE / "README.md").read_text(encoding="utf-8")
    short = text.split("## World record history", 1)[1].split("## Rules", 1)[0]
    out = []
    for line in short.splitlines():
        m = ROW.match(line.strip())
        if m:
            n, _, desc, when, log, who = m.groups()
            link = re.search(r"\((" + re.escape(TRACK) + r"[^)]*)\)", log)
            out.append((int(n), datetime.strptime(when, "%m/%d/%y").date(), LINK.sub(r"\1", desc).strip(),
                        link.group(1) if link else None, who.strip()))
    return out


def contributors(who):
    """The people (handles) and AI systems a record names."""
    if "not a new record" in who:
        return None
    names = re.findall(r"@([\w.\-]+)", who)
    names += [f"AI system {s}" for s in re.findall(r"AI [Ss]ystem \[([^\]]+)\]", who)]
    return names


def logs(link):
    """A record's run logs: those beside the linked log, or under the linked folder, its baselines' left out."""
    path = SOURCE / link
    if path.is_file():
        found = [p for p in path.parent.iterdir() if p.suffix in (".txt", ".log")]
    elif path.is_dir():
        found = [p for p in path.rglob("*") if p.suffix in (".txt", ".log")
                 and not any("baseline" in part.lower() for part in p.relative_to(path).parts)]
    else:
        found = []
    return sorted(found)


def run(text):
    """(minutes, final validation loss, steps, PyTorch release) of a run's log, None where it logs no last step."""
    last = None
    for m in STEP.finditer(text):
        step, steps, loss, ms = m.groups()
        if step == steps:
            last = (int(ms) / 60000, float(loss), int(steps))
    if last is None:
        return None
    torch = TORCH.search(text)
    return (*last, torch.group(1) if torch else None)


def techniques(text):
    """What the run's code (the log before its first rule of '=') has: its components with their descriptors'
       values, {component: {descriptor: value}}, and its optimisers and systems tools."""
    code = text.split("\n====", 1)[0]
    found = lambda p: p is None or re.search(p, code, re.M)
    parts = {c: {} for c, p in COMPONENTS.items() if found(p)}
    for c, d, values in FORMS:
        if c in parts:
            parts[c][d] = next(v for v, p in values if found(p))
    has = lambda table: {k for k, v in table.items() if re.search(v, code, re.M)}
    return parts, has(OPTIMISERS), has(SYSTEMS_TOOLS)


def features(parts):
    """A model's components and their descriptors' values, as the things an attempt can bring: {name or "name: d v"}."""
    return set(parts) | {f"{c}: {d} {v}" for c, vs in parts.items() for d, v in vs.items()}


def words(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return {w for w in re.findall(r"[a-z][a-z0-9]+", text.lower()) if w not in STOP}


def matched(rows, pulls):
    """Each README record's pull request number (None where none), by the words shared, within a fortnight."""
    pairs = []
    for n, when, desc, link, who in rows:
        rw = words(desc + " " + (link or "").rstrip("/").split("/")[-1].split("_", 1)[-1])
        for p in pulls:
            gap = (day(p["created_at"]) - when).days
            if -14 <= gap <= 14:
                share = len(rw & words(p["title"] + " " + (p["body"] or "")[:600])) / max(1, len(rw))
                if share > 0:
                    pairs.append((share + 0.2 * bool(p["merged_at"]) - 0.01 * abs(gap), n, p["number"]))
    got, used = {}, set(k for k in MATCH.values() if k)
    for score, n, k in sorted(pairs, reverse=True):
        if n in got or n in MATCH or k in used or score < 0.25:
            continue
        got[n] = k
        used.add(k)
    got.update(MATCH)
    return got


def kinds_from(text):
    """The steps an attempt known only by words (a title, a description) necessitates."""
    if TUNE.search(text) and not SYSTEMS.search(text):
        return {"tune"}
    return {"optimise"} if SYSTEMS.search(text) else {"devise"}


def derive():
    rows, dropped = table(), Counter()
    pulls = {p["number"]: p for p in json.loads((PRS / "pulls.json").read_text(encoding="utf-8"))}
    said = Counter()
    for c in json.loads((PRS / "issue_comments.json").read_text(encoding="utf-8")):
        said[(int(c["issue_url"].rsplit("/", 1)[1]), person(c["user"]["login"]))] += 1
    for c in json.loads((PRS / "review_comments.json").read_text(encoding="utf-8")):
        said[(int(c["pull_request_url"].rsplit("/", 1)[1]), person(c["user"]["login"]))] += 1
    dropped["a re-timing, no new record"] = sum(1 for r in rows if contributors(r[4]) is None)
    rows = [r for r in rows if contributors(r[4]) is not None]
    pr_of = matched(rows, pulls.values())
    claimed = set(pr_of.values())
    attempts = [p for p in pulls.values() if p["number"] not in claimed and ATTEMPT.search(p["title"])
                and not OTHER.search(p["title"] + " " + (p["body"] or "")[:300])]
    for p in attempts:
        if p["merged_at"]:
            dropped["a merged request matching no record"] += 1
    attempts = [p for p in attempts if not p["merged_at"]]
    names = [x.lower() for *_, who in rows for x in contributors(who)]
    names += [person(p["user"]["login"]) for p in attempts] + [who for (_, who) in sorted(said)]
    merges = Counter(day(p["merged_at"]) for p in pulls.values() if p["merged_at"])
    batch = {d for d, n in merges.items() if n >= BULK}
    people = numbered(names, "h")

    selections, trace, tools, materials = {}, [], {}, {}
    accepted = [(r[1], f"r{r[0]}") for r in rows]          # (date, id) of each accepted record, in order

    def base_at(when):
        """The record an attempt opened on that date builds on: the last accepted by then."""
        earlier = [i for d, i in accepted if d <= when]
        return earlier[-1] if earlier else None

    ran = {}                                               # an accepted record's runs' mean minutes and final loss

    def project(i, opened, base, base_day, kinds, agents, values, runs, pull, outcome, parts=None):
        if pull:                                           # the request's author (2026-12-29, SNN.md 14), and whether
            p = pulls[pull]                                # one of theirs was merged before it was opened (SNN.md 15)
            regular = any(q["user"]["login"] == p["user"]["login"] and q["merged_at"]
                          and q["merged_at"] < p["created_at"] for q in pulls.values())
            values = {**values, "author": people[person(p["user"]["login"])],
                      "merged before": "yes" if regular else "no"}
        built_on = [instance(i, "base", {"record": base, **ran.get(base, {})})] if base else []
        selections[i] = instance(i, "model", values, children=[instance(i, k) for k in sorted(kinds)] + [
            instance(i, slug(c), vs) for c, vs in (parts or {}).items()] + built_on)
        if runs:
            ran[i] = {"minutes": round(st.fmean(r[0] for r in runs), 4), "final loss": st.fmean(r[1] for r in runs)}
        used = [base] if base else []
        if base:
            materials[base] = f"Record {base[1:]}"
        at = f"{opened.isoformat()} 00:00:00"
        if base_day is not None and opened < base_day:  # opened before the record built on, rebased on it later
            dropped["a span opened before the record built on"] += 1
            base_day = None
        for k in sorted(kinds):
            if base_day is not None:
                trace.append(record(i, k, f"{base_day.isoformat()} 00:00:00", "days", (opened - base_day).days,
                                    agents=agents, materials=used))
        for n, (minutes, loss, steps, torch, kit) in enumerate(runs, 1):
            trace.append(record(i, "train", at, "minutes", round(minutes, 4), agents=agents, tools=kit,
                                materials=used, run=str(n)))
            trace.append(record(i, "train", at, "final loss", loss, agents=agents, tools=kit, materials=used,
                                run=str(n)))
        if pull:
            p = pulls[pull]
            end = p["merged_at"] or p["closed_at"]
            who = sorted({people[w] for (k, w), _ in said.items() if k == pull and w != person(p["user"]["login"])})
            if end and p["merged_at"] and day(p["merged_at"]) in batch:
                dropped["Review days of a request merged in a batch"] += 1
            elif end:
                trace.append(record(i, "review", f"{p['created_at'][:10]} 00:00:00", "days",
                                    (day(end) - day(p["created_at"])).days, agents=who or None))
        if outcome is not None:
            trace.append(record(i, "review", at, "accepted", outcome))

    previous_code = ({}, set(), set())
    for k, (n, when, desc, link, who) in enumerate(rows):
        i, pull = f"r{n}", pr_of.get(n)
        opened = day(pulls[pull]["created_at"]) if pull else when
        base = accepted[k - 1][1] if k else None            # a record builds on the one before it
        base_day = next((d for d, k in accepted if k == base), None)
        runs, code = [], None
        for p in logs(link) if link else []:
            text = p.read_text(encoding="utf-8", errors="replace")
            if len(GPU.findall(text)) not in (0, 8):        # the track is timed on 8; a run on fewer is no record's time
                dropped["a run on other than 8 GPUs"] += 1
                continue
            got = run(text)
            if got:
                minutes, loss, steps, torch = got
                code = code or techniques(text)
                kit = sorted(code[1] | code[2]) + ([f"pytorch-{torch}"] if torch else [])
                for t in kit:
                    tools[t] = f"PyTorch {t[8:]}" if t.startswith("pytorch-") else t[0].upper() + t[1:]
                runs.append((minutes, loss, steps, torch, kit))
        if not runs:
            dropped["a record with no timed run logged (kept, no Train)"] += 1
        kinds = set()
        if code:
            brought = features(code[0]) - features(previous_code[0])    # a component, or one of its alternatives
            kinds |= {"devise"} if brought or code[1] - previous_code[1] else set()
            kinds |= {"optimise"} if code[2] - previous_code[2] else set()
            previous_code = code
        if not kinds:
            kinds = {"tune"} if change(n) == "tuning" else {"optimise"} if change(n) == "software" else kinds_from(desc)
        values = {"change": change(n)}
        if runs:
            values["steps"] = runs[0][2]
        agents = [people[x.lower()] for x in contributors(who)] or None
        project(i, opened, base, base_day, kinds, agents, values, runs, pull, "yes", parts=code[0] if code else None)

    for p in sorted(attempts, key=lambda p: p["number"]):
        opened = day(p["created_at"])
        base = base_at(opened)
        base_day = next((d for d, k in accepted if k == base), None)
        outcome = None if p["state"] == "open" else "no"
        project(f"pr{p['number']}", opened, base, base_day, kinds_from(p["title"]),
                [people[person(p["user"]["login"])]], {}, [], p["number"], outcome)

    states = Counter("record" if i.startswith("r") else ("open" if not any(
        r["project"] == i and r["metric"] == "accepted" for r in trace) else "not accepted") for i in selections)
    print(f"{len(selections)} projects {dict(states)}; {sum(1 for r in trace if r['metric'] == 'minutes')} runs; "
          f"{len(people)} people; requests matched to records {sum(1 for v in pr_of.values() if v)}; "
          f"by step {dict(Counter(r['step'] for r in trace if r['metric'] == 'days'))}; left out: {dict(dropped)}")
    option = lambda k, name: {"id": k, "name": name, "steps": [k], "descriptors": [], "children": []}
    component = lambda c: {"id": slug(c), "name": c[0].upper() + c[1:], "steps": ["train"], "children": [],
                           "descriptors": [{"name": d, "kind": CAT} for x, d, _ in FORMS if x == c]}
    root = {"id": "model", "name": "Model", "steps": ["train", "review"],
            "descriptors": [{"name": "change", "kind": CAT}, {"name": "steps", "kind": NUM},
                            {"name": "author", "kind": CAT}, {"name": "merged before", "kind": CAT}],
            "children": [option("devise", "New technique"), option("optimise", "Systems change"),
                         option("tune", "Tuning")] + [component(c) for c in COMPONENTS]
                        # the record built on (2026-12-29, as llm-training's bases): its id and its runs' means, its
                        # recorded results read by the work done with it, in place of the tests' hand-carried value
                        + [{"id": "base", "name": "Record built on", "steps": [], "children": [],
                            "descriptors": [{"name": "record", "kind": CAT}, {"name": "minutes", "kind": NUM},
                                            {"name": "final loss", "kind": NUM}]}]}
    arc = lambda product, src, tgt: {"product": product, "src": src, "tgt": tgt, "basis": "reasoned", "source": BASIS}
    build(DATASET_ID,
          {"jobs": [{"id": "systems", "name": "Systems engineering"}, {"id": "research", "name": "Research"},
                    {"id": "review", "name": "Review"}],
           "steps": [{"id": "devise", "name": "Devise", "job": "research"},
                     {"id": "tune", "name": "Tune", "job": "research"},
                     {"id": "optimise", "name": "Optimise", "job": "systems"},
                     {"id": "train", "name": "Train", "job": "research"},
                     {"id": "review", "name": "Review", "job": "review"}],
           # (2026-12-29) no product arc from outside: the record built on's code is a generic input embodied in the
           # attempt's, a material (MODELLING.md), named on the records
           "arcs": [arc("The code, changed", "devise", "train"), arc("The code, retuned", "tune", "train"),
                    arc("The code, faster", "optimise", "train"),
                    arc("The runs' logs and the code, a pull request", "train", "review"),
                    arc("An accepted record", "review", None)],
           "metrics": [{"name": "days", "kind": "numerical", "steps": ["devise", "tune", "optimise", "review"]},
                       {"name": "minutes", "kind": "numerical", "steps": ["train"]},
                       {"name": "final loss", "kind": "numerical", "steps": ["train"]},
                       {"name": "accepted", "kind": "categorical", "steps": ["review"]}]},
          root, selections, trace, lambda a: a,
          tools=[{"id": t, "name": v} for t, v in sorted(tools.items())],
          materials=[{"id": m, "name": v} for m, v in sorted(materials.items(), key=lambda kv: int(kv[0][1:]))],
          records=RECORDS)
    # what the forecasts read (2026-12-23, after a review): Train, the model's components, by their presence and their
    # alternatives; the days, the option the attempt necessitates. Not the README's change, kept for SNN.md 1 alone.
    # Each also reads the record built on's own (2026-12-29)
    for m in ("minutes", "final loss"):
        declare_uses(DATASET_ID, m, [slug(c) for c in COMPONENTS] + [f"{slug(c)}.{d}" for c, d, _ in FORMS]
                     + [f"base.{m}"])
    declare_uses(DATASET_ID, "days", ["devise", "optimise", "tune"])


if __name__ == "__main__":
    derive()
