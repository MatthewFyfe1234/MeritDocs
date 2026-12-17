"""Imports the San Francisco buildings dataset: reads the city's building permits, permit contacts and building
inspections, as published on DataSF, and writes the model's JSON files.

Each permit filed in YEARS that was inspected through to its final inspection is a project on one shared master
process: plan review, from filing to issue, then the construction stages its inspections record (STAGES), each
reached at its first passed inspection, its time running from the stage before (or the permit's issue). The
contractor named on the permit does the construction; an owner-builder's permit names none. Failed inspections
before a stage passed are counted as its rework.

Usage:
    py -m importers.import_sf_buildings     (re)import data/sf-buildings/ from data/sf-buildings/source/
"""

import csv
import re
from collections import Counter, defaultdict

from business import DATA
from importers.common import (build, cached, days, in_order, instance, number, numbered, record, records_as,
                              specification)

DATASET_ID = "sf-buildings"
RECORDS = records_as("start", "days", 24)              # dated when the stage began (filing, the stage before)
SOURCE = DATA / DATASET_ID / "source"
CACHE = SOURCE / "extract.json"                  # the rows read, so a re-import need not read the files again
YEARS = ("2017", "2018")

# The stages, in the order construction passes through them: (step, name, inspections that pass it)
STAGES = [
    ("start", "Start work", {"START WORK", "SITE VERIFICATION"}),
    ("foundation", "Foundation", {"REINFORCING STEEL", "OK TO POUR", "OK TO POUR, PARTIAL", "FORMS", "FORMS, PARTIAL",
                                  "MASONRY"}),
    ("frame", "Frame", {"ROUGH FRAME", "ROUGH FRAME, PARTIAL", "SHEAR WALL"}),
    ("close", "Close in", {"INSULATION", "SHEETROCK NAILING", "LATH, EXTERIOR", "OK TO COVER", "OK TO COVER, PARTIAL",
                           "CEILING INSPECTION", "CEILING INSPECTION, PARTIAL"}),
    ("final", "Final", {"PRE-FINAL", "FINAL INSPECT/APPRVD"}),
]
# The part of the building each stage's node stands for, where the stage is named for the work (2026-11-28)
PART = {"start": "Site set-up", "close": "Walls and ceilings"}
ORDER = ["review"] + [s for s, _, _ in STAGES]
STAGE_OF = {d: s for s, _, ds in STAGES for d in ds}
OWNERS = {"owner builder", "owner"}

METRICS = [
    {"name": "days", "kind": "numerical"},                          # days the step took
    {"name": "failed", "kind": "numerical", "steps": [s for s, _, _ in STAGES]},  # failed inspections before it passed
]


def day(text):
    """yyyy-mm-dd from "yyyy/mm/dd ...", None where blank."""
    return text[:10].replace("/", "-") if text and len(text) >= 10 else None


def read(name, keep):
    with open(SOURCE / f"{name}.csv", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if keep(r):
                yield r


def extract():
    """The permits filed in YEARS, their inspections and their contractor, read once (see cached)."""
    return cached(CACHE, sorted(SOURCE.glob("*.csv")), read_files)


def read_files():
    permits = {}
    for r in read("permits", lambda r: (r["Filed Date"] or "")[:4] in YEARS):
        permits[r["Permit Number"]] = {
            "type": r["Permit Type Definition"] or "None", "filed": day(r["Filed Date"]),
            "issued": day(r["Issued Date"]), "cost": number(r["Estimated Cost"]),
            "stories": number(r["Number of Proposed Stories"]), "units": number(r["Proposed Units"])}
    inspections = defaultdict(list)
    for r in read("inspections", lambda r: r["reference_number_type"] == "permit" and r["reference_number"] in permits):
        inspections[r["reference_number"]].append(
            (day(r["scheduled_date"]), r["inspection_description"], r["result"], r["inspector"]))
    contractor = {}
    for r in read("contacts", lambda r: r["Permit Number"] in permits and r["Role"].lower() == "contractor"):
        firm = (r["Firm Name"] or "").strip()
        who = "owner" if firm.lower() in OWNERS or (r["First Name"] + r["Last Name"]).lower() in OWNERS else (
            r["License1"] or firm or None)
        contractor.setdefault(r["Permit Number"], who)
    return {"permits": permits, "inspections": inspections, "contractor": contractor}


def stages(found, dropped):
    """A permit's stages, {step: (passed, failed before)}, each at its first passed inspection, in the stages'
       order. A stage passed before the stage reached before it is out of order and left out (counted)."""
    passed, failed = {}, Counter()
    for when, what, result, _ in sorted(i for i in found if i[0]):
        s = STAGE_OF.get(what)
        if s is None or s in passed:
            continue
        if result == "PASSED":
            passed[s] = (when, failed[s])
        elif result == "FAILED":
            failed[s] += 1
    return in_order(passed, ORDER[1:], lambda p: p[0], dropped)


def read_permits():
    data = extract()
    dropped, cases = Counter(), {}
    for p, info in data["permits"].items():
        if not (info["filed"] and info["issued"]) or info["issued"] < info["filed"]:
            dropped["not issued"] += 1
            continue
        st = stages(data["inspections"].get(p, []), dropped)
        if "final" not in st:
            dropped["no final inspection passed"] += 1
            continue
        if min(w for w, _ in st.values()) < info["issued"]:
            dropped["inspected before issue"] += 1
            continue
        missing = [k for k in ("cost", "stories", "units") if info[k] is None]
        if missing:
            dropped[f"no {missing[0]} given"] += 1
            continue
        who = data["contractor"].get(p)
        cases[p] = {"permit type": info["type"], "filed": info["filed"], "issued": info["issued"],
                    "estimated cost": info["cost"], "stories": info["stories"], "units": info["units"],
                    "stages": st, "contractor": None if who == "owner" else who,
                    "owner builder": "Y" if who == "owner" else "N"}
    print(f"{len(cases)} permits; left out: {dict(dropped)}")
    return cases


DESCRIPTORS = [("permit type", "categorical"), ("owner builder", "categorical"), ("estimated cost", "numerical"),
               ("stories", "numerical"), ("units", "numerical")]

# What else the permit states of the building when it is filed, categorical, "None" where blank, so no permit is
# left out for it (2026-11-27): the proposed construction type, occupancy and use, the structural notification and
# whether it adds an accessory dwelling unit. The existing stories and units, numerical, are left out: a permit
# missing either would be left out, the cut changing.
FIELDS = {"construction type": "Proposed Construction Type", "occupancy": "Proposed Occupancy",
          "use": "Proposed Use", "structural notification": "Structural Notification", "ADU": "ADU"}
FIELDS_CACHE = SOURCE / "permit-fields.json"


def fields():
    """{permit: {descriptor: value}} of FIELDS, read from permits.csv once (see cached)."""
    def read_fields():
        return {r["Permit Number"]: {k: (r[c] or "None").strip() or "None" for k, c in FIELDS.items()}
                for r in read("permits", lambda r: (r["Filed Date"] or "")[:4] in YEARS)}
    return cached(FIELDS_CACHE, [SOURCE / "permits.csv"], read_fields)


# What the permit asks to do, read from its description (2026-12-15), fixed on the descriptions alone before any
# forecast. Its purpose, the first that fits: a permit to have finished work inspected, to revise an earlier permit,
# to answer a notice of violation, else new work. And the kinds of work it names, each 1 or 0, as a permit may name
# several: those the city lists for its over-the-counter permits (reroofing, windows and doors, siding, decks and
# stairs, kitchens and baths, signs and awnings), its ordered soft story retrofits, and the rest the descriptions hold
PURPOSE = [("final inspection", r"\bfinal (?:inspection|insp)|\bfor final\b|\bwork (?:is |was )?(?:100% )?complete"),
           ("revision", r"\brevis(?:ion|e)\b|\brev\.? to\b"),
           ("violation", r"\bn\.?o\.?v\b|\bviolation|\bcomplaint")]
WORKS = {"kitchen": r"\bkit(?:chen)?s?\b",
         "bathroom": r"\bbath(?:room)?s?\b|\bshower|\brestrooms?\b|\btoilet",
         "windows and doors": r"\bwindows?\b|\bskylights?\b|\bdoors?\b",
         "roof": r"\bre-?\s?roof|\broof(?:ing)?\b",
         "siding": r"\bsiding\b|\bstucco\b|\bdry\s?-?rot|\bfacade\b",
         "decks and stairs": r"\bdecks?\b|\bstairs?\b|\bstairway|\bstaircase|\bbalcon|\bporch",
         "signs and awnings": r"\bsigns?\b|\bawnings?\b",
         "soft story": r"\bsoft.?story\b|\bchapter 4d\b|\bsfebc\b",
         "structural": r"\bseismic|\bfoundation|\bfootings?\b|\bshear walls?\b|\bbeams?\b|\bretaining wall",
         "partitions": r"\bpartitions?\b|\btenant improvement|\bt\.?i\.?\b",
         "mechanical and electrical": r"\bmeps?\b|\bhvac\b|\bduct|\bmechanical\b|\belectrical\b|\blighting\b",
         "fire safety": r"\bsprinkler|\bfire alarm|\blife.?safety\b|\bstandpipe",
         "space added": r"\badditions? (?:to|at)\b|\b(?:horizontal|vertical|rear|story|side) (?:addition|extension|expansion)"
                        r"|\badd(?:ing)? (?:(?:an?|new|one|two|full|half|\(?n\)?|\(?\d+\)?) )*(?:bed|bath|unit|stor(?:y|ies)|"
                        r"floor|room)|\bnew (?:dwelling )?unit|\badu\b|\blegaliz"}
# The building as the city's assessor held it before any of these permits was filed (the 2016 roll, by block and lot,
# DataSF wv5m-vpq2): its age at filing, its area and its lot's, in square feet, unbound where the roll gives none
ROLL, ROLL_YEAR = SOURCE / "assessor-2016.csv", 2016
WORK_CACHE = SOURCE / "permit-work.json"
BUILDING = {"building age": None, "building area": "property_area", "lot area": "lot_area"}
CHANGES = ["units added"]                               # proposed units less existing, 0 where the existing is blank


def work():
    """{permit: {descriptor: value}} of the purpose, the kinds of work, the building's, whether its use changes and
       the units added, read from permits.csv and the assessor's roll once (see cached)."""
    purpose = [(k, re.compile(v, re.I)) for k, v in PURPOSE]
    works = {k: re.compile(v, re.I) for k, v in WORKS.items()}

    def building(r, roll):
        a = roll.get((r["Block"], r["Lot"]), {})
        built = number(a.get("year_property_built")) or 0
        found = {"building age": max(0, int(r["Filed Date"][:4]) - int(built))} if built > 1800 else {}
        for d, column in BUILDING.items():
            if column and (number(a.get(column)) or 0) > 0:
                found[d] = number(a[column])
        return found

    def read_work():
        roll = {(a["block"], a["lot"]): a for a in read(ROLL.stem, lambda a: True)}
        out = {}
        for r in read("permits", lambda r: (r["Filed Date"] or "")[:4] in YEARS):
            text = r["Description"] or ""
            before, after = number(r["Existing Units"]), number(r["Proposed Units"])
            out[r["Permit Number"]] = {
                "purpose": next((k for k, x in purpose if x.search(text)), "new work"),
                "use changes": "Y" if r["Existing Use"] and r["Proposed Use"] != r["Existing Use"] else "N",
                "units added": after - before if before is not None and after is not None else 0,
                **{k: int(bool(x.search(text))) for k, x in works.items()}, **building(r, roll)}
        return out
    return cached(WORK_CACHE, [SOURCE / "permits.csv", ROLL], read_work)


def derive():
    """Plan review, then the stages in order, each passing the work so far to the next, a permit's skipped stage
       (an alteration with no foundation) passing it on down the line; the permit, with what is known when it is
       filed, reviewed and finally inspected, and a node for each construction stage it may reach."""
    cases = read_permits()
    more, asked = fields(), work()
    for p, c in cases.items():
        c.update(more.get(p, {k: "None" for k in FIELDS}))
        c.update(asked[p])
    described = (DESCRIPTORS + [(k, "categorical") for k in [*FIELDS, "purpose", "use changes"]]
                 + [(k, "numerical") for k in [*CHANGES, *WORKS, *BUILDING]])
    who = numbered(sorted({c["contractor"] for c in cases.values() if c["contractor"]}), "c")
    arcs = [("Application", None, "review"), ("Completed building", "final", None)] + [
        ("Issued permit" if u == "review" else f"{u.capitalize()} passed", u, v) for u, v in zip(ORDER, ORDER[1:])]
    build(DATASET_ID,
          {"jobs": [{"id": "PR", "name": "Plan review"}, {"id": "CO", "name": "Contractor"}],
           "steps": [{"id": "review", "name": "Plan review", "job": "PR"}]
                    + [{"id": s, "name": name, "job": "CO"} for s, name, _ in STAGES],
           "arcs": [{"product": p, "src": u, "tgt": v, "basis": "reasoned"} for p, u, v in arcs],
           "metrics": METRICS},
          specification(("permit", "Permitted works", ["review", "final"],
                         [{"name": n, "kind": k} for n, k in described],
                         [(s, PART.get(s, name), [s], [], []) for s, name, _ in STAGES if s != "final"])),
          {p: instance(p, "permit", {n: c[n] for n, _ in described if n in c},
                       [instance(p, s) for s, _, _ in STAGES if s != "final" and s in c["stages"]])
           for p, c in cases.items()},
          derive_trace(cases, who),
          lambda a: f"Contractor {a[1:]}", records=RECORDS)


def derive_trace(cases, who):
    """Plan review's days, dated by filing; each stage's days from the step before and its failed inspections,
       dated by when the step before finished, naming the contractor. The cut keeps every date in order (issued
       after filing, stages in order, none before issue), so no time is negative."""
    trace = []
    for p, c in cases.items():
        trace.append(record(p, "review", c["filed"], "days", days(c["filed"], c["issued"])))
        prev = c["issued"]
        agents = [who[c["contractor"]]] if c["contractor"] else None
        for s in ORDER[1:]:
            if s in c["stages"]:
                when, failed = c["stages"][s]
                trace += [record(p, s, prev, "days", days(prev, when), agents),
                          record(p, s, prev, "failed", failed, agents)]
                prev = when
    return trace


if __name__ == "__main__":
    derive()
