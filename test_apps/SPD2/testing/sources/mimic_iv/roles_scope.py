"""Scope check for a second MIMIC model (mimic-iv-hospital), on the hospital model's finer breakdown (the viewer's
   models/hospital: teams, jobs of 2 to 5 steps, a care tree of anatomy, then structure, then intervention). The
   current mimic-iv is left as it is. Before any import or forecast, four questions:

   1. which case types are commonest: admissions per HCFA billing group (its severity suffix dropped), the TOP
      chosen by count alone among those the hospital model has the team for (the commonest service its admissions
      are first under is one of the model's, teams_to_sql.SERVICES: no obstetrics, 2026-12-01), the current
      model's three marked
   2. does the hospital model's tree, authored from the 100-patient demo, cover the full data: its own builder
      (build_tree.py) run on the chosen types' admissions, PER_TYPE of each, evenly spread, and its nodes compared
      with the demo's; the items it cannot place counted
   3. which of the master's steps those types need, and which the data times at both ends: the steps the demo's
      node-to-step links bring for nodes MIN_CASES or more of a type's admissions reach, and for each step whether
      the data timestamps its end (a product it makes is a timed kind, TIMED) and its start (the job's previous step
      timed at its end, or for a job's first step a timed input). A step timed at one end only has no duration.
   4. per admission, for the steps timed at both ends: in each admission the step is brought for (any node it reaches
      links the step), whether the data records the step's start (the first event of a start kind) and an end after
      it (the first event of an end kind from the start on), and the span between (EVENTS: each kind's table and
      time). A span of 0 is a start and end entered together, not a duration.

   The builder's files (they name admissions) go to data/mimic-iv-hospital/source/tree/, kept out of the repository
   with the MIMIC source; the counts to data/mimic-iv-hospital/prospectingclaude/scope.txt.

   py -m testing.sources.mimic_iv.roles_scope"""

import collections
import contextlib
import csv
import gzip
import json
import re
import sys
from pathlib import Path

from business import DATA

HOSPITAL = Path(r"C:\workspace\viewer\models\hospital")      # the hospital model, read only
SOURCE = DATA / "mimic-source"                                 # the full MIMIC-IV, as published (moved 2026-12-05)
OUT = DATA / "mimic-iv-hospital"                               # the model it scopes (mimic-iv-roles dropped, 2026-12-01)
TREE_OUT = OUT / "source" / "tree"
TOP = 5
PER_TYPE = 1000
MIN_CASES = 30
CURRENT = ("CORONARY BYPASS", "RENAL FAILURE", "SEPTICEMIA OR SEVERE SEPSIS")   # import_mimic.TYPES

# Product kinds (process_products.py) whose making the full data timestamps: orders, results, charting, given
# drugs, moves, admission and discharge. Not timed: reports and opinions (radiology and ECG reports are in other
# MIMIC modules), coded procedures (a date only), coding, and the inferred bed and transfer products.
TIMED = {"order:", "consult_request", "lab_result", "micro_result", "bedside", "line", "ventilation", "prescription",
         "routine_rx", "verify", "emar", "icu_given", "charting", "icu_output", "registration", "admission_decision",
         "transfer_accept", "move", "move_lounge", "patient_move", "bed_alloc", "bed_release", "bed_request",
         "discharge_order", "discharge_arranged", "acceptance", "theatre", "family", "notification"}


def timed(kind):
    return any(kind.startswith(k) if k.endswith(":") else kind == k for k in TIMED)


def group_of(description):
    """The billing group without its severity suffix: 'SEPTICEMIA OR SEVERE SEPSIS W/O MV >96 HOURS W MCC' ->
       'SEPTICEMIA OR SEVERE SEPSIS'."""
    return re.split(r" W(?:/O)? | WITH(?:OUT)? ", description.strip().upper())[0].strip()


def table(rel):
    """A MIMIC table's rows, streamed, with a line every EVERY rows so a long read shows progress (2026-12-05)."""
    with gzip.open(SOURCE / f"{rel}.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), 1):
            if n % EVERY == 0:
                print(f"  {rel}: {n:,} rows read", file=sys.stderr, flush=True)
            yield row


EVERY = 5_000_000


def choose():
    """{group: [hadm_id]} for the TOP groups the model has the team for, every group's count, and each group's
       commonest first service."""
    sys.path.insert(0, str(HOSPITAL))
    from teams_to_sql import SERVICES
    groups = collections.defaultdict(set)
    for r in table("hosp/drgcodes"):
        if r["drg_type"] == "HCFA" and r["hadm_id"]:
            groups[group_of(r["description"])].add(r["hadm_id"])
    first = {}                                         # each admission's first service
    for r in table("hosp/services"):
        if r["hadm_id"] and (r["hadm_id"] not in first or r["transfertime"] < first[r["hadm_id"]][0]):
            first[r["hadm_id"]] = (r["transfertime"], r["curr_service"])
    ranked = sorted(groups.items(), key=lambda kv: -len(kv[1]))
    service = {g: collections.Counter(first[h][1] for h in hs if h in first).most_common(1)[0][0]
               for g, hs in ranked[:30]}
    kept = [(g, hs) for g, hs in ranked[:30] if service[g] in SERVICES][:TOP]
    return {g: sorted(hs) for g, hs in kept}, ranked, service


def sample(hs):
    step = max(1, len(hs) // PER_TYPE)
    return hs[::step][:PER_TYPE]


def build(wanted):
    """Runs the hospital model's tree builder on the wanted admissions of the full data, its output redirected to
       TREE_OUT."""
    sys.path.insert(0, str(HOSPITAL))
    import build_tree

    def rows(rel):
        n = 0
        print(f"  reading {rel}", file=sys.stderr, flush=True)
        for r in table(rel):
            n += 1
            if n % 5_000_000 == 0:
                print(f"    {rel}: {n:,} rows", file=sys.stderr, flush=True)
            if "hadm_id" not in r or r["hadm_id"] in wanted:
                yield r

    TREE_OUT.mkdir(parents=True, exist_ok=True)
    model_out = (HOSPITAL / "out").resolve()

    def redirected(path, mode="r", *a, **kw):
        p = Path(path).resolve()
        if "w" in mode and p.parent == model_out:
            p = TREE_OUT / p.name                         # never over the hospital model's own files
        return open(p, mode, *a, **kw)

    build_tree.rows = rows
    build_tree.open = redirected
    build_tree.main()


def paths(tree):
    by = {n["Id"]: n for n in tree}

    def path(n):
        parts = []
        while n is not None:
            parts.append(n["Name"])
            n = by.get(n["ParentResultNodeId"])
        return " > ".join(reversed(parts))
    return {path(n): n for n in tree}


def master():
    """The demo master: its steps by key, each step's inputs and outputs (product kinds), and node path -> steps."""
    sys.path.insert(0, str(HOSPITAL))
    import process_products
    P = json.load(open(HOSPITAL / "out" / "process.json", encoding="utf-8"))
    kinds = collections.defaultdict(set)
    for p in process_products.load_process_products():
        kinds[p["name"]].add(p["kind"])
    steps = {f"{s['job']} [{s['team']}] step {s['step']}": s for s in P["steps"]}
    makes, needs = collections.defaultdict(set), collections.defaultdict(set)
    for e in P["product_edges"] + P["output_stubs"]:
        makes[e["from"]] |= kinds.get(e["product"], {"other"})
        if "to" in e:
            needs[e["to"]] |= kinds.get(e["product"], {"other"})
    sql = (HOSPITAL / "out" / "network" / "node_result_nodes.sql").read_text(encoding="utf-8")
    links = collections.defaultdict(set)
    q = r"N'((?:[^']|'')*)'"
    for path, job, team, k in re.findall(rf"\({q}, {q}, {q}, (\d+), (?:NULL|\d+)\)", sql):
        links[path.replace("''", "'")].add(f"{job.replace(chr(39) * 2, chr(39))} [{team.replace(chr(39) * 2, chr(39))}] step {k}")
    roots = set(json.load(open(HOSPITAL / "authored" / "job_steps.json", encoding="utf-8-sig"))["root_jobs"])
    return steps, makes, needs, links, roots


def timing(steps, makes, needs, roots):
    """{step key: (start timed, end timed)}."""
    end = {k: any(timed(x) for x in makes[k]) for k in steps}
    out = {}
    for k, s in steps.items():
        before = f"{s['job']} [{s['team']}] step {s['step'] - 1}"
        start = end.get(before, False) if s["step"] > 1 else (s["job"] in roots or any(timed(x) for x in needs[k]))
        out[k] = (start, end[k])
    return out


def kinds_at(steps, makes, needs, roots, k):
    """(start kinds, end kinds) of a step: its end, the timed kinds it makes; its start, the previous step's end, or
       for a job's first step its timed inputs (a root job's, the patient's arrival)."""
    s = steps[k]
    end = {x for x in makes[k] if timed(x)}
    if s["step"] > 1:
        start = {x for x in makes[f"{s['job']} [{s['team']}] step {s['step'] - 1}"] if timed(x)}
    else:
        start = {x for x in needs[k] if timed(x)} | ({"arrival"} if s["job"] in roots else set())
    return start, end


# Each kind's events, (table, time column, which rows): read per admission for question 4. ICU charting stands in by
# the ICU stay's start (the first charting is at arrival; chartevents' 300 million rows not read).
EVENTS = {
    "order:<type>": "hosp/poe ordertime, by order_type", "consult_request": "hosp/poe ordertime, Consults",
    "bed_request": "hosp/poe ordertime, ADT orders other than Discharge", "discharge_order": "hosp/poe ordertime, "
    "ADT orders: Discharge", "verify": "hosp/pharmacy verifiedtime", "prescription": "hosp/prescriptions starttime",
    "acceptance": "hosp/services transfertime", "move": "hosp/transfers intime", "bed_release": "hosp/transfers outtime",
    "registration": "hosp/admissions admittime", "discharge_arranged": "hosp/admissions dischtime",
    "arrival": "hosp/admissions edregtime, else admittime", "bedside, line": "icu/procedureevents starttime",
    "ventilation": "icu/procedureevents endtime, Invasive Ventilation", "theatre": "icu/procedureevents, OR Sent / "
    "Received", "family": "icu/procedureevents, Family", "icu_given": "icu/inputevents starttime",
    "lab_result": "hosp/labevents storetime", "micro_result": "hosp/microbiologyevents storetime",
    "charting": "icu/icustays intime",
}


def events_of(wanted, skip=()):
    """{hadm_id: {kind: sorted times}} for the wanted admissions; the tables in skip not read (their kinds none)."""
    ev = collections.defaultdict(lambda: collections.defaultdict(list))

    def add(h, kinds, t):
        if h in wanted and t:
            for k in kinds:
                ev[h][k].append(t[:19])

    def scan(rel, each):
        if rel in skip:
            return
        print(f"  reading {rel}", file=sys.stderr, flush=True)
        for n, r in enumerate(table(rel), 1):
            if n % 10_000_000 == 0:
                print(f"    {rel}: {n:,} rows", file=sys.stderr, flush=True)
            if r.get("hadm_id") in wanted:
                each(r)

    def poe(r):
        t, kinds = r["order_type"], ["order:" + r["order_type"]]
        if t == "Consults":
            kinds.append("consult_request")
        if t == "ADT orders":
            kinds.append("discharge_order" if r["order_subtype"] == "Discharge" else "bed_request")
        add(r["hadm_id"], kinds, r["ordertime"])
    scan("hosp/poe", poe)
    scan("hosp/pharmacy", lambda r: add(r["hadm_id"], ["verify"], r["verifiedtime"]))
    scan("hosp/prescriptions", lambda r: add(r["hadm_id"], ["prescription", "routine_rx"], r["starttime"]))
    scan("hosp/services", lambda r: add(r["hadm_id"], ["acceptance"], r["transfertime"]))

    def transfer(r):
        add(r["hadm_id"], ["move", "patient_move", "bed_alloc", "move_lounge"], r["intime"])
        add(r["hadm_id"], ["bed_release"], r["outtime"])
    scan("hosp/transfers", transfer)

    def admission(r):
        add(r["hadm_id"], ["registration", "admission_decision", "transfer_accept"], r["admittime"])
        add(r["hadm_id"], ["discharge_arranged"], r["dischtime"])
        add(r["hadm_id"], ["arrival"], r["edregtime"] or r["admittime"])
    scan("hosp/admissions", admission)
    label = {r["itemid"]: r["label"] for r in table("icu/d_items")}

    def procedure(r):
        name = label.get(r["itemid"], "")
        if name == "Invasive Ventilation":
            add(r["hadm_id"], ["ventilation"], r["endtime"])
        if name.startswith("OR "):
            add(r["hadm_id"], ["theatre"], r["starttime"])
        if name.startswith("Family"):
            add(r["hadm_id"], ["family"], r["starttime"])
        add(r["hadm_id"], ["bedside", "line"], r["starttime"])
    scan("icu/procedureevents", procedure)
    scan("icu/inputevents", lambda r: add(r["hadm_id"], ["icu_given"], r["starttime"]))
    scan("icu/icustays", lambda r: add(r["hadm_id"], ["charting", "icu_output"], r["intime"]))
    scan("hosp/microbiologyevents", lambda r: add(r["hadm_id"], ["micro_result"], r["storetime"]))
    scan("hosp/labevents", lambda r: add(r["hadm_id"], ["lab_result"], r["storetime"]))
    for h in ev:
        for k in ev[h]:
            ev[h][k].sort()
    return ev


def span(ev, start, end):
    """Hours from the first start event to the first end event from it on, or None."""
    import bisect
    from datetime import datetime
    starts = [ev[k][0] for k in start if ev.get(k)]
    if not starts:
        return None
    t0 = min(starts)
    ends = [ev[k][i] for k in end if ev.get(k) for i in [bisect.bisect_left(ev[k], t0)] if i < len(ev[k])]
    if not ends:
        return None
    f = "%Y-%m-%d %H:%M:%S"
    return (datetime.strptime(min(ends), f) - datetime.strptime(t0, f)).total_seconds() / 3600


def main():
    chosen, ranked, service = choose()
    print("Admissions by billing group (HCFA DRG, severity dropped), the commonest, with the service they are first "
          "under:")
    for g, hs in ranked[:12]:
        print(f"  {len(hs):6,}  {g} [{service[g]}]{'  (chosen)' if g in chosen else ''}"
              f"{'  (current model)' if g in CURRENT else ''}")
    for g in CURRENT:
        rank = next((i for i, (x, _) in enumerate(ranked, 1) if x == g), None)
        print(f"  current type {g}: rank {rank}")
    picked = {g: sample(hs) for g, hs in chosen.items()}
    of = {h: g for g, hs in picked.items() for h in hs}
    print(f"\nTree built from {len(of):,} admissions, at most {PER_TYPE} of each type, evenly spread")
    build(set(of))

    tree = json.load(open(TREE_OUT / "care_tree.json", encoding="utf-8"))
    events = json.load(open(TREE_OUT / "node_events.json", encoding="utf-8"))
    unplaced = json.load(open(TREE_OUT / "not_placed.json", encoding="utf-8"))
    demo = paths(json.load(open(HOSPITAL / "out" / "care_tree.json", encoding="utf-8")))
    full = paths(tree)
    steps, makes, needs, links, roots = master()
    times = timing(steps, makes, needs, roots)

    print("\n2. The tree on the full data")
    print(f"  nodes: {len(full)} (demo {len(demo)}); in the demo's tree {sum(p in demo for p in full)}, "
          f"new {sum(p not in demo for p in full)}")
    for k, v in unplaced.items():
        print(f"  not placed ({k}): {len(v)} distinct items, e.g. {' | '.join(v[:4])}")
    reach = collections.defaultdict(lambda: collections.defaultdict(set))   # type: path: admissions
    for path, evs in events.items():
        for h, _ in evs:
            if h in of:
                reach[of[h]][path].add(h)

    print(f"\n3. Steps each type needs (nodes {MIN_CASES}+ of its admissions reach), and their timing")
    union, union_new = set(), set()
    for g in chosen:
        n = len(picked[g])
        kept = {p: hs for p, hs in reach[g].items() if len(hs) >= MIN_CASES}
        mapped = [p for p in kept if p in links]
        new = [p for p in kept if p not in demo]
        union_new |= set(new)
        brought = collections.defaultdict(set)
        for p in mapped:
            for k in links[p]:
                brought[k] |= kept[p]
        union |= set(brought)
        both = [k for k in brought if k in times and all(times[k])]
        jobs = collections.Counter(steps[k]["job"] for k in both)
        print(f"\n  {g}: {n} admissions sampled of {len(chosen[g]):,}")
        print(f"    nodes reached by {MIN_CASES}+: {len(kept)}; with steps in the demo's links {len(mapped)}; "
              f"not in the demo's tree {len(new)}")
        print(f"    steps brought {len(brought)}; timed at both ends {len(both)}, one end "
              f"{sum(k in times and any(times[k]) and not all(times[k]) for k in brought)}, neither "
              f"{sum(k in times and not any(times[k]) for k in brought)}")
        print(f"    jobs with 2+ steps timed at both ends: {sum(c >= 2 for c in jobs.values())} of "
              f"{len({steps[k]['job'] for k in brought if k in steps})}")
        for k in sorted(both, key=lambda k: -len(brought[k]))[:12]:
            print(f"      {len(brought[k]) / n:4.0%}  {k}: {steps[k]['name']}")

    both = [k for k in union if k in times and all(times[k])]
    teams = {steps[k]["team"] for k in union if k in steps}
    jobs = collections.Counter((steps[k]["job"], steps[k]["team"]) for k in both)
    print(f"\n  Over the {len(chosen)} types: the master cut to {len(teams)} of 39 teams, "
          f"{len({(steps[k]['job'], steps[k]['team']) for k in union if k in steps})} of {len({(s['job'], s['team']) for s in steps.values()})} "
          f"job copies, {len(union)} of {len(steps)} steps; {len(both)} steps timed at both ends, in "
          f"{len(jobs)} job copies, {sum(c >= 2 for c in jobs.values())} of them with 2 or more")
    print(f"  nodes the types reach that the demo's tree lacks (no steps linked yet): {len(union_new)}")
    for p in sorted(union_new)[:15]:
        print(f"      {p}")

    print("\n4. Per admission, the steps timed at both ends: the share whose start and end are recorded, the share of "
          "those with a span of 0, and the span in hours (median, 10th and 90th percentile)")
    brings = collections.defaultdict(set)                  # admission: steps
    for path, evs in events.items():
        for h, _ in evs:
            if h in of and path in links:
                brings[h] |= links[path]
    ev = events_of(set(of))
    for k in sorted(both, key=lambda k: (steps[k]["team"], steps[k]["job"], steps[k]["step"])):
        start, end = kinds_at(steps, makes, needs, roots, k)
        hs = [h for h in brings if k in brings[h]]
        spans = [s for s in (span(ev.get(h, {}), start, end) for h in hs) if s is not None]
        line = f"  {k}: {steps[k]['name']}  ({' / '.join(sorted(start))} -> {' / '.join(sorted(end))[:60]})"
        if not spans:
            print(f"{line}\n      brought for {len(hs)}, none recorded")
            continue
        spans.sort()
        q = lambda p: spans[min(len(spans) - 1, int(p * len(spans)))]
        print(f"{line}\n      brought for {len(hs)}, recorded {len(spans) / len(hs):.0%}, span 0 "
              f"{sum(s == 0 for s in spans) / len(spans):.0%}; hours {q(0.5):.1f} ({q(0.1):.1f} to {q(0.9):.1f})")
        for g in chosen:
            mine = [s for h in hs if of[h] == g for s in [span(ev.get(h, {}), start, end)] if s is not None]
            if mine:
                mine.sort()
                print(f"        {g[:40]}: {len(mine)}, median {mine[len(mine) // 2]:.1f} h")


if __name__ == "__main__":
    from simulation.prospecting import Tee
    (OUT / "prospectingclaude").mkdir(parents=True, exist_ok=True)
    with open(OUT / "prospectingclaude" / "scope.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
