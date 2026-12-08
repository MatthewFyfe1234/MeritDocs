"""Imports the tablet batches (Žagar and Mihelič 2022, Scientific Data): 1,005 production batches of a film-coated
tablet, made to stock in campaigns, 2018 to 2021, and writes the model's JSON files.

Each batch is a project, specified before it runs: its product code, its strength and the tablets it is to make
(Laboratory.csv), whether it opens its campaign (the first batch of a run of one product, which takes the press's
changeover), and the lots of material it is made from, each with its laboratory results (the active ingredient's
water, impurities, assay and particle sizes; the lactose's and microcrystalline cellulose's water and particle
sizes; the starch's water). The batch and its lots necessitate the tablet press's two steps, read from the process
time series, a reading every 10 seconds:

   start-up     from the batch's first reading until the press counts its first good tablet
   production   the rest of the batch's readings

Each step's hours are its readings counted, 10 seconds each: the press's time with stops kept as recorded (weekends
and holidays as zero speed), gaps for shift changes and calibration removed at source. Its waste is the tablets
rejected over it. The time series give no operator or press, so records name no agents or tools. The tablets pressed
(2026-12-05), the good counted (in thousands) and the rejected, stand for the material the batch uses, its tablets to
make the minimum derivable from its descriptors: the start-up's its rejects, the production's the rest.

A batch missing from the time series, or with a laboratory value missing for a descriptor, is left out and counted:
a missing value read as zero would distort the fit on it. Four of the files write times as "ddmmyyyy HH:MM", and
some readings have day and month swapped where the day could be a month (2019-01-07 for 1 July, its neighbour
2019-07-01): a batch's date is its first reading, read whichever way is nearer the laboratory's start month. The
hours, counted from the readings, do not depend on it.

Usage:
    py -m importers.import_pharma       (re)import data/pharma/ from data/pharma/source/
"""

import csv
import sys
from collections import Counter
from datetime import datetime

from business import DATA
from importers.common import build, cached, chain, instance, number, record, records_as, specification

DATASET_ID = "pharma"
RECORDS = records_as("start", "hours", 1)              # each step dated at the batch's start, in hours
SOURCE = DATA / DATASET_ID / "source"
SERIES = SOURCE / "process" / "Process"
CACHE = SOURCE / "batches-v3.json"              # v3: the good tablets counted (2026-12-05)
TICK = 10 / 3600                                 # hours a reading stands for

METRICS = [{"name": "hours", "kind": "numerical"}, {"name": "waste", "kind": "numerical"},
           {"name": "tablets pressed", "kind": "numerical"}]

# Each lot's laboratory results kept as descriptors: (node, name, the lot's column, [(descriptor, column)])
LOTS = [
    ("api", "Active ingredient lot", "api_batch",
     [("water", "api_water"), ("impurities", "api_total_impurities"), ("assay", "api_content"),
      ("particle size d10", "api_ps01"), ("particle size d50", "api_ps05"), ("particle size d90", "api_ps09")]),
    ("lactose", "Lactose lot", "lactose_batch",
     [("water", "lactose_water"), ("sieve 0.045", "lactose_sieve0045"), ("sieve 0.15", "lactose_sieve015"),
      ("sieve 0.25", "lactose_sieve025")]),
    ("smcc", "Microcrystalline cellulose lot", "smcc_batch",
     [("water", "smcc_water"), ("tapped density", "smcc_td"), ("bulk density", "smcc_bd"),
      ("particle size d50", "smcc_ps05")]),
    ("starch", "Starch lot", "starch_batch", [("water", "starch_water"), ("pH", "starch_ph")]),
]
STEPS = ["start-up", "production"]


MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "maj": 5, "jun": 6, "jul": 7, "avg": 8, "sep": 9, "okt": 10,
          "nov": 11, "dec": 12}                  # Laboratory.csv's start, "jun.19", in Slovene


def readings(text):
    """The times a reading's text can be: "yyyy-mm-dd HH:MM:SS" or "ddmmyyyy HH:MM", and, where the day could be a
       month, the same with day and month swapped, as some files store them."""
    if text[4] == "-":
        y, a, b, clock = text[:4], text[5:7], text[8:10], text[11:]
    else:
        b, a, y, clock = text[:2], text[2:4], text[4:8], text[9:] + ":00"
    found = []
    for m, d in ((a, b), (b, a)):
        try:
            found.append(datetime.fromisoformat(f"{y}-{m}-{d}T{clock}"))
        except ValueError:
            pass
    return found


def dated(text, start):
    """The batch's first reading's time: of the times its text can be, the nearest to the laboratory's start month."""
    m, y = start.split(".")
    month = (2000 + int(y)) * 12 + MONTHS[m.lower()]
    return min(readings(text), key=lambda t: abs(t.year * 12 + t.month - month)).isoformat()


def read_series():
    """Each batch's readings summed: {batch: {campaign, code, first, start-up and production hours and waste, the
       good tablets made}}, the press's counters running totals (produced in thousands)."""
    batches = {}
    for path in sorted(SERIES.glob("*.csv"), key=lambda p: int(p.stem)):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                b = batches.setdefault(r["batch"], {"campaign": f"{r['code']}-{r['campaign']}", "code": r["code"],
                                                    "first": None, "started": False, "start-up": 0, "production": 0,
                                                    "start-up waste": 0.0, "waste": 0.0, "made": 0.0})
                b["first"] = b["first"] or r["timestamp"]              # in the file's order, as written
                if not b["started"] and (number(r["produced"]) or 0) > 0:
                    b["started"], b["start-up waste"] = True, number(r["waste"]) or 0.0
                b["production" if b["started"] else "start-up"] += 1
                b["waste"] = max(b["waste"], number(r["waste"]) or 0.0)
                b["made"] = max(b["made"], (number(r["produced"]) or 0.0) * 1000)
    return batches


def read_batches():
    series = cached(CACHE, sorted(SERIES.glob("*.csv")), read_series)
    dropped, batches = Counter(), {}
    with open(SOURCE / "Laboratory.csv", encoding="utf-8") as f:
        lab = {r["batch"]: r for r in csv.DictReader(f, delimiter=";")}
    for i, r in lab.items():
        s = series.get(i)
        if s is None or not s["started"]:
            dropped["no press record" if s is None else "no good tablet counted"] += 1
            continue
        values = {(node, d): number(r[col]) for node, _, _, ds in LOTS for d, col in ds}
        if any(v is None for v in values.values()) or number(r["size"]) is None:
            dropped["a laboratory value missing"] += 1
            continue
        batches[i] = {**s, "first": dated(s["first"], r["start"]), "strength": r["strength"], "size": number(r["size"]), "values": values,
                      "lots": {node: r[col] for node, _, col, _ in LOTS}}
    # the first batch of each campaign, by its first reading
    for c in {b["campaign"] for b in batches.values()}:
        first = min((b for b in batches.values() if b["campaign"] == c), key=lambda b: b["first"])
        first["opens"] = True
    print(f"{len(batches)} batches in {len({b['campaign'] for b in batches.values()})} campaigns; "
          f"left out: {dict(dropped)}")
    return batches


# The lots are generic inputs, not made for the batch and consumed by it: materials, named on the steps' records,
# their laboratory results the lot's own properties, kept in resources.json (2026-11-27; specification nodes before,
# their results descriptors, which as such made the waste forecasts worse: simulation.pharma_lots). With "nodes",
# the earlier form, for that comparison. The press is the steps' tool, the job its operator's.
LOT_NODES = False
PRESS = {"id": "press", "name": "Tablet press"}


def derive():
    batches = read_batches()
    process = chain([("start-up", "Start-up", "PO", "Press operator"), ("production", "Production", "PO", "Press operator")],
                    ["Batch materials", "Press set up", "Tablets"], METRICS, basis="data")
    children = [(node, name, STEPS, [{"name": d, "kind": "numerical"} for d, _ in ds], [])
                for node, name, _, ds in LOTS] if LOT_NODES else []
    spec = specification(("batch", "Batch", STEPS,
                          [{"name": "code", "kind": "categorical"}, {"name": "strength", "kind": "categorical"},
                           {"name": "tablets", "kind": "numerical"}, {"name": "opens campaign", "kind": "categorical"}],
                          children))
    selections = {i: instance(i, "batch", {"code": b["code"], "strength": b["strength"], "tablets": b["size"],
                                          "opens campaign": "yes" if b.get("opens") else "no"},
                              [instance(i, node, {d: b["values"][(node, d)] for d, _ in ds}) for node, _, _, ds in LOTS]
                              if LOT_NODES else [])
                  for i, b in batches.items()}
    lot_id = lambda node, b: f"{node}:{b['lots'][node]}"
    materials = {}
    for b in batches.values():
        for node, name, _, ds in LOTS:
            materials.setdefault(lot_id(node, b), {"id": lot_id(node, b), "name": f"{name} {b['lots'][node]}",
                                                   "properties": {d: b["values"][(node, d)] for d, _ in ds}})
    trace = []
    for i, b in batches.items():
        up, prod = round(b["start-up"] * TICK, 3), round(b["production"] * TICK, 3)
        used = None if LOT_NODES else [lot_id(node, b) for node, *_ in LOTS]
        press = [PRESS["id"]]
        trace += [record(i, "start-up", b["first"], "hours", up, tools=press, materials=used),
                  record(i, "start-up", b["first"], "waste", b["start-up waste"], tools=press, materials=used),
                  record(i, "production", b["first"], "hours", prod, tools=press, materials=used),
                  record(i, "production", b["first"], "waste", b["waste"] - b["start-up waste"], tools=press,
                         materials=used),
                  record(i, "start-up", b["first"], "tablets pressed", b["start-up waste"], tools=press,
                         materials=used),
                  record(i, "production", b["first"], "tablets pressed",
                         b["made"] + b["waste"] - b["start-up waste"], tools=press, materials=used)]
    build(DATASET_ID, process, spec, selections, trace, lambda a: a, tools=[PRESS],
          materials=[] if LOT_NODES else sorted(materials.values(), key=lambda m: m["id"]), records=RECORDS)


if __name__ == "__main__":
    LOT_NODES = sys.argv[1:] == ["nodes"]
    derive()
