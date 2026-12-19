"""Imports the New York parks capital projects dataset: reads NYC Parks' Capital Project Tracker and its parks
properties, as published (importers.fetch_cities nyc-parks), and writes the model's JSON files.

Each completed project is a project, its rows (one a park it works in) taken as one. Its process is the city's
capital process as the tracker dates it (data/nyc-parks/RATIONALE.md): the design, the procurement of the
construction contract to its registration, the start of work, and the construction. The specification is
the project as the tracker describes it: its borough, the kinds of work its title and summary name, who funded it and
how much, the parks it is in and their condition before, and the days the agency projected for each phase, kept for comparison and not read by the
forecasts. No agent is named but the project's liaison, which is not kept.

Usage:
    py -m importers.import_nyc_parks        (re)import data/nyc-parks/ from data/nyc-parks/source/
"""

import csv
import re
from collections import Counter
from datetime import date, timedelta

from business import DATA
from importers.common import build, days, instance, number, record, records_as, specification

DATASET_ID = "nyc-parks"
RECORDS = records_as("start", "days", 24)              # dated when the step began
SOURCE = DATA / DATASET_ID / "source"
PROJECTS, PROPERTIES = SOURCE / "capital-projects.csv", SOURCE / "properties.csv"

STEPS = [("design", "Design", "DE", "Designer"),
         ("procure", "Procure", "PR", "Tendering and award"),
         ("start", "Start work", "CO", "Contractor"),
         ("construct", "Construct", "CO", "Contractor")]
# Each arc's product and what sets it (data/nyc-parks/source/SOURCES.md). The procurement ends when the contract is
# registered (NYC Parks, How We Build Parks: 100%, registered with the Comptroller), so Start work is the notice to
# proceed and the contractor's mobilising (2026-12-18; before, read as the registration)
ARCS = [("Funded project", None, "design", "City Charter ch 9, capital budget"),
        ("Contract documents", "design", "procure", "NYC Parks, How We Build Parks; Procurement Policy Board rules"),
        ("Registered contract", "procure", "start", "City Charter s 328; NYC Parks, How We Build Parks"),
        ("Site taken over", "start", "construct", "NYC Parks, How We Build Parks"),
        ("Completed works", "construct", None, "NYC Parks, Capital Project Tracker")]
# The outcomes declared at Construct, which records them (2026-12-18; before, at every step, so no project had a value)
METRICS = [{"name": "days", "kind": "numerical"},       # days from the step's start to its end
           {"name": "acceptable after", "kind": "numerical", "steps": ["construct"]},  # the park's condition after
           {"name": "clean after", "kind": "numerical", "steps": ["construct"]}]       # the works (see rated); its
                                                                                       # cleanliness, alike
INSPECTIONS, STRUCTURES = SOURCE / "inspections.csv", SOURCE / "structures.csv"
YEAR = 365
# The parks inspections' overall rating (2026-12-18): the share rated acceptable of a project's parks' inspections in
# the year after the construction's completion is the works' outcome, recorded at Construct; the share in the year
# before its start a descriptor, read by Construct alone. Rated inspections only (acceptable or unacceptable, not N),
# and none of a site closed or under construction but where the rest of it was rated. The cleanliness rating alike,
# its share clean the metric clean after (2026-12-18)
# The step's start and end, as the tracker's fields
DATES = {"design": ("designstart", "designactualcompletion"),
         "procure": ("procurementstart", "procurementactualcompletion"),
         "start": ("procurementactualcompletion", "constructionstart"),
         "construct": ("constructionstart", "constructionactualcompletion")}
# The days the agency projected for each phase, from its start to the projected completion
PLANNED = {"design": ("designstart", "designprojectedcompletion"),
           "procure": ("procurementstart", "procurementprojectedcompletion"),
           "construct": ("constructionstart", "constructionprojectedcom")}

# The kinds of work the title names, each a part of the project (2026-12-18; before, the first that fitted, so a
# playground with a comfort station was one or the other by the patterns' order): {node: (name, pattern)}
WORK = {"planting": ("Trees and planting", r"\btree|planting|greenstreet|garden|forest"),
        "pool": ("Pools and beaches", r"\bpool|beach|boardwalk|natatorium"),
        "building": ("Buildings", r"building|restroom|comfort station|recreation cent|\broof|house|boiler|hvac|"
                                  r"electrical|\bcenter\b"),
        "field": ("Fields and courts", r"field|turf|court|track|\bdiamond|soccer|baseball|tennis|handball"),
        "playground": ("Playgrounds", r"playground|\bplay\b|spray|swing"),
        "paths": ("Paths and structures", r"path|pavement|sidewalk|lighting|stair|seawall|bulkhead|bridge|wall|"
                                          r"fence|parkway|step|pier|shoreline|esplanade")}
# a title naming none of them gives the project no part: what is missing is not a kind of work (2026-12-18). Matched
# in the title and the summary (2026-12-18; before, the title alone)
FUNDERS = {"Mayoral": "mayor", "City Council": "council", "Borough President": "borough president",
           "Federal": "other", "State": "other", "Private": "other"}
# The tracker's phases in turn: a phase is finished once the project is in a later one
PHASES = ["proposed", "design", "design-procurement", "procurement", "construction", "completed"]
DONE = {"design": "procurement", "procure": "construction", "start": "construction", "construct": "completed"}

# park subtype and waterfront, the parks', from the properties (2026-12-18)
DESCRIPTORS = [("borough", "categorical"), ("funders", "categorical"), ("funding", "numerical"),
               ("sites", "numerical"), ("park type", "categorical"), ("park subtype", "categorical"),
               ("waterfront", "categorical"), ("acres", "numerical")] \
              + [(f"planned {s} days", "numerical") for s in PLANNED] \
              + [("acceptable before", "numerical"), ("clean before", "numerical")]
INFORMS = {**{f"planned {s} days": [s] for s in PLANNED},   # each phase's own plan
           "acceptable before": ["construct"], "clean before": ["construct"]}
# The buildings part's age (2026-12-18): years from the median construction year of its parks' structures built before
# the work began to the year it began, the age of what the part works on; on the part, not the project, as only a
# project working on buildings works on them
PART_DESCRIPTORS = {"building": [{"name": "age", "kind": "numerical"}]}


def funders(text):
    """Who funded it, grouped: the mayor alone, elected officials alone (the council and the borough presidents), the
       two together, or with federal, state or private money."""
    found = {v for k, v in FUNDERS.items() if k in text}
    if not found:
        return None
    if "other" in found:
        return "With federal, state or private"
    if found == {"mayor"}:
        return "Mayoral"
    return "Elected officials" if "mayor" not in found else "Mayoral and elected"


def dollars(text):
    """The funding in dollars where stated as a sum, None where only a band is given (Less than $1 million)."""
    m = re.fullmatch(r"\$\s*([\d,]+(?:\.\d+)?)", text.strip())
    return number(m[1].replace(",", "")) if m else None


BOROUGHS = {"Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"}


def borough(rows):
    """The project's borough; Several where it names more than one (the source runs their names together), Citywide
       where it says so or names none."""
    names = {r["borough"].strip() for r in rows} - {""}
    if len(names) == 1 and next(iter(names)) in BOROUGHS:
        return next(iter(names))
    return "Several" if any(b in n for n in names for b in BOROUGHS) else "Citywide"


def ratings(field):
    """{park: [(day, acceptable)]} of the inspections rated on field (overall_condition, cleanliness), by the park's
       number (a zone's, M029-ZN03, its park's)."""
    out = {}
    for x in csv.DictReader(open(INSPECTIONS, encoding="utf-8")):
        if x[field] in ("A", "U") and x["date"] and (not x["closed"] or x["closed"].startswith("Partial")):
            out.setdefault(x["prop_id"].split("-")[0], []).append((x["date"][:10], x[field] == "A"))
    return out


def built():
    """{park: [construction year]} of its structures, where stated."""
    out = {}
    for x in csv.DictReader(open(STRUCTURES, encoding="utf-8")):
        if x["construction_year"].strip().isdigit():
            out.setdefault(x["gispropnum"], []).append(int(x["construction_year"]))
    return out


def age(years, parks, begun):
    """Years from the median construction year of the parks' structures built before begun (an ISO day) to its year,
       None where none is."""
    ys = sorted(y for k in parks for y in years.get(k, ()) if y < int(begun[:4]))
    return int(begun[:4]) - ys[len(ys) // 2] if ys else None


def rated(inspected, parks, start, end):
    """The share acceptable of the parks' inspections after start and up to end (ISO days), None where there is none."""
    got = [ok for k in parks for d, ok in inspected.get(k, ()) if start < d <= end]
    return round(sum(got) / len(got), 4) if got else None


def shifted(day, n):
    return (date.fromisoformat(day[:10]) + timedelta(days=n)).isoformat()


def read():
    """Every project with a finished phase, {project: (steps, values, kinds of work)}, and the counts of what is left
       out. A phase's record is kept once the project has moved past it, so an unfinished project's finished phases
       are records too (2026-12-18); one ending before it began is left out alone, the project's other phases kept."""
    parks = {p["gispropnum"]: p for p in csv.DictReader(open(PROPERTIES, encoding="utf-8"))}
    inspected, clean, years = ratings("overall_condition"), ratings("cleanliness"), built()
    rows = {}
    for r in csv.DictReader(open(PROJECTS, encoding="utf-8")):
        rows.setdefault(r["trackerid"], []).append(r)
    cases, dropped = {}, Counter()
    for p, rs in rows.items():
        r = rs[0]                                        # a project's rows differ only in the park
        at = PHASES.index(r["currentphase"]) if r["currentphase"] in PHASES else 0
        steps = {}
        for s, (a, b) in DATES.items():
            if at < PHASES.index(DONE[s]):
                continue                                 # not finished yet
            if not (r[a] and r[b]):
                dropped[f"{s} undated"] += 1
            elif days(r[a], r[b]) < 0:
                dropped[f"{s} ending before it began"] += 1
            else:
                steps[s] = (r[a][:10], days(r[a], r[b]))
        if not steps:
            dropped["no phase finished" if at < PHASES.index("procurement") else "no finished phase dated"] += 1
            continue
        found = [parks[x["parkid"]] for x in rs if x["parkid"] in parks]
        one = lambda xs: (next(iter(xs)) if len(xs) == 1 else "Several") if xs else None
        kinds, subtypes = {x["typecategory"] for x in found}, {x["subcategory"] for x in found} - {""}
        acres = [number(x["acres"]) for x in found]
        text = f"{r['title']} {r['summary']}".lower()
        work = [k for k, (_, x) in WORK.items() if re.search(x, text)]
        values = {"borough": borough(rs), "funders": funders(r["fundingsource"]), "funding": dollars(r["totalfunding"]),
                  "sites": len(rs), "park type": one(kinds), "park subtype": one(subtypes),
                  "waterfront": ("Yes" if any(x["waterfront"] == "true" for x in found) else "No") if found else None,
                  "acres": round(sum(acres), 2) if found and None not in acres else None,
                  **{f"planned {s} days": days(r[a], r[b]) for s, (a, b) in PLANNED.items() if r[a] and r[b]}}
        where = {x["parkid"] for x in rs}
        first = min(when for when, _ in steps.values())  # the work's first dated start
        parts = {k: ({"age": age(years, where, first)} if k in PART_DESCRIPTORS else {}) for k in work}
        after = clean_after = None
        if "construct" in steps:
            begun, ended = r["constructionstart"][:10], r["constructionactualcompletion"][:10]
            values["acceptable before"] = rated(inspected, where, shifted(begun, -YEAR), shifted(begun, -1))
            values["clean before"] = rated(clean, where, shifted(begun, -YEAR), shifted(begun, -1))
            after = rated(inspected, where, ended, shifted(ended, YEAR))
            clean_after = rated(clean, where, ended, shifted(ended, YEAR))
        cases[p] = (steps, {k: v for k, v in values.items() if v is not None},
                    {k: {n: v for n, v in vs.items() if v is not None} for k, vs in parts.items()},
                    {"acceptable after": after, "clean after": clean_after})
    return cases, dropped


def derive():
    """The four steps in turn, each a record of days dated at its start; the project with what the tracker states."""
    cases, dropped = read()
    whole = sum(len(steps) == len(STEPS) for steps, *_ in cases.values())
    print(f"{len(cases)} projects, {whole} with every phase; left out: {dict(dropped)}")
    trace = [record(p, s, when, "days", d) for p, (steps, *_) in cases.items() for s, (when, d) in steps.items()]
    trace += [record(p, "construct", steps["construct"][0], m, v)
              for p, (steps, _, _, outcomes) in cases.items() for m, v in outcomes.items() if v is not None]
    aged = [w["building"]["age"] for _, _, w, _ in cases.values() if "age" in w.get("building", {})]
    print(f"clean after: {sum(o['clean after'] is not None for *_, o in cases.values())} projects; buildings part "
          f"{sum('building' in w for _, _, w, _ in cases.values())}, aged {len(aged)}, median "
          f"{sorted(aged)[len(aged) // 2] if aged else None} years")
    order = [s for s, *_ in STEPS]
    build(DATASET_ID,
          {"jobs": [{"id": j, "name": name} for j, name in {j: name for _, _, j, name in STEPS}.items()],
           "steps": [{"id": s, "name": name, "job": j} for s, name, j, _ in STEPS],
           "arcs": [{"product": p, "src": u, "tgt": v, "basis": "reasoned", "source": a} for p, u, v, a in ARCS],
           "metrics": METRICS},
          specification(("project", "Project", order,
                         [{"name": n, "kind": k, **({"steps": INFORMS[n]} if n in INFORMS else {})}
                          for n, k in DESCRIPTORS],
                         [(k, name, order, PART_DESCRIPTORS.get(k, []), []) for k, (name, _) in WORK.items()])),
          {p: instance(p, "project", values, [instance(p, k, vs) for k, vs in work.items()])
           for p, (_, values, work, _) in cases.items()},
          trace, str, records=RECORDS)


if __name__ == "__main__":
    derive()
