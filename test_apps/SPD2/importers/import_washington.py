"""Imports the Washington public works dataset: reads the Department of Labor & Industries' prevailing wage records,
as published on data.wa.gov (data/washington/source/SOURCES.md), and writes the model's JSON files.

Each building project awarded from 2019 to 2024, completed, with two or more firms reporting their work, is a project
(data/washington/RATIONALE.md). Its selection is the building's components, those its firms reported working on, read
from the trades on their affidavits, each with what their intents planned; each component brings its own work, and the
firms are the agents. What was planned by each day, the components never reported among it, is written beside the
source (source/arrivals.json) for the tests that forecast from what was known then (simulation.at_filing).

Usage:
    py -m importers.import_washington        (re)import data/washington/ from data/washington/source/
"""

import csv
import json
import re
from collections import Counter, defaultdict

from business import DATA
from importers.common import (build, cached, days, declare_uses, instance, number, numbered, record, records_as,
                              specification)

DATASET_ID = "washington"
RECORDS = records_as("start", "days", 24)           # dated when the step began, its value the days to its end
SOURCE = DATA / DATASET_ID / "source"
CACHE = SOURCE / "extract.json"
YEARS = {str(y) for y in range(2019, 2025)}          # the award years kept, the projects file's
FIRMS = 2                                            # the fewest firms a project kept has
NAMED_FROM = 100                                     # a trade on this many projects kept has a component of its own
LATE = 1                                             # days an event may precede the one before it, read as the same day
csv.field_size_limit(10 ** 9)

# The building's systems, each with its components: (id, name, its step, the trades that identify it). The trades are
# the source's, folded by trade() and labelled(); a trade named here nowhere is Other works
SYSTEMS = [
    ("site", "Site", [
        ("survey", "Survey", "Survey", ["Surveyors"]),
        ("earthworks", "Earthworks", "Operate equipment", ["Power Equipment Operators"]),
        ("haulage", "Haulage", "Haul", ["Truck Drivers"]),
        ("sewer-water", "Underground sewer and water", "Lay sewer and water",
         ["Laborers - Underground Sewer & Water", "Power Equipment Operators- Underground Sewer & Water",
          "Inspection/Cleaning/Sealing Of Sewer & Water Systems By Remote Control"]),
        ("fence", "Fence", "Erect fence", ["Fence Erectors"]),
        ("landscape", "Landscape", "Landscape", ["Landscape Construction", "Landscape Maintenance"]),
        ("playground", "Playground", "Install playground", ["Playground & Park Equipment Installers"]),
        ("markings", "Road and parking markings", "Paint markings", ["Traffic Control Stripers"]),
        ("traffic", "Traffic control", "Control traffic", ["Flaggers"])]),
    ("structure", "Structure", [
        ("concrete-delivery", "Ready-mix concrete", "Deliver concrete", ["Truck Drivers - Ready Mix"]),
        ("concrete", "Concrete finish", "Place and finish concrete", ["Cement Masons"]),
        ("steel", "Steel", "Set steel", ["Ironworkers"]),
        ("masonry", "Masonry", "Lay masonry", ["Brick Mason", "Hod Carriers & Mason Tenders", "Stone Masons"]),
        ("metalwork", "Metalwork", "Fabricate metalwork", ["Metal Fabrication (In Shop)"])]),
    ("envelope", "Envelope", [
        ("roof", "Roof", "Install roofing", ["Roofers"]),
        ("glazing", "Glazing", "Install glazing", ["Glaziers", "Solar Controls For Windows"]),
        ("insulation", "Insulation", "Install insulation", ["Insulation Applicators"])]),
    ("interior", "Interior", [
        ("drywall", "Drywall", "Hang drywall", ["Drywall Applicator", "Drywall Applicators", "Lathers"]),
        ("drywall-finish", "Drywall finish", "Tape drywall", ["Drywall Tapers"]),
        ("ceiling", "Acoustical ceiling", "Install ceilings", ["Carpenters: acoustical"]),
        ("plaster", "Plaster", "Plaster", ["Plasterers"]),
        ("flooring", "Flooring", "Lay flooring", ["Soft Floor Layers", "Carpenters: floor"]),
        ("tile", "Tile", "Set tile",
         ["Tile Setters", "Tile Marble & Terrazzo Finishers", "Marble Setters", "Terrazzo Workers"]),
        ("paint", "Paint", "Paint", ["Painters"]),
        ("casework", "Casework", "Make casework", ["Cabinet Makers (In Shop)"]),
        ("signs", "Signs", "Install signs",
         ["Sign Makers & Installers (Non-Electrical)", "Sign Makers & Installers (Electrical)"])]),
    ("mechanical", "Mechanical", [
        ("plumbing", "Plumbing and piping", "Install plumbing and piping", ["Plumbers & Pipefitters"]),
        ("refrigeration", "Refrigeration", "Install refrigeration", ["Refrigeration & Air Conditioning Mechanics"]),
        ("heating", "Heating equipment", "Install heating equipment", ["Heating Equipment Mechanics"]),
        ("boiler", "Boiler", "Install boiler", ["Boilermakers"]),
        ("pipe-insulation", "Pipe and duct insulation", "Insulate pipes and ducts",
         ["Heat & Frost Insulators And Asbestos Workers"]),
        ("machinery", "Machinery", "Install machinery", ["Millwright"])]),
    ("electrical", "Electrical", [
        ("power", "Power and lighting", "Install power and lighting",
         ["Electricians - Inside", "Electricians", "Electrical Fixture Maintenance Workers"]),
        ("low-voltage", "Low voltage", "Install low voltage",
         ["Electronic Technicians", "Telecommunication Technicians"])]),
    (None, None, [                                   # sheet metal may be ductwork or the roof's, so it is in no system
        ("sheet-metal", "Sheet metal", "Install sheet metal", ["Sheet Metal Workers"]),
        ("sprinklers", "Fire sprinklers", "Install sprinklers", ["Sprinkler Fitters (Fire Protection)"]),
        ("elevator", "Elevator", "Install elevator", ["Elevator Constructors"]),
        ("abatement", "Asbestos abatement", "Remove asbestos", ["Asbestos Abatement Workers"])]),
    ("general", "General works", [
        ("carpentry", "Carpentry", "Carpentry", ["Carpenters"]),
        ("labouring", "Labouring", "Labouring", ["Laborers"]),
        ("cleaning", "Cleaning", "Clean", ["Building Service Employees", "Industrial Power Vacuum Cleaner"]),
        ("other", "Other works", "Other works", [])]),
]
COMPONENTS = [c for _, _, cs in SYSTEMS for c in cs]
COMPONENT_OF = {t: c[0] for c in COMPONENTS for t in c[3]}
SYSTEM_OF = {c[0]: s for s, _, cs in SYSTEMS for c in cs}
# The jobs, each a skillset and the steps it covers, components' work among them, crossing the systems
JOBS = [
    ("agency", "Agency", ["bid", "close"]),
    ("office", "Contractor's office", ["start", "affidavits"]),
    ("groundworker", "Groundworker", ["survey", "earthworks", "haulage", "sewer-water", "fence", "landscape",
                                      "playground", "markings", "traffic", "concrete-delivery"]),
    ("labourer", "Labourer", ["labouring", "concrete", "cleaning", "abatement"]),
    ("mason", "Mason", ["masonry"]),
    ("steelworker", "Steelworker", ["steel", "metalwork"]),
    ("roofer", "Roofer", ["roof"]),
    ("glazier", "Glazier", ["glazing"]),
    ("carpenter", "Carpenter", ["carpentry", "ceiling", "casework"]),
    ("insulator", "Insulator", ["insulation", "pipe-insulation"]),
    ("plumber", "Plumber", ["plumbing", "boiler", "sprinklers"]),
    ("heating-cooling", "Heating and cooling engineer", ["sheet-metal", "refrigeration", "heating"]),
    ("electrician", "Electrician", ["power", "low-voltage"]),
    ("millwright", "Millwright", ["machinery", "elevator"]),
    ("finisher", "Interior finisher", ["drywall", "drywall-finish", "plaster", "paint"]),
    ("floor-layer", "Floor and tile layer", ["flooring", "tile"]),
    ("other", "Other", ["signs", "other"]),
]
JOB_OF = {s: j for j, _, ss in JOBS for s in ss}
# The components only buildings have: a project planning one is a building, or two where it also plans a road's trades,
# or where the one is plumbing and it plans groundwork (25% of those have a civil work's name, a pump station's, say)
BUILDING = {"roof", "glazing", "insulation", "drywall", "drywall-finish", "ceiling", "plaster", "flooring", "tile",
            "casework", "plumbing", "sheet-metal", "refrigeration", "heating", "pipe-insulation", "sprinklers",
            "elevator"}
ROAD = {"markings", "traffic"}
GROUND = {"earthworks", "haulage", "sewer-water", "concrete-delivery"}
SHIP = {"Shipbuilding & Ship Repair", "Inland Boatmen"}      # a project planning these is a vessel's
NOTICE_OVER = 35_000                                 # dollars over which the notice of completion is required
PROJECT = [("agency category", "categorical"), ("contract type", "categorical"), ("contract amount", "numerical"),
           ("federally funded", "categorical"), ("apprentice utilization required", "categorical"),
           ("OMWBE utilization required", "categorical"),
           # from the prime's intent (2026-12-18): its contract paid by time and materials, the days from the award to
           # the start it expected, whether it expected subcontractors and apprentices, and the county of most of its
           # trades, the project's place
           ("time and materials", "categorical"), ("planned start days", "numerical"),
           ("subcontractors expected", "categorical"), ("apprentices expected", "categorical"),
           ("county", "categorical")]
# the prime's intent is filed after the award and, on 36% of the projects, after the work began (2026-12-18), so what it
# states informs Close alone, by when every intent is filed; its expected start is a plan to compare the start with,
# read by nothing (data/washington/RATIONALE.md)
INFORMED = {"time and materials": ["close"], "subcontractors expected": ["close"], "apprentices expected": ["close"],
            "contract amount": "after bid", "planned start days": ["start"]}
PLANNED = [("workers", "numerical"), ("subcontract amount", "numerical"), ("rates", "categorical")]
READ = ["project.agency category", "project.contract type", "project.contract amount",     # with each component's own
        "project.county"]
# The shares of the hours worked by women, minorities and veterans, and the share of the work by minority- and
# women-owned firms, as the project's final report gives them, recorded at Close (2026-12-18)
SHARES = {"female share": "final_female_hours", "minority share": "final_minority_hours",
          "veteran share": "final_veteran_hours"}


def rows(name):
    with open(SOURCE / name, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def trade(text):
    """A trade's name, its case, spacing and commas folded (CARPENTERS, Carpenters)."""
    return re.sub(r"\s+", " ", text.replace(",", "").strip()).title()


def labelled(name, classification):
    """The trade, a carpenter's told apart where the job classification names a component: ceilings or floors."""
    t = trade(name)
    if t in ("Carpenters", "Residential Carpenters"):
        kind = re.search(r"acoustical|floor", classification.lower())
        if kind:
            return f"{t}: {kind[0]}"
    return t


def component(t):
    """The component a trade identifies, the residential trades with the rest (the rates tell them apart)."""
    return COMPONENT_OF.get(t.removeprefix("Residential "), "other")


def contract(text):
    """A contract type's name without the date its rules changed, 7/1/2024: the same small works before and after."""
    return re.sub(r"\s+", " ", re.sub(r"\((prior to|on or after) [\d/]+\)", "", text)).strip()


def read():
    """The projects with two or more firms, of every kind, each with its firms' intents, affidavits and trades, and the
       counts of what was left out."""
    dropped = Counter()
    projects = {}
    for r in rows("projects.csv"):
        if r["award_date"][:4] in YEARS and r["date_work_completed"]:
            total = number(r["final_total_hours"])
            omwbe = number(r["final_omwbe_utilization"])
            projects[r["project_id"]] = {
                "bid": r["bid_due_date"][:10], "award": r["award_date"][:10], "notice": r["noc_file_date"][:10],
                "agency": r["awarding_agency_name"], "prime": r["prime_contractor_ubi"],
                "prime intent": r["prime_intent_id"],
                "apprentices": round((number(r["final_apprentice_hours"]) or 0) / total, 4) if total else None,
                "shares": {**{m: round((number(r[f]) or 0) / total, 4) for m, f in SHARES.items()},
                           "OMWBE share": round(omwbe / 100, 4) if omwbe is not None else None} if total else {},
                "values": {"agency category": r["agency_category_type"], "contract type": contract(r["contract_type"]),
                           "contract amount": number(r["contract_total_amt"]),
                           "federally funded": r["federaly_funded"],
                           "apprentice utilization required": r["apprentice_utilization"],
                           "OMWBE utilization required": r["omwbe_utilization_required"]}}
    affidavits = defaultdict(list)
    for r in rows("affidavits.csv"):
        if r["project_id"] in projects:
            affidavits[r["project_id"]].append({
                "id": r["id"], "ubi": r["ubi"], "intent": r["intent"], "start": r["workstartdate"][:10],
                "end": r["projectcompletiondate"][:10], "received": r["formreceiveddate"][:10],
                # its owner-operators did the work themselves, so it reports no hours
                "owner": r["owner_operatorsworked"] == "Yes" and r["allworksubcontracted"] != "Yes"})
    kept = [p for p, a in affidavits.items() if len({x["ubi"] for x in a}) >= FIRMS]
    dropped["projects with fewer firms reporting"] = len(projects) - len(kept)
    wanted = {a["intent"] for p in kept for a in affidavits[p]} | {projects[p]["prime intent"] for p in kept}
    intents = {}
    for r in rows("intents.csv"):
        if r["intent_id"] in wanted:
            intents[r["intent_id"]] = {"ubi": r["ubi"], "hirer": r["hiringcomapanyubi"],
                                       "received": r["application_received_date"][:10],
                                       "amount": number(r["cntrct_amt"]), "planned": [],
                                       "time and materials": r["time_matr_flg"], "expected": r["expected_start_dt"][:10],
                                       "subcontractors": r["anysubcontractor"], "apprentices": r["anyapprentices"],
                                       "counties": Counter()}
    for r in rows("intent-trades.csv"):
        if r["intent_id"] in intents:
            intents[r["intent_id"]]["planned"].append({
                "trade": labelled(r["trade_name"], r["job_classification_desc"]),
                "classification": r["job_classification_desc"], "workers": number(r["work_qty_num"])})
            intents[r["intent_id"]]["counties"][r["county_name"]] += 1
    ids = {a["id"] for p in kept for a in affidavits[p]}
    hours = defaultdict(Counter)                     # affidavit: {trade: hours}
    for r in rows("affidavit-trades.csv"):
        if r["id"] in ids:
            hours[r["id"]][labelled(r["trade"], r["job_classification"])] += number(r["number_of_hours_worked"]) or 0.0
    out = {}
    for p in kept:
        for a in affidavits[p]:
            a["trades"] = dict(hours.get(a["id"], {}))
        o = projects[p]
        i = intents.get(o["prime intent"])
        if i:                                        # what the prime's intent states (see PROJECT)
            yes = {"True": "Yes", "False": "No", "Yes": "Yes", "No": "No"}
            expected = days(o["award"], i["expected"]) if i["expected"] and o["award"] else None
            county = i["counties"].most_common(1)[0][0] if i["counties"] else None
            o["values"].update({"time and materials": yes.get(i["time and materials"]),
                                "planned start days": expected if expected is not None and expected >= 0 else None,
                                "subcontractors expected": yes.get(i["subcontractors"]),
                                "apprentices expected": yes.get(i["apprentices"]), "county": county})
        out[p] = {**o, "affidavits": affidavits[p],
                  "intents": {a["intent"]: intents[a["intent"]] for a in affidavits[p] if a["intent"] in intents}}
    return {"projects": out, "dropped": dropped}


def clean(values):
    return {k: v for k, v in values.items() if v not in (None, "")}


def is_building(planned):
    """Whether the components planned make the project a building."""
    found = planned & BUILDING
    n = len(found) - ({"drywall", "drywall-finish"} <= planned)                  # hung and taped, one component here
    return n >= (2 if planned & ROAD or found == {"plumbing"} and planned & GROUND else 1)


def components(o):
    """{component: its values}, planned on the intents: the workers planned, the amount of the subcontracts planning it
       (a subcontract planning several counts whole in each; the prime's, the whole project's, left out), and the
       rates, residential where any trade planned is."""
    found = {}
    for i in o["intents"].values():
        here = set()
        for x in i["planned"]:
            c = component(x["trade"])
            v = found.setdefault(c, {"workers": None, "subcontract amount": None, "rates": "Commercial"})
            if x["workers"]:
                v["workers"] = (v["workers"] or 0) + x["workers"]
            if x["trade"].startswith("Residential "):
                v["rates"] = "Residential"
            here.add(c)
        if i["ubi"] != o["prime"] and i["amount"]:
            for c in here:
                found[c]["subcontract amount"] = round((found[c]["subcontract amount"] or 0) + i["amount"], 2)
    return found


def arrivals(o):
    """What the project was expected to be, as its intents came in: [{from: a date, node, parent, values}], an entry each
       time an intent filed brings a component or changes what is planned for it, its values all planned by then; and
       the Notice of completion from the award, where the contract's amount requires it."""
    out, last = [], {}
    for d in sorted({i["received"] for i in o["intents"].values() if i["received"]}):
        filed = {k: i for k, i in o["intents"].items() if i["received"] and i["received"] <= d}
        for c, v in components({**o, "intents": filed}).items():
            if last.get(c) != v:
                last[c] = v
                out.append({"from": d, "node": c, "parent": SYSTEM_OF[c], "values": clean(v)})
    if (o["values"]["contract amount"] or 0) > NOTICE_OVER:
        out.append({"from": o["award"], "node": "notice", "parent": None, "values": {}})
    return sorted(out, key=lambda x: x["from"])


def derive():
    """Each building project: its records, each step's span once, and its selection. A project whose events run
       backwards by more than LATE days is left out, counted by the step that ran backwards."""
    data = cached(CACHE, sorted(SOURCE.glob("*.csv")), read)
    dropped, kept_notes = Counter(data["dropped"]), Counter()
    projects = {}
    for pid, o in data["projects"].items():
        planned = components(o)
        trades = {x["trade"] for i in o["intents"].values() for x in i["planned"]}
        if is_building(set(planned)) and not trades & SHIP:
            projects[pid] = (o, planned)
        else:
            dropped["projects not buildings"] += 1
    unnamed = Counter(t for o, _ in projects.values() for t in {
        x["trade"].removeprefix("Residential ") for i in o["intents"].values() for x in i["planned"]
        if component(x["trade"]) == "other"})
    if any(n >= NAMED_FROM for n in unnamed.values()):
        raise ValueError(f"trades with no component: {[x for x in unnamed.most_common() if x[1] >= NAMED_FROM]}")
    firms = numbered(sorted({a["ubi"] for o, _ in projects.values() for a in o["affidavits"]}), "f")
    agencies = numbered(sorted({o["agency"] for o, _ in projects.values()}), "a")

    trace, selections = [], {}
    for pid, (o, planned) in projects.items():
        p, recs, back = f"p{pid}", [], set()

        def step(s, start, end, agents):
            d = days(start, end)
            if d < -LATE:
                back.add(s)
            recs.append(record(p, s, start, "days", max(d, 0), agents))

        agency = [agencies[o["agency"]]]
        prime = [firms[o["prime"]]] if o["prime"] in firms else None
        seen, dated = set(), []
        for a in o["affidavits"]:
            if not (a["start"] and a["end"]):        # none of these names a trade
                kept_notes["affidavits undated"] += 1
                continue
            key = (a["ubi"], a["start"], a["end"], tuple(sorted(a["trades"].items())))
            if a["trades"] and key in seen:          # the same firm, days and hours: one report filed twice
                kept_notes["affidavits repeated, read once"] += 1
                continue
            seen.add(key)
            dated.append(a)
        work, filing = defaultdict(list), defaultdict(list)     # component: [(start, end, firm, hours)], [days to file]
        for a in dated:
            by = Counter()
            for t, h in a["trades"].items():
                by[component(t)] += h
            if not a["trades"] and a["owner"]:       # owner-operators' own work, its hours unreported: what they planned
                by = {component(x["trade"]): None for x in o["intents"].get(a["intent"], {}).get("planned", [])}
            for c, h in by.items():
                work[c].append((a["start"], a["end"], firms[a["ubi"]], h))
                if a["received"] and days(a["end"], a["received"]) >= 0:
                    filing[c].append(days(a["end"], a["received"]))
            kept_notes["affidavits naming no trade, with no work to date"] += not by
        if not work:
            dropped["projects with no work reported"] += 1
            continue
        if not set(work) & BUILDING:
            dropped["projects whose building work was never reported"] += 1
            continue
        step("bid", o["bid"], o["award"], agency)
        step("start", o["award"], min(a["start"] for a in dated), prime)
        for c, xs in work.items():                   # one span over the firms doing it, their hours added
            who, began = sorted({f for _, _, f, _ in xs}), min(b for b, *_ in xs)
            step(c, began, max(e for _, e, _, _ in xs), who)
            if all(h is not None for *_, h in xs):   # left out where an owner-operator's are missing from them
                recs.append(record(p, c, began, "labour hours", round(sum(h for *_, h in xs), 2), who))
            if filing[c]:                            # the slowest of its firms, as the last affidavit holds up the closing
                recs.append(record(p, c, began, "days to affidavit", max(filing[c]), who))
        last = max(a["end"] for a in dated)
        filed = max(dated, key=lambda a: a["received"])
        if filed["received"]:
            step("affidavits", last, filed["received"], [firms[filed["ubi"]]])
        # the Notice of completion where the law requires it, from the award alone: a notice filed on a smaller
        # contract is known only at the end, so does not bring the node (2026-12-18)
        closes = (o["values"]["contract amount"] or 0) > NOTICE_OVER
        ready = filed["received"] or last            # when the agency has all the affidavits
        if closes and not o["notice"]:
            kept_notes["close untimed, no notice of completion"] += 1
        elif closes and days(ready, o["notice"]) < -LATE:
            kept_notes["close untimed, its notice before the last affidavit"] += 1
        elif closes:
            step("close", ready, o["notice"], agency)
            if o["values"]["apprentice utilization required"] == "true" and o["apprentices"] is not None:
                recs.append(record(p, "close", ready, "apprentice share", o["apprentices"], prime))
            recs += [record(p, "close", ready, m, v, prime) for m, v in o.get("shares", {}).items() if v is not None]
        for s in back:
            dropped[f"projects with {s} running backwards"] += 1
        if back:
            continue
        every = {c: planned.get(c, {}) for c in work}         # what was built: the rest planned is left out
        kept_notes["components"] += len(every)
        kept_notes["components reported, not planned"] += len(set(every) - set(planned))
        kept_notes["components planned, never reported, left out"] += len(set(planned) - set(every))
        kept_notes["components with no hours, an owner-operator's"] += sum(
            any(h is None for *_, h in xs) for xs in work.values())
        kept_notes["projects with a close"] += closes
        kept_notes["projects with a record at every step"] += bool(
            filed["received"] and (not closes or any(r["step"] == "close" for r in recs)))
        children = [instance(p, "notice")] if closes else []
        for s, _, cs in SYSTEMS:
            here = [instance(p, c[0], clean(every[c[0]])) for c in cs if c[0] in every]
            children += [instance(p, s, children=here)] if s and here else here
        trace += recs
        selections[p] = instance(p, "project", clean(o["values"]), children)
    print(f"{len(selections)} projects, {len(trace)} records; left out: {dict(dropped)}; kept: {dict(kept_notes)}")

    (SOURCE / "arrivals.json").write_text(json.dumps({p: arrivals(projects[p[1:]][0]) for p in selections}),
                                          encoding="utf-8")

    law = lambda a, u, v, source=None: {"product": a, "src": u, "tgt": v, "basis": "reasoned",
                                        **({"source": source} if source else {})}
    steps = [c[0] for c in COMPONENTS]
    process = {
        "jobs": [{"id": j, "name": name} for j, name, _ in JOBS],
        "steps": [{"id": s, "name": name, "job": JOB_OF[s]} for s, name in [
            ("bid", "Bid"), ("start", "Start work"), *[(c[0], c[2]) for c in COMPONENTS],
            ("affidavits", "Collect affidavits"), ("close", "Close")]],
        "arcs": [law("Advertised project", None, "bid"), law("Awarded contract", "bid", "start"),
                 *[law("Opened site", "start", c) for c in steps],
                 *[law("Work done", c, "affidavits", "RCW 39.12.040") for c in steps],
                 law("Affidavits of wages paid", "affidavits", "close"),
                 law("Affidavits of wages paid", "affidavits", None),        # where no notice is required
                 law("Notice of completion", "close", None, "RCW 60.28.051")],
        "metrics": [{"name": "days", "kind": "numerical"},
                    {"name": "labour hours", "kind": "numerical", "steps": steps},
                    {"name": "days to affidavit", "kind": "numerical", "steps": steps},
                    {"name": "apprentice share", "kind": "numerical", "steps": ["close"]},
                    *[{"name": m, "kind": "numerical", "steps": ["close"]} for m in [*SHARES, "OMWBE share"]]]}
    kinds = lambda ds: [{"name": n, "kind": k} for n, k in ds]
    after_bid = [s["id"] for s in process["steps"] if s["id"] != "bid"]      # the amount is settled by the award
    steps_of = lambda n: after_bid if INFORMED.get(n) == "after bid" else INFORMED.get(n)
    project = [{**d, **({"steps": steps_of(d["name"])} if d["name"] in INFORMED else {})} for d in kinds(PROJECT)]
    tree = [("notice", "Notice of completion", ["close"], [], [])]
    for s, name, cs in SYSTEMS:
        # what is planned for a component informs its own work: read at every step, a past project would serve only
        # where it had the very same components
        nodes = [(c[0], c[1], [c[0]], [{**d, "steps": [c[0]]} for d in kinds(PLANNED)], []) for c in cs]
        tree += [(s, name, [], [], nodes)] if s else nodes
    build(DATASET_ID, process,
          specification(("project", "Building", ["bid", "start", "affidavits"], project, tree)),
          selections, trace, lambda a: f"Firm {a[1:]}" if a[0] == "f" else f"Agency {a[1:]}", records=RECORDS)
    for metric in ("labour hours", "days"):
        declare_uses(DATASET_ID, metric, READ + [f"{c}.{d}" for c in steps for d, _ in PLANNED])


if __name__ == "__main__":
    derive()
