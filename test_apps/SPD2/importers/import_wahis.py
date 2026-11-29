"""Imports the avian influenza outbreaks dataset: fetches events and their outbreaks from WAHIS, WOAH's World Animal
Health Information System, through its public interface's API, and writes the model's JSON files from them.

Each outbreak of high pathogenicity avian influenza in poultry, in the events chosen, is a project on one shared
master process, mapped before any outbreak: a step for each control measure (MEASURES), side by side but for culling,
disposal and disinfection in turn (SEQUENCE), each in its skillset's job (JOB_OF), then the outbreak resolved. Each
measure the country reports applied is
a node of the outbreak's selection and brings its step, so an outbreak, once found, derives its plan from the
measures alone. The measures sit under what they act on (PARTS, 2026-11-28): the infected premises, the zone, the
contacts, the surroundings, the animals screened, wildlife and the population at risk; a part with one measure
carries its step itself. Each measure stays its own node, as countries apply them one by one (tracing without
quarantine in 3,989 outbreaks, say). WAHIS dates no measure: each is recorded untimed (0 days) and the outbreak's days, from its start to
when the country reports it ended, are recorded on resolving it, with the animals killed. (Laboratory confirmation is
reported for the event, mostly, not for each outbreak.) What is known when an outbreak is found, the country, the
kind of unit, the species, the animals at risk and how many outbreaks its event has had before it, is bound on its
selection.

The events are chosen by a fixed rule, before any forecast: those of DISEASE that started in YEARS. The list of all
events is kept as events.json, each chosen event's full information as events/<id>.json and each of its outbreaks'
as outbreaks/<id>.json (its species and counts of animals, given only there); an outbreak the API refuses is listed
in refused.json.

Usage:
    py -m importers.import_wahis fetch  fetch the events and outbreaks not yet fetched into data/wahis/source/
    py -m importers.import_wahis        (re)import data/wahis/ from data/wahis/source/
"""

import json
import sys
from collections import Counter

from business import DATA
from importers.common import build, days, fetch_json, instance, record, records_as, specification

DATASET_ID = "wahis"
RECORDS = records_as("start", "days", 24)              # dated at the outbreak's start
SOURCE = DATA / DATASET_ID / "source"
API = "https://wahis.woah.org/api/v1/pi"
DISEASE = "High pathogenicity avian influenza viruses (Inf. with) (poultry)"
YEARS = (2017, 2024)
PAGE = 100

METRICS = [
    {"name": "days", "kind": "numerical"},                          # days from the outbreak's start to its end
    {"name": "killed", "kind": "numerical", "steps": ["resolve"]},  # animals killed and disposed of
]

# Each step's measures as WAHIS names them (spaces collapsed), its name, and the products into and out of it.
# The control measures: (name, the measures WAHIS reports for it, the order from outside, its product)
MEASURES = {
    "cull": ("Cull", ["Stamping out", "Selective killing and disposal", "Slaughter"],
             "Order to cull", None),
    "dispose": ("Dispose", ["Official disposal of carcasses, by-products and waste",
                            "Official destruction of animal products",
                            "Process to inactivate the pathogenic agent in products or by-products"], None, None),
    "disinfect": ("Disinfect", ["Disinfection", "Disinfestation"], None, "Premises disinfected"),
    "zone": ("Zone", ["Zoning"], "Order to zone", "Zone set"),
    "trace": ("Trace", ["Traceability"], "Order to trace", "Contacts traced"),
    "quarantine": ("Quarantine", ["Quarantine"], "Order to quarantine", "Quarantine held"),
    "movement": ("Control movement", ["Movement control", "Movement control inside the country"],
                 "Order to control movement", "Movements controlled"),
    "survey_in": ("Survey the zone", ["Surveillance within the restricted zone",
                                      "Surveillance within containment and or the protection zone",
                                      "Surveillance within infected and/or protection zone"],
                  "Order to survey the zone", "Zone surveyed"),
    "survey_out": ("Survey outside the zone", ["Surveillance outside the restricted zone",
                                               "Surveillance outside containment and or the protection zone",
                                               "Surveillance outside infected and/or protection zone"],
                   "Order to survey outside the zone", "Surroundings surveyed"),
    "screen": ("Screen", ["Screening", "Ante and post-mortem inspections"], "Order to screen", "Animals screened"),
    "wildlife": ("Control wildlife", ["Control of wildlife reservoirs"], "Order to control wildlife",
                 "Wildlife controlled"),
    "vaccinate": ("Vaccinate", ["Vaccination in response to the outbreak (s)"], "Order to vaccinate",
                  "Flocks vaccinated"),
}
STEP_OF = {" ".join(name.split()): s for s, (_, names, _, _) in MEASURES.items() for name in names}
# What the measures act on: (node, name, its measures); a part of several holds each as a node beneath it, a part of
# one is that measure's node itself
PARTS = [("premises", "Infected premises", ["cull", "dispose", "disinfect"]),
         ("zone-area", "Restricted zone", ["zone", "movement", "survey_in"]),
         ("contacts", "Contacts", ["trace", "quarantine"]),
         ("surroundings", "Surroundings", ["survey_out"]),
         ("screening", "Inspected animals", ["screen"]),
         ("wildlife", "Wildlife", ["wildlife"]),
         ("population", "Population at risk", ["vaccinate"])]
NODE_OF = {ms[0]: p for p, _, ms in PARTS if len(ms) == 1}      # a single measure's node: its part
# The measures run side by side, each from its order to the outbreak resolved, but for the one true sequence: the
# carcasses culled, then disposed of, then the premises disinfected (SEQUENCE). Zoning, movement control, culling and
# surveillance run at once in practice; a chain would accumulate the days along a path that does not exist (the
# measures are untimed here, 0 days, so it moved no forecast, but misstated the process; a chain of all thirteen until
# 2026-11-27).
SEQUENCE = ["cull", "dispose", "disinfect"]
PRODUCT = {**{s: out for s, (_, _, _, out) in MEASURES.items() if out}, "cull": "Carcasses",
           "dispose": "Premises cleared"}
ARCS = ([(into, None, s) for s, (_, _, into, _) in MEASURES.items() if into]
        + [(PRODUCT[u], u, v) for u, v in zip(SEQUENCE, SEQUENCE[1:])]
        + [(PRODUCT[s], s, "resolve") for s in MEASURES if s not in SEQUENCE[:-1]]
        # culling and disposal each into resolution as well (2026-11-29): a product passes skipped steps only within
        # the receiving step's job, so an outbreak that culled without disposing or disinfecting (99), or disposed
        # without disinfecting (93), left its product reaching no step
        + [("Holding depopulated", "cull", "resolve"), ("Waste disposed of", "dispose", "resolve")]
        + [("Outbreak report", None, "resolve"), ("Outbreak resolved", "resolve", None)])
# The measures' skillsets, each a job; the country's veterinary service the agent of every one
JOBS = {"containment": ("CT", "Containment"), "surveillance": ("SV", "Surveillance"),
        "destruction": ("DS", "Destruction"), "protection": ("PR", "Vaccination and wildlife"),
        "resolution": ("RS", "Resolution")}
JOB_OF = {"quarantine": "CT", "movement": "CT", "zone": "CT", "screen": "SV", "survey_in": "SV", "survey_out": "SV",
          "trace": "SV", "cull": "DS", "dispose": "DS", "disinfect": "DS", "vaccinate": "PR", "wildlife": "PR",
          "resolve": "RS"}


# Fetching ------------------------------------------------------------------------------------------------------


def events():
    """Every event's latest report in the list, by event id."""
    found, page = {}, 0
    while True:
        body = {"eventIds": [], "reportIds": [], "countries": [], "firstDiseases": [], "secondDiseases": [],
                "typeStatuses": [], "reasons": [], "eventStatuses": [], "reportTypes": [], "reportStatuses": [],
                "eventStartDate": None, "submissionDate": None, "animalTypes": [], "sortColumn": "submissionDate",
                "sortOrder": "desc", "pageSize": PAGE, "pageNumber": page}
        result = fetch_json(f"{API}/event/filtered-list?language=en", body)
        for e in result["list"]:
            found.setdefault(e["eventId"], e)
        if (page + 1) * PAGE >= result["totalSize"]:
            return found
        page += 1


def fetch():
    """The events the rule picks and their outbreaks, each kept in SOURCE once fetched."""
    (SOURCE / "events").mkdir(parents=True, exist_ok=True)
    (SOURCE / "outbreaks").mkdir(exist_ok=True)
    listed = events()
    (SOURCE / "events.json").write_text(json.dumps(listed), encoding="utf-8")
    chosen = sorted(i for i, e in listed.items() if e["disease"].strip() == DISEASE
                    and e["eventStartDate"] and YEARS[0] <= int(e["eventStartDate"][:4]) <= YEARS[1])
    print(f"{len(listed)} events listed, {len(chosen)} chosen", flush=True)
    for i in chosen:
        path = SOURCE / "events" / f"{i}.json"
        if not path.is_file():
            path.write_text(json.dumps(fetch_json(f"{API}/review/event/{i}/all-information?language=en")),
                            encoding="utf-8")
    refused_path = SOURCE / "refused.json"
    refused = set(json.loads(refused_path.read_text())) if refused_path.is_file() else set()
    for i in chosen:
        event = json.loads((SOURCE / "events" / f"{i}.json").read_text(encoding="utf-8"))
        for o in event.get("outbreaks") or []:
            path = SOURCE / "outbreaks" / f"{o['outbreakId']}.json"
            if path.is_file() or o["outbreakId"] in refused:
                continue
            info = fetch_json(f"{API}/review/report/{o['lastUpdateReportId']}/outbreak/{o['outbreakId']}"
                              f"/all-information?language=en")
            if info is None:
                refused.add(o["outbreakId"])
                refused_path.write_text(json.dumps(sorted(refused)))
            else:
                path.write_text(json.dumps(info), encoding="utf-8")


# Importing -----------------------------------------------------------------------------------------------------


def read_outbreaks():
    """Every outbreak with a start, an end on or after it, and its animals counted."""
    dropped, cases = Counter(), {}
    for path in sorted((SOURCE / "events").glob("*.json"), key=lambda p: int(p.stem)):
        event = json.loads(path.read_text(encoding="utf-8"))
        country = event["event"]["country"]["isoCode"]
        listed = sorted(event.get("outbreaks") or [], key=lambda o: o["startDate"] or "")
        for n, o in enumerate(listed):
            detail_path = SOURCE / "outbreaks" / f"{o['outbreakId']}.json"
            if not detail_path.is_file():
                dropped["no detail"] += 1
                continue
            detail = json.loads(detail_path.read_text(encoding="utf-8"))
            start, end = (o["startDate"] or "")[:10], (o["endDate"] or "")[:10]
            if not (start and end) or end < start:
                dropped["no start or end"] += 1
                continue
            quantities = [q["totalQuantities"] for q in detail.get("speciesQuantities") or [] if q.get("totalQuantities")]
            if not quantities:
                dropped["no animals counted"] += 1
                continue
            if all(q.get("susceptible") is None for q in quantities):
                dropped["no animals at risk given"] += 1
                continue
            main = max(quantities, key=lambda q: q.get("susceptible") or 0)
            counts = [x for q in quantities for x in (q.get("killed"), q.get("slaughtered")) if x is not None]
            applied = {" ".join(m["measure"]["name"].split()) for m in detail.get("controlMeasures") or []
                       if (m.get("status") or {}).get("keyValue") == "applied"}
            dropped.update(f"measure unmapped: {m}" for m in applied if m not in STEP_OF)
            cases[str(o["outbreakId"])] = {
                "measures": sorted({STEP_OF[m] for m in applied if m in STEP_OF}, key=list(MEASURES).index),
                "country": country, "start": start, "end": end,
                "unit": (detail["outbreak"].get("epiUnitType") or {}).get("keyValue") or "None",
                "species": main.get("speciesName") or "None",
                "susceptible": sum(q.get("susceptible") or 0 for q in quantities),
                "killed": sum(counts) if counts else None,         # None: no count given, left unrecorded
                "outbreaks before": n}
    print(f"{len(cases)} outbreaks; left out: {dict(dropped)}")
    return cases


def parts_of(i, measures):
    """The outbreak's parts holding the measures applied (PARTS): a part of several with a node beneath for each
       measure applied, a part of one as that measure's node."""
    out = []
    for p, _, ms in PARTS:
        applied = [s for s in ms if s in measures]
        if applied:
            out.append(instance(i, p, children=[] if len(ms) == 1 else [instance(i, s) for s in applied]))
    return out


def derive():
    """The outbreak, with what is known when it is found, and the parts its measures act on, each measure applied a
       node (PARTS); the countries' veterinary services as agents."""
    cases = read_outbreaks()
    known = ["country", "unit", "species", "susceptible", "outbreaks before"]
    steps = [(s, name) for s, (name, *_) in MEASURES.items()] + [("resolve", "Resolve")]
    nodes = [(p, name, ms, [], []) if len(ms) == 1 else
             (p, name, [], [], [(s, MEASURES[s][0], [s], [], []) for s in ms]) for p, name, ms in PARTS]
    build(DATASET_ID,
          {"jobs": [{"id": j, "name": name} for j, name in JOBS.values()],
           "steps": [{"id": s, "name": name, "job": JOB_OF[s]} for s, name in steps],
           "arcs": [{"product": p, "src": u, "tgt": v, "basis": "reasoned"} for p, u, v in ARCS],
           "metrics": METRICS},
          specification(("outbreak", "Outbreak brought under control", ["resolve"],
                         [{"name": d, "kind": "numerical" if d in ("susceptible", "outbreaks before") else "categorical"}
                          for d in known], nodes)),
          {i: instance(i, "outbreak", {d: c[d] for d in known}, parts_of(i, c["measures"]))
           for i, c in cases.items()},
          derive_trace(cases),
          lambda a: f"Veterinary service of {a[1:]}", records=RECORDS)


def derive_trace(cases):
    """Each measure applied, at 0 days: a placeholder, as WAHIS dates no measure and a project is delivered only
       once every step has a record; the outbreak's days on resolving it, and the animals killed where a count is
       given; all dated by the outbreak's start, naming the country's veterinary service."""
    trace = []
    for i, c in cases.items():
        service = [f"s{c['country']}"]
        trace += [record(i, s, c["start"], "days", 0, service) for s in c["measures"]]
        trace.append(record(i, "resolve", c["start"], "days", days(c["start"], c["end"]), service))
        if c["killed"] is not None:
            trace.append(record(i, "resolve", c["start"], "killed", c["killed"], service))
    return trace


if __name__ == "__main__":
    fetch() if sys.argv[1:] == ["fetch"] else derive()
