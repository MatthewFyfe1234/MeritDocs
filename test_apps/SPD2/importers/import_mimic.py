"""Imports the MIMIC-IV dataset: reads MIMIC-IV's tables, as published, streaming the large ones, and writes the
model's JSON files.

The cut, fixed before any forecast: every admission of three case types, each chosen by its billing group (HCFA
DRG, TYPES), on one shared master process: a case type and the care a patient needs select which of its steps run.
Left out, and counted: a bypass admission with no theatre or cardiac ICU recorded (its ICU arrival is the OR
Received event, or the first cardiac ICU transfer after theatre where that is not charted), and an admission with no
care recorded in the ED, an ICU or a ward.
Each stay's course is read from its transfers between care units, its ICU procedure events, its orders
and its charting, and each step timed by the events that start and end it (STEPS). Who executed each step
is read from the events too (AGENTS). The jobs, the steps and the specification follow the breakdown of
the hospital model (models/hospital) cut down to what the raw data times; they are reasoned choices, not
in the data. The arcs are the moves between steps that the stays make.

Usage:
    py -m importers.import_mimic        (re)import data/mimic-iv/ from data/mimic-iv/source/
"""

import csv
import gzip
import re
from collections import Counter, defaultdict
from datetime import datetime

from business import DATA
from importers.common import (build, cached, instance, job_chain, moves, process_from_moves, record, records_as, slug,
                              specification)

DATASET_ID = "mimic-iv"
RECORDS = records_as("start", "duration", 1)           # dated at the step's first stay's start, in hours (the dates
                                                        # shifted per patient, so the folds are leave-one-out)
SOURCE = DATA / DATASET_ID / "source"
CACHE = SOURCE / "cases.json"                    # the cases read, so a re-import need not stream the tables again

# The case types: (id, billing group the admissions are chosen by)
TYPES = [("cabg", "CORONARY BYPASS"), ("renal", "RENAL FAILURE"), ("sepsis", "SEPTICEMIA OR SEVERE SEPSIS")]

JOBS = [("ED", "Emergency medicine"), ("CS", "Cardiac surgery"), ("CC", "Critical care"), ("WD", "Ward"),
        ("DP", "Discharge planning")]

# The steps, each in its job, in the pathway's order, with what starts and ends it
STEPS = [
    ("ed", "Emergency assessment", "ED", "time in the emergency department, its observation unit included"),
    ("ward-before", "Ward care before intensive care", "WD", "time on wards before the first ICU transfer, for a "
                                                              "patient who deteriorates there"),
    ("pre-op", "Pre-operative workup", "CS", "from admission, or leaving the ED, to leaving for theatre: in time of "
                                             "the first PACU or CVICU transfer"),
    ("operate", "Operate", "CS", "from leaving for theatre to arriving in the ICU: the ICU's OR Received event"),
    ("ventilate", "Ventilate and wean", "CC", "from arriving from theatre to extubation: end of the Invasive "
                                              "Ventilation event"),
    ("icu", "Intensive care", "CC", "time in intensive care units; after surgery, from extubation"),
    ("ward", "Ward care", "WD", "time on wards; after surgery, from leaving the ICU; to the doctor's discharge "
                                "order where there is one, else to discharge"),
    # the patient medically ready, waiting on discharge planning, transport and the family: the hospital's flow,
    # not the ward's medicine
    ("discharge", "Discharge", "DP", "from the last discharge order on the ward (poe, ADT orders: Discharge) to "
                                     "leaving the hospital"),
]

# Who executed each step, as the data records it. The operating surgeon is not recorded: the one who
# orders most on the day of surgery stands in.
AGENTS = {
    "ed": "the provider with most orders in the ED (poe.order_provider_id)",
    "pre-op": "the admitting provider (admissions.admit_provider_id)",
    "operate": "the provider with most orders on the day of surgery (poe.order_provider_id)",
    "ventilate": "the caregiver recording the ventilation (procedureevents.caregiver_id)",
    "icu": "the caregiver charting most in the ICU (chartevents.caregiver_id)",
    "ward": "the provider with most orders on the wards (poe.order_provider_id)",
    "ward-before": "as the ward's, counted over all the stay's ward time (the cache keeps no orders by span)",
    "discharge": "the provider placing the discharge order (case management and transport are not recorded)",
}

# The product on each move between steps, or into or out of the process (None): what its source step makes, recorded
# against the patient and worked from by the steps after (2026-11-30; before, the patient, named for the move, which
# makes every move a product). The patient is what the work is done on, as a house is; from outside, what arrives.
MADE = {"ed": "ED assessment and admission decision", "pre-op": "Pre-operative workup", "operate": "Operative record",
        "ventilate": "Ventilation and weaning record", "ward-before": "Ward assessment", "icu": "ICU care record",
        "ward": "Ward care record", "discharge": "Discharge summary"}
ARRIVES = {"ed": "Emergency arrival", "pre-op": "Planned admission", "icu": "Admission to ICU",
           "ventilate": "Admission to ICU", "ward": "Admission to a ward", "ward-before": "Admission to a ward"}
PRODUCTS = {**{(None, v): p for v, p in ARRIVES.items()},
            **{(u, v): MADE[u] for u, v in [
                ("ed", "ward-before"), ("ed", None), ("ed", "pre-op"), ("ed", "icu"), ("ed", "ward"),
                ("ed", "ventilate"), ("ward-before", "icu"), ("ward-before", "ward"), ("ward-before", "ventilate"),
                ("pre-op", "operate"), ("operate", "ventilate"), ("operate", "icu"), ("ventilate", "icu"),
                ("ventilate", "ward"), ("ventilate", None), ("icu", "ward"), ("icu", None), ("ward", None),
                ("ward", "discharge"), ("discharge", None)]}}

# What a case takes on, after the hospital model's anatomy: (id, name, steps, descriptors, children). Its
# case type, and the care it needs, each care setting a node of its own, as a case may not need it.
SPECIFICATION = ("patient", "Patient", [],
                 [{"name": "age", "kind": "numerical"},
                  {"name": "admission", "kind": "categorical"},
                  # the admission's billing group (its DRG), as the hospital classifies the stay: read by every
                  # step, the care settings' among them, which the condition's node beside them does not reach
                  {"name": "billing group", "kind": "categorical"},
                  # known at arrival from the patient's earlier stays (2026-11-28, arrival)
                  {"name": "prior admissions", "kind": "numerical"},
                  {"name": "on dialysis", "kind": "categorical"},
                  # the weight where one is recorded (the outpatient reading nearest the admission, else the ICU's),
                  # unbound where none is, the stay kept (2026-11-29, a descriptor may go unbound; before, on an
                  # optional node that brought no step, so no step read it)
                  {"name": "weight", "kind": "numerical"}], [
    ("chest", "Chest", [], [], [
        ("bypass", "Coronary artery bypass", ["pre-op", "operate"],
         [{"name": "grafts", "kind": "numerical", "range": [1, 5]}], []),
    ]),
    # the condition's severity at arrival, where a lab was drawn then (arrival, LAB_HOURS)
    ("kidneys", "Kidneys", [], [], [
        ("renal-failure", "Renal failure", [], [], [
            ("creatinine-at-arrival", "Creatinine at arrival", [], [{"name": "creatinine", "kind": "numerical"}], []),
        ]),
    ]),
    ("whole-body", "Whole body", [], [], [
        ("sepsis", "Sepsis", [], [], [
            ("lactate-at-arrival", "Lactate at arrival", [], [{"name": "lactate", "kind": "numerical"}], []),
        ]),
    ]),
    # the care given, each setting named for what it provides (2026-11-28; "Care coordination" and the settings' names
    # before): a service, part of what the stay delivers
    ("care", "Care received", [], [], [
        # invasive ventilation, whatever the condition (2026-11-28; before, after bypass only)
        ("ventilation", "Ventilation received", ["ventilate"], [], []),
        ("emergency", "Emergency care received", ["ed"], [], []),
        ("early-ward", "Ward care before intensive care", ["ward-before"], [], []),
        ("intensive", "Intensive care received", ["icu"], [], []),
        ("wards", "Ward care received", ["ward"], [], []),
        ("discharge-planning", "Discharge plan", ["discharge"], [], []),
    ]),
])
TYPE_NODE = {"cabg": ("chest", "bypass"), "renal": ("kidneys", "renal-failure"), "sepsis": ("whole-body", "sepsis")}
CARE_NODE = {"ventilate": "ventilation", "ed": "emergency", "ward-before": "early-ward", "icu": "intensive",
             "ward": "wards", "discharge": "discharge-planning"}
LAB_NODE = {"renal": ("creatinine-at-arrival", "creatinine"), "sepsis": ("lactate-at-arrival", "lactate")}

# The admission types, as planned or not: split further, a type has too few cases to forecast from
PLANNED = {"ELECTIVE", "SURGICAL SAME DAY ADMISSION"}

COUNTS = {"single": 1, "one": 1, "double": 2, "two": 2, "three": 3, "four": 4}

# The paper's anaesthetic example (worked examples, Figure 9), as the ICU records it: the first propofol
# infusion started in a stay, its dose a metric of the material used, and the largest fall in mean
# arterial pressure (MAP) within the hour after it, from the last reading in the hour before, a metric
# depending on the dose. Theatre is not recorded, so this is sedation started in the ICU, not induction.
SEDATIVE = "Propofol"
MAP = {"Arterial Blood Pressure mean", "Non Invasive Blood Pressure mean"}
WINDOW = 60                                      # minutes before and after the start the MAP is read in
METRICS = [
    {"name": "duration", "kind": "numerical"},
    {"name": "propofol dose", "kind": "numerical", "steps": ["ventilate", "icu"]},          # mcg/kg/min
    {"name": "MAP fall", "kind": "numerical", "steps": ["ventilate", "icu"], "depends": "propofol dose"},  # mmHg
    # where the patient goes (admissions.discharge_location): discharge planning's product, home or a facility
    {"name": "destination", "kind": "categorical", "steps": ["discharge"]},
]

# The inventory the ICU steps drew on: each drug, fluid or feed given there (inputevents) as a material,
# those given in at least MIN_CASES stays, and the machines (procedureevents) as tools. The wards and
# the ED record no inventory here, their records leaving tools and materials unrecorded.
MIN_CASES = 3
TOOLS = {"Invasive Ventilation": "Ventilator", "Non-invasive Ventilation": "Non-invasive ventilator",
         "Dialysis - CRRT": "CRRT machine"}
LBS = 0.45359237
# Not materials drawn on: what the patient drank or was given before the ICU, and the carrier solutions
# drugs are mixed in, recorded as items of their own
NOT_MATERIALS = ("14-", "16-")                   # order categories: oral or gastric intake, pre-admission
CARRIERS = {"Solution", "Piggyback", "Sterile Water"}


def table(name, key=None, wanted=None, columns=None):
    """A table's rows, as dicts of the columns wanted (all by default), streamed; with key, only the rows whose
       key is in wanted, each tested before it is made a dict, so a large table is read once without holding it."""
    with gzip.open(SOURCE / f"{name}.csv.gz", "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        at_key = head.index(key) if key else None
        keep = [(c, head.index(c)) for c in (columns or head)]
        for row in r:
            if at_key is None or row[at_key] in wanted:
                yield {c: row[i] for c, i in keep}


def by_admission(name, wanted, columns=None):
    """A table's rows for the admissions wanted, by admission."""
    rows = defaultdict(list)
    for r in table(name, "hadm_id", wanted, columns and ["hadm_id", *columns]):
        rows[r["hadm_id"]].append(r)
    return rows


def charting(wanted, maps):
    """From chartevents, for the admissions wanted: how many entries each caregiver charted in each hour,
       {hadm: Counter((caregiver, hour))}, and the readings of the MAP items, {hadm: [(time, value)]}."""
    charted, readings = defaultdict(Counter), defaultdict(list)
    with gzip.open(SOURCE / "icu/chartevents.csv.gz", "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        h, who, t, item, v = (head.index(c) for c in ("hadm_id", "caregiver_id", "charttime", "itemid", "valuenum"))
        for row in r:
            if row[h] in wanted:
                if row[who]:
                    charted[row[h]][(row[who], row[t][:13])] += 1
                if row[item] in maps and row[v]:
                    readings[row[h]].append((row[t], float(row[v])))
    return charted, readings


def at(text):
    return datetime.fromisoformat(text)


def hours(start, end):
    return (at(end) - at(start)).total_seconds() / 3600


def unit(careunit):
    """A care unit's kind: "ed", "icu", "theatre" or "ward"."""
    if careunit.startswith("Emergency Department"):
        return "ed"
    if "Intensive Care" in careunit or "SICU" in careunit or "(CCU)" in careunit:
        return "icu"
    return "theatre" if careunit == "PACU" else "ward"


def grafts(titles):
    """The arteries bypassed, counted from the procedure codes' titles: "(Aorto)coronary bypass of three
       coronary arteries" is 3, "Single internal mammary-coronary artery bypass" 1."""
    n = 0
    for t in titles:
        t = t.lower()
        if "bypass" not in t or "excision" in t:
            continue
        m = re.search(r"\b(single|one|double|two|three|four)\b", t)
        n += COUNTS[m.group(1)] if m else 1
    return n


class Sources:
    """The tables a case is read from, each by admission, kept to the admissions of the case types."""
    def __init__(self):
        drg = {r["hadm_id"]: r["description"] for r in table("hosp/drgcodes") if r["drg_type"] == "HCFA"}
        self.types = {h: t for t, group in TYPES for h, d in drg.items() if d.startswith(group)}
        wanted = set(self.types)
        print(f"{len(wanted)} admissions of the case types", flush=True)
        self.admissions = {r["hadm_id"]: r for r in table("hosp/admissions", "hadm_id", wanted)}
        subjects = {a["subject_id"] for a in self.admissions.values()}
        self.patients = {r["subject_id"]: r for r in table("hosp/patients", "subject_id", subjects)}
        self.items = {r["itemid"]: r["label"] for r in table("icu/d_items")}
        self.titles = {(r["icd_code"], r["icd_version"]): r["long_title"] for r in table("hosp/d_icd_procedures")}
        self.transfers = by_admission("hosp/transfers", wanted)
        self.procedures = by_admission("icu/procedureevents", wanted)
        self.orders = by_admission("hosp/poe", wanted, ["order_provider_id", "ordertime"])
        self.coded = by_admission("hosp/procedures_icd", wanted)
        self.inputs = by_admission("icu/inputevents", wanted,
                                   ["itemid", "starttime", "rate", "rateuom", "caregiver_id", "patientweight",
                                    "ordercategoryname"])
        print("tables read; charting next", flush=True)
        self.omr = defaultdict(list)
        for r in table("hosp/omr", "subject_id", subjects):
            self.omr[r["subject_id"]].append(r)
        maps = {i for i, label in self.items.items() if label in MAP}
        self.charted, self.maps = charting(wanted, maps)
        print("charting read", flush=True)


def most(rows, who, when, spans):
    """Who appears most in rows within the spans of time, [(start, end)], or None."""
    c = Counter(r[who] for r in rows if r[who] and any(s <= r[when] <= e for s, e in spans))
    return c.most_common(1)[0][0] if c else None


def most_charting(charted, spans):
    """The caregiver who charted most within the spans of time, counted by the hour, or None."""
    c = Counter()
    for (who, hour), n in charted.items():
        if any(s[:13] <= hour <= e[:13] for s, e in spans):
            c[who] += n
    return c.most_common(1)[0][0] if c else None


def surgical(h, src, stays):
    """A coronary bypass stay's steps: the ED if it came through it, the workup to theatre, the operation,
       ventilation after it where recorded, then the ICU from extubation and the wards to discharge."""
    a = src.admissions[h]
    events = defaultdict(list)
    for e in src.procedures[h]:
        events[src.items[e["itemid"]]].append(e)
    theatre = next((t["intime"] for t in stays if unit(t["careunit"]) == "theatre" or "CVICU" in t["careunit"]), None)
    cvicu = [t["intime"] for t in stays if "CVICU" in t["careunit"]]
    if theatre is None or not cvicu:
        return None                                      # no theatre or cardiac ICU recorded
    # arrival in the ICU from theatre: the OR Received event, or, where it is not charted (most of 2020-2022), the
    # first cardiac ICU transfer after leaving for theatre
    received = (min(e["starttime"] for e in events["OR Received"]) if events["OR Received"]
                else min((c for c in cvicu if c >= theatre), default=None))
    if received is None:
        return None
    vent = min((e for e in events["Invasive Ventilation"] if e["endtime"] > received),
               key=lambda e: e["starttime"], default=None)
    left_icu = max(t["outtime"] for t in stays if "CVICU" in t["careunit"])
    extubated = vent["endtime"] if vent else received
    steps = {}
    ed = [t for t in stays if unit(t["careunit"]) == "ed"]
    if ed:
        steps["ed"] = ([(t["intime"], t["outtime"]) for t in ed],
                       most(src.orders[h], "order_provider_id", "ordertime", [(t["intime"], t["outtime"]) for t in ed]))
    workup = ed[-1]["outtime"] if ed else a["admittime"]
    steps["pre-op"] = ([(workup, theatre)], a["admit_provider_id"])
    steps["operate"] = ([(theatre, received)], most(src.orders[h], "order_provider_id", "ordertime",
                                                    [(received[:10], received[:10] + " 23:59:59")]))
    if vent:
        steps["ventilate"] = ([(received, extubated)], vent["caregiver_id"])
    steps["icu"] = ([(extubated, left_icu)], most_charting(src.charted[h], [(extubated, left_icu)]))
    steps["ward"] = ([(left_icu, a["dischtime"])], most(src.orders[h], "order_provider_id", "ordertime",
                                                       [(left_icu, a["dischtime"])]))
    return steps


def medical(h, src, stays):
    """A medical stay's steps: its time in the ED, in intensive care and on wards, each where it has any,
       a stay moving back and forth counted as its time in each."""
    steps = {}
    for kind in ("ed", "icu", "ward"):
        spans = [(t["intime"], t["outtime"]) for t in stays if unit(t["careunit"]) == kind]
        if spans:
            who = (most_charting(src.charted[h], spans) if kind == "icu"
                   else most(src.orders[h], "order_provider_id", "ordertime", spans))
            steps[kind] = (spans, who)
    return steps


def weight(h, src):
    """The patient's weight in kg: the outpatient record's weight nearest the admission, or else the ICU's
       admission weight, or None."""
    a = src.admissions[h]
    day = at(a["admittime"]).date()
    readings = [(abs((datetime.fromisoformat(r["chartdate"]).date() - day).days), float(r["result_value"]))
                for r in src.omr[a["subject_id"]] if r["result_name"] == "Weight (Lbs)"]
    if readings:
        return round(min(readings)[1] * LBS, 1)
    icu = [float(r["patientweight"]) for r in src.inputs[h] if r["patientweight"]]
    return icu[0] if icu else None


def sedation(h, src, steps):
    """The first propofol infusion started in the stay, where MAP is read in the hour before and after:
       the step it falls in, when, who started it, its dose (mcg/kg/min) and the fall in MAP (mmHg)."""
    starts = sorted((r for r in src.inputs[h] if src.items[r["itemid"]] == SEDATIVE and r["rateuom"].startswith("mcg/kg")),
                    key=lambda r: r["starttime"])
    readings = sorted(src.maps[h])
    for r in starts:
        t = at(r["starttime"])
        before = [v for c, v in readings if 0 <= (t - at(c)).total_seconds() <= WINDOW * 60]
        after = [v for c, v in readings if 0 < (at(c) - t).total_seconds() <= WINDOW * 60]
        step = next((s for s in ("ventilate", "icu") if s in steps
                     and any(a <= r["starttime"] <= b for a, b in steps[s][0])), None)
        if before and after and step:
            return {"step": step, "time": r["starttime"], "agent": r["caregiver_id"] or None,
                    "dose": round(float(r["rate"]), 2), "fall": round(before[-1] - min(after), 1)}
    return None


def inventory(h, src, steps):
    """What each ICU step drew on, {step: (tools, materials)}: the machines in use and the drugs, fluids
       and feeds started during its spans of time."""
    used = {}
    for s in ("ventilate", "icu"):
        if s not in steps:
            continue
        spans = steps[s][0]
        during = lambda a, b: any(a <= e and b >= f for f, e in spans)        # overlaps a span
        tools = {TOOLS[src.items[e["itemid"]]] for e in src.procedures[h]
                 if src.items[e["itemid"]] in TOOLS and during(e["starttime"], e["endtime"])}
        materials = {src.items[r["itemid"]] for r in src.inputs[h] if during(r["starttime"], r["starttime"])
                     and not r["ordercategoryname"].startswith(NOT_MATERIALS)
                     and src.items[r["itemid"]] not in CARRIERS}
        used[s] = (sorted(tools), sorted(materials))
    return used


def read_cases():
    """Each admission's case type, steps (each its spans of time and who executed it), patient,
       sedation and the inventory its ICU steps drew on."""
    src = Sources()
    cases, dropped = {}, Counter()
    for h, kind in sorted(src.types.items(), key=lambda kv: ([t for t, _ in TYPES].index(kv[1]), kv[0])):
        a = src.admissions.get(h)
        if a is None:
            dropped["no admission record"] += 1
            continue
        stays = sorted((t for t in src.transfers[h] if t["eventtype"] != "discharge"), key=lambda t: t["intime"])
        p = src.patients[a["subject_id"]]
        steps = (surgical if kind == "cabg" else medical)(h, src, stays)
        if not steps:
            dropped[f"{kind}: no theatre or cardiac ICU" if kind == "cabg" else f"{kind}: no care recorded"] += 1
            continue
        cases[f"{kind}-{h}"] = {
            "type": kind,
            "steps": steps,
            "sedation": sedation(h, src, steps),
            "inventory": inventory(h, src, steps),
            "weight": weight(h, src),
            "age": int(p["anchor_age"]) + at(a["admittime"]).year - int(p["anchor_year"]),
            "admission": "Planned" if a["admission_type"] in PLANNED else "Unplanned",
            "grafts": grafts(src.titles[(c["icd_code"], c["icd_version"])] for c in src.coded[h]),
        }
    print(f"{len(cases)} cases; left out: {dict(dropped)}", flush=True)
    return cases


def derive():
    """The process, an arc for each move between steps the stays make; the agents who executed a step or started
       its sedation, the machines the ICU steps used, as tools, and the materials kept."""
    read = cached(CACHE, sorted(SOURCE.glob("*/*.csv.gz")), read_cases)
    known = arrival(read)
    cases = split_discharge(split_ward(ventilated(timed(read), known)))
    made = moves([s for s in ORDER if s in c["steps"]] for c in cases.values())
    missing = made - PRODUCTS.keys()
    if missing:
        raise ValueError(f"no product named for the moves {sorted(missing, key=str)}")
    job_name = dict(JOBS)
    process = process_from_moves([(s, name, j, job_name[j]) for s, name, j, _ in STEPS], made,
                                 dict.fromkeys([None, *ORDER]), METRICS)
    for a in process["arcs"]:                            # each move's product named for the move, not its source
        a["product"] = PRODUCTS[(a["src"], a["tgt"])]
    # each job's steps in turn, a stay's skipped step passing the patient on down the line: where no stay moves
    # straight between two of a job's steps (the ward before intensive care and the ward after), reasoned
    for u, v in job_chain(ORDER, {s: j for s, _, j, _ in STEPS}, [j for j, _ in JOBS]):
        if (u, v) not in made:
            process["arcs"].append({"product": PRODUCTS[(u, v)], "src": u, "tgt": v, "basis": "reasoned"})
    build(DATASET_ID, process, specification(SPECIFICATION), derive_selections(cases, known), derive_trace(cases),
          lambda a: f"Caregiver {a}" if a.isdigit() else f"Provider {a}",
          tools=[{"id": slug(t), "name": t} for t in sorted(set(TOOLS.values()))],
          materials=[{"id": slug(m), "name": m} for m in sorted(stocked(cases))], records=RECORDS)


ORDER = [s for s, *_ in STEPS]


def timed(cases):
    """The cases with each step's spans kept only where both ends are recorded and the end is not before the start;
       a case with a step left with none is left out (counted), as its path would skip a step it took. A case with
       no weight recorded is kept, its weight left unbound (2026-11-29)."""
    kept, dropped = {}, Counter()
    for i, c in cases.items():
        steps = {s: ([(a, b) for a, b in spans if a and b and b >= a], who) for s, (spans, who) in c["steps"].items()}
        untimed = [s for s, (spans, _) in steps.items() if not spans]
        if untimed:
            dropped[f"{c['type']}: {untimed[0]} untimed"] += 1
        else:
            kept[i] = {**c, "steps": steps}
    print(f"{len(kept)} cases timed; {dict(dropped)}", flush=True)
    return kept


def ventilated(cases, known):
    """A medical stay invasively ventilated in intensive care takes ventilation as a step of its own, as a bypass
       stay does (2026-11-28; before, inside intensive care): from its first intensive care arrival to its last
       extubation, the intensive care time after it the ICU step. The time in intensive care before intubation is
       short (sepsis median 0.8 hours, three quarters within 6.6; ventilation-check.txt), so it is taken into the
       ventilation rather than made a step; an episode's gaps likewise. A stay leaving intensive care still
       ventilated has no ICU step after. The ventilation names the ventilator as its tool, its materials unrecorded
       (the ICU's inventory is read over the whole of its time); a sedation started during it moves to it."""
    moved = 0
    for i, c in cases.items():
        st = c["steps"]
        vent = known.get(i, {}).get("vent") or []
        if c["type"] == "cabg" or "icu" not in st or not vent:
            continue
        spans, who = st["icu"]
        start, end = min(a for a, _ in spans), max(b for _, b in spans)
        overlapping = [(a, b) for a, b in vent if a < end and b > start]
        if not overlapping:
            continue
        extubated = min(max(b for _, b in overlapping), end)
        st["ventilate"] = ([(a, min(b, extubated)) for a, b in spans if a < extubated], who)
        after = [(max(a, extubated), b) for a, b in spans if b > extubated]
        if after:
            st["icu"] = (after, who)
        else:
            del st["icu"]
        tools, materials = c["inventory"].get("icu", (None, None))
        c["inventory"] = {**c["inventory"], "ventilate": (["Ventilator"], None)}
        if not after:
            c["inventory"].pop("icu", None)
        sed = c.get("sedation")
        if sed and sed["step"] == "icu" and any(a <= sed["time"] <= b for a, b in st["ventilate"][0]):
            c["sedation"] = {**sed, "step": "ventilate"}
        moved += 1
    print(f"{moved} medical stays with ventilation a step of its own", flush=True)
    return cases


def split_ward(cases):
    """A stay on a ward before its first ICU transfer, as well as after, has two ward steps with different inputs:
       the ward before intensive care, for a patient admitted there who deteriorates, and the ward after, stepping
       down; one ward step would put both after the ICU. Ward spans ending by the first ICU transfer are the ward
       before; the rest the ward after."""
    split = 0
    for c in cases.values():
        st = c["steps"]
        # the first critical care: a medical stay's ventilation, where it has one, now begins its intensive care
        kinds = ("icu",) if c["type"] == "cabg" else ("ventilate", "icu")
        critical = [a for s in kinds if s in st for a, _ in st[s][0]]
        if critical and "ward" in st:
            first_icu = min(critical)
            spans, who = st["ward"]
            before = [(a, b) for a, b in spans if b <= first_icu]
            if before:
                split += 1
                st["ward-before"] = (before, who)
                after = [(a, b) for a, b in spans if b > first_icu]
                if after:
                    st["ward"] = (after, who)
                else:
                    del st["ward"]
    print(f"{split} stays with ward care before intensive care", flush=True)
    return cases


DISCHARGES = SOURCE / "discharges.json"


def read_discharges():
    """{hadm_id: [(order time, provider)]} of the discharge orders (poe: ADT orders, Discharge), streamed."""
    out = defaultdict(list)
    with gzip.open(SOURCE / "hosp/poe.csv.gz", "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        h, t, kind, sub, who = (head.index(c) for c in ("hadm_id", "ordertime", "order_type", "order_subtype",
                                                         "order_provider_id"))
        for row in r:
            if row[kind] == "ADT orders" and row[sub] == "Discharge" and row[h]:
                out[row[h]].append((row[t], row[who] or None))
    return out


def split_discharge(cases):
    """The ward step ended at the last discharge order placed while on the ward, the time after it the discharge
       step: the patient medically ready, waiting on the hospital's discharge planning and transport. A stay with
       no discharge order on its wards (died, left from intensive care, or none placed) keeps its ward step whole."""
    orders = cached(DISCHARGES, [SOURCE / "hosp/poe.csv.gz"], read_discharges)
    goes = {r["hadm_id"]: r["discharge_location"] for r in table("hosp/admissions", "hadm_id",
                                                                  {i.split("-", 1)[1] for i in cases})}
    split = 0
    for i, c in cases.items():
        st = c["steps"]
        if "ward" not in st:
            continue
        spans, who = st["ward"]
        start, end = min(a for a, _ in spans), max(b for _, b in spans)
        placed = [(t, p) for t, p in orders.get(i.split("-", 1)[1], []) if start < t < end]
        if not placed:
            continue
        t, p = max(placed)
        ward = [(a, min(b, t)) for a, b in spans if a < t]
        after = [(max(a, t), b) for a, b in spans if b > t]
        st["ward"], st["discharge"] = (ward, who), (after, p)
        c["destination"] = (goes.get(i.split("-", 1)[1]) or "").capitalize() or None
        split += 1
    print(f"{split} ward stays ended at a discharge order", flush=True)
    return cases


ARRIVAL = SOURCE / "arrival.json"
LAB_HOURS = 6                                    # a lab drawn from arrival to this many hours after counts as at arrival
LABS = {"creatinine": ("Creatinine", "Blood"), "lactate": ("Lactate", "Blood")}
DIALYSIS = {("Z992", "10"), ("V4511", "9")}      # dependence on renal dialysis, ICD-10 and ICD-9


def read_arrival(cases):
    """What is known of each case at arrival, and its ventilation (2026-11-28), {case: {...}}: its invasive
       ventilation spans (procedureevents); the first creatinine and lactate drawn from arrival (its first step's
       start) to LAB_HOURS after, by the patient, as the ED's labs often carry no admission; how many admissions the
       patient had before; and whether an earlier admission recorded dependence on dialysis. Streamed once."""
    hadm = {i.split("-", 1)[1]: i for i in cases}
    arrived = {i: at(min(a for spans, _ in c["steps"].values() for a, _ in spans if a)) for i, c in cases.items()}
    admissions = list(table("hosp/admissions", columns=["subject_id", "hadm_id", "admittime"]))
    subject = {r["hadm_id"]: r["subject_id"] for r in admissions if r["hadm_id"] in hadm}
    subjects = set(subject.values())
    earlier = defaultdict(list)                          # subject: [(admittime, hadm)]
    for r in admissions:
        if r["subject_id"] in subjects:
            earlier[r["subject_id"]].append((r["admittime"], r["hadm_id"]))
    print(f"arrival: {len(hadm)} cases, {len(subjects)} patients", flush=True)
    items = {r["itemid"]: r["label"] for r in table("icu/d_items")}
    vent = defaultdict(list)
    for r in table("icu/procedureevents", "hadm_id", set(hadm), ["hadm_id", "itemid", "starttime", "endtime"]):
        if items.get(r["itemid"]) == "Invasive Ventilation" and r["starttime"] and r["endtime"]:
            vent[hadm[r["hadm_id"]]].append((r["starttime"], r["endtime"]))
    print("arrival: ventilation read", flush=True)
    on_dialysis = {r["hadm_id"] for r in table("hosp/diagnoses_icd", "subject_id", subjects)
                   if (r["icd_code"], r["icd_version"]) in DIALYSIS}
    lab_item = {r["itemid"]: name for r in table("hosp/d_labitems") for name, (label, fluid) in LABS.items()
                if r["label"] == label and r["fluid"] == fluid}
    labs = defaultdict(list)                             # subject: [(time, name, value)]
    with gzip.open(SOURCE / "hosp/labevents.csv.gz", "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        s, item, t, v = (head.index(c) for c in ("subject_id", "itemid", "charttime", "valuenum"))
        for n, row in enumerate(r):
            if row[item] in lab_item and row[s] in subjects and row[v]:
                labs[row[s]].append((row[t], lab_item[row[item]], float(row[v])))
            if n % 20_000_000 == 0:
                print(f"arrival: labevents, {n:,} rows read", flush=True)
    out = {}
    for h, i in hadm.items():
        p, start = subject.get(h), arrived[i]
        mine = next((t for t, x in earlier[p] if x == h), None)
        before = [x for t, x in earlier[p] if mine and t < mine]
        first = {}
        for t, name, value in sorted(labs[p]):
            if name not in first and 0 <= (at(t) - start).total_seconds() <= LAB_HOURS * 3600:
                first[name] = value
        out[i] = {"vent": sorted(vent[i]), **{name: first.get(name) for name in LABS},
                  "prior admissions": len(before), "on dialysis": "Yes" if on_dialysis & set(before) else "No"}
    return out


def arrival(cases):
    """read_arrival, cached in data/mimic-iv/source/arrival.json."""
    return cached(ARRIVAL, [SOURCE / "hosp/labevents.csv.gz", CACHE], lambda: read_arrival(cases))


def stocked(cases):
    """The materials kept: those given in at least MIN_CASES stays, propofol always."""
    stays = Counter(m for c in cases.values() for m in {m for _, ms in c["inventory"].values() for m in ms or ()})
    return {m for m, n in stays.items() if n >= MIN_CASES} | {SEDATIVE}


def derive_selections(cases, known):
    """Each admission's selection: the patient, with what its earlier stays tell (known, see arrival), its weight
       where recorded, its case type, the bypass with its grafts, the condition's lab at arrival where drawn, and
       the care settings it passed through, invasive ventilation among them."""
    selections = {}
    for i, c in cases.items():
        node = lambda id, values=None, children=(): instance(i, id, values, children)
        group, leaf = TYPE_NODE[c["type"]]
        k = known.get(i, {})
        if c["type"] == "cabg":
            kind = node(leaf, {"grafts": c["grafts"]})
        else:
            lab, name = LAB_NODE[c["type"]]
            kind = node(leaf, children=[node(lab, {name: k[name]})] if k.get(name) is not None else [])
        care = [node(n) for s, n in CARE_NODE.items() if s in c["steps"]]
        weighed = {"weight": c["weight"]} if c["weight"] is not None else {}
        selections[i] = node("patient", {"age": c["age"], "admission": c["admission"],
                                         "billing group": dict(TYPES)[c["type"]].capitalize(),
                                         "prior admissions": k.get("prior admissions", 0),
                                         "on dialysis": k.get("on dialysis", "No"), **weighed},
                             [node(group, children=[kind]), node("care", children=care)])
    return selections


def derive_trace(cases):
    """One record per step executed: its duration in hours, the sum of its spans, with its first start,
       who executed it, and, at the ICU steps, the tools and materials it drew on (elsewhere unrecorded,
       None). Where a stay's sedation is recorded, two records more at its step: the propofol dose and
       the fall in MAP, each naming propofol and who started it."""
    kept = {m: slug(m) for m in stocked(cases)}
    trace = []
    for i, c in cases.items():
        for s in ORDER:
            if s not in c["steps"]:
                continue
            spans, who = c["steps"][s]
            tools, materials = c["inventory"].get(s, (None, None))
            trace.append(record(i, s, spans[0][0], "duration", round(sum(hours(a, b) for a, b in spans), 2),
                                [who] if who else None,
                                None if tools is None else sorted(slug(t) for t in tools),
                                None if materials is None else sorted(kept[m] for m in materials if m in kept)))
        if c.get("destination") and "discharge" in c["steps"]:
            spans, who = c["steps"]["discharge"]
            trace.append(record(i, "discharge", spans[0][0], "destination", c["destination"], [who] if who else None,
                                None, None))
        sed = c["sedation"]
        if sed:
            who = [sed["agent"]] if sed["agent"] else None
            trace += [record(i, sed["step"], sed["time"], m, sed[k], who, None, [slug(SEDATIVE)])
                      for m, k in (("propofol dose", "dose"), ("MAP fall", "fall"))]
    return trace


if __name__ == "__main__":
    derive()
