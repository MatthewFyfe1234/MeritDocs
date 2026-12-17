"""Imports the avian influenza outbreaks dataset: fetches events and their outbreaks from WAHIS, WOAH's World Animal
Health Information System, through its public interface's API, and writes the model's JSON files from them.

Each outbreak of high pathogenicity avian influenza in poultry, in the events chosen, is a project on one shared
master process, mapped before any outbreak from the published protocols (ARCS): a step for each control measure
(MEASURES), all ordered on the outbreak's confirmation, side by side but for what each takes from another, each in
its skillset's job (JOB_OF), then the outbreak resolved. Each
measure the country reports applied is
a node of the outbreak's selection and brings its step, so an outbreak, once found, derives its plan from the
measures alone. The measures sit under what they act on (PARTS, 2026-11-28): the infected premises, the zone, the
contacts, the surroundings, the animals screened, wildlife and the population at risk; a part with one measure
carries its step itself. Each measure stays its own node, as countries apply them one by one (tracing without
quarantine in 3,989 outbreaks, say). WAHIS dates no measure: each is recorded untimed (0 days) and the outbreak's days, from its start to
when the country reports it ended, are recorded on resolving it, with the animals killed. (Laboratory confirmation is
reported for the event, mostly, not for each outbreak.) What is known when an outbreak is found, the country, the
protocol it follows (PROTOCOL), the kind of unit, the species, the animals at risk and how many outbreaks its event has had before it, is bound on its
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
import math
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
NEAR = 10                                               # km: the EU's surveillance zone (2020/687, Annex V)

METRICS = [
    {"name": "days", "kind": "numerical"},                          # days from the outbreak's start to its end
    {"name": "killed", "kind": "numerical", "steps": ["resolve"]},  # animals killed and disposed of
]

# Each step's measures as WAHIS names them (spaces collapsed), its name, and the product out of it.
# The control measures: (name, the measures WAHIS reports for it, its product)
MEASURES = {
    "cull": ("Cull", ["Stamping out", "Selective killing and disposal", "Slaughter"], "Holding depopulated"),
    "dispose": ("Dispose", ["Official disposal of carcasses, by-products and waste",
                            "Official destruction of animal products",
                            "Process to inactivate the pathogenic agent in products or by-products"],
                "Waste disposed of"),
    "disinfect": ("Disinfect", ["Disinfection", "Disinfestation"], "Premises disinfected"),
    "zone": ("Zone", ["Zoning"], "Zone set"),
    "trace": ("Trace", ["Traceability"], "Contacts traced"),
    "quarantine": ("Quarantine", ["Quarantine"], "Quarantine held"),
    "movement": ("Control movement", ["Movement control", "Movement control inside the country"],
                 "Movements controlled"),
    "survey_in": ("Survey the zone", ["Surveillance within the restricted zone",
                                      "Surveillance within containment and or the protection zone",
                                      "Surveillance within infected and/or protection zone"], "Zone surveyed"),
    "survey_out": ("Survey outside the zone", ["Surveillance outside the restricted zone",
                                               "Surveillance outside containment and or the protection zone",
                                               "Surveillance outside infected and/or protection zone"],
                   "Surroundings surveyed"),
    "screen": ("Screen", ["Screening", "Ante and post-mortem inspections"], "Animals screened"),
    "wildlife": ("Control wildlife", ["Control of wildlife reservoirs"], "Wildlife controlled"),
    "vaccinate": ("Vaccinate", ["Vaccination in response to the outbreak (s)"], "Flocks vaccinated"),
}
STEP_OF = {" ".join(name.split()): s for s, (_, names, _) in MEASURES.items() for name in names}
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
# The arcs, from the published protocols (data/wahis/source/SOURCES.md, RATIONALE.md; recut 2026-12-15, before, each
# measure from an order of its own to the outbreak resolved). The suspicion, the one product from outside, is
# investigated and confirmed (Confirm, Art 6, 11: diagnosis, finding what the outbreak needs; which measures it needs
# is its selection, not an order); the measures then run side by side on the confirmation (Art 7, 12, 21), the
# wildlife's control and vaccination as responses to it too, no source placing them, but for what each takes from
# another: the carcasses culled, then disposed of, then the premises disinfected (SEQUENCE, Art 15, Annex IV); the
# zone bringing movement control and the visits within it (Art 21, 26, 27); surveillance in turn (SURVEY); and the
# outbreak reported over after them. The protocol ends an outbreak when its zones are lifted (Art 39, 55), but the date
# WAHIS holds is the country's report, often sooner than that (RESULTS.md), so those arcs cite nothing (2026-12-16)
# and the lifting is no step (RATIONALE.md, Left out). Tracing finds contacts to quarantine or cull
# (Art 17-18), but the infected premises are culled and quarantined at once (Art 7, 12) and WAHIS records no contact's
# measure apart, so no arc from tracing into culling or quarantine: a step waits for all its inputs (until
# 2026-12-15, after review, both arcs held culling up). The measures are untimed (0 days), so the
# arcs move no forecast but state the process. Each arc a source gives carries it (CITED),
# its basis still reasoned, so the departure counts can tell the sourced arcs from the rest.
SEQUENCE = ["cull", "dispose", "disinfect"]
# Surveillance in turn, one team working through it (data/wahis/RATIONALE.md, reasoned without a source but in
# part): tracing first, as it finds the premises to sample (Art 8, 14), the protection zone's visits (Art 26), the
# surveillance zone's (Art 41), then screening, which no source places; a product passes the steps an outbreak skips
SURVEY = ["trace", "survey_in", "survey_out", "screen"]
CONFIRMED = ["cull", "zone", "trace", "quarantine", "wildlife", "vaccinate"]
PRODUCT = {s: out for s, (_, _, out) in MEASURES.items()}
TAKES = [("zone", "movement"), ("zone", "survey_in")]
REG = "EU 2020/687"
CITED = {(None, "confirm"): f"{REG} Art 6, 11", ("confirm", "cull"): f"{REG} Art 12",
         ("confirm", "zone"): f"{REG} Art 21", ("confirm", "trace"): f"{REG} Art 8, 17",
         ("confirm", "quarantine"): f"{REG} Art 7", ("cull", "dispose"): f"{REG} Art 12(1)(c)",
         ("dispose", "disinfect"): f"{REG} Art 15, Annex IV", ("zone", "movement"): f"{REG} Art 21, 27",
         ("zone", "survey_in"): f"{REG} Art 26", ("trace", "survey_in"): f"{REG} Art 14",
         ("survey_in", "survey_out"): f"{REG} Art 26, 41"}
ARCS = ([("Suspicion", None, "confirm")]
        + [("Outbreak confirmed", "confirm", s) for s in CONFIRMED]
        + [("Carcasses", "cull", "dispose"), ("Premises cleared", "dispose", "disinfect")]
        + [(PRODUCT[u], u, v) for u, v in zip(SURVEY, SURVEY[1:])]
        + [(PRODUCT[u], u, v) for u, v in TAKES]
        # each measure into the report of the end too, as what else takes its product may not run: a product passes
        # skipped steps only within the receiving step's job
        + [(PRODUCT[s], s, "resolve") for s in MEASURES]
        + [("Outbreak report", "confirm", "resolve"), ("Report of the end", "resolve", None)])
# The measures' skillsets, each a job; the country's veterinary service the agent of every one
JOBS = {"containment": ("CT", "Containment"), "surveillance": ("SV", "Surveillance"),
        "destruction": ("DS", "Destruction"), "protection": ("PR", "Vaccination and wildlife"),
        "resolution": ("RS", "Resolution")}
JOB_OF = {"quarantine": "CT", "movement": "CT", "zone": "CT", "screen": "SV", "survey_in": "SV", "survey_out": "SV",
          "trace": "SV", "cull": "DS", "dispose": "DS", "disinfect": "DS", "vaccinate": "PR", "wildlife": "PR",
          "confirm": "SV", "resolve": "RS"}
# The protocol the reporting country follows, known before the outbreak runs (SOURCES.md, national variants): the EU's
# (2020/687, kept by the UK as retained law), the USA's, Canada's, Korea's (its culling radius cut from 3 km to
# 500 m to 1 km by 2022) and the Philippines'; the rest, stamping out under the WOAH Code, as one
EU = set("AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE"
         " GBR".split())
PROTOCOL = {"USA": "USA", "CAN": "Canada", "PHL": "Philippines"}


def protocol(country, start):
    """The protocol of the country reporting an outbreak begun on start (PROTOCOL, EU)."""
    if country == "KOR":
        return "Korea to 2021" if start < "2022" else "Korea from 2022"
    return "EU" if country in EU else PROTOCOL.get(country, "other")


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


def apart(a, b):
    """The kilometres between two points, each (latitude, longitude)."""
    (p, l), (q, m) = [tuple(map(math.radians, x)) for x in (a, b)]
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin((m - l) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def outbreaks_near():
    """{outbreak: how many others were open within NEAR km when it started}: begun on an earlier day and not yet
       ended, or with no end given, so what was known that day, whatever the event or country (2026-12-15). Every
       outbreak the events list is counted, kept here or not."""
    listed = {}
    for path in (SOURCE / "events").glob("*.json"):
        for o in json.loads(path.read_text(encoding="utf-8")).get("outbreaks") or []:
            if o.get("latitude") is not None and o.get("longitude") is not None and o["startDate"]:
                listed[str(o["outbreakId"])] = ((o["latitude"], o["longitude"]), o["startDate"][:10],
                                                (o["endDate"] or "9999")[:10])
    cells = {}                                              # by degree of latitude, so only neighbours are measured
    for i, (at, _, _) in listed.items():
        cells.setdefault(math.floor(at[0]), []).append(i)
    return {i: sum(1 for c in (-1, 0, 1) for j in cells.get(math.floor(at[0]) + c, ())
                   if listed[j][1] < start <= listed[j][2] and abs(listed[j][0][0] - at[0]) < 0.1
                   and apart(at, listed[j][0]) <= NEAR)
            for i, (at, start, _) in listed.items()}


def read_outbreaks():
    """Every outbreak with a start, an end on or after it, and its animals counted."""
    dropped, cases, near = Counter(), {}, outbreaks_near()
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
                "country": country, "protocol": protocol(country, start), "start": start, "end": end,
                "unit": (detail["outbreak"].get("epiUnitType") or {}).get("keyValue") or "None",
                "species": main.get("speciesName") or "None",
                "susceptible": sum(q.get("susceptible") or 0 for q in quantities),
                "killed": sum(counts) if counts else None,         # None: no count given, left unrecorded
                "outbreaks before": n, "outbreaks near": near[str(o["outbreakId"])]}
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
    known = ["country", "protocol", "unit", "species", "susceptible", "outbreaks before", "outbreaks near"]
    steps = ([("confirm", "Confirm")] + [(s, name) for s, (name, *_) in MEASURES.items()]
             + [("resolve", "Report the outbreak over")])
    nodes = [(p, name, ms, [], []) if len(ms) == 1 else
             (p, name, [], [], [(s, MEASURES[s][0], [s], [], []) for s in ms]) for p, name, ms in PARTS]
    build(DATASET_ID,
          {"jobs": [{"id": j, "name": name} for j, name in JOBS.values()],
           "steps": [{"id": s, "name": name, "job": JOB_OF[s]} for s, name in steps],
           "arcs": [{"product": p, "src": u, "tgt": v, "basis": "reasoned"}
                    | ({"source": CITED[u, v]} if (u, v) in CITED else {}) for p, u, v in ARCS],
           "metrics": METRICS},
          specification(("outbreak", "Outbreak brought under control", ["confirm", "resolve"],
                         [{"name": d, "kind": "numerical" if d in ("susceptible", "outbreaks before", "outbreaks near")
                           else "categorical"} for d in known], nodes)),
          {i: instance(i, "outbreak", {d: c[d] for d in known}, parts_of(i, c["measures"]))
           for i, c in cases.items()},
          derive_trace(cases),
          lambda a: f"Veterinary service of {a[1:]}", records=RECORDS)


def derive_trace(cases):
    """Each measure applied, at 0 days: a placeholder, as WAHIS dates no measure and a project is delivered only
       once every step has a record; likewise the confirmation, inferred, as WAHIS does not time it for an outbreak,
       though each one reported was confirmed; the outbreak's days on resolving it, and the animals killed where a
       count is given; all dated by the outbreak's start, naming the country's veterinary service."""
    trace = []
    for i, c in cases.items():
        service = [f"s{c['country']}"]
        trace += [record(i, s, c["start"], "days", 0, service) for s in ["confirm"] + c["measures"]]
        trace.append(record(i, "resolve", c["start"], "days", days(c["start"], c["end"]), service))
        if c["killed"] is not None:
            trace.append(record(i, "resolve", c["start"], "killed", c["killed"], service))
    return trace


if __name__ == "__main__":
    fetch() if sys.argv[1:] == ["fetch"] else derive()
