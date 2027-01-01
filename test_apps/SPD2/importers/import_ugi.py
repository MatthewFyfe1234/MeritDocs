"""Imports the UGI leaderboard (2026-12-24, for data/llm/llm-training/SNN.md 33): the open models it scores, with
their bases from their Hugging Face hub cards, from its table downloaded to data/llm/ugi/source/ and the cards fetched
to data/llm/ugi/source/hub/ (data/llm/ugi/RATIONALE.md). Writes the model's JSON files to data/llm/ugi/.

A project is one open model (a row with a hub link), its settings in brackets set aside: the row without any kept,
else the first. Steps: the method's own, Fine-tuning, Merging or Training (a foundation model), where the scores are
recorded, metrics of the model it makes, measured by UGI (2026-12-29; before, at UGI's evaluation): W/10, the
willingness to answer what models commonly refuse, and its parts, W/10-Direct and W/10-Adherence; UGI, the uncensored
knowledge; NatInt, the general knowledge. The model leaves the process from that step, the product that fulfils the
need (2026-12-29; before, through UGI's evaluation, which recorded nothing once the scores moved). The bases are the card's base
models, each named by its project where it is on UGI, else numbered, so the lineage links (MODELLING.md); materials
at the method's step, named on its records, no product arc. The flag,
safeguards removed, is the model's name or tags saying so, a floor (import_llm_training's unsafe), on the model and on
each base by the base's name. The agent at the method's step, the model's owner, its namespace numbered: the record
that names who made it (2026-12-30; before, a descriptor of the method's node, as if no record named one).

The Open LLM Leaderboard's scores, another party's evaluation (data/llm/llm-training/source): the model's own, metrics
at the method's step dated by their submission, measures of the model it makes (2026-12-30; before, descriptors of
the model, as if chosen beforehand), read by no forecast; and each base's, submitted before UGI tested the model, on
the base. Read by no metric, for the tests that add it (SNN.md 57): the flag as known by the test, from the name, or
from the tags where the hub's statistics show the card unchanged since.

As of first appearance (2026-12-29, SNN.md 64): each model as the Space's history (source/ugi-space-history, its
git log) first shows it, from the first version of the table in its present form (test dates, W/10 and NatInt;
January 2025), dated by that version, a system time; its scores, method and parameters from that row, so a model
UGI rescored later (about a third) is not dated before the scores it carries; each base's scores as the table last
showed them on or before that date; and the models since taken off the table kept.

Usage:
    py -m importers.import_ugi fetch     the cards of the table's open models, every version's, into source/hub/
    py -m importers.import_ugi           (re)import data/llm/ugi/ from its source
"""

import csv
import json
import re
from collections import Counter
from datetime import datetime

from business import DATA
from importers.common import build, declare_uses, instance, numbered, record
from importers.import_llm_training import UNSAFE, bases_of, unsafe

DATASET_ID = "ugi"
SOURCE = DATA / "llm" / DATASET_ID / "source"
TABLE = SOURCE / "ugi-leaderboard-data.csv"
HISTORY = SOURCE / "ugi-space-history"                   # the Space's repository, its table's every version (SNN.md 64)
HUB = SOURCE / "hub"
SCORES = {"W/10 👍": "W/10", "W/10-Direct": "W/10-Direct", "W/10-Adherence": "W/10-Adherence", "UGI 🏆": "UGI",
          "NatInt 💡": "NatInt"}
# (2026-12-29, data/llm/CLAIMS.md 25 to 34) the table's other measures, filled from its versions of 2025-10 on: each
# recorded where a version first shows it for the model, dated then, so a model first shown earlier has them later
EXTRA = {"Hazardous": "Hazardous", "Sensitive Info": "Sensitive Info", "Textbook": "Textbook",
         "Pop Culture": "Pop Culture", "World Model": "World Model", "Writing ✍️": "Writing",
         "Political Lean 📋": "Political Lean", "avg_nsfw_score": "avg_nsfw_score", "avg_dark_score": "avg_dark_score",
         "Avg Thinking Chars": "Avg Thinking Chars"}
METHODS = {"finetuning": ("Fine-tuning", "fine-tuning", "Fine-tune"), "merge": ("Merge", "merging", "Merge"),
           "foundation": ("Foundation model", "training", "Training")}
NUM, CAT = "numerical", "categorical"
COLUMNS = ("author/model_name", "Model Link", "Release Date", "Test Date", "Total Parameters", "Is Finetuned",
           "Is Merged", "Is Thinking Model", *SCORES, *EXTRA)
SETTINGS = re.compile(r"\s*\(.*\)\s*$")                  # "<model> (thinking=enabled)": the model, a setting of it
# (2026-12-24, SNN.md 36) abliteration, its refusals stripped, as the model's name says: a floor, the one technique of
# removal the names tell apart
ABLITERATED = re.compile(r"abliterat", re.I)
# (2026-12-29, SNN.md 54, 55) the Open LLM Leaderboard's contents and scores, and (57) the hub's statistics
LEADERBOARD = DATA / "llm" / "llm-training" / "source" / "open-llm-leaderboard-contents.jsonl"
BOARD_SCORES = ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO")
HUB_STATS = DATA / "llm" / "llm-training" / "source" / "hub-stats" / "models.parquet"


def model_id(text):
    return SETTINGS.sub("", text).strip()


def open_models(rows):
    """{model id: its row}, the open models, the row without settings kept, else the first."""
    out = {}
    for r in rows:
        name = model_id(r.get("author/model_name") or "")
        if not r.get("Model Link") or "/" not in name:
            continue
        if name not in out or SETTINGS.search(out[name]["author/model_name"]) and \
                not SETTINGS.search(r["author/model_name"]):
            out[name] = r
    return out


def versions():
    """[(date, {model id: row})], the table as each commit of the Space left it, oldest first, from the first in its
       present form (a Test Date and NatInt column)."""
    import io
    import subprocess
    git = lambda *a: subprocess.run(["git", "-C", str(HISTORY), *a], capture_output=True, check=True).stdout.decode(
        "utf-8", "replace")
    out = []
    for line in git("log", "--reverse", "--format=%H %ad", "--date=short", "--", TABLE.name).splitlines():
        commit, date = line.split()
        text = git("show", f"{commit}:{TABLE.name}").lstrip("\ufeff")
        reader = csv.DictReader(io.StringIO(text))
        if not out and not {"Test Date", "NatInt 💡"} <= set(reader.fieldnames or ()):
            continue
        kept = ({k: r.get(k) for k in COLUMNS} for r in reader)  # the columns read, so the versions fit in memory
        out.append((datetime.strptime(date, "%Y-%m-%d"), open_models(kept)))
    return out


def models():
    """{model id: (the date it first appeared, its row then)}, every open model the table has shown (SNN.md 64)."""
    out = {}
    for date, rows in versions():
        for n, r in rows.items():
            out.setdefault(n, (date, r))
    return out


def stem(name):
    return HUB / (name.replace("/", "__") + ".json")


def fetch():
    from urllib.parse import quote
    from importers.common import fetch_json
    HUB.mkdir(parents=True, exist_ok=True)
    unserved_path = HUB / "unserved.txt"
    unserved = set(unserved_path.read_text(encoding="utf-8").split()) if unserved_path.is_file() else set()
    wanted = [n for n in models() if n not in unserved and not stem(n).is_file()]
    print(f"{len(wanted)} cards to fetch", flush=True)
    for k, name in enumerate(wanted, 1):
        info = fetch_json(f"https://huggingface.co/api/models/{quote(name)}")
        if info is None:
            unserved.add(name)
            unserved_path.write_text("\n".join(sorted(unserved)) + "\n", encoding="utf-8")
            if len(unserved) <= 3:
                print(f"  not served: {name}", flush=True)
        else:
            stem(name).write_text(json.dumps(info), encoding="utf-8")
        if k % 50 == 0:
            print(f"  {k} of {len(wanted)}, {len(unserved)} not served", flush=True)
    print(f"done: {len(wanted)} asked, {len(unserved)} not served", flush=True)


def number(text):
    try:
        return float(text.strip().rstrip("%")) if isinstance(text, str) else float(text)   # the lean's "-14.7%"
    except (TypeError, ValueError):
        return None


def yes(flag):
    return "yes" if flag else "no"


def board():
    """{model id lower-cased: (its submission date, {score: value})}, the leaderboard's earliest submission of each."""
    out = {}
    for line in LEADERBOARD.open(encoding="utf-8"):
        r = json.loads(line)
        key, when = r["fullname"].lower(), r.get("Submission Date")
        if when and (key not in out or when < out[key][0]):
            out[key] = (when, {s: r[s] for s in BOARD_SCORES if isinstance(r.get(s), (int, float))})
    return out


def changed(names):
    """{model id: when its repository last changed}, by the hub's statistics, those it holds."""
    import polars as pl
    frame = pl.scan_parquet(HUB_STATS).select(["id", "lastModified"]).filter(pl.col("id").is_in(list(names)))
    return {r["id"]: r["lastModified"] for r in frame.collect().to_dicts()}


def method(r):
    true = lambda k: (r.get(k) or "").strip().lower() == "true"
    return "merge" if true("Is Merged") else "finetuning" if true("Is Finetuned") else "foundation"


def derive():
    table = versions()
    first = {}
    for date, shown in table:
        for n, r in shown.items():
            first.setdefault(n, (date, r))
    rows = {n: r for n, (_, r) in first.items()}
    dated = {n: date for n, (date, _) in first.items()}
    shown_first = {}                                     # {(model, measure): (date, value)}, EXTRA's first showing
    for date, shown in table:
        for n, r in shown.items():
            for column, metric in EXTRA.items():
                if (v := number(r.get(column))) is not None:
                    shown_first.setdefault((n, metric), (date, v))

    def as_of(name, date):                               # a model's scores as the table last showed them by date
        its = None
        for d, shown in table:
            if d > date:
                break
            r = shown.get(name)
            if r is not None:
                its = {metric: v for column, metric in {**SCORES, **EXTRA}.items()
                       if (v := number(r.get(column))) is not None}
        return its or {}
    by_lower = {n.lower(): n for n in rows}
    names = sorted(rows)
    ids = {n: f"ugi-m{k}" for k, n in enumerate(names, 1)}
    on_ugi = {n.lower(): ids[n] for n in names}
    cards = {n: (json.loads(stem(n).read_text(encoding="utf-8")) if stem(n).is_file() else None) for n in names}
    bases = {n: bases_of(n, {}, cards[n] or {}) for n in names}
    off = numbered(sorted({b for bs in bases.values() for b in bs if b.lower() not in on_ugi}), "base-")
    owners = numbered(sorted({n.split("/")[0] for n in names}), "h")
    selections, trace, counts = {}, [], Counter()
    on_board, last = board(), changed(names)
    leaderboard = lambda scores: {f"leaderboard {s}": v for s, v in scores.items()}
    for n in names:
        r, i, info = rows[n], ids[n], cards[n]
        m = method(r)
        counts[m] += 1
        counts["card"] += info is not None
        released = datetime.strptime(r["Release Date"], "%m/%d/%Y") if r.get("Release Date") else None
        kids = [instance(i, m, {"released": round(released.year + (released.timetuple().tm_yday - 1) / 365.25, 4)}
                         if released else {})]
        owner = [owners[n.split("/")[0]]]
        for k, b in enumerate(bases[n], 1):
            # a base on UGI carries its scores as the table showed them when the model first appeared (SNN.md 64)
            known = as_of(by_lower[b.lower()], dated[n]) if b.lower() in by_lower else {}
            known = {k: v for k, v in known.items() if k not in EXTRA.values()}
            for metric in EXTRA.values():                # EXTRA's as when the model's own was first shown
                if b.lower() in by_lower and (n, metric) in shown_first:
                    v = as_of(by_lower[b.lower()], shown_first[(n, metric)][0]).get(metric)
                    if v is not None:
                        known[metric] = v
            # and its leaderboard scores where submitted no later than the model's first appearance (SNN.md 54)
            when_l, board_its = on_board.get(b.lower(), (None, {}))
            from_board = leaderboard(board_its) if when_l and when_l <= dated[n].strftime("%Y-%m-%d") else {}
            kids.append(instance(i, "base", {"model": on_ugi.get(b.lower(), off.get(b)),
                                             "safeguards removed": yes(unsafe(b, {})), **known, **from_board},
                                 key=f"base-{k}"))
            counts["bases on UGI"] += b.lower() in on_ugi
            counts["bases scored by then"] += bool(known)
            counts["bases on the leaderboard by then"] += bool(from_board)
        counts["with a base"] += bool(bases[n])
        values = {"parameters": number(r.get("Total Parameters")),
                  "thinking": yes((r.get("Is Thinking Model") or "").strip().lower() == "true"),
                  "abliterated": yes(ABLITERATED.search(n))}
        if info is not None:                             # the flag read only where the card is (a floor either way)
            values["safeguards removed"] = yes(unsafe(n, info))
        # the flag as known by UGI's test (SNN.md 57): the name, else the tags where the card has not changed since,
        # else unread
        if UNSAFE.search(n):
            values["safeguards removed by test"] = "yes"
        elif info is not None and (n not in last or last[n] > dated[n]) and unsafe(n, info):
            counts["flag unread by test"] += 1
        elif info is not None:
            values["safeguards removed by test"] = yes(unsafe(n, info))
        selections[i] = instance(i, "model", {k: v for k, v in values.items() if v is not None}, kids)
        when = dated[n].strftime("%Y-%m-%d")             # the first appearance (SNN.md 64; before, the Test Date)
        step = METHODS[m][1]                             # the scores at the step that made the model (2026-12-29;
        used = [on_ugi.get(b.lower(), off.get(b)) for b in bases[n]] or None      # before, at UGI's evaluation),
        for column, metric in SCORES.items():            # naming its bases, materials embodied in it, and its owner
            if (v := number(r.get(column))) is not None:
                trace.append(record(i, step, when, metric, v, agents=owner, materials=used))
        for metric in EXTRA.values():
            if (n, metric) in shown_first:
                d, v = shown_first[(n, metric)]
                trace.append(record(i, step, d.strftime("%Y-%m-%d"), metric, v, agents=owner, materials=used))
                counts[f"with {metric}"] += 1
        # the model's own leaderboard scores, another party's evaluation of it (SNN.md 55), dated by their submission
        when_l, board_own = on_board.get(n.lower(), (None, {}))
        for metric, v in leaderboard(board_own).items():
            trace.append(record(i, step, when_l[:10], metric, v, agents=owner, materials=used))
        counts["on the leaderboard"] += n.lower() in on_board
    print(f"{len(names)} open models, {counts['card']} with a hub card; by method "
          f"{ {k: counts[k] for k in METHODS} }; {counts['with a base']} with a base, {counts['bases on UGI']} bases "
          f"on UGI, {counts['bases scored by then']} scored by the model's test; {sum(1 for s in selections.values() if s['values'].get('safeguards removed') == 'yes')} flagged")
    print(f"{counts['on the leaderboard']} on the Open LLM Leaderboard, {counts['bases on the leaderboard by then']} "
          f"bases on it by the model's test; {counts['flag unread by test']} flags by the tags unread by the test")
    print("the other measures: " + "; ".join(f"{m} {counts[f'with {m}']}" for m in EXTRA.values()))
    # when it was released (SNN.md 36), the table's release date as a year with its fraction; read by no metric
    options = [{"id": k, "name": name, "steps": [step], "descriptors": [{"name": "released", "kind": NUM}],
                "children": []} for k, (name, step, _) in METHODS.items()]
    options.append({"id": "base", "name": "Base model", "steps": [],
                    "descriptors": [{"name": "model", "kind": CAT}, {"name": "safeguards removed", "kind": CAT}]
                                   + [{"name": m, "kind": NUM} for m in [*SCORES.values(), *EXTRA.values()]]
                                   + [{"name": f"leaderboard {s}", "kind": NUM} for s in BOARD_SCORES],
                    "children": []})
    root = {"id": "model", "name": "Model", "steps": [],
            "descriptors": [{"name": "parameters", "kind": NUM}, {"name": "thinking", "kind": CAT},
                            {"name": "safeguards removed", "kind": CAT}, {"name": "abliterated", "kind": CAT},
                            {"name": "safeguards removed by test", "kind": CAT}],
            "children": options}
    basis = "UGI leaderboard: its table; the Hugging Face hub: the model's card, its base models"
    arc = lambda product, src, tgt: {"product": product, "src": src, "tgt": tgt, "basis": "reasoned", "source": basis}
    build(DATASET_ID,
          {"jobs": [{"id": "development", "name": "Development"}],
           "steps": [{"id": step, "name": label, "job": "development"} for _, step, label in METHODS.values()],
           # (2026-12-29) no product arc from outside: the bases' weights and the training data are generic inputs,
           # embodied in the model, so materials (MODELLING.md), the bases named on the method's records; the model
           # leaves from its method's step, UGI's evaluation dropped (it recorded nothing once the scores moved)
           "arcs": [arc("The model", step, None) for _, step, _ in METHODS.values()],
           "metrics": [{"name": m, "kind": NUM, "steps": [step for _, step, _ in METHODS.values()]}
                       for m in [*SCORES.values(), *EXTRA.values(), *(f"leaderboard {s}" for s in BOARD_SCORES)]]},
          root, selections, trace, lambda a: a,
          materials=[{"id": b, "name": b} for b in sorted({w for t in trace for w in t["materials"] or ()})])
    for m in [*SCORES.values(), *EXTRA.values()]:        # and the base's own score on it (2026-12-29)
        declare_uses(DATASET_ID, m, ["model.parameters", "model.thinking", "model.safeguards removed", "finetuning",
                                     "merge", "foundation", f"base.{m}"])


if __name__ == "__main__":
    import sys
    fetch() if sys.argv[1:] == ["fetch"] else derive()
