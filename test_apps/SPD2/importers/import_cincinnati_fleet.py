"""Imports the Cincinnati vehicle repairs dataset: reads Fleet Services' work orders, as published
(importers.fetch_cities cincinnati-fleet), and writes the model's JSON files.

Each visit is a project: a vehicle's spell out of service, the work orders opened on it that day (1 to 11, two or more
on 14%). Each order is a part of the visit by its kind of work (KINDS: preventive maintenance, repair, tires, body,
paint and glass, new equipment), and each kind brings its own steps, waiting at its shop for labour and then the work
(data/cincinnati-fleet/RATIONALE.md), so a visit's process is derived from the kinds it selects. The kinds' steps run
side by side, as the records set no order between them. The specification is the visit as the source states it at its
opening: the department whose vehicle it is and the meter reading, and on each part its reason, priority, warranty and
estimated hours. The shops are the agents; no mechanic is recorded.

A sample of the vehicles (SAMPLE, by the vehicle's number), every order of each kept, so a vehicle's history is whole.

Usage:
    py -m importers.import_cincinnati_fleet        (re)import data/cincinnati-fleet/ from its source/
"""

import csv
import re
import zlib
from collections import Counter
from datetime import date, timedelta

from business import DATA
from importers.common import build, days, instance, number, record, records_as, specification

DATASET_ID = "cincinnati-fleet"
RECORDS = records_as("start", "days", 24)              # dated when the step began; the source dates days only
SOURCE = DATA / DATASET_ID / "source"
ORDERS = SOURCE / "work-orders.csv"
SAMPLE = 8                                             # one vehicle in SAMPLE, by its number's checksum

# The kinds of work, each a part and a job: {node: (name, job name)}. An order's kind is its shop's trade where the shop
# has one (the tire shop, the body, paint and glass shop, the new equipment shop), else its job type
KINDS = {"maintenance": ("Preventive maintenance", "Maintenance"),
         "repair": ("Repair", "Repair"),
         "tires": ("Tires", "Tires"),
         "body": ("Body, paint and glass", "Body, paint and glass"),
         "new": ("New equipment", "New equipment fitting")}
TRADES = [("TIRE", "tires"), ("BODY", "body"), ("NEW EQUIP", "new")]
# Each kind's steps, between two of the order's dates. The vehicle leaves service the day it is in at the shop, and is
# back in service the day the work is finished or before, on every order, so neither is a step (RATIONALE.md)
DATES = {"wait": ("Wait for labour", "datetime_unit_in", "datetime_first_labor"),
         "work": ("Work", "datetime_first_labor", "datetime_finished")}
BASIS = "City of Cincinnati, Fleet Services work orders (2a8x-bxjm): the order's dates"
COMEBACK = 30                                          # days after a visit's finish within which a repair is a comeback
# reasons a later repair has that the earlier work cannot have caused, so they are no comeback
NOT_COMEBACK = {"ACCIDENT", "VANDALISM", "DAMAGE IN OPERATION", "USER CAUSED", "LANDFILL DAMAGE",
                "BULK COLLECT DAMAGE", "DISASTER RELATED", "SALE PREPARATION", "CAPITAL", "WINTER OPS",
                "MANUFACTURERS RECALL"}
FINISHED = {"CLOSED", "WORK FINISHED"}
DEPARTMENTS = 0.01                                     # a department under this share of the visits is "Other"

VISIT_DESCRIPTORS = [("department", "categorical"), ("meter", "numerical")]
PART_DESCRIPTORS = [{"name": "reason", "kind": "categorical"}, {"name": "priority", "kind": "categorical"},
                    {"name": "warranty", "kind": "categorical"}, {"name": "estimated hours", "kind": "numerical"}]


def step(kind, s):
    return f"{kind}-{s}"


def reason(text):
    """The reason as the source names it, its "(TARGET)" or "(NON TARGET)" and the "-TARGET" endings left off; None
       where none is given."""
    text = re.sub(r"\s*\((NON ?)?TARGE?T?\)?$|-(NON )?TARGET$", "", text.strip()).strip()
    return text.capitalize() if text and text != "DO NOT USE" else None


def kind(r):
    shop = r["loc_work_order_loc_name"].upper()
    return next((k for word, k in TRADES if word in shop), "maintenance" if r["job_type"] == "PM" else "repair")


def kept(vehicle):
    return zlib.crc32(vehicle.encode()) % SAMPLE == 0


def read():
    """The sampled vehicles' visits, {visit: [(row, steps)]}, each order's steps {wait or work: (start day, days)}, and
       the counts left out. A finished order with no step dated is left out; a step ending before it began is left out
       alone, the order's other step kept."""
    rows = [r for r in csv.DictReader(open(ORDERS, encoding="utf-8")) if kept(r["eq_equip_no"])]
    visits, dropped = {}, Counter()
    for r in rows:
        if r["work_order_status"] not in FINISHED or not r["datetime_out_service"]:
            dropped["not finished"] += 1
            continue
        steps = {}
        for s, (_, a, b) in DATES.items():
            if not (r[a] and r[b]):
                dropped[f"{s} undated"] += 1
            elif days(r[a], r[b]) < 0:
                dropped[f"{s} ending before it began"] += 1
            else:
                steps[s] = (r[a][:10], days(r[a], r[b]))
        if not steps:
            dropped["order with no step dated"] += 1
            continue
        for a, b, what in (("datetime_out_service", "datetime_unit_in", "in at the shop other than the day out of service"),
                           ("datetime_finished", "datetime_in_service", "back in service other than the day finished")):
            if r[a] and r[b] and days(r[a], r[b]) != 0:
                dropped[f"(kept) {what}, {'before' if days(r[a], r[b]) < 0 else 'after'}"] += 1
        visits.setdefault(f"{r['eq_equip_no']}-{r['datetime_out_service'][:10]}", []).append((r, steps))
    return rows, visits, dropped


def comebacks(rows, visits):
    """{visit: 1 or 0} for each visit with a repair, finished at least COMEBACK days before the last order's opening: 1
       where the vehicle came out of service again for a repair, of a reason the work could have caused, within COMEBACK
       days of the visit's last finish, on a later day than the visit's own."""
    last = max(date.fromisoformat(r["datetime_open"][:10]) for r in rows if r["datetime_open"])
    repairs = {}
    for r in rows:
        why = reason(r["reas_for_repair_desc"]) or ""
        if r["job_type"] == "REPAIR" and r["datetime_out_service"] and why.upper() not in NOT_COMEBACK:
            repairs.setdefault(r["eq_equip_no"], []).append(date.fromisoformat(r["datetime_out_service"][:10]))
    out = {}
    for v, orders in visits.items():
        if not any(kind(r) == "repair" for r, _ in orders) or not all(r["datetime_finished"] for r, _ in orders):
            continue
        began = date.fromisoformat(orders[0][0]["datetime_out_service"][:10])
        done = max(date.fromisoformat(r["datetime_finished"][:10]) for r, _ in orders)
        if done + timedelta(days=COMEBACK) > last:
            continue
        out[v] = int(any(began < d and done < d <= done + timedelta(days=COMEBACK)
                         for d in repairs.get(orders[0][0]["eq_equip_no"], ())))
    return out


def derive():
    rows, visits, dropped = read()
    counts = Counter(orders[0][0]["dept_equip_dept_name"] for orders in visits.values())
    common = {d for d, n in counts.items() if n >= DEPARTMENTS * len(visits)}
    came = comebacks(rows, visits)
    several = sum(len(orders) > 1 for orders in visits.values())
    kinds = Counter(tuple(sorted({kind(r) for r, _ in orders})) for orders in visits.values() if len(orders) > 1)
    print(f"{len({r['eq_equip_no'] for r in rows})} vehicles, {len(rows)} orders; {len(visits)} visits, {several} with "
          f"two or more orders, {sum(len(k) > 1 for k in kinds.elements())} of two or more kinds; left out: "
          f"{dict(dropped)}; comebacks {sum(came.values())} of {len(came)} visits with a repair; departments "
          f"{len(common)} named, the rest other; commonest kinds together {kinds.most_common(5)}")
    selections, trace, shops = {}, [], {}
    for v, orders in visits.items():
        first = orders[0][0]
        meter = max((x for r, _ in orders if (x := number(r["meter_1_reading"])) and x > 0), default=None)
        dept = first["dept_equip_dept_name"].strip().title() if first["dept_equip_dept_name"] in common else "Other"
        parts, seen = [], Counter()
        for r, steps in orders:
            k = kind(r)
            seen[k] += 1
            values = {"reason": reason(r["reas_for_repair_desc"]), "priority": r["pri_priority_code"] or None,
                      "warranty": {"YES": "Yes", "NO": "No"}.get(r["warranty"]),
                      "estimated hours": (lambda x: x if x and x > 0 else None)(number(r["qty_est_hours"]))}
            parts.append(instance(v, k, {n: x for n, x in values.items() if x is not None},
                                  key=k if seen[k] == 1 else f"{k}-{seen[k]}"))
            shop = f"shop-{r['loc_work_order_loc']}"
            shops[shop] = r["loc_work_order_loc_name"].strip().title()
            for s, (when, d) in steps.items():
                trace.append(record(v, step(k, s), when, "days", d, agents=[shop]))
            if "work" in steps:
                when = steps["work"][0]
                for m, field in (("downtime hours", "downtime_hrs_shop"), ("labour hours", "labor_hours"),
                                 ("cost", "total_cost")):
                    x = number(r[field])
                    if x and x > 0:
                        trace.append(record(v, step(k, "work"), when, m, x, agents=[shop]))
        repaired = next(((r, s) for r, s in orders if kind(r) == "repair" and "work" in s), None)
        if v in came and repaired:
            r, steps = repaired
            trace.append(record(v, step("repair", "work"), steps["work"][0], "comeback", came[v],
                                agents=[f"shop-{r['loc_work_order_loc']}"]))
        values = {"department": dept, "meter": meter}
        selections[v] = instance(v, "visit", {n: x for n, x in values.items() if x is not None}, parts)
    works = [step(k, "work") for k in KINDS]
    steps = [{"id": step(k, s), "name": f"{name}: {label.lower()}", "job": k}
             for k, (name, _) in KINDS.items() for s, (label, _, _) in DATES.items()]
    arcs = [a for k in KINDS for a in (
        {"product": f"Vehicle at the shop for {KINDS[k][0].lower()}", "src": None, "tgt": step(k, "wait")},
        {"product": f"Vehicle in {KINDS[k][0].lower()}", "src": step(k, "wait"), "tgt": step(k, "work")},
        {"product": f"{KINDS[k][0]} done", "src": step(k, "work"), "tgt": None})]
    build(DATASET_ID,
          {"jobs": [{"id": k, "name": job} for k, (_, job) in KINDS.items()],
           "steps": steps,
           "arcs": [{**a, "basis": "reasoned", "source": BASIS} for a in arcs],
           "metrics": [{"name": "days", "kind": "numerical"},
                       {"name": "downtime hours", "kind": "numerical", "steps": works},
                       {"name": "labour hours", "kind": "numerical", "steps": works},
                       {"name": "cost", "kind": "numerical", "steps": works},
                       {"name": "comeback", "kind": "numerical", "steps": [step("repair", "work")]}]},
          specification(("visit", "Visit", [], [{"name": n, "kind": t} for n, t in VISIT_DESCRIPTORS],
                         [(k, name, [step(k, s) for s in DATES], PART_DESCRIPTORS, [])
                          for k, (name, _) in KINDS.items()])),
          selections, trace, lambda a: shops.get(a, a), records=RECORDS)


if __name__ == "__main__":
    derive()
