"""Imports the parcel pickup dataset: reads LaDe's pickups for Yantai (Cainiao, LaDe-P), as published, and writes the
model's JSON files.

Each package to be picked up in REGION is a project with one step: its courier accepts the task and picks the
package up, within the window the customer asked for. The source gives times as month and day, without the year;
YEAR is taken from the dataset's paper (six months of 2022), so the order within those months is kept.

Usage:
    py -m importers.import_lade         (re)import data/lade/ from data/lade/source/
"""

import csv
from collections import Counter

from business import DATA
from importers.common import build, chain, hours, instance, record, records_as, specification

DATASET_ID = "lade"
RECORDS = records_as("start", "minutes", 1 / 60)       # dated when the pickup was accepted, in minutes
SOURCE = DATA / DATASET_ID / "source" / "pickup_yt.csv"
REGION = "108"                                   # the median region of Yantai by packages
YEAR = 2022

METRICS = [{"name": "minutes", "kind": "numerical"}]                # from accepting the task to picking it up


def at(text):
    """An ISO time from "mm-dd HH:MM:SS", in YEAR."""
    return f"{YEAR}-{text[:5]}T{text[6:]}" if text else None


def read_packages():
    dropped, cases = Counter(), {}
    with open(SOURCE, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"] != REGION:
                continue
            accept, got, end = at(r["accept_time"]), at(r["pickup_time"]), at(r["time_window_end"])
            if not (accept and got and end) or got < accept:
                dropped["incomplete or out of order"] += 1
                continue
            cases[r["order_id"]] = {"courier": f"k{r['courier_id']}", "accept": accept, "got": got,
                                    "window": round(max(0, 60 * hours(accept, end, 6)), 1),
                                    "aoi type": r["aoi_type"] or "None"}
    print(f"{len(cases)} packages; left out: {dict(dropped)}")
    return cases


def derive():
    cases = read_packages()
    build(DATASET_ID,
          chain([("pickup", "Pick up", "CR", "Courier")], ["Pickup request", "Package"], METRICS, basis="data"),
          specification(("package", "Package", ["pickup"],
                         [{"name": "area type", "kind": "categorical"}, {"name": "window minutes", "kind": "numerical"}],
                         [])),
          {i: instance(i, "package", {"area type": c["aoi type"], "window minutes": c["window"]})
           for i, c in cases.items()},
          [record(i, "pickup", c["accept"], "minutes", round(60 * hours(c["accept"], c["got"], 6), 1), [c["courier"]])
           for i, c in cases.items()],
          lambda a: f"Courier {a[1:]}", records=RECORDS)


if __name__ == "__main__":
    derive()
