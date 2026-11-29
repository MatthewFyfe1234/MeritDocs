"""Imports the machine shop's production reports (Levy 2014, 4TU.ResearchData): an ERP export of the operations
reported on 225 work orders for standard parts, January to March 2012, and writes the model's JSON files.

Each work order is a project: a batch of one part (a cable head, a ballnut, a spur gear), its quantity given. Each
operation reported is grouped into a step by STEP_OF (turning and milling with its setups and rework, its quality
check, laser marking, lapping, round grinding and so on), the step's records one per report: its hours from start to
completion, setup (S), production (D) and breakdown (B) reports alike, all time the operation held the order, and the
parts it rejected. Each report names the worker, as the agent, and the machine, as the tool, where the resource is a
machine; a manual station or the quality check names none (an empty list).

The steps follow ORDER, the routing most orders take (machining before its check before heat treatment before the
finishing, marking, flat grinding and lapping, before round grinding, before final inspection and packing), each in
the job of the worker who does it, the inspectors and the finishers each holding several; an order reaching a step
out of that order keeps the step, the process ordering it as the routing does. A part made in fewer than RARE orders is grouped as "other part",
too few to forecast from on its own.

Usage:
    py -m importers.import_levy         (re)import data/levy/ from data/levy/source/
"""

import csv
from collections import Counter

from business import DATA
from importers.common import (build, hours, instance, job_chain, process_from_moves, record, records_as, same_job, slug,
                              specification)

DATASET_ID = "levy"
RECORDS = records_as("start", "hours", 1)              # each report dated at its start, its hours its own span
SOURCE = DATA / DATASET_ID / "source" / "data" / "Production_Data.csv"
RARE = 3

METRICS = [{"name": "hours", "kind": "numerical"},       # the reports' time from start to completion, summed
           {"name": "rejected", "kind": "numerical"}]    # parts rejected

# (step, name, job, job name), in the routing's order. A job is what one worker does for an order: the inspectors
# check the machining and make the final inspection (the same worker in 95% of orders with both), and the finishers
# mark, flat grind and lap (76-78% for each pair, 61% marking and flat grinding); every other pair of steps shares
# a worker in 5% of orders or fewer.
ORDER = [
    ("machining", "Turning and milling", "MC", "Machining"),
    ("machining-qc", "Machining check", "QC", "Quality control"),
    ("heat", "Stress relief and nitration", "HT", "Heat treatment"),
    ("laser", "Laser marking", "FN", "Finishing"),
    ("flat-grinding", "Flat grinding", "FN", "Finishing"),
    ("lapping", "Lapping", "FN", "Finishing"),
    ("round-grinding", "Round grinding", "RG", "Round grinding"),
    ("fix", "Fixes and changes", "FX", "Fixes"),
    ("final-qc", "Final inspection", "QC", "Quality control"),
    ("packing", "Packing", "PK", "Packing"),
]
STEP_OF = {
    "Turning & Milling": "machining", "Turning": "machining", "Milling": "machining", "Wire Cut": "machining",
    "Turn & Mill. & Screw Assem": "machining", "SETUP     Turning & Milling": "machining", "Setup": "machining",
    "Rework Milling": "machining", "Turning Rework": "machining", "Deburring": "machining",
    "Turning & Milling Q.C.": "machining-qc", "Turning Q.C.": "machining-qc", "Milling Q.C.": "machining-qc",
    "Laser Marking": "laser",
    "Flat Grinding": "flat-grinding",
    "Stress Relief": "heat", "Nitration Q.C.": "heat",
    "Lapping": "lapping",
    "Round Grinding": "round-grinding", "Grinding Rework": "round-grinding", "Round  Q.C.": "round-grinding",
    "Fix": "fix", "Fix EDM": "fix", "Change Version": "fix",
    "Final Inspection Q.C.": "final-qc", "Final Inspection": "final-qc",
    "Packing": "packing",
}
PRODUCT = {None: "Work order", "machining": "Machined parts", "machining-qc": "Checked parts", "laser": "Marked parts",
           "flat-grinding": "Flat-ground parts", "heat": "Treated parts", "lapping": "Lapped parts",
           "round-grinding": "Ground parts", "fix": "Fixed parts", "final-qc": "Inspected parts",
           "packing": "Packed parts"}


def at(text):
    """An ISO time from "yyyy/mm/dd HH:MM:SS.fff"."""
    return text[:10].replace("/", "-") + "T" + text[11:19]


def read_orders():
    dropped, orders = Counter(), {}
    with open(SOURCE, encoding="latin-1") as f:
        for r in csv.DictReader(f):
            activity = r["Activity"].split(" - ")[0].strip() if " - " in r["Activity"] else r["Activity"].strip()
            step = STEP_OF.get(activity) or STEP_OF.get(r["Activity"].split(" - ")[0])
            if step is None:
                dropped[f"activity {activity}"] += 1
                continue
            a, b = at(r["Start Timestamp"]), at(r["Complete Timestamp"])
            if b < a:
                dropped["completed before started"] += 1
                continue
            resource = r["Resource"].strip()
            o = orders.setdefault(r["Case ID"], {"part": r["Part Desc."].strip(), "quantity": int(r["Work Order  Qty"]),
                                                 "reports": []})
            o["reports"].append({"step": step, "start": a, "hours": hours(a, b, 3),
                                 "worker": r["Worker ID"].strip() or None,
                                 "machine": slug(resource) if "machine" in resource.lower() or resource == "Oven" else None,
                                 "machine name": resource,
                                 "rejected": int(r["Qty Rejected"] or 0)})
    parts = Counter(o["part"] for o in orders.values())
    for o in orders.values():
        o["part group"] = o["part"] if parts[o["part"]] >= RARE else "other part"
    print(f"{len(orders)} orders, {sum(len(o['reports']) for o in orders.values())} reports; left out: {dict(dropped)};"
          f" {sum(parts[o['part']] < RARE for o in orders.values())} orders of rare parts grouped as other part")
    return orders


def steps_of(o):
    return [s for s, *_ in ORDER if any(r["step"] == s for r in o["reports"])]


# The route the steps an order takes are joined by, reasoned from how the work depends, the source recording which
# steps an order took but not what each needed, and in the order the records mostly take: machining, its check, heat
# treatment (before marking in 6 of 7 orders with both, before lapping in 6 of 6), the finisher's marking, flat
# grinding and lapping in turn (marked first in 94 of 124 orders with lapping, flat ground before lapping in 32 of
# 41), round grinding, fixes, final inspection, packing.
ROUTE = [s for s, *_ in ORDER]
JOB = {s: j for s, _, j, _ in ORDER}


def route_moves(orders):
    """Each move between steps along ROUTE, over the orders' steps, and each job's steps in turn, a step passing its
       product to the job's next, an order's skipped step passing it on down the line; so a move within a job that
       jumps one of its steps is left to that. The work order comes in at an order's first recorded step, the export
       beginning some orders after machining; the packed parts alone leave, an order whose records stop before
       packing being unfinished at the export's end, not handing its parts out."""
    found = set()
    for o in orders:
        taken = set(steps_of(o))
        main = [None, *[s for s in ROUTE if s in taken], None]
        found |= {(u, v) for u, v in zip(main, main[1:]) if v is not None or u == "packing"} - {(None, None)}
    return {m for m in found if not same_job(JOB, *m)} | set(job_chain(ROUTE, JOB))


# What a work order specifies: its quantity, the part (its type a categorical descriptor), and the part's features,
# each necessitating the operation that makes it; the order itself brings its final inspection and packing, and a
# change of the part's version its fixes. The source records the operations, not the features: an order's features
# are read from the operations it reached.
FEATURES = [("machined", "Machined form", ["machining", "machining-qc"]), ("marked", "Laser marking", ["laser"]),
            ("flat-ground", "Flat-ground faces", ["flat-grinding"]), ("heat-treated", "Hardening", ["heat"]),
            ("lapped", "Lapped faces", ["lapping"]), ("round-ground", "Round-ground diameters", ["round-grinding"])]
SPECIFICATION = ("order", "Ordered parts", ["final-qc", "packing"], [{"name": "quantity", "kind": "numerical"}], [
    ("part", "Part", [], [{"name": "type", "kind": "categorical"}],
     [(node, name, steps, [], []) for node, name, steps in FEATURES]),
    ("version", "Revision", ["fix"], [], []),
])


def derive():
    orders = read_orders()
    process = process_from_moves(ORDER, route_moves(orders.values()), PRODUCT, METRICS)
    for arc in process["arcs"]:
        arc["basis"] = "reasoned"                # the steps an order took are recorded; their order is the route's
    spec = specification(SPECIFICATION)
    # an order selects the part, and each feature any of whose steps its records hold; every order brings its
    # inspection and packing, so one whose records stop before packing, or begin after machining (its machining
    # before the export), derives a step not recorded and is delivered as far as executed, with no value of its own
    selections = {}
    for i, o in orders.items():
        taken = set(steps_of(o))
        features = [instance(i, node) for node, _, steps in FEATURES if taken & set(steps)]
        children = [instance(i, "part", {"type": o["part group"]}, features)]
        if "fix" in taken:
            children.append(instance(i, "version"))
        selections[i] = instance(i, "order", {"quantity": o["quantity"]}, children)
    trace = []
    for i, o in orders.items():
        for r in sorted(o["reports"], key=lambda r: r["start"]):
            agents = [r["worker"]] if r["worker"] else None
            tools = [r["machine"]] if r["machine"] else []
            trace.append(record(i, r["step"], r["start"], "hours", r["hours"], agents, tools))
            trace.append(record(i, r["step"], r["start"], "rejected", r["rejected"], agents, tools))
    machines = {r["machine"]: r["machine name"] for o in orders.values() for r in o["reports"] if r["machine"]}
    build(DATASET_ID, process, spec, selections, trace, lambda a: f"Worker {a}",
          tools=[{"id": m, "name": n} for m, n in sorted(machines.items())], records=RECORDS)


if __name__ == "__main__":
    derive()
