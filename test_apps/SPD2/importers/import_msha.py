"""Imports the mine inspections dataset: reads MSHA's open data sets (inspections, violations, assessed violations,
mines, quarterly employment), as published, and writes the model's JSON files.

Each regular safety and health inspection is a project on one shared master process. The inspection is done by an
MSHA field office, which logs the hours it took. Each violation found is added to the project as it is cited, and
brings three steps after the inspection: the operator abates it (cited until terminated), MSHA assesses its penalty
(the bill printed), and the assessment becomes a final order. A project's step after the inspection is done once
its last violation is through it, so its time runs from the inspection's end to the last violation's date.

Usage:
    py -m importers.import_msha         (re)import data/msha/ from data/msha/source/
"""

from collections import Counter, defaultdict
from datetime import date

from business import DATA
from importers.common import build, cached, days, instance, number, record, records_as, specification, zipped_rows

DATASET_ID = "msha"
RECORDS = records_as("start", "days", 24)              # dated when the step began (the inspection's start or end, the bill)
SOURCE = DATA / DATASET_ID / "source"
CACHE = SOURCE / "extract.json"                  # the rows read, so a re-import need not stream the tables again
ACTIVITY = "E01"                                 # Regular Safety and Health Inspection
YEARS = ("2017", "2018")                         # inspections begun in these years

STEPS = [("inspect", "Inspect", "IN", "Inspecting office"),
         ("abate", "Abate violations", "OP", "Operator"),
         ("assess", "Assess penalties", "AS", "Assessments"),
         ("finalise", "Final order", "AS", "Assessments")]

METRICS = [
    {"name": "days", "kind": "numerical", "steps": None},             # days the step took
    {"name": "hours", "kind": "numerical", "steps": ["inspect"]},     # inspection hours logged, all inspectors
]


def rows(name, keep=None):
    """A table's rows as dicts, from its zip, keep(row) saying which to keep."""
    return zipped_rows(SOURCE / f"{name}.zip", keep)


def day(text):
    """A date from mm/dd/yyyy, None where blank."""
    if not text or len(text) < 10:
        return None
    m, d, y = text[:10].split("/")
    return date(int(y), int(m), int(d)).isoformat()


def extract():
    """The inspections chosen, their violations and assessments, and their mines' details, read from the tables
       once (see cached)."""
    return cached(CACHE, sorted(SOURCE.glob("*.zip")), read_tables)


def read_tables():
    inspections = {}
    for r in rows("Inspections", lambda r: r["ACTIVITY_CODE"] == ACTIVITY and r["INSPECTION_BEGIN_DT"][-4:] in YEARS):
        inspections[r["EVENT_NO"]] = {
            "mine": r["MINE_ID"], "begin": day(r["INSPECTION_BEGIN_DT"]), "end": day(r["INSPECTION_END_DT"]),
            "office": r["INSPECT_OFFICE_CD"], "hours": number(r["SUM(TOTAL_INSP_HOURS)"]),
            "sections": number(r["ACTIVE_SECTIONS"]) or 0, "coal": r["COAL_METAL_IND"]}
    print(f"{len(inspections)} inspections", flush=True)
    violations = {}
    for r in rows("Violations", lambda r: r["EVENT_NO"] in inspections):
        violations[r["VIOLATION_NO"]] = {
            "event": r["EVENT_NO"], "issued": day(r["VIOLATION_ISSUE_DT"]), "terminated": day(r["TERMINATION_DT"]),
            "violator": r["VIOLATOR_ID"], "sig_sub": 1 if r["SIG_SUB"] == "Y" else 0}
    print(f"{len(violations)} violations", flush=True)
    for r in rows("AssessedViolations", lambda r: r["VIOLATION_NO"] in violations):
        v = violations[r["VIOLATION_NO"]]
        v["billed"], v["final"] = day(r["BILL_PRINT_DT"]), day(r["FINAL_ORDER_DT"])
    mines_wanted = {i["mine"] for i in inspections.values()}
    mines = {r["MINE_ID"]: {"type": r["CURRENT_MINE_TYPE"], "commodity": r["PRIMARY_CANVASS"] or "None"}
             for r in rows("Mines", lambda r: r["MINE_ID"] in mines_wanted)}
    employees = defaultdict(dict)                        # mine: {(year, quarter): average employees, all subunits}
    for r in rows("MinesProdQuarterly", lambda r: r["MINE_ID"] in mines_wanted and r["CAL_YR"] in ("2016", *YEARS)):
        q = (int(r["CAL_YR"]), int(r["CAL_QTR"]))
        employees[r["MINE_ID"]][f"{q[0]}-{q[1]}"] = employees[r["MINE_ID"]].get(f"{q[0]}-{q[1]}", 0) + (
            number(r["AVG_EMPLOYEE_CNT"]) or 0)
    return {"inspections": inspections, "violations": violations, "mines": mines, "employees": employees}


def before(d):
    """The quarter before the one date d falls in, as "year-quarter"."""
    y, q = int(d[:4]), (int(d[5:7]) - 1) // 3 + 1
    return f"{y - 1}-4" if q == 1 else f"{y}-{q - 1}"


def elapsed(a, b):
    """The days a step ran past a (the inspection's end, or the bill), to b: 0 where it was done by then, as most
       abatements are, during the inspection. No date in the cut is out of order: none terminated before it was
       cited, none final before it was billed."""
    return max(0, days(a, b))


def read_inspections():
    data = extract()
    dropped, cases = Counter(), {}
    by_event = defaultdict(list)
    for no, v in data["violations"].items():
        by_event[v["event"]].append((no, v))
    for e, i in data["inspections"].items():
        if not (i["begin"] and i["end"] and i["hours"] is not None and i["mine"] in data["mines"]):
            dropped["incomplete inspection"] += 1
            continue
        vs = by_event.get(e, [])
        if vs and not all(v["terminated"] and v.get("billed") and v.get("final") for _, v in vs):
            dropped["violation not through"] += 1           # a violation not terminated, billed or final
            continue
        employees = data["employees"].get(i["mine"], {}).get(before(i["begin"]))
        if employees is None:
            dropped["no employees recorded the quarter before"] += 1
            continue
        mine = data["mines"][i["mine"]]
        cases[e] = {**i, "type": mine["type"], "commodity": mine["commodity"], "employees": employees,
                    "violations": vs}
    print(f"{len(cases)} inspections; left out: {dict(dropped)}")
    return cases


ARCS = [("Mine", None, "inspect"), ("Inspection report", "inspect", None), ("Citation", "inspect", "abate"),
        ("Citation", "inspect", "assess"), ("Abated violation", "abate", None),
        ("Proposed assessment", "assess", "finalise"), ("Final order", "finalise", None)]
DESCRIPTORS = [("mine type", "categorical", "type"), ("commodity", "categorical", "commodity"),
               ("employees", "numerical", "employees"), ("active sections", "numerical", "sections")]

# What each violation records of what must be put right (2026-11-27), categorical, "None" where blank: the standard
# cited, grouped by its part of 30 CFR and its section's subject (56.14 machinery, 75.4 combustible materials), and
# the inspector's gravity (likelihood, injury), negligence and the citation's type. A violation is cited during the
# inspection, so all of it is read back: known before the abatement, not before the inspection (REPORT.md).
VIOLATION_FIELDS = {"likelihood": "LIKELIHOOD", "injury": "INJ_ILLNESS", "negligence": "NEGLIGENCE",
                    "citation type": "CIT_ORD_SAFE"}
FIELDS_CACHE = SOURCE / "violation-fields.json"


def standard(part_section):
    """The standard's group: its part and its section's leading digits, 56.14132(a) as 56.14, 75.400 as 75.4."""
    text = (part_section or "").strip()
    if "." not in text:
        return "None"
    part, section = text.split(".", 1)
    digits = "".join(ch for ch in section if ch.isdigit())
    return f"{part}.{digits[:2] if len(digits) >= 5 else digits[:1]}" if digits else part


def violation_fields(numbers):
    """{violation: {field: value}} for the violations given, read from Violations.zip once (see cached)."""
    def read_fields():
        return {r["VIOLATION_NO"]: {"standard": standard(r.get("PART_SECTION")),
                                    **{k: (r.get(c) or "").strip() or "None" for k, c in VIOLATION_FIELDS.items()}}
                for r in rows("Violations", lambda r: r["VIOLATION_NO"] in numbers)}
    return cached(FIELDS_CACHE, [SOURCE / "Violations.zip"], read_fields)


def derive():
    """The inspection, with its mine's details, and a violation node for each violation cited; the inspecting
       offices and the operators cited as agents."""
    cases = read_inspections()
    more = violation_fields({no for c in cases.values() for no, _ in c["violations"]})
    named = ["standard"] + list(VIOLATION_FIELDS)
    blank = {k: "None" for k in named}
    jobs = dict((j, n) for _, _, j, n in STEPS)
    build(DATASET_ID,
          {"jobs": [{"id": j, "name": n} for j, n in jobs.items()],
           "steps": [{"id": s, "name": name, "job": j} for s, name, j, _ in STEPS],
           "arcs": [{"product": p, "src": u, "tgt": v, "basis": "reasoned"} for p, u, v in ARCS],
           "metrics": [{k: v for k, v in m.items() if v is not None} for m in METRICS]},
          specification(("inspection", "Inspection", ["inspect"], [{"name": n, "kind": k} for n, k, _ in DESCRIPTORS],
                         [("violation", "Violation", ["abate", "assess", "finalise"],
                           [{"name": "significant and substantial", "kind": "numerical"}]
                           + [{"name": n, "kind": "categorical"} for n in named], [])])),
          {e: instance(e, "inspection", {n: c[f] for n, _, f in DESCRIPTORS},
                       [instance(e, "violation", {"significant and substantial": v["sig_sub"], **more.get(no, blank)},
                                 key=f"v{no}")
                        for no, v in c["violations"]]) for e, c in cases.items()},
          derive_trace(cases),
          lambda a: f"{'Office' if a[0] == 'o' else 'Operator'} {a[1:]}", records=RECORDS)


def derive_trace(cases):
    """The inspection's days and hours, dated by its start, naming its office; and for a project with violations,
       each later step's days from the inspection's end to its last violation's date, dated by the inspection's
       end, the abatement naming the operators cited."""
    trace = []
    for e, c in cases.items():
        office = [f"o{c['office']}"] if c["office"] else None
        trace += [record(e, "inspect", c["begin"], "days", elapsed(c["begin"], c["end"]) + 1, office),
                  record(e, "inspect", c["begin"], "hours", c["hours"], office)]
        vs = [v for _, v in c["violations"]]
        if vs:
            last = lambda field: max(v[field] for v in vs)
            operators = sorted({f"p{v['violator']}" for v in vs if v["violator"]}) or None
            trace += [record(e, "abate", c["end"], "days", elapsed(c["end"], last("terminated")), operators),
                      record(e, "assess", c["end"], "days", elapsed(c["end"], last("billed"))),
                      record(e, "finalise", last("billed"), "days", elapsed(last("billed"), last("final")))]
    return trace


if __name__ == "__main__":
    derive()
