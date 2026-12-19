"""Imports the New York tree work dataset: reads NYC Parks' forestry records (ForMS 2.0), as published (importers.fetch_cities
nyc-trees), and writes the model's JSON files.

Each closed work order made from 2017 to 2019 is a project (data/nyc-trees/RATIONALE.md): the request it came from, if
any, the inspection, the work (the crews' tasks, the contractors' line items, or the order alone), its closing, and the
inspections nobody requested that follow it on the same planting space until the next order there. The orders name no
planting space; each is placed through its inspection. A tenth of the planting spaces is kept (SAMPLE), by a hash of
the space's id, so a space keeps all its orders and inspections; a block's size is counted over every order.

Usage:
    py -m importers.import_nyc_trees        (re)import data/nyc-trees/ from data/nyc-trees/source/
"""

import csv
import re
import zlib
from collections import Counter, defaultdict
from datetime import datetime

from business import DATA
from importers.common import build, cached, instance, number, numbered, record, records_as, specification

DATASET_ID = "nyc-trees"
RECORDS = records_as("start", "days", 24)           # dated when the step began, its value the days to its end
SOURCE = DATA / DATASET_ID / "source"
CACHE = SOURCE / "extract.json"
YEARS = ("2017", "2018", "2019")                     # orders made in these years, where the crews' hours are recorded
SAMPLE = 10                                          # one planting space in SAMPLE kept
FILLED = 0.1                                         # the share of a work node's instances a descriptor must be given on
WITHIN = 3 * 365                                     # days after the work a later inspection's findings are its outcome
LATE = 1.0                                         # days an event may precede the one before it, read as the same time
csv.field_size_limit(10 ** 9)

# The jobs are skillsets: a city crew or a contractor is an agent with whichever it covers (2026-12-17; before, a job
# for the crews and one for the contractors, the same work on two steps)
JOBS = {"PU": "Public", "FO": "Forester", "CP": "Climber and pruner", "GW": "Ground worker", "HS": "Hardscaper",
        "GA": "Gardener", "OF": "Forestry office"}
STEPS = [("request", "Request", "PU"), ("inspect", "Inspect", "FO"),
         ("prune", "Prune", "CP"), ("remove", "Remove tree", "CP"), ("stump", "Remove stump", "GW"),
         ("clear", "Clear up", "GW"), ("other", "Other work", "GW"), ("bed", "Prepare tree bed", "HS"),
         ("sidewalk", "Repair sidewalk", "HS"), ("guard", "Fit guard", "HS"), ("plant", "Plant tree", "GA"),
         ("treat", "Treat", "GA"), ("close", "Close order", "OF"), ("reinspect", "Inspect again", "FO")]
WORK = [s for s, _, j in STEPS if j not in ("PU", "FO", "OF")]
# What each kind of work is, as a node of the order
WORK_NODE = {"prune": "Pruning", "remove": "Tree removal", "stump": "Stump removal", "clear": "Clear-up",
             "other": "Other work", "bed": "Tree bed", "sidewalk": "Sidewalk repair", "guard": "Guard",
             "plant": "Planting", "treat": "Treatment"}
ARCS = [("Reported tree", None, "request"), ("Service request", "request", "inspect"),
        ("Tree due for inspection", None, "inspect"),
        *[("Work order", "inspect", s) for s in WORK], ("Work order", "inspect", "close"),
        ("Felled wood", "remove", "clear"), ("Cut limbs", "prune", "clear"),
        ("Cleared site", "remove", "bed"), ("Cleared site", "remove", "plant"),
        ("Cleared site", "stump", "bed"), ("Cleared site", "stump", "plant"),
        ("Prepared tree bed", "bed", "plant"), ("Planted tree", "plant", "guard"),
        *[("Work done", s, "close") for s in WORK],
        ("Closed order", "close", "reinspect"), ("Closed order", "close", None),
        ("Inspection findings", "reinspect", None)]

# A crew task's step by its type, the first that fits; one that fits none is other work. "No Access; Must Return" is a
# return visit, not work, and makes no record
CREW = [("clear", r"^Pick-up|Unblock|Remove Other Object"), ("stump", r"Stump"),
        ("remove", r"^Remove Tree|^Utility Removal"),
        ("prune", r"^Prune|Hanging Limb|Utility Topping|Crown Reduction"), ("treat", r"Treat|^Water"),
        ("plant", r"Plant|Transplant")]
# A contract order with no line items, its step by the order's type, the first that fits; other work where none does
ORDER = [("treat", r"Pest|Disease"), ("stump", r"Stump"), ("sidewalk", r"Sidewalk"),
         ("remove", r"Removal|Tree Down"), ("prune", r"Prun|Canopy|Traffic"),
         ("clear", r"Limb|Debris|Wood"), ("plant", r"Plant")]
RETURN = "No Access; Must Return"
# A contract line item's step by its description, the first that fits; the materials laid at planting (mulch,
# topsoil) are the planting's
ITEM = [("guard", r"GUARD|GRATE"), ("stump", r"STUMP"), ("remove", r"TREE REMOVAL"),
        ("plant", r"PLANT|MULCH|TOPSOIL|WATERING"), ("bed", r"PREPAR|EXCAVAT|SAW CUT|PAVEMENT|CONCRETE|CURB|BED")]
# The steps whose work is a crew's task, and those whose work is a contract's line item: each kind of work's node
# carries the descriptors its records hold
TASKED = {s for s, _ in CREW} | {"other"}
ITEMED = {s for s, _ in ITEM} | {"other"}
# Each metric at the steps that record it (2026-12-18; before, every step, so no project had a value for labour hours,
# cost or the outcomes): days at every step, the crews' hours at their tasks' steps, cost at the line items', the
# outcomes at the work steps
METRICS = [{"name": "days", "kind": "numerical"},
           {"name": "labour hours", "kind": "numerical", "steps": sorted(TASKED)},
           {"name": "travel hours", "kind": "numerical", "steps": sorted(TASKED)},
           {"name": "cost", "kind": "numerical", "steps": sorted(ITEMED)},
           # the later inspection's finding at the last timed work step, read against the crew or contract that did
           # the work (2026-12-18; before, at Close order, the office's)
           {"name": "defect found", "kind": "numerical", "steps": WORK},
           # the crews' outcomes at their own steps (2026-12-18; before, at Close order, the office's): the planted tree
           # lost at Plant, and wood left on the site at the last step cutting or clearing it, 1 or 0
           {"name": "tree lost", "kind": "numerical", "steps": ["plant"]},
           {"name": "wood left", "kind": "numerical", "steps": ["prune", "remove", "stump", "clear"]}]
WOODY = {"prune", "remove", "stump", "clear"}
LEFT = {"Unprocessed Wood", "< 4 in diam, <4 ft length", "< 12 in diam, <4 ft length", "> 12 in diam, <4 ft length"}
STAFF = {"staffcpcc": "climbers and pruners in charge", "staffcp": "climbers and pruners",
         "staffapsw": "park service workers", "staffcpw": "city park workers", "staffforester": "foresters",
         "staffgardener": "gardeners"}

SPEC_NODES = {                                       # id: (name, steps, [(descriptor, kind[, steps it informs])])
    "space": ("Planting space", [], [("site", "categorical"), ("borough", "categorical"),
                                     ("community board", "categorical"), ("overhead utilities", "categorical")]),
    # the tree's age, years from its planting to the inspection (2026-12-18). Its diameter, condition and structure the
    # inspection's alone: the census holds the tree as it is now, perhaps after the work, so only its genus is read
    # from it, and not its stump's diameter, undated (2026-12-18)
    "tree": ("Tree", [], [("genus", "categorical"), ("diameter", "numerical"), ("condition", "categorical"),
                          ("structure", "categorical"), ("age", "numerical")]),
    # with the complaint and its detail, as the caller gave them (2026-12-18)
    "request": ("Request", ["request"], [("category", "categorical"), ("type", "categorical"),
                                         ("priority", "categorical"), ("source", "categorical"),
                                         ("complaint", "categorical"), ("detail", "categorical")]),
    "inspection": ("Inspection", ["inspect"], [("type", "categorical")]),
    "defect": ("Defect", [], [("defect", "categorical"), ("location", "categorical"), ("failure", "numerical"),
                              ("impact", "numerical"), ("consequence", "numerical"), ("risk rating", "numerical")]),
    "order": ("Work order", ["close"], [("category", "categorical"), ("type", "categorical"),
                                        ("priority", "categorical"), ("wire conflict", "categorical"),
                                        ("equipment", "categorical"), ("funding", "categorical"),
                                        ("block size", "numerical"), ("contract", "categorical"),
                                        ("contract kind", "categorical")]),
    # the work of each kind on the order: a crew task (staff by grade), a contract line item (quantity and unit), or
    # a contract order with neither
    **{f"work-{s}": (WORK_NODE[s], [s], [(n, "numerical") for n in STAFF.values() if s in TASKED]
                     + [(n, k) for n, k in (("quantity", "numerical"), ("unit", "categorical"),
                                            ("method", "categorical")) if s in ITEMED])
       for s in WORK},
    "reinspection": ("Later inspection", ["reinspect"], [("type", "categorical")]),
    "later-defect": ("Defect found", [], [("defect", "categorical"), ("location", "categorical"),
                                          ("failure", "numerical"), ("impact", "numerical"),
                                          ("consequence", "numerical"), ("risk rating", "numerical")]),
}
TREE = ("space", [("tree", []), ("request", []), ("inspection", [("defect", [])]),
                  ("order", [(n, []) for n in SPEC_NODES if n.startswith("work-")]),
                  ("reinspection", [("later-defect", [])])])


def rows(name, fields):
    """The file's rows, each the fields given, in order."""
    with open(SOURCE / name, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        head = next(reader)
        at = [head.index(x) for x in fields]
        for r in reader:
            yield [r[k] for k in at]


def sampled(space):
    return bool(space) and zlib.crc32(space.encode()) % SAMPLE == 0


def method(what):
    """A line item's method, its description less sizes and other numbers and the words that only spell them out
       ("PREPARING LAWN TREE BEDS WITH AMENDED EXISTING SOIL"; 2026-12-18), so like items read alike."""
    text = re.split(r"\d", what)[0]                  # the sizes and all after them
    text = re.sub(r"\([^)]*\)?", " ", text)          # bracketed letters, (R)
    text = re.sub(r"\s+", " ", text).strip(" -,.\"'–")
    while (t := re.sub(r"\s*\b(OF|OVER|UP TO|AND|OR|INCLUDING|-)$", "", text).strip(" -,")) != text:
        text = t
    return text.replace("STREE ", "STREET ")[:60]


def first(patterns, text, default):
    return next((k for k, p in patterns if re.search(p, text)), default)


def read():
    """The orders kept, each with all it is joined to, and the counts of what was left out."""
    dropped = Counter()
    ins = {}                                         # inspection id: (space, date, request, type, tree, dbh, cond, struct)
    unrequested = defaultdict(list)                  # space: [(date, inspection id, type)]
    dead = defaultdict(list)                         # space: [dates an inspection found its tree dead]
    for g, space, when, req, ty, tree, dbh, cond, struct in rows("inspections.csv", [
            "globalid", "plantingspaceglobalid", "inspectiondate", "servicerequestglobalid", "inspectiontype",
            "treepointglobalid", "treepointdbh", "inspectiontpcondition", "inspectiontpstructure"]):
        if sampled(space) and when:
            ins[g] = (space, when, req, ty, tree, dbh, cond, struct)
            if not req:
                unrequested[space].append((when, g, ty))
            if cond == "Dead":
                dead[space].append(when)
    every_root = set()                               # the inspections an order was made from, any year or status
    block = Counter()                                # (contract, closing day, street): orders, over every order
    by_space = defaultdict(list)                     # space: [(made, order id)], every order on a sampled space
    removed = defaultdict(list)                      # space: [dates a removal order was made]
    orders = {}
    for (oid, g, i, made, closed, status, cat, ty, pri, wire, equip, entity, contract, crew, street, finish, borough,
         board, wood) in rows(
            "work-orders.csv", ["objectid", "globalid", "inspectionglobalid", "createddate", "closeddate", "wostatus",
                                "wocategory", "wotype", "wopriority", "wowireconflict", "woequipment", "woentity",
                                "wocontract", "crewglobalid", "streetname", "actualfinishdate", "boroughcode",
                                "communityboard", "wowoodremains"]):
        if cat == "Block Pruning" and status == "Closed":
            block[(contract, closed[:10], street)] += 1
        if i not in ins:
            continue
        by_space[ins[i][0]].append((made, oid))
        every_root.add(i)
        if re.search(r"Removal|Tree Down", ty) and made:
            removed[ins[i][0]].append(made)
        if status != "Closed" or made[:4] not in YEARS or not closed:
            continue
        orders[oid] = {"id": g, "inspection": i, "made": made, "closed": closed, "crew": crew, "contract": contract,
                       "finish": finish, "wood": wood,
                       "where": {"borough": borough, "community board": board.split(".")[0]},
                       "block": (contract, closed[:10], street) if cat == "Block Pruning" else None,
                       "values": {"category": cat, "type": ty, "priority": pri, "wire conflict": wire,
                                  "equipment": equip, "funding": entity}}
    for o in orders.values():
        if o["block"]:
            o["values"]["block size"] = block[o["block"]]
    for space in by_space:
        by_space[space].sort()
    for o in orders.values():                        # the later inspections: nobody's request, none an order's root
        space = ins[o["inspection"]][0]
        following = [m for m, _ in by_space[space] if m > o["closed"]]
        until = following[0] if following else "9999"
        o["later"] = [(w, g, ty) for w, g, ty in sorted(unrequested[space])
                      if o["closed"] < w < until and g not in every_root]
        # the tree lost: found dead by an inspection, or a removal ordered, within WITHIN days of the closing
        # (2026-12-18; read for planting, the planted tree's survival)
        o["lost"] = [w for w in dead[space] + removed[space] if 0 < days(o["closed"], w) <= WITHIN]
    wanted = {o["inspection"] for o in orders.values()} | {g for o in orders.values() for _, g, _ in o["later"]}
    requests = {}
    need = {ins[o["inspection"]][2] for o in orders.values()} - {""}
    for g, made, cat, ty, pri, src, complaint, detail in rows("service-requests.csv", [
            "globalid", "createddate", "srcategory", "srtype", "srpriority", "srsource", "complainttype", "descriptor1"]):
        if g in need:
            requests[g] = {"made": made, "values": {"category": cat, "type": ty, "priority": pri, "source": src,
                                                    "complaint": complaint, "detail": detail}}
    defects = defaultdict(list)
    for i, d, where, fail, impact, cons, rating in rows("risk-assessments.csv", [
            "inspectionglobalid", "radefect", "radefectlocation", "failure", "impacttarget", "consequence",
            "riskrating"]):
        if i in wanted and d and d != "No Visible Defect":
            defects[i].append({"defect": d, "location": where, "failure": number(fail), "impact": number(impact),
                               "consequence": number(cons), "risk rating": number(rating)})
    by_id = {o["id"]: oid for oid, o in orders.items()}
    tasks = defaultdict(list)
    for (w, ty, done, crew, labour, travel, *staff) in rows("tasks.csv", [
            "workorderglobalid", "tasktype", "completeddate", "crewglobalid", "labortime", "traveltime", *STAFF]):
        if w in by_id and done:
            tasks[by_id[w]].append({"type": ty, "done": done, "crew": crew, "labour": number(labour),
                                    "travel": number(travel), "staff": [number(x) for x in staff]})
    items = defaultdict(list)
    for w, what, unit, qty, cost, when in rows("contract-work.csv", ["work_order_id", "line_item_description",
                                                                    "unit_of_measure", "units_used", "total_cost",
                                                                    "transaction_date"]):
        if w in orders and when[:2] in ("19", "20"):
            items[w].append({"what": what.upper(), "unit": unit, "quantity": number(qty), "cost": number(cost),
                             "when": when})
    trees_wanted = {ins[o["inspection"]][4] for o in orders.values()} - {""}
    trees = {}
    for g, genus, planted in rows("trees.csv", ["globalid", "genusspecies", "planteddate"]):
        if g in trees_wanted:
            trees[g] = {"genus": genus.split(" ")[0], "planted": planted[:10]}
    spaces_wanted = {ins[o["inspection"]][0] for o in orders.values()}
    spaces = {}
    for g, site, borough, board, utilities in rows("planting-spaces.csv", [
            "globalid", "pssite", "boroughcode", "communityboard", "overheadutilities"]):
        if g in spaces_wanted:
            spaces[g] = {"site": site, "borough": borough, "community board": board.split(".")[0],
                         "overhead utilities": utilities}
    out = {}
    for oid, o in orders.items():
        i = ins[o["inspection"]]
        req = requests.get(i[2])
        tree = dict(trees.get(i[4], {}))
        tree = {**tree, **{k: v for k, v in (("diameter", number(i[5])), ("condition", i[6]), ("structure", i[7]))
                           if v not in (None, "")}}
        planted = tree.pop("planted", "")              # its age at the inspection, where planted before it
        if planted and planted < i[1][:10]:
            tree["age"] = round(days(planted, i[1][:10]) / 365.25, 1)
        out[oid] = {**o, "inspected": i[1], "inspection type": i[3], "request": req, "tree": tree,
                    "space": {**clean(o["where"]), **clean(spaces.get(i[0], {}))},     # the order's where the space's
                    "defects": defects.get(o["inspection"], []),                     # are blank
                    "tasks": sorted(tasks.get(oid, []), key=lambda t: t["done"]),
                    "items": sorted(items.get(oid, []), key=lambda t: t["when"]),
                    "later": [(w, ty, defects.get(g, [])) for w, g, ty in o["later"]]}
    return {"orders": out, "dropped": dropped}


def when(text):
    return datetime.fromisoformat(text[:19])


def days(a, b):
    return (when(b) - when(a)).total_seconds() / 86400


def clean(values):
    return {k: v for k, v in values.items() if v not in (None, "")}


def derive():
    """Each kept order a project: its records in the order its events took, each step from the event before it; an
       order whose events run backwards by more than LATE days is left out, counted."""
    data = cached(CACHE, sorted(SOURCE.glob("*.csv")), read)
    dropped = Counter(data["dropped"])
    crews = numbered(sorted({t["crew"] for o in data["orders"].values() for t in o["tasks"] if t["crew"]}), "k")
    trace, selections = [], {}
    for oid, o in data["orders"].items():
        p, recs, back = f"o{oid}", [], False

        def step(s, start, end, agents=None, **extra):
            nonlocal back
            d = days(start, end)
            back |= d < -LATE
            recs.append(record(p, s, start[:19], "days", round(max(d, 0.0), 3), agents))
            for m, v in extra.items():
                if v is not None:
                    recs.append(record(p, s, start[:19], m.replace("_", " "), v, agents))

        parts = []
        if o["request"]:
            r = o["request"]
            step("request", r["made"], r["made"])
            step("inspect", r["made"], o["inspected"])
            parts.append(instance(p, "request", clean(r["values"])))
        else:
            step("inspect", o["inspected"], o["inspected"])
        parts.append(instance(p, "inspection", {"type": o["inspection type"]},
                              [instance(p, "defect", clean(d), key=f"defect-{k}") for k, d in enumerate(o["defects"])]))
        if o["tree"]:
            parts.append(instance(p, "tree", clean(o["tree"])))
        work, last, holder, untimed = [], o["made"], None, None
        for k, t in enumerate(o["tasks"]):
            if t["type"] == RETURN:
                dropped["return visits, no record"] += 1
                continue
            s = first(CREW, t["type"], "other")
            step(s, last, t["done"], [crews[t["crew"]]] if t["crew"] else None,
                 labour_hours=t["labour"], travel_hours=t["travel"])
            work.append(instance(p, f"work-{s}", clean(dict(zip(STAFF.values(), t["staff"]))), key=f"task-{k}"))
            last = max(last, t["done"])
        contract = [o["contract"]] if o["contract"] else None
        for k, it in enumerate(o["items"]):
            s = first(ITEM, it["what"], "other")
            step(s, last, it["when"], contract, cost=it["cost"])
            work.append(instance(p, f"work-{s}", clean({"quantity": it["quantity"], "unit": it["unit"],
                                                        "method": method(it["what"])}),
                                 key=f"item-{k}"))
            last = max(last, it["when"])
        if not work and o["values"]["funding"] not in ("In-House", "Horticulture", "CPTP"):
            # a contract order with neither tasks nor items: its work timed only where the order gives its actual
            # finish, else present and untimed, its days to the closing the office's (2026-12-17; before, the order's
            # making to its closing, two thirds of it the office's lag)
            s = first(ORDER, o["values"]["type"], "other")
            if o["finish"] and o["made"] <= o["finish"] <= o["closed"]:
                step(s, o["made"], o["finish"], contract)
                work.append(instance(p, f"work-{s}", key="work"))
                last = o["finish"]
            else:                                    # present, its step untimed: its time is in the order's, Close
                dropped["contract work untimed, no actual finish"] += 1     # order's, whose agent the contract is,
                work.append(instance(p, f"work-{s}", key="work"))         # its days mostly the contractor's
                holder, untimed = contract, s                              # (2026-12-17)
        step("close", last, o["closed"], holder)
        timed = [r for r in recs if r["metric"] == "days"]
        # the outcome, for SNN: whether an inspection nobody requested within WITHIN days of the closing found a
        # defect, 1 or 0, at the last timed work step, or where the contract's work is untimed at its step, dated at
        # the closing, the contract its agent; no record where none came then, or the order has no work (2026-12-17;
        # at the work step 2026-12-18)
        soon = [found for w, _, found in o["later"] if days(o["closed"], w) <= WITHIN]
        done = [r for r in timed if r["step"] in WORK]
        if soon and done:
            r = done[-1]
            recs.append(record(p, r["step"], r["time"], "defect found", int(any(soon)), r["agents"]))
        elif soon and untimed:
            recs.append(record(p, untimed, o["closed"][:19], "defect found", int(any(soon)), contract))
        plant = [r for r in timed if r["step"] == "plant"]
        if plant:                                    # a planted tree lost within WITHIN days (2026-12-18)
            r = plant[-1]
            recs.append(record(p, "plant", r["time"], "tree lost", int(bool(o["lost"])), r["agents"]))
        woody = [r for r in timed if r["step"] in WOODY]
        if o["wood"] and woody:
            r = woody[-1]
            recs.append(record(p, r["step"], r["time"], "wood left", int(o["wood"] in LEFT), r["agents"]))
        # the contract the order went to, by its number, and its kind, the number's letters (BP block pruning): where
        # the work is untimed and so names no agent, the contractor known from the order (2026-12-17)
        kind = re.match(r"[A-Za-z]+", o["contract"] or "")
        parts.append(instance(p, "order", clean({**o["values"], "contract": o["contract"],
                                                 "contract kind": kind[0].upper() if kind else None}), work))
        before = o["closed"]
        for k, (w, ty, found) in enumerate(o["later"]):
            step("reinspect", before, w)
            parts.append(instance(p, "reinspection", {"type": ty},
                                  [instance(p, "later-defect", clean(d), key=f"later-{k}-{j}")
                                   for j, d in enumerate(found)], key=f"reinspection-{k}"))
            before = w
        if back:
            dropped["events out of order"] += 1
            continue
        trace += recs
        selections[p] = instance(p, "space", clean(o["space"]), parts)
    print(f"{len(selections)} orders, {len(trace)} records; left out: {dict(dropped)}")

    # a work node's descriptors, those its instances' records give on FILLED of them or more (2026-12-17; before, by
    # the kinds of record a step may take, so planting carried staff counts no record gives)
    held, seen = Counter(), Counter()

    def tally(x):                                    # over the timed work only: an untimed order's work holds nothing
        if not x["id"].endswith("-work"):
            seen[x["node"]] += 1
            held.update((x["node"], k) for k in x["values"])
        for c in x["children"]:
            tally(c)
    for x in selections.values():
        tally(x)
    kept = {node: [x for x in d if not node.startswith("work-") or held[(node, x[0])] >= FILLED * seen[node]]
            for node, (_, _, d) in SPEC_NODES.items()}

    def strip(x):                                    # the values of descriptors dropped, dropped from the instances
        names = {n for n, *_ in kept[x["node"]]}
        x["values"] = {k: v for k, v in x["values"].items() if k in names}
        for c in x["children"]:
            strip(c)
    for x in selections.values():
        strip(x)

    def spec(node, children):
        name, steps, _ = SPEC_NODES[node]
        descriptors = kept[node]
        return (node, name, steps, [{"name": n, "kind": k, **({"steps": s[0]} if s else {})}
                                    for n, k, *s in descriptors],
                [spec(c, cc) for c, cc in children])
    build(DATASET_ID,
          {"jobs": [{"id": j, "name": n} for j, n in JOBS.items()],
           "steps": [{"id": s, "name": n, "job": j} for s, n, j in STEPS],
           "arcs": [{"product": a, "src": u, "tgt": v, "basis": "reasoned", "source": "RATIONALE.md"}
                    for a, u, v in ARCS],
           "metrics": METRICS},
          specification(spec(*TREE)), selections, trace,
          lambda a: f"Crew {a[1:]}" if a[0] == "k" and a[1:].isdigit() else f"Contract {a}", records=RECORDS)


if __name__ == "__main__":
    derive()
