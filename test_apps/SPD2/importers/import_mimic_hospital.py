"""Imports a second MIMIC-IV model, the hospital model distilled (mimic-iv-hospital; mimic-iv is left as it is): the
viewer's models/hospital, distilled with as little reshaping as it allows: its care tree, teams, jobs, steps and the
products between them, cut to the subset the commonest case types need, each admission a project.

The cut, fixed before any forecast (testing/sources/mimic_iv/roles_scope.py):
- the case types: the five commonest billing groups whose admissions are first under a service the hospital model has
  the team for (sepsis, digestive disorders, heart failure, stroke, psychoses), and from 2026-12-01 five more for
  descriptors that should drive what a stay uses (ADDED: GI haemorrhage, coronary bypass, cardiac valve surgery,
  diabetes, major joint replacement of the lower limb); at most 1,000 admissions of each, evenly spread; on the
  patient, the labs drawn at arrival (LABS, the first within LAB_HOURS)
- the specification (2026-12-01, as the hospital model intends it; see DIAGNOSES): the patient, the body area, the
  body system diagnosed, the malady (the principal diagnoses), the procedures on it (those the hospital model's own
  builder, build_tree.py, places for the admission); its maladies and procedures kept where MIN_CASES or more of a
  type's admissions reach them, with their ancestors; on the patient, age, sex, admission route and what is added
- the master process: every step those nodes bring (each tier's job, SPECIALIST and the rest; a procedure's by the
  hospital model's node-to-step links), in the source's jobs and teams
- the arcs: the hospital model's product edges between those steps and each job's steps in their order; across a step
  of its own job no node brings, carried on to a kept step of the same job (bridged; not to another job, where what
  arrives is the skipped step's product); within a job, and bridged, an arc carries the step's own
  product, of the kind the hospital model authors it to make (authored/job_steps.json), or for a step it gives none
  (a receipt, a review, an assessment) one named for that work ("Sample received", "Assessment"); only within a team or between teams its network
  contracts, and never to an earlier generation; a step with nothing before it takes its input from outside, one with
  nothing after it hands its product out

A step's record is its span in the admission, where the data times both its ends (roles_scope.TIMED): from the first
event of its start kinds (the job's previous step's products, or for a job's first step its timed inputs) to the first
event of its end kinds from then on. The rest of the steps are unrecorded: the data records the first event of a kind,
not when such a step starts and ends (mimic-iv REPORT.md, limitation 9).

Added on the distilled masters (2026-12-01), from the data: on the patient, weight and height (the outpatient reading
nearest before the admission) and prior admissions; two metrics of what untimed steps use or produce, measured
there alone, each admission's one record dated at its first event, as a total and per day of the stay: the lab
tests run at the biomedical scientist's Analyse and report (hosp/labevents), the fluids given in mL at Give drugs,
fluids and blood (icu/inputevents), the doses given at the ward nurse's Give medication and care (hosp/emar); two
categorical outcomes, where the patient goes at Arrange discharge and whether Decide admission sends the patient to
an ICU, read from what is known at arrival alone (dataset.json's uses); on
each record of duration, the agent who made the event that ends it
(the ordering provider, or the ICU caregiver), where the data names one; and on the critical care nurse's Give drugs,
fluids and blood, the drugs and fluids started in its span (icu/inputevents), as materials.

Usage:
    py -m importers.import_mimic_hospital        (re)import data/mimic-iv-hospital/ from data/mimic-source/, the
                                                 tree built first into its source/tree/ where it is not there
"""

import json
import sys
from collections import Counter, defaultdict
from datetime import datetime

from business import DATA
from importers.common import build, cached, instance, record, records_as, slug, specification

DATASET_ID = "mimic-iv-hospital"
RECORDS = records_as("start", "duration", 1)           # dated at the step's start, in hours
SOURCE = DATA / "mimic-source"                         # the full MIMIC-IV, as published (moved 2026-12-05)
TREE = DATA / DATASET_ID / "source" / "tree"            # the hospital model's tree, built by its own builder
CACHE = DATA / DATASET_ID / "source" / "events.json"    # names admissions: kept out of the repository
MIN_CASES = 30
KEEP = 0.8
F = "%Y-%m-%d %H:%M:%S"


# Added to the cut (2026-12-01), for descriptors that should drive what a stay uses, not by any forecast: the groups
# whose stays turn on what arrival labs show (a bleed's haemoglobin, a diabetic's glucose) or on an operation
ADDED = ["G.I. HEMORRHAGE", "CORONARY BYPASS", "CARDIAC VALVE & OTH MAJ CARDIOTHORACIC PROC", "DIABETES",
         "MAJOR JOINT REPLACEMENT OR REATTACHMENT OF LOWER EXTREMITY"]


def admissions():
    """{hadm: billing group} for the cut's admissions: the scope check's five commonest groups and the ADDED ones, at
       most 1,000 of each, evenly spread."""
    from testing.sources.mimic_iv.roles_scope import choose, sample
    chosen, ranked, _ = choose()
    groups = {**chosen, **{g: sorted(hs) for g, hs in ranked if g in ADDED}}
    return {h: g for g, hs in groups.items() for h in sample(hs)}


def read():
    from testing.sources.mimic_iv.roles_scope import events_of, table
    of = admissions()
    patients = {}
    info = {}
    for r in table("hosp/admissions"):
        if r["hadm_id"] in of:
            info[r["hadm_id"]] = {"type": of[r["hadm_id"]].capitalize(), "subject": r["subject_id"],
                                  "admission": r["admission_type"].capitalize(), "year": int(r["admittime"][:4])}
            patients[r["subject_id"]] = None
    for r in table("hosp/patients"):
        if r["subject_id"] in patients:
            patients[r["subject_id"]] = (r["gender"], int(r["anchor_age"]), int(r["anchor_year"]))
    for h, a in info.items():
        sex, age, year = patients[a.pop("subject")]
        a.update(sex=sex, age=age + a.pop("year") - year)
    ev = events_of(set(of), skip={"hosp/labevents", "hosp/microbiologyevents", "hosp/pharmacy"})
    return {"admissions": info, "events": {h: dict(k) for h, k in ev.items()}}


MORE = DATA / DATASET_ID / "source" / "more.json"       # added on the foundation (2026-12-01): names admissions
LBS, INCHES = 0.4536, 2.54


def read_more():
    """What the data adds to the distilled masters, for the cut's admissions: each patient's weight and height (the
       outpatient reading nearest before the admission, hosp/omr) and prior admissions; who made each event the
       records are timed by (poe and prescriptions' ordering provider, the ICU's caregiver), {hadm: {kind: [[time,
       agent]]}}; and the ICU's drugs and fluids started, [[time, item]]."""
    from testing.sources.mimic_iv.roles_scope import table
    of = admissions()
    adm, by_subject = {}, defaultdict(list)
    for r in table("hosp/admissions"):
        by_subject[r["subject_id"]].append(r["admittime"])
        if r["hadm_id"] in of:
            adm[r["hadm_id"]] = (r["subject_id"], r["admittime"])
    subjects = {s for s, _ in adm.values()}
    omr = defaultdict(list)
    for r in table("hosp/omr"):
        if r["subject_id"] in subjects and r["result_name"] in ("Weight (Lbs)", "Height (Inches)"):
            omr[r["subject_id"]].append((r["chartdate"], r["result_name"], r["result_value"]))
    patient = {}
    for h, (s, t) in adm.items():
        def nearest(name, scale):
            got = sorted((d, v) for d, n, v in omr[s] if n == name and d <= t[:10])
            try:
                return round(float(got[-1][1]) * scale, 1) if got else None
            except ValueError:
                return None
        patient[h] = {"weight": nearest("Weight (Lbs)", LBS), "height": nearest("Height (Inches)", INCHES),
                      "prior admissions": sum(a < t for a in by_subject[s])}
    agents = defaultdict(lambda: defaultdict(list))
    wanted = set(of)

    def poe(r):
        kinds = ["order:" + r["order_type"]] + (["consult_request"] if r["order_type"] == "Consults" else []) + (
            ["discharge_order" if r["order_subtype"] == "Discharge" else "bed_request"]
            if r["order_type"] == "ADT orders" else [])
        for k in kinds:
            agents[r["hadm_id"]][k].append([r["ordertime"][:19], r["order_provider_id"]])   # "" where none named
    label = {r["itemid"]: r["label"] for r in table("icu/d_items")}
    given = defaultdict(list)
    for rel, each in (("hosp/poe", poe),
                      ("hosp/prescriptions", lambda r: agents[r["hadm_id"]]["prescription"].append(
                          [r["starttime"][:19], r["order_provider_id"]])),
                      ("icu/procedureevents", lambda r: [agents[r["hadm_id"]][k].append(
                          [r["starttime"][:19], r["caregiver_id"]]) for k in ("bedside", "line")]),
                      ("icu/inputevents", lambda r: (agents[r["hadm_id"]]["icu_given"].append(
                          [r["starttime"][:19], r["caregiver_id"]]),
                          given[r["hadm_id"]].append([r["starttime"][:19], label.get(r["itemid"], r["itemid"])])))):
        for r in table(rel):
            if r.get("hadm_id") in wanted and (r.get("ordertime") or r.get("starttime")):
                each(r)
    return {"patient": patient, "agents": {h: {k: sorted(v) for k, v in ks.items()} for h, ks in agents.items()},
            "given": {h: sorted(v) for h, v in given.items()}}


QUANTITIES = DATA / DATASET_ID / "source" / "quantities.json"
# What untimed steps use or produce (2026-12-01), each measured at its step alone, one record per admission: the
# total, and per day of the stay (the total over the stay's days, so the forecast need not know the stay's length)
WARD, ICU = "Ward nurse [Inpatient care] step 2", "Critical care nurse [Critical care] step 4"
QUANTITY = {"tests": "Biomedical scientist [Laboratory medicine] step 2",     # Analyse and report: lab tests run
            "volume": ICU,                                                    # Give drugs, fluids and blood: mL given
            "doses": WARD}                                                    # Give medication and care: doses given
# Decisions (2026-12-01): a dose forecast when the drug is decided, from the latest lab before it, against what was
# prescribed or given; the first decision of the stay, one record dated at it (a step's records are summed, so only
# one decision a stay; mimic-iv tests every decision). metric: (step, lab read, the lab's item)
DECISIONS = {"first insulin dose": (WARD, "glucose before insulin", "50931"),           # units ordered
             "first diuretic dose": (WARD, "creatinine before diuretic", "50912"),      # furosemide mg equivalent
             "first transfusion": (ICU, "haemoglobin before transfusion", "51222")}     # red cells, mL in 24 hours
DIURETIC = {"furosemide": 1, "bumetanide": 40, "torsemide": 2}                      # mg to furosemide mg, oral or IV
RED_CELLS = "225168"                                    # icu/d_items: Packed Red Blood Cells
# The labs drawn at arrival, the first value within LAB_HOURS of the admission (hosp/labevents itemid), as patient
# descriptors known at the start
LABS = {"haemoglobin": "51222", "platelets": "51265", "INR": "51237", "creatinine": "50912", "potassium": "50971",
        "glucose": "50931", "bicarbonate": "50882", "lactate": "50813"}
LAB_HOURS = 12
# Categorical outcomes of timed steps, read from what is known at arrival alone (dataset.json's uses): where the
# patient goes from the hospital, and whether the decision to admit sends the patient to intensive care
OUTCOME = {"destination": "Discharge coordinator [Patient access & bed management] step 2",   # Arrange discharge
           "first unit": "Emergency physician [Emergency medicine] step 5"}                   # Decide admission


def read_quantities():
    """For each of the cut's admissions, as the systems record it: the lab tests run (hosp/labevents rows), the fluids
       given in mL (icu/inputevents, amount in mL) and the ward doses given (hosp/emar, Administered), each with the
       time of its first record, {metric: {hadm: [first, total]}}; the stay's days and where the patient went
       (hosp/admissions); and, for an arrival through the emergency department, whether its first unit after it was
       an ICU (hosp/transfers), with the time the patient left the department."""
    from datetime import timedelta
    from testing.sources.mimic_iv.roles_scope import table
    wanted = set(admissions())
    out = {m: {} for m in QUANTITY}
    admitted = {}
    for r in table("hosp/admissions"):
        if r["hadm_id"] in wanted and r["admittime"]:
            t = min(x for x in (r["admittime"], r["edregtime"]) if x)[:19]
            admitted[r["hadm_id"]] = (t, (datetime.strptime(t, F) + timedelta(hours=LAB_HOURS)).strftime(F))

    def add(metric, h, t, amount):
        q = out[metric].setdefault(h, [t[:19], 0.0])
        q[0], q[1] = min(q[0], t[:19]), q[1] + amount
    item_lab = {v: k for k, v in LABS.items()}
    read_before = {item for _, _, item in DECISIONS.values()}
    labs = defaultdict(dict)                              # hadm: lab: (time, value), the first in the window
    series = defaultdict(lambda: defaultdict(list))       # hadm: item: [(time, value)], for the decisions' labs
    for r in table("hosp/labevents"):
        h = r["hadm_id"]
        if h in wanted and r["charttime"]:
            add("tests", h, r["charttime"], 1)
            name = item_lab.get(r["itemid"])
            if name and h in admitted and admitted[h][0] <= r["charttime"][:19] <= admitted[h][1] and r["valuenum"]:
                if name not in labs[h] or r["charttime"] < labs[h][name][0]:
                    labs[h][name] = (r["charttime"], float(r["valuenum"]))
            if r["itemid"] in read_before and r["valuenum"]:
                series[h][r["itemid"]].append((r["charttime"][:19], float(r["valuenum"])))
    transfused = defaultdict(list)                        # hadm: [(start, mL)] of red cells
    for r in table("icu/inputevents"):
        if r["hadm_id"] in wanted and r["starttime"] and r["amountuom"].lower() == "ml":
            try:
                ml = float(r["amount"])
            except ValueError:
                continue
            add("volume", r["hadm_id"], r["starttime"], ml)
            if r["itemid"] == RED_CELLS:
                transfused[r["hadm_id"]].append((r["starttime"][:19], ml))
    for r in table("hosp/emar"):
        if r["hadm_id"] in wanted and r["charttime"] and r["event_txt"] == "Administered":
            add("doses", r["hadm_id"], r["charttime"], 1)
    ordered = defaultdict(dict)                           # hadm: decision: (time, dose), the stay's first order
    for r in table("hosp/prescriptions"):
        h, drug = r["hadm_id"], (r["drug"] or "").lower()
        if h not in wanted or not r["starttime"] or r["drug_type"] != "MAIN":
            continue
        try:
            dose = float(r["dose_val_rx"])
        except ValueError:                                # a range ("2-10", a sliding scale): no one dose decided
            continue
        t = r["starttime"][:19]
        if "insulin" in drug and r["dose_unit_rx"].upper() == "UNIT":
            kind, value = "first insulin dose", dose
        elif r["dose_unit_rx"].lower() == "mg" and any(d in drug for d in DIURETIC):
            kind, value = "first diuretic dose", dose * next(f for d, f in DIURETIC.items() if d in drug)
        else:
            continue
        if kind not in ordered[h] or t < ordered[h][kind][0]:
            ordered[h][kind] = (t, value)
    for h, ts in transfused.items():                      # the first transfusion, and all given in its 24 hours
        ts.sort()
        t0 = ts[0][0]
        until = (datetime.strptime(t0, F) + timedelta(hours=24)).strftime(F)
        ordered[h]["first transfusion"] = (t0, sum(ml for t, ml in ts if t <= until))
    decisions = defaultdict(dict)                         # metric: hadm: [time, value, latest lab before or None]
    for h, ds in ordered.items():
        for metric, (t, value) in ds.items():
            item = DECISIONS[metric][2]
            before = [v for lt, v in sorted(series[h][item]) if lt <= t]
            decisions[metric][h] = [t, round(value, 2), before[-1] if before else None]
    stay, went = {}, {}
    for r in table("hosp/admissions"):
        if r["hadm_id"] in wanted and r["admittime"] and r["dischtime"]:
            stay[r["hadm_id"]] = max((datetime.strptime(r["dischtime"][:19], F)
                                      - datetime.strptime(r["admittime"][:19], F)).total_seconds() / 86400, 1 / 24)
            went[r["hadm_id"]] = [r["dischtime"][:19], (r["discharge_location"] or "Not recorded").capitalize()]
    moves = defaultdict(list)
    for r in table("hosp/transfers"):
        if r["hadm_id"] in wanted and r["intime"]:
            moves[r["hadm_id"]].append((r["intime"][:19], r["careunit"]))
    unit = {}
    for h, ms in moves.items():
        ms.sort()
        ed = [t for t, u in ms if u.startswith("Emergency")]
        after = [(t, u) for t, u in ms if ed and t > ed[0] and not u.startswith("Emergency")]
        if ed and after:
            unit[h] = [after[0][0], "ICU" if any(w in after[0][1] for w in ("Intensive Care", "ICU", "CCU"))
                       else "Ward"]
    return {**out, "stay": stay, "destination": went, "first unit": unit,
            "labs": {h: {k: v for k, (_, v) in ls.items()} for h, ls in labs.items()}, "decisions": decisions}


# The specification as the hospital model intends it (2026-12-01): 0 the patient, 1 the body area of the ailment, 2
# the body system diagnosed, 3 the malady, 4 the procedure on it; each tier a finding that extends the selection, so
# the process, as in SPD's worked example (the receptionist makes the case, the generalist the tier 2 call, ...).
# The source's tree places interventions on structures and puts the teams (Care coordination) in it; here the teams
# come in by their tier. The maladies are each admission's principal diagnoses (hosp/diagnoses_icd, the first
# PRINCIPAL in sequence; the rest counted as comorbidities on the patient), coded at discharge, so the selection is
# known in hindsight, as the first mimic-iv's is.
DIAGNOSES = DATA / DATASET_ID / "source" / "diagnoses.json"
RELEASE = "Bed manager [Patient access & bed management] step 4"      # Release bed, timed at the end of the stay
PRINCIPAL = 1       # the principal diagnosis alone (2026-12-02; the first three brought a hypertension's or an
                    # anaemia's specialist into stays they never touched: Cardiology 0.21, Haematology 0.01 precision)
STEP = lambda job, team, n: f"{job} [{team}] step {n}"
# (2026-12-05) the bed manager's step 1, Check availability, is optional in the source and needs an availability
# request only the transfer coordinator makes, so it comes with the Transfer route (ROUTE_STEPS), not with every
# patient; the bed is Allocate bed, step 3. The porter moves every patient to the bed allocated (its step 1 needs a
# bed allocated, a theatre or a move), so its two steps come with every patient.
PATIENT_STEPS = [STEP("Bed manager", "Patient access & bed management", n) for n in (2, 3, 4)] \
    + [STEP("Discharge coordinator", "Patient access & bed management", n) for n in (1, 2)] \
    + [STEP("Clinical coder", "Health records & coding", n) for n in (1, 2, 3)] \
    + [STEP("Porter", "Patient transport", n) for n in (1, 2)]
# How the patient arrived, the receptionist's first finding, beside the area at tier 1: each route its own door, as the
# source's root jobs are (the emergency department's admissions officer and the emergency physician; the transfer
# coordinator and the main admissions officer)
ROUTE_STEPS = {
    "Emergency": [STEP("Admissions officer", "Emergency medicine", n) for n in (1, 2)]
    + [STEP("Emergency physician", "Emergency medicine", n) for n in (1, 2, 3, 4, 5)],
    "Transfer": [STEP("Transfer coordinator", "Patient access & bed management", n) for n in (1, 2)]
    + [STEP("Admissions officer", "Patient access & bed management", n) for n in (1, 2)]
    + [STEP("Bed manager", "Patient access & bed management", 1)],
    "Planned": [STEP("Admissions officer", "Patient access & bed management", n) for n in (1, 2)]}
# The generalist's tier: the investigations ordered to make the tier 2 call
AREA_STEPS = [STEP("Biomedical scientist", "Laboratory medicine", n) for n in (1, 2)] \
    + [STEP("Radiographer", "Diagnostic radiology", n) for n in (1, 2)] \
    + [STEP("Radiologist", "Diagnostic radiology", n) for n in (1, 2)]
# The teams no tier brings, kept as the source brings them: its Care coordination, the node a stay reaches when the
# team takes the patient on (the general physician after the emergency physician's assessment, and the surgical teams
# whose systems bring a medical specialist)
COORDINATION = ("General medicine", "General surgery", "Neurosurgery", "Thoracic surgery", "Vascular surgery")
# A system's specialist: (job, team, the assessing steps the system brings, the treating steps a malady brings)
SPECIALIST = {"Circulatory": ("Cardiologist", "Cardiology", (1, 2), (3, 4, 5)),
              "Respiratory": ("Respiratory physician", "Respiratory medicine", (1,), (3, 4)),
              "Digestive": ("Gastroenterologist", "Gastroenterology & hepatology", (1,), (3, 4)),
              "Urinary": ("Nephrologist", "Nephrology & dialysis", (1,), (3, 4)),
              "Nervous": ("Neurologist", "Neurology", (1,), (3, 4)),
              "Mental": ("Psychiatrist", "Psychiatry & addiction", (1,), (2, 3, 4)),
              "Endocrine": ("Endocrinologist", "Endocrinology & diabetes", (1,), (2, 3)),
              "Metabolic": ("Endocrinologist", "Endocrinology & diabetes", (1,), (2, 3)),
              "Blood": ("Haematologist", "Haematology & oncology", (1, 2), (4, 5)),
              "Immune": ("Infectious diseases physician", "Infectious diseases", (1,), (2, 3)),
              "Musculoskeletal": ("Orthopaedic surgeon", "Orthopaedics", (1,), (3, 4)),
              "Integumentary": ("Tissue viability nurse", "Wound care & dermatology", (1,), (2, 3)),
              "Neoplasm": ("Medical oncologist", "Haematology & oncology", (1,), (2,)),
              "Reproductive": ("Gynaecologist", "Gynaecology", (1,), (3, 4)),
              "Sensory": ("Ophthalmologist", "Ophthalmology", (1,), (2,)),
              # injuries here are mostly fractures, the orthopaedic surgeon's (2026-12-02; to the trauma surgeon, that
              # team was derived for 150 stays and acted in 12)
              "Injury": ("Orthopaedic surgeon", "Orthopaedics", (1,), (3, 4))}
TREATMENT = [STEP("Clinical pharmacist", "Pharmacy", n) for n in (1, 2, 3)] \
    + [STEP("Ward nurse", "Inpatient care", n) for n in (1, 2, 3)]       # what any malady's treatment brings
AREA_OF_SYSTEM = {"Circulatory": "Chest", "Respiratory": "Chest", "Digestive": "Abdomen", "Urinary": "Abdomen",
                  "Reproductive": "Pelvis", "Nervous": "Head & neck", "Mental": "Head & neck",
                  "Sensory": "Head & neck"}


def system_of(code, version):
    """The body system of a diagnosis, by its ICD chapter, in the hospital model's system names (anatomy.json); None
       for symptoms, findings and external causes, which name no system."""
    c = code.strip().upper()
    if version == "10":
        letter, n = c[0], int(c[1:3]) if c[1:3].isdigit() else 0
        if letter == "I" and 60 <= n <= 69:
            return "Nervous"                             # cerebrovascular disease: ICD's circulatory chapter, the
                                                         # neurologist's (stroke)
        if letter in "AB":
            return "Immune"
        if letter == "C" or (letter == "D" and n < 50):
            return "Neoplasm"
        return {"D": "Blood", "E": "Metabolic" if n >= 70 else "Endocrine", "F": "Mental", "G": "Nervous",
                "H": "Sensory", "I": "Circulatory", "J": "Respiratory", "K": "Digestive", "L": "Integumentary",
                "M": "Musculoskeletal", "N": "Reproductive" if n >= 60 else "Urinary", "O": "Reproductive",
                "S": "Injury", "T": "Injury"}.get(letter)
    if not c[:3].isdigit():
        return None                                      # V and E codes
    n = int(c[:3])
    if 430 <= n <= 438:
        return "Nervous"                                 # cerebrovascular disease, as in ICD-10
    for low, high, system in ((1, 139, "Immune"), (140, 239, "Neoplasm"), (240, 269, "Endocrine"),
                              (270, 279, "Metabolic"), (280, 289, "Blood"), (290, 319, "Mental"),
                              (320, 359, "Nervous"), (360, 389, "Sensory"), (390, 459, "Circulatory"),
                              (460, 519, "Respiratory"), (520, 579, "Digestive"), (580, 608, "Urinary"),
                              (610, 679, "Reproductive"), (680, 709, "Integumentary"), (710, 739, "Musculoskeletal"),
                              (800, 999, "Injury")):
        if low <= n <= high:
            return system
    return None


def read_diagnoses():
    """{"stay": {hadm: [[seq, code, version, title]]}, "earlier": {hadm: systems coded on the patient's earlier
       admissions}, "theatre": {hadm: [left, arrived]}} for the cut's admissions (hosp/diagnoses_icd,
       d_icd_diagnoses, admissions, transfers). The comorbidities (2026-12-02) are those known at arrival, coded on
       earlier stays, not this stay's, which include what develops during it (an acute kidney injury, partly the
       outcome). The theatre, as the first mimic-iv times it: the first recovery (PACU) or cardiac ICU transfer begins
       on leaving for theatre; a PACU stay ends on leaving recovery, a cardiac ICU's at its OR Received event."""
    from testing.sources.mimic_iv.roles_scope import table
    wanted = set(admissions())
    titles = {(r["icd_code"], r["icd_version"]): r["long_title"] for r in table("hosp/d_icd_diagnoses")}
    subject, at = {}, {}
    for r in table("hosp/admissions"):
        subject[r["hadm_id"]], at[r["hadm_id"]] = r["subject_id"], r["admittime"]
    patients = {subject[h] for h in wanted if h in subject}
    stay, coded = defaultdict(list), defaultdict(set)    # coded: an admission of the patients': its systems
    for r in table("hosp/diagnoses_icd"):
        h = r["hadm_id"]
        if h in wanted:
            stay[h].append([int(r["seq_num"]), r["icd_code"], r["icd_version"],
                            titles.get((r["icd_code"], r["icd_version"]), r["icd_code"])])
        if subject.get(h) in patients:
            s = system_of(r["icd_code"], r["icd_version"])
            if s:
                coded[h].add(s)
    by_patient = defaultdict(list)
    for h, s in subject.items():
        if s in patients:
            by_patient[s].append((at[h], h))
    earlier = {h: len(set().union(*[coded[e] for t, e in by_patient[subject[h]] if t < at[h]] or [set()]))
               for h in wanted if h in subject}
    moves = defaultdict(list)
    for r in table("hosp/transfers"):
        if r["hadm_id"] in wanted and r["intime"]:
            moves[r["hadm_id"]].append((r["intime"][:19], (r["outtime"] or "")[:19], r["careunit"]))
    theatre = {}                                          # as the first mimic-iv times it: the recovery unit's stay
    for h, ms in moves.items():                           # begins on leaving for theatre
        ms.sort()
        k = next((i for i, (_, _, u) in enumerate(ms) if "PACU" in u or "CVICU" in u), None)
        if k is not None:
            theatre[h] = [ms[k][0], ms[k][1] if "PACU" in ms[k][2] else None]   # the cardiac ICU's end: OR Received
    label = {r["itemid"]: r["label"] for r in table("icu/d_items")}
    received = defaultdict(list)                          # the ICU's OR Received, not OR Sent (2026-12-02)
    for r in table("icu/procedureevents"):
        if r["hadm_id"] in wanted and r["starttime"] and label.get(r["itemid"]) == "OR Received":
            received[r["hadm_id"]].append(r["starttime"][:19])
    return {"stay": {h: sorted(v) for h, v in stay.items()}, "earlier": earlier, "theatre": theatre,
            "received": {h: sorted(v) for h, v in received.items()}}


def clinical_tree(of, links, steps, old_events, old_tree):
    """The specification as intended (see DIAGNOSES): {path: name}, {path: steps it brings}, {path: admissions reaching
       it}, and {hadm: comorbidities}, its maladies and procedures kept where MIN_CASES or more of a type's admissions
       reach them, with their ancestors."""
    from testing.sources.mimic_iv.roles_scope import HOSPITAL, paths
    anatomy = json.load(open(HOSPITAL / "authored" / "anatomy.json", encoding="utf-8-sig"))

    def place(text):                                     # build_tree's placement: overrides, then the first match
        t = " " + text.lower() + " "
        for o in anatomy.get("overrides", []):
            if any(m in t for m in o["match"]):
                return next(s for s in anatomy["structures"] if s["structure"] == o["structure"])
        return next((s for s in anatomy["structures"] if any(m in t for m in s["match"])), None)
    system_of_structure = {s["structure"]: s["system"] for s in anatomy["structures"]}
    read = cached(DIAGNOSES, [], read_diagnoses)
    diagnoses = read["stay"]
    names, reached, maladies = {}, defaultdict(set), defaultdict(list)
    comorbid = {h: read["earlier"].get(h, 0) for h in of}   # the systems coded on earlier admissions
    category_titles = defaultdict(Counter)
    for h, ds in diagnoses.items():
        for _, code, version, title in ds:
            category_titles[(version, code[:3])][title.split(",")[0]] += 1
    for h in of:
        ds = [d for d in diagnoses.get(h, []) if system_of(d[1], d[2])]
        for _, code, version, title in ds[:PRINCIPAL]:
            system = system_of(code, version)
            spec = place(title)
            area = spec["area"] if spec else AREA_OF_SYSTEM.get(system, "Whole body")
            malady = category_titles[(version, code[:3])].most_common(1)[0][0]
            maladies[h].append((system, f"Patient > {area} > {system} > {malady}"))
    # a malady too rare to keep (fewer than MIN_CASES of every type) folds into its system's other conditions, so the
    # stay keeps its treatment and procedures (2026-12-02; dropped, 960 stays lost them)
    common = Counter((of[h], p) for h, ms in maladies.items() for _, p in ms)
    for h, ms in maladies.items():
        folded = []
        for system, p in ms:
            if not any(common[(t, p)] >= MIN_CASES for t in set(of.values())):
                p = f"{p.rsplit(' > ', 1)[0]} > Other {system.lower()} conditions"
            folded.append((system, p))
            names[p] = p.rsplit(" > ", 1)[1]
        maladies[h] = folded
    # the procedures the source's tree places for each admission, each under its malady of the same system, else its
    # principal malady; not the teams (Care coordination), the medicines (materials) or the investigations (the area's)
    by_path = paths(old_tree)
    # a node the source never linked (new in the full data, its links authored from the demo) brings what its
    # siblings in the same source structure bring (2026-12-02; the hip and knee replacements brought nothing, so no
    # Operate); an ICU bedside procedure brings the critical care nurse's drugs, fluids and blood with its bedside care
    bedside = STEP("Critical care nurse", "Critical care", 3)
    giving = STEP("Critical care nurse", "Critical care", 4)

    operating = ("surgeon", "Anaesthetist", "Perfusionist", "Surgical assistant")

    def linked(old):
        own = {k for k in links.get(old, ()) if k in steps}
        if not own:                                       # the siblings' operating jobs alone (2026-12-02: all their
            parent = old.rsplit(" > ", 1)[0]              # links brought the emergency physician and the ICU too)
            own = {k for p in by_path if p.rsplit(" > ", 1)[0] == parent and p != old
                   and by_path[p]["ResultNodeTypeId"] == 3 for k in links.get(p, ())
                   if k in steps and any(w in steps[k]["job"] for w in operating)}
        return own | ({giving} if bedside in own and giving in steps else set())
    for old, evs in old_events.items():
        n = by_path.get(old)
        if n is None or n["ResultNodeTypeId"] != 3 or "Care coordination" in old or n["Description"] not in (
                "Procedure", "Bedside procedure", "Referral"):
            continue
        system = system_of_structure.get(old.split(" > ")[2])
        for h in {h for h, _ in evs if h in of and maladies.get(h)}:
            under = next((p for s, p in maladies[h] if s == system), maladies[h][0][1])
            path = f"{under} > {n['Name']}"
            names[path] = n["Name"]
            reached[path].add(h)
            links.setdefault(path, set()).update(linked(old))
    for h, ms in maladies.items():
        for _, path in ms:
            reached[path].add(h)
    # the route, from the admission (hosp/admissions): through the emergency department, transferred in, or planned
    from testing.sources.mimic_iv.roles_scope import table
    for r in table("hosp/admissions"):
        if r["hadm_id"] in of:
            route = "Emergency" if r["edregtime"] else "Transfer" if "TRANSFER" in (r["admission_location"] or "") \
                else "Planned"
            path = f"Patient > Arrival: {route}"
            names[path] = f"Arrival: {route}"
            reached[path].add(r["hadm_id"])
            links[path] = set(ROUTE_STEPS[route])
    # the source's own Care coordination for the teams no tier brings, as it places and links them
    for old, evs in old_events.items():
        if old.startswith("Patient > Whole body > Care coordination > Expected: ") and \
                old.split(" > ")[3][len("Expected: "):] in COORDINATION:
            names[old] = old.split(" > ")[-1]
            reached[old] |= {h for h, _ in evs if h in of}
            links[old] = {k for k in links.get(old, ()) if k in steps}
    kept = {p for p, hs in reached.items() if max(Counter(of[h] for h in hs).values()) >= MIN_CASES}
    for p in list(kept):
        parts = p.split(" > ")
        kept |= {" > ".join(parts[:k]) for k in range(1, len(parts))}
    for p in kept:
        parts = p.split(" > ")
        names.setdefault(p, parts[-1])
        level = len(parts) - 1
        if p.startswith("Patient > Arrival: ") or "> Care coordination" in p:
            links[p] = {k for k in links.get(p, set()) if k in steps}   # the route's, and the source's own
            continue
        if level == 0:
            links[p] = set(PATIENT_STEPS)
        elif level == 1:
            links[p] = set(AREA_STEPS)
        elif level == 2 and parts[2] in SPECIALIST:
            job, team, assess, _ = SPECIALIST[parts[2]]
            links[p] = {STEP(job, team, n) for n in assess}
        elif level == 3:
            job, team, _, treat = SPECIALIST.get(parts[2], (None, None, (), ()))
            links[p] = {STEP(job, team, n) for n in treat} | set(TREATMENT) if job else set(TREATMENT)
        links[p] = {k for k in links.get(p, set()) if k in steps}
    for p in kept:                                       # an ancestor is reached with its descendants
        for c in [q for q in kept if q.startswith(p + " > ")]:
            reached[p] |= reached.get(c, set())
    reached["Patient"] = set(of)
    return {p: names[p] for p in kept}, links, reached, comorbid


RESPONSES = DATA / DATASET_ID / "source" / "responses.json"
# Further metrics (2026-12-02), each at its step: a dose's effect, depending on the dose given (Metric.depends); the
# material chosen at a decision; and a yes or no at discharge
EFFECTS = {"glucose fall": (WARD, "first insulin dose", "50931", 1, 6, -1),             # before less after
           "haemoglobin rise": (ICU, "first transfusion", "51222", 1, 36, 1)}          # after less before
ANTIBIOTICS = ("vancomycin", "piperacillin", "cefepime", "ceftriaxone", "meropenem", "cefazolin", "metronidazole",
               "ciprofloxacin", "levofloxacin", "azithromycin", "ampicillin", "clindamycin", "doxycycline",
               "sulfamethoxazole", "nafcillin", "linezolid", "daptomycin", "aztreonam", "cefpodoxime", "cephalexin")
READMIT_DAYS = 30


def read_responses():
    """For the cut's admissions: the glucose and haemoglobin series (hosp/labevents), [[time, value]]; the first
       antibiotic prescribed, [time, drug] (hosp/prescriptions); and whether the patient was admitted again within
       READMIT_DAYS of leaving, [discharge, "Yes" or "No"], a death left out (hosp/admissions)."""
    from datetime import timedelta
    from testing.sources.mimic_iv.roles_scope import table
    wanted = set(admissions())
    items = {item for _, _, item, _, _, _ in EFFECTS.values()}
    series = defaultdict(lambda: defaultdict(list))
    for r in table("hosp/labevents"):
        if r["hadm_id"] in wanted and r["itemid"] in items and r["charttime"] and r["valuenum"]:
            series[r["hadm_id"]][r["itemid"]].append([r["charttime"][:19], float(r["valuenum"])])
    antibiotic = {}
    for r in table("hosp/prescriptions"):
        h = r["hadm_id"]
        if h in wanted and r["starttime"] and r["drug_type"] == "MAIN":
            drug = next((a for a in ANTIBIOTICS if a in (r["drug"] or "").lower()), None)
            if drug and (h not in antibiotic or r["starttime"] < antibiotic[h][0]):
                antibiotic[h] = [r["starttime"][:19], drug.capitalize()]
    stays = defaultdict(list)
    for r in table("hosp/admissions"):
        stays[r["subject_id"]].append((r["admittime"][:19], r["dischtime"][:19] if r["dischtime"] else "",
                                       r["hadm_id"], r["discharge_location"] or ""))
    readmitted = {}
    for subject, ss in stays.items():
        ss.sort()
        for k, (a, d, h, where) in enumerate(ss):
            if h in wanted and d and "DIED" not in where.upper():
                until = (datetime.strptime(d, F) + timedelta(days=READMIT_DAYS)).strftime(F)
                readmitted[h] = [d, "Yes" if any(d < a2 <= until for a2, *_ in ss[k + 1:]) else "No"]
    return {"series": {h: {i: sorted(v) for i, v in s.items()} for h, s in series.items()},
            "antibiotic": antibiotic, "readmitted": readmitted}


VENTILATION = DATA / DATASET_ID / "source" / "ventilation.json"
VENT_STEP = "Respiratory therapist [Critical care] step 2"         # Manage airway, ventilator and oxygen
MACHINES = {"Invasive Ventilation": "ventilator", "Non-invasive Ventilation": "non-invasive-ventilator"}


def read_ventilation():
    """{hadm: [first start, hours, machines]}: the ventilation the ICU records for each of the cut's admissions
       (icu/procedureevents, Invasive and Non-invasive Ventilation, start to end), summed over its spells
       (2026-12-02): a quantity at the respiratory therapist's step, drawing on the machines used, tools."""
    from testing.sources.mimic_iv.roles_scope import table
    wanted = set(admissions())
    label = {r["itemid"]: r["label"] for r in table("icu/d_items")}
    out = {}
    for r in table("icu/procedureevents"):
        machine = MACHINES.get(label.get(r["itemid"]))
        if r["hadm_id"] in wanted and machine and r["starttime"] and r["endtime"]:
            h = hours_between(r["starttime"], r["endtime"])
            if h is not None and h > 0:
                q = out.setdefault(r["hadm_id"], [r["starttime"][:19], 0.0, set()])
                q[0], q[1] = min(q[0], r["starttime"][:19]), q[1] + h
                q[2].add(machine)
    return {h: [t, round(v, 2), sorted(m)] for h, (t, v, m) in out.items()}


EXTENSIONS = DATA / DATASET_ID / "source" / "extensions.json"
# both at the ICU's dialysis nurse, where the source links Hemodialysis (2026-12-02; the nephrology dialysis nurse it
# brings for intermittent filtration on the ward only)
DIALYSIS = FILTRATION = "Dialysis nurse [Critical care] step 2"
SHARE_MIN = 5                                       # the deciding physician's other stays the ICU share needs
KTH = 3                                             # decisions a stay, each its own metric (a step's records summed)
# Every decision (2026-12-02): the k-th order of each drug, against the latest lab before it; metric stem: (drug
# words, unit, lab, lab's name in the timed labs, to furosemide mg)
ORDERS = {"insulin dose": (("insulin",), "UNIT", "glucose"),
          "diuretic dose": (tuple(DIURETIC), "mg", "creatinine"),
          "enoxaparin dose": (("enoxaparin",), "mg", "creatinine")}
# Responses (2026-12-02): a dose at a step, the lab before it and after; metric: (step, the dose's metric, the
# episode or ICU order, the lab, hours after the dose's start (or end) the lab is read in, from the end?, sign)
RESPONSE = {"potassium fall": (DIALYSIS, "dialysis hours", ("episode", "Hemodialysis"), "potassium", 0, 12, True, -1),
            "creatinine fall": (FILTRATION, "filtration hours", ("episode", "Dialysis - CRRT"), "creatinine", 20, 36,
                                False, -1),
            "PTT rise": (ICU, "heparin units", ("order", "Heparin Sodium", "units"), "ptt", 4, 12, False, 1),
            "magnesium rise": (ICU, "magnesium grams", ("order", "Magnesium Sulfate", "grams"), "magnesium", 1, 24,
                               False, 1)}


def read_extensions():
    """From the first mimic-iv's cached extracts of the full tables (testing/sources/mimic_iv/source.py, filters.py), for
       the cut's admissions: every order of the ORDERS drugs with the lab before it; each RESPONSE's dose and the lab
       before and after; each stay's first CRRT filter's life (until a change, a run ending first censored and left
       out) and its transmembrane pressure 2 to 6 hours in, the filter's early wear."""
    import polars as pl
    from testing.sources.mimic_iv import filters as F
    from testing.sources.mimic_iv.source import episodes, more_labs, orders, read, timed_labs
    wanted = {int(h) for h in admissions()}
    labs = pl.concat([timed_labs().select("hadm_id", pl.col("lab").alias("name"), pl.col("time").cast(pl.Utf8),
                                          "value"),
                      more_labs().select("hadm_id", "name", pl.col("time").cast(pl.Utf8), "value")],
                     how="vertical_relaxed")
    labs = labs.filter(pl.col("hadm_id").cast(pl.Int64).is_in(list(wanted)))
    series = defaultdict(lambda: defaultdict(list))
    for h, name, t, v in labs.iter_rows():
        if v is not None:
            series[int(h)][name].append((str(t)[:19], float(v)))
    for s in series.values():
        for v in s.values():
            v.sort()
    before = lambda h, lab, t: next((v for at, v in reversed(series[h][lab]) if at <= t), None)
    rx = read("hosp/prescriptions", ["subject_id", "hadm_id", "drug", "starttime", "dose_val_rx", "dose_unit_rx"])
    rx = rx.filter(pl.col("hadm_id").cast(pl.Int64, strict=False).is_in(list(wanted)))
    decided = defaultdict(lambda: defaultdict(list))      # stem: hadm: [(time, dose)]
    for h, drug, t, dose, unit in rx.select("hadm_id", "drug", "starttime", "dose_val_rx", "dose_unit_rx").iter_rows():
        try:
            d = float(dose)
        except (TypeError, ValueError):
            continue
        low = (drug or "").lower()
        for stem, (words, u, _) in ORDERS.items():
            if d > 0 and t and (unit or "").upper() == u.upper() and any(w in low for w in words):
                factor = next((f for w, f in DIURETIC.items() if w in low), 1) if stem == "diuretic dose" else 1
                decided[stem][int(h)].append((str(t)[:19], d * factor))
    out = {"orders": {}, "responses": {}, "filters": {}}
    for stem, by_h in decided.items():
        lab = ORDERS[stem][2]
        out["orders"][stem] = {str(h): [[t, d, before(h, lab, t)] for t, d in sorted(v)[:KTH]] for h, v in by_h.items()}
    for metric, (step, dose_metric, source, lab, low, high, from_end, sign) in RESPONSE.items():
        if source[0] == "episode":
            ev = episodes(source[1]).filter(pl.col("hadm_id").is_in(list(wanted))).sort("start")
            firsts = {h: (str(a)[:19], str(b)[:19], hrs) for h, a, b, hrs in
                      ev.select("hadm_id", "start", "end", "hours").unique("hadm_id", keep="first").iter_rows()}
        else:
            ev = orders(source[1], source[2]).filter(pl.col("hadm_id").is_in(list(wanted))).sort("time")
            firsts = {h: (str(t)[:19], str(t)[:19], amt) for h, t, amt in
                      ev.select("hadm_id", "time", "amount").unique("hadm_id", keep="first").iter_rows()}
        got = {}
        for h, (a, b, dose) in firsts.items():
            was = before(h, lab, a)
            ref = b if from_end else a
            after = next((v for at, v in series[h][lab]
                          if (x := hours_between(ref, at)) is not None and low <= x <= high), None)
            if was is not None and after is not None:
                got[str(h)] = [a, round(dose, 2), was, round(sign * (after - was), 3)]
        out["responses"][metric] = got
    ch = F.charted()
    fs = F.filters(ch)
    tmp = defaultdict(list)
    for h, t, x in ch.filter((pl.col("name") == "TMP") & pl.col("number").is_not_null()) \
            .select("hadm_id", "time", "number").iter_rows():
        tmp[h].append((t, x))
    for h, runs in fs.items():
        if h not in wanted or not runs:
            continue
        a, b, why = sorted(runs)[0]
        if why == "run ended":
            continue                                      # censored: its life at least its hours
        early = [x for t, x in tmp.get(h, []) if 2 <= (t - a).total_seconds() / 3600 <= 6]
        if early:
            out["filters"][str(h)] = [str(a)[:19], round((b - a).total_seconds() / 3600, 2), st_median(early)]
    return out


SNN = DATA / DATASET_ID / "source" / "snn.json"         # added for the SNN paper's tests: names admissions
YEAR_BAND = "year band"                                 # on the patient, not read by any forecast (see UNREAD)
UNREAD = {YEAR_BAND}
ICU_UNIT = "ICU unit"                                   # categorical, at Give drugs, fluids and blood
CREATININE = ("creatinine peak", "creatinine last")      # numerical, at Analyse and report


def read_snn():
    """For the cut's admissions: the patient's year band (hosp/patients anchor_year_group, the years the shifted
       dates stand for), the first ICU stay's unit and its start (icu/icustays), and the creatinine during the stay
       (hosp/labevents, from the admission to the discharge): the highest and the last, each with its time."""
    import polars as pl
    from testing.sources.mimic_iv.source import read as table, timed_labs
    wanted = set(admissions())
    def rows(name, columns):                              # in the order asked, whatever the table's
        return table(name, columns).select(columns).iter_rows()
    adm = {str(h): (str(s), str(a)[:19], str(d)[:19])
           for s, h, a, d in rows("hosp/admissions", ["subject_id", "hadm_id", "admittime", "dischtime"])
           if str(h) in wanted}
    band = {str(s): g for s, g in rows("hosp/patients", ["subject_id", "anchor_year_group"])}
    icu = {}
    for h, t, u in rows("icu/icustays", ["hadm_id", "intime", "first_careunit"]):
        h, t = str(h), str(t)[:19]
        if h in wanted and (h not in icu or t < icu[h][0]):
            icu[h] = [t, u]
    labs = timed_labs().filter((pl.col("lab") == "creatinine") & pl.col("value").is_not_null()
                               & pl.col("hadm_id").cast(pl.Utf8).is_in(list(wanted)))
    series = defaultdict(list)
    for h, t, v in labs.select("hadm_id", "time", "value").iter_rows():
        h, t = str(h), str(t)[:19]
        if h in adm and adm[h][1] <= t <= adm[h][2]:
            series[h].append((t, float(v)))
    creatinine = {}
    for h, s in series.items():
        s.sort()
        peak = max(s, key=lambda x: (x[1], x[0]))
        creatinine[h] = {"creatinine peak": list(peak), "creatinine last": list(s[-1])}
    return {"band": {h: band[s] for h, (s, _, _) in adm.items() if band.get(s)}, "icu": icu,
            "creatinine": creatinine}


def st_median(xs):
    import statistics
    return round(statistics.median(xs), 2)


def hours_between(a, b):
    """Hours from time a to b, both 'YYYY-MM-DD HH:MM:SS'."""
    try:
        return (datetime.strptime(b[:19], F) - datetime.strptime(a[:19], F)).total_seconds() / 3600
    except ValueError:
        return None


def agent_at(found, kinds, t):
    """Who made the event of one of the kinds at time t, where the data names one."""
    import bisect
    for k in kinds:
        v = found.get(k, [])
        j = bisect.bisect_left(v, [t, ""])
        while j < len(v) and v[j][0] == t:
            if v[j][1]:
                return v[j][1]
            j += 1
    return None


def span(ev, start, end):
    """(start, hours, end): from the first event of a start kind to the first of an end kind from then on, or None."""
    import bisect
    starts = [ev[k][0] for k in start if ev.get(k)]
    if not starts:
        return None
    t0 = min(starts)
    ends = [ev[k][i] for k in end if ev.get(k) for i in [bisect.bisect_left(ev[k], t0)] if i < len(ev[k])]
    t1 = min(ends) if ends else None
    if t1 is None:
        return None
    return t0, round((datetime.strptime(t1, F) - datetime.strptime(t0, F)).total_seconds() / 3600, 4), t1


def derive():
    from testing.sources.mimic_iv.roles_scope import HOSPITAL, kinds_at, master, paths, timing
    from testing.sources.mimic_iv.roles_scope import build as build_tree
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    if not (TREE / "care_tree.json").is_file():           # the hospital model's builder on the cut's admissions
        build_tree(set(admissions()))
    found = cached(CACHE, [], read)
    info, events = found["admissions"], found["events"]
    of = {h: a["type"] for h, a in info.items()}
    steps, makes, needs, links, roots = master()
    times = timing(steps, makes, needs, roots)
    tree = json.load(open(TREE / "care_tree.json", encoding="utf-8"))
    old_events = json.load(open(TREE / "node_events.json", encoding="utf-8"))
    names, links, reached, comorbid = clinical_tree(of, links, steps, old_events, tree)
    kept_nodes = set(names)
    # (2026-12-05) each job a node brings, whole, as the source defines it (authored/job_steps.json): its steps not
    # optional, and its optional ordering and reviewing steps (named Order or Review), routine for the job wherever it
    # acts; an optional procedure with no stated trigger (draining ascites, a kidney biopsy) left out, as nothing
    # recorded says it ran. Before, the jobs came as the tiers listed them, 19 steps of kept jobs missing.
    spec = json.load(open(HOSPITAL / "authored" / "job_steps.json", encoding="utf-8-sig"))

    def step_def(job, team, n):
        ss = spec.get("variants", {}).get(f"{job}@{team}", spec["jobs"].get(job, []))
        return ss[n - 1] if 0 < n <= len(ss) else {}
    routine = lambda d: not d.get("optional") or d.get("step", "").split(" ")[0] in ("Order", "Review")
    for p in kept_nodes:
        present = {(steps[k]["job"], steps[k]["team"]) for k in links.get(p, ()) if k in steps}
        links[p] = set(links.get(p, ())) | {k for k, s in steps.items() if (s["job"], s["team"]) in present
                                            and routine(step_def(s["job"], s["team"], s["step"]))}

    # every step the kept nodes bring; recorded where the data times both ends
    brings = defaultdict(set)                              # admission: steps
    for p in kept_nodes:
        for h in reached.get(p, ()):
            brings[h] |= {k for k in links.get(p, ()) if k in steps}
    kept = sorted({k for ks in brings.values() for k in ks}, key=lambda k: (steps[k]["team"], steps[k]["job"],
                                                                            steps[k]["step"]))
    more = cached(MORE, [], read_more)
    quantities = cached(QUANTITIES, [], read_quantities)
    responses = cached(RESPONSES, [], read_responses)
    ventilated = cached(VENTILATION, [], read_ventilation)
    ext = cached(EXTENSIONS, [], read_extensions)
    snn = cached(SNN, [], read_snn)
    # the scoped descriptors each further metric reads, {metric: (step, descriptor)}: a lab before a decision or a
    # dose, the filter's early wear (2026-12-02)
    scoped = {**{f"{stem} {k}": (WARD, f"{ORDERS[stem][2]} before {stem} {k}") for stem in ORDERS
                 for k in range(1, KTH + 1)},
              **{m: (r[0], f"{r[3]} before {m}") for m, r in RESPONSE.items()},
              "filter life": (FILTRATION, "early TMP"),
              "first unit": (OUTCOME["first unit"], "physician's ICU share")}
    spans, ends = {}, {}
    coded = cached(DIAGNOSES, [], read_diagnoses)
    theatre, received = coded["theatre"], coded["received"]
    for k in kept:
        spans[k] = {}
        if k == RELEASE:                                # the bed released at the end (2026-12-02): from the last
            ends[k] = set()                             # discharge order, the coordinator's patient move it needs, to
            spans[k] = {}                               # the patient leaving the bed (the first-event rule timed the
            for h in brings:                            # first unit's stay, though the step is the process's last)
                ev = events.get(h, {})
                left = [t for t in ev.get("bed_release", [])]
                orders = ev.get("discharge_order", [])
                if k in brings[h] and left and orders:
                    t1 = left[-1]
                    t0 = max((o for o in orders if o <= t1), default=None)
                    if t0:
                        spans[k][h] = (t0, round((datetime.strptime(t1, F) - datetime.strptime(t0, F))
                                                 .total_seconds() / 3600, 4), t1)
        elif steps[k]["name"].startswith("Operate"):  # timed by the theatre (2026-12-02): a departure, the source's
            ends[k] = set()                             # Operate making a coded procedure, dated only
            spans[k] = {}
            for h in brings:
                if k in brings[h] and h in theatre:
                    t0, t1 = theatre[h]
                    if t1 is None:                      # the cardiac ICU's OR Received, after leaving for theatre
                        t1 = next((t for t in received.get(h, []) if t > t0), None)
                    if t1 and t1 > t0:
                        spans[k][h] = (t0, round((datetime.strptime(t1, F) - datetime.strptime(t0, F))
                                                 .total_seconds() / 3600, 4), t1)
        elif k in times and all(times[k]):
            start, end = kinds_at(steps, makes, needs, roots, k)
            ends[k] = end
            spans[k] = {h: s for h in brings if k in brings[h]
                        for s in [span(events.get(h, {}), start, end)] if s is not None}
    timed = [k for k in kept if spans[k]]
    print(f"{len(kept_nodes)} nodes; {len(kept)} steps in "
          f"{len({(steps[k]['job'], steps[k]['team']) for k in kept})} jobs; {len(timed)} timed, recorded in "
          + ", ".join(f"{steps[k]['job']} {steps[k]['step']} "
                      f"{len(spans[k]) / sum(k in b for b in brings.values()):.0%}" for k in timed))

    # arcs: the product edges between kept steps, bridged across steps left out
    P = json.load(open(HOSPITAL / "out" / "process.json", encoding="utf-8"))
    out_edges = defaultdict(list)
    made, received = defaultdict(Counter), defaultdict(Counter)
    for e in P["product_edges"]:
        out_edges[e["from"]].append((e["to"], e["product"]))
        made[e["from"]][e["product"]] += 1
        received[e["to"]][e["product"]] += 1
    for e in P["output_stubs"]:
        made[e["from"]][e["product"]] += 1

    sys.path.insert(0, str(HOSPITAL))
    import process_products
    kinds_of = defaultdict(set)                            # a product's kinds (process_products' families)
    for p in process_products.load_process_products():
        kinds_of[p["name"]].add(p["kind"])
    authored = {(job, i + 1): s.get("makes") or [] for job, ss in
                json.load(open(HOSPITAL / "authored" / "job_steps.json", encoding="utf-8-sig"))["jobs"].items()
                for i, s in enumerate(ss)}

    def matches(pattern, kind):
        base = pattern.split("@")[0]
        if base == "order:*":
            return kind.startswith("order:")
        return kind == base or kind == base.split(":")[0] and not base.startswith("order:")

    def work(name):
        """A product named for the work of a step the source gives none: what it receives, reviews or assesses."""
        verb, _, rest = name.partition(" ")
        done = {"Receive": "received", "Review": "reviewed", "Discuss": "discussed"}
        if verb in done:
            return f"{rest[:1].upper()}{rest[1:]} {done[verb]}"
        if verb == "Admit":
            return "Patient admitted"
        return "Assessment" if verb in ("Assess", "Triage") else f"{name} done"

    def handed(k):
        """What a step hands on to its own job, named for what it delivers there: an Order step its tests ordered,
           an assessment its assessment, Arrange discharge the discharge arranged, bedside care the care given (the
           source's names, a catch-all order type, "Patient accepted", "Patient move", are what other jobs receive);
           else the product of the first kind the source authors it to make (job_steps.json), else one named for its
           work."""
        s = steps[k]
        verb = s["name"].split(" ")[0]
        if verb == "Order":
            return "Tests ordered"
        if verb in ("Assess", "Triage") or s["name"].startswith("Admit and assess"):
            return "Assessment"
        if s["name"] == "Arrange discharge":
            return "Discharge arranged"
        if s["name"] == "Bedside care and samples":
            return "Bedside care given"
        return authored_product(k)

    def authored_product(k):
        s = steps[k]
        for pattern in authored.get((s["job"], s["step"]), []):
            found = Counter({p: n for p, n in made[k].items() if any(matches(pattern, x) for x in kinds_of[p])})
            if found:
                return found.most_common(1)[0][0]
        return made[k].most_common(1)[0][0] if made[k] else work(s["name"])
    for k, s in steps.items():                             # a job's steps in its own order, each handing on its product
        nxt = f"{s['job']} [{s['team']}] step {s['step'] + 1}"
        if nxt in steps:
            out_edges[k].append((nxt, handed(k)))
    sid = {k: slug(f"{steps[k]['job']} {steps[k]['team']} {steps[k]['step']}") for k in kept}
    # every product edge the source draws between kept steps (2026-12-05). Before, a product passed only within a team
    # or between teams its network contracts, and never from a later generation to an earlier: 133 of the source's own
    # flows dropped. A specific flow (the emergency physician's assessment to the general physician) is better evidence
    # than a network summary leaving it out; and a generation is the fewest product exchanges from arrival, a distance,
    # not the order of work (anaesthetising, generation 2, hands the patient to the operation, generation 1). Only an
    # arc closing a cycle is still dropped (below), as the process is acyclic.
    team = lambda k: steps[k]["team"]
    allowed = lambda u, v: True
    arcs = {}
    for k in kept:
        seen, frontier = {k}, [(t, p, False) for t, p in out_edges[k]]
        while frontier:
            t, p, crossed = frontier.pop()
            if t in seen:
                continue
            seen.add(t)
            same_job = lambda u: team(u) == team(k) and steps[u]["job"] == steps[k]["job"]
            if t in sid:
                # a bridge only within the job (2026-12-01): across a skipped step to another job, what arrives is
                # the skipped step's product, not the source step's
                if allowed(k, t) and (not crossed or same_job(t)):
                    if (k, t) not in arcs or (p == handed(k) and not crossed):    # of several products, the main one
                        arcs[(k, t)] = (p, "bridged" if crossed else "data")
            elif t in steps and same_job(t):
                frontier += [(u, handed(k), True) for u, _ in out_edges[t]]   # across a step of its own job no
                                                                              # node brings, with its own product
    # (2026-12-05) a step the source says takes any one of several inputs (its "requires", a list of alternatives:
    # the cardiologist's first, a cardiology consult request, an assessment or the porter's move) fed by every kept
    # step making one of them, where the source's flows give it fewer; an input "kind@Job@Team" made by that job (and
    # team) alone, "consult_request:cardiology" by any consult request
    def makes_it(token, k):
        kind, *at = token.split("@")
        s = steps[k]
        if (at and s["job"] != at[0]) or (len(at) > 1 and s["team"] != at[1]):
            return False
        made_kinds = step_def(s["job"], s["team"], s["step"]).get("makes") or []
        return any(m == kind or kind.startswith(m + ":") or (m == "order:*" and kind.startswith("order:"))
                   for m in made_kinds)

    added = 0
    for v in kept:
        for alt in step_def(steps[v]["job"], steps[v]["team"], steps[v]["step"]).get("requires") or []:
            if not isinstance(alt, list) or len(alt) < 2:
                continue                                   # one input: the source's own flows carry it
            for token in alt:
                for u in kept:
                    if u != v and (u, v) not in arcs and makes_it(token, u):
                        kind = token.split("@")[0]
                        named = next((p for p, _ in made[u].most_common() if any(
                            x == kind or kind.startswith(x + ":") for x in kinds_of[p])), kind.replace("_", " "))
                        arcs[(u, v)] = (named, "data")
                        added += 1
    print(f"{added} arcs from the alternative inputs a step requires")
    order = {k: i for i, k in enumerate(kept)}
    # the process acyclic: an arc closing a cycle dropped (counted)
    graph = defaultdict(set)
    for u, v in arcs:
        graph[u].add(v)

    def reaches(a, b):
        """Whether b can be reached from a: a search marking each step once (2026-12-05; before, a recursion over
           every path, whose cost grew with the paths, not the arcs, and never ended once the alternatives' arcs
           were added)."""
        seen, frontier = {a}, [a]
        while frontier:
            here = frontier.pop()
            if here == b:
                return True
            for c in graph[here]:
                if c not in seen:
                    seen.add(c)
                    frontier.append(c)
        return False
    dropped = 0
    for (u, v) in sorted(arcs, key=lambda uv: (arcs[uv][1] != "data", order[uv[0]])):
        graph[u].discard(v)
        if reaches(v, u):
            del arcs[(u, v)]
            dropped += 1
        else:
            graph[u].add(v)
    into = {v for _, v in arcs}
    outof = {u for u, _ in arcs}
    # where a patient arrives (2026-12-05): the first step of each of the source's root jobs (job_steps.json), the
    # patient coming from outside the hospital, whatever else feeds it (the admissions officer receiving a planned
    # admission, fed by the source only from the transfer coordinator, whom most admissions do not see)
    roots = set(json.load(open(HOSPITAL / "authored" / "job_steps.json", encoding="utf-8-sig"))["root_jobs"])
    arrives = {k for k in kept if steps[k]["job"] in roots and steps[k]["step"] == 1}
    # what the source sends out of the process (2026-12-05): each output stub from a kept step (process.json's
    # output_stubs, a lab result, an ECG, an echo, to the record), whatever else the step feeds; before, only a step
    # with no other arc out had one, so a result whose named readers an admission lacks reached nothing
    stubs = defaultdict(list)
    for e in P["output_stubs"]:
        if e["from"] in kept and e["product"] not in stubs[e["from"]]:
            stubs[e["from"]].append(e["product"])
    arc_list = [{"product": p, "src": sid[u], "tgt": sid[v], "basis": b} for (u, v), (p, b) in arcs.items()]
    arc_list += [{"product": received[k].most_common(1)[0][0] if received[k] else "Patient", "src": None,
                  "tgt": sid[k], "basis": "data"} for k in kept if k not in into]
    arc_list += [{"product": "Patient arriving", "src": None, "tgt": sid[k], "basis": "data"}
                 for k in kept if k in into and k in arrives]
    arc_list += [{"product": handed(k), "src": sid[k], "tgt": None, "basis": "data"} for k in kept if k not in outof]
    arc_list += [{"product": p, "src": sid[k], "tgt": None, "basis": "data"}
                 for k in kept if k in outof for p in stubs.get(k, [])]
    print(f"{len(arcs)} arcs between kept steps ({sum(b == 'bridged' for _, b in arcs.values())} bridged), "
          f"{dropped} closing a cycle dropped")
    jobs = {}
    for k in kept:
        jobs.setdefault(slug(f"{steps[k]['job']} {steps[k]['team']}"), f"{steps[k]['job']} ({steps[k]['team']})")
    process = {"jobs": [{"id": j, "name": n} for j, n in jobs.items()],
               "steps": [{"id": sid[k], "name": steps[k]["name"], "job": slug(f"{steps[k]['job']} {steps[k]['team']}")}
                         for k in kept],
               "arcs": arc_list,
               "metrics": [{"name": "duration", "kind": "numerical"},
                           # what untimed steps use or produce, and two outcomes, each measured at its step alone
                           *[{"name": n, "kind": "numerical", "steps": [sid[s]]}
                             for m, s in QUANTITY.items() if s in sid for n in (m, f"{m} per day")],
                           *[{"name": m, "kind": "numerical", "steps": [sid[s]]}
                             for m, (s, _, _) in DECISIONS.items() if s in sid],
                           *[{"name": m, "kind": "categorical", "steps": [sid[s]]} for m, s in OUTCOME.items()],
                           # a dose's effect, depending on the dose given; the material chosen; a yes or no at
                           # discharge (2026-12-02)
                           *[{"name": m, "kind": "numerical", "steps": [sid[s]], "depends": dose}
                             for m, (s, dose, *_) in EFFECTS.items() if s in sid],
                           *([{"name": "first antibiotic", "kind": "categorical", "steps": [sid[WARD]]}]
                             if WARD in sid else []),
                           {"name": "readmitted", "kind": "categorical", "steps": [sid[OUTCOME["destination"]]]},
                           *([{"name": "ventilation hours", "kind": "numerical", "steps": [sid[VENT_STEP]]}]
                             if VENT_STEP in sid else []),
                           # every decision, each a metric; responses depending on their dose; a filter's life
                           *[{"name": f"{stem} {k}", "kind": "numerical", "steps": [sid[WARD]]}
                             for stem in ORDERS for k in range(1, KTH + 1) if WARD in sid],
                           *[x for m, (step, dose, *_) in RESPONSE.items() if step in sid
                             for x in ({"name": dose, "kind": "numerical", "steps": [sid[step]]},
                                       {"name": m, "kind": "numerical", "steps": [sid[step]], "depends": dose})],
                           *([{"name": "filter life", "kind": "numerical", "steps": [sid[FILTRATION]]}]
                             if FILTRATION in sid else []),
                           # for the SNN paper's tests: the ICU's unit, the creatinine during the stay
                           *([{"name": ICU_UNIT, "kind": "categorical", "steps": [sid[ICU]]}] if ICU in sid else []),
                           *[{"name": m, "kind": "numerical", "steps": [sid[QUANTITY["tests"]]]}
                             for m in CREATININE if QUANTITY["tests"] in sid]]}

    # the specification: the kept nodes, each with the kept steps it brings; the patient n0, as dataset.json names it
    nid = {p: "n0" if p == "Patient" else slug(p) for p in kept_nodes}
    children = defaultdict(list)
    for p in kept_nodes:
        if " > " in p:
            children[p.rsplit(" > ", 1)[0]].append(p)

    # (the nodes' counts, the hospital model's Count descriptor, dropped 2026-12-01: they added nothing to the step
    # forecasts, and for the count metrics they would be the answer)
    def node(p):
        d = [{"name": n, "kind": k} for n, k in (("age", "numerical"), ("sex", "categorical"),
                                                 ("admission route", "categorical"), ("weight", "numerical"),
                                                 ("height", "numerical"), ("prior admissions", "numerical"),
                                                 *((lab, "numerical") for lab in LABS),
                                                 # the case type (2026-12-01), standing in for the condition the
                                                 # source's tree lacks: coded at discharge, so mild hindsight for an
                                                 # emergency, known before an elective operation, as mimic-iv reads it
                                                 ("case type", "categorical"),
                                                 # the diagnoses beyond the principal ones (the source's Comorbidities)
                                                 ("comorbidities", "numerical"),
                                                 (YEAR_BAND, "categorical"))] \
            + [{"name": lab, "kind": "numerical", "steps": [sid[step]]}   # the lab before a decision informs its step
               for step, lab, _ in DECISIONS.values() if step in sid] \
            + [{"name": d, "kind": "numerical", "steps": [sid[step]]} for step, d in scoped.values() if step in sid] \
            if p == "Patient" else []
        return (nid[p], names[p], sorted(sid[k] for k in links.get(p, ()) if k in sid), d,
                [node(c) for c in sorted(children[p])])
    spec = specification(node("Patient"))

    selections, trace, untested, stocked, undecided = {}, [], 0, set(), 0
    # each admission's further records and the scoped descriptors bound with them (2026-12-02)
    further_records, further = defaultdict(list), defaultdict(dict)
    for stem in ORDERS:
        for h, ds in ext["orders"].get(stem, {}).items():
            for k, (t, dose, lab) in enumerate(ds, 1):
                if lab is not None:
                    further_records[h].append((WARD, t, f"{stem} {k}", round(dose, 2), None))
                    further[h][scoped[f"{stem} {k}"][1]] = lab
    for m, (step, dose_metric, *_) in RESPONSE.items():
        for h, (t, dose, was, change) in ext["responses"].get(m, {}).items():
            further_records[h] += [(step, t, dose_metric, dose, None), (step, t, m, change, None)]
            further[h][scoped[m][1]] = was
    for h, (t, life, early) in ext["filters"].items():
        further_records[h].append((FILTRATION, t, "filter life", life, ["crrt-filter"]))
        further[h]["early TMP"] = early
    # the deciding physician's ICU share over their other stays (2026-12-02: the decider as a descriptor, matching on
    # the physician leaving too few records), with at least SHARE_MIN of them
    k = OUTCOME["first unit"]
    decider = {h: who for h in spans.get(k, {}) if quantities["first unit"].get(h)
               for who in [agent_at(more["agents"].get(h, {}), ends[k], spans[k][h][2])] if who}
    by_decider = defaultdict(list)
    for h, who in decider.items():
        by_decider[who].append(quantities["first unit"][h][1] == "ICU")
    for h, who in decider.items():
        icu, n = sum(by_decider[who]) - (quantities["first unit"][h][1] == "ICU"), len(by_decider[who]) - 1
        if n >= SHARE_MIN:
            further[h]["physician's ICU share"] = round(icu / n, 3)
    for h in list(further):                               # a descriptor bound only where its step is in the process
        further[h] = {d: v for d, v in further[h].items()
                      if any(dd == d and step in sid for step, dd in scoped.values())}
    for h in sorted(of):
        mine = {p for p in kept_nodes if h in reached.get(p, ())} | {"Patient"}
        for p in list(mine):
            parts = p.split(" > ")
            mine |= {" > ".join(parts[:k]) for k in range(1, len(parts))}

        def inst(p):
            extra = more["patient"].get(h, {})
            values = {"age": info[h]["age"], "sex": info[h]["sex"], "admission route": info[h]["admission"],
                      "case type": info[h]["type"], "comorbidities": comorbid.get(h, 0),
                      **({YEAR_BAND: snn["band"][h]} if h in snn["band"] else {}),
                      **{n: extra[n] for n in ("weight", "height", "prior admissions") if extra.get(n) is not None},
                      **quantities["labs"].get(h, {}),
                      **{lab: d[2] for m, (step, lab, _) in DECISIONS.items() if step in sid
                         for d in [quantities["decisions"].get(m, {}).get(h)]
                         if d and d[1] > 0 and d[2] is not None},
                      **further.get(h, {})} \
                if p == "Patient" else {}
            return instance(h, nid[p], values, [inst(c) for c in sorted(children[p]) if c in mine])
        selections[h] = inst("Patient")
        ran = {k for p in mine for k in links.get(p, ()) if k in sid}
        for metric, step in QUANTITY.items():             # dated at the first record
            q, days = quantities[metric].get(h), quantities["stay"].get(h)
            if step in ran and q:
                trace.append(record(h, sid[step], q[0], metric, round(q[1], 1)))
                if days:
                    trace.append(record(h, sid[step], q[0], f"{metric} per day", round(q[1] / days, 2)))
        for metric, (step, _, _) in DECISIONS.items():     # dated at the decision; a dose of 0 or less (a sliding
            d = quantities["decisions"].get(metric, {}).get(h)   # scale's placeholder) is no dose decided (2026-12-02)
            if step in ran and d and d[1] > 0:
                trace.append(record(h, sid[step], d[0], metric, d[1]))
            elif step in ran and d:
                undecided += 1
        for metric, (step, dose, item, low, high, sign) in EFFECTS.items():   # dated at the dose
            d = quantities["decisions"].get(dose, {}).get(h)
            if step in ran and d and d[1] > 0 and d[2] is not None:
                t = d[0]
                after = next((v for at, v in responses["series"].get(h, {}).get(item, [])
                              if hours_between(t, at) is not None and low <= hours_between(t, at) <= high), None)
                if after is not None:
                    trace.append(record(h, sid[step], t, metric, round(sign * (after - d[2]), 2)))
        for step, t, metric, value, tools in further_records.get(h, []):   # every decision, responses, filters
            if step in ran:
                trace.append(record(h, sid[step], t, metric, value, tools=tools))
        v = ventilated.get(h)                             # hours on the ventilator, the tool drawn on
        if v and VENT_STEP in ran:
            trace.append(record(h, sid[VENT_STEP], v[0], "ventilation hours", v[1], tools=v[2]))
        a = responses["antibiotic"].get(h)                # the material chosen at the first antibiotic decision
        if a and WARD in ran:
            trace.append(record(h, sid[WARD], a[0], "first antibiotic", a[1]))
        u = snn["icu"].get(h)                             # the first ICU stay's unit, dated at its start
        if u and ICU in ran:
            trace.append(record(h, sid[ICU], u[0], ICU_UNIT, u[1]))
        if QUANTITY["tests"] in ran:                      # the creatinine during the stay, dated at its reading
            for m in CREATININE:
                c = snn["creatinine"].get(h, {}).get(m)
                if c:
                    trace.append(record(h, sid[QUANTITY["tests"]], c[0], m, c[1]))
        back = responses["readmitted"].get(h)             # dated at the discharge, when the stay is known whole
        if back and OUTCOME["destination"] in ran:
            trace.append(record(h, sid[OUTCOME["destination"]], back[0], "readmitted", back[1]))
        for metric, step in OUTCOME.items():              # dated at the step's start: the last discharge order before
            q = quantities[metric].get(h)                 # the discharge (2026-12-02; the discharge, its end, before),
            if step in ran and q:                         # and leaving the ED
                t = q[0]
                if metric == "destination":
                    t = max((o for o in events.get(h, {}).get("discharge_order", []) if o <= q[0]), default=q[0])
                # the decision's maker, the agent recorded at the step (2026-12-02: who decides the ICU, extension
                # by a decision, read as the agent's context)
                k = step
                who = agent_at(more["agents"].get(h, {}), ends[k], spans[k][h][2]) \
                    if k in ends and h in spans.get(k, {}) else None
                trace.append(record(h, sid[step], t, metric, q[1], [who] if who else None))
        if any(h not in spans[k] for k in ran):
            untested += 1                                 # a step it runs unrecorded: no whole-stay test
        for k in ran:
            if h in spans[k]:
                t0, d, t1 = spans[k][h]
                who = agent_at(more["agents"].get(h, {}), ends[k], t1)
                drugs = sorted({item for t, item in more["given"].get(h, []) if t0 <= t <= t1}) \
                    if "icu_given" in ends[k] else None   # the drugs and fluids the step started
                trace.append(record(h, sid[k], t0, "duration", d, [who] if who else None,
                                    materials=[slug(m) for m in drugs] if drugs is not None else None))
                stocked.update(drugs or ())
    print(f"{len(selections)} admissions, {len(trace)} records; {untested} with a step unrecorded (not testable); "
          f"{undecided} first doses of 0 left out")
    print(f"{sum(1 for r in trace if r['agents'])} records name an agent, {sum(1 for r in trace if r['materials'])} "
          f"materials; {len(stocked)} materials")
    build(DATASET_ID, process, spec, selections, trace, lambda a: f"Caregiver {a}" if a.isdigit() else f"Provider {a}",
          tools=[{"id": "ventilator", "name": "Ventilator"},
                 {"id": "non-invasive-ventilator", "name": "Non-invasive ventilator"},
                 {"id": "crrt-filter", "name": "CRRT filter"}],
          materials=[{"id": slug(m), "name": m} for m in sorted(stocked)], records=RECORDS)
    # duration reads every node and the patient's descriptors but the labs before a decision, known only partway
    # through a stay (2026-12-02: Give drugs, fluids and blood is timed, and would read the haemoglobin before its
    # own transfusion)
    from importers.common import declare_uses
    decided = {lab for _, lab, _ in DECISIONS.values()}
    root = spec["descriptors"]
    later = decided | {d for _, d in scoped.values()} | UNREAD
    declare_uses(DATASET_ID, "duration", sorted(f"n0.{d['name']}" for d in root if d["name"] not in later)
                 + sorted(n for n in nid.values() if n != "n0"))
    # each further metric: the patient's descriptors known at arrival, and its own scoped one (2026-12-02)
    base = sorted(f"n0.{d['name']}" for d in root if d["name"] not in later)
    for metric, (step, d) in scoped.items():          # first unit's uses written by hand, arrival only, the share added
        if step in sid and metric not in OUTCOME:
            declare_uses(DATASET_ID, metric, base + [f"n0.{d}"])
    for m, (step, dose_metric, *_) in RESPONSE.items():
        if step in sid:
            declare_uses(DATASET_ID, dose_metric, base)
    # the metrics that read everything read everything but UNREAD, as before it was added
    every = sorted(f"n0.{d['name']}" for d in root if d["name"] not in UNREAD) + sorted(n for n in nid.values() if n != "n0")
    for m in ("tests", "tests per day", "readmitted", "ventilation hours"):
        declare_uses(DATASET_ID, m, every)


if __name__ == "__main__":
    derive()
