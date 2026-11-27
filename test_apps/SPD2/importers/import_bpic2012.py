"""Imports the loan applications dataset: reads the BPI Challenge 2012 event log, as published, and writes the model's
JSON files.

Each application that staff worked on is a project on one shared master process, its steps the log's work items
(W_), in the order applications move through them (STAGES). A work item is scheduled, then started and completed by
a named resource, perhaps over several sessions, so the time worked on it is recorded apart from the time waiting.
Who did a session is the resource that started it.

Usage:
    py -m importers.import_bpic2012     (re)import data/bpic2012/ from data/bpic2012/source/
"""

import gzip
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

from business import DATA
from importers.common import build, hours, instance, moves, process_from_moves, record, records_as, specification

DATASET_ID = "bpic2012"
RECORDS = records_as("start", "turnaround", 1)         # each step's records dated when it was scheduled, in hours
SOURCE = DATA / DATASET_ID / "source" / "BPI_Challenge_2012.xes.gz"

# The stages, in the order applications move through them: (step, name, job, job name, work item)
STAGES = [
    ("leads", "Handle leads", "LD", "Lead handler", "W_Afhandelen leads"),
    ("complete", "Complete application", "CA", "Application completer", "W_Completeren aanvraag"),
    ("offers", "Follow up offers", "FO", "Offer follow-up", "W_Nabellen offertes"),
    ("validate", "Validate application", "VA", "Validator", "W_Valideren aanvraag"),
    ("incomplete", "Follow up incomplete files", "FI", "Incomplete-file follow-up", "W_Nabellen incomplete dossiers"),
]
ORDER = [s for s, *_ in STAGES]
STEP = {item: s for s, _, _, _, item in STAGES}

PRODUCT = {None: "Application", "leads": "Qualified lead", "complete": "Completed application",
           "offers": "Accepted offer", "validate": "Validated application", "incomplete": "Completed file"}

METRICS = [
    {"name": "turnaround", "kind": "numerical"},                    # hours, first scheduled to last completed
    {"name": "work", "kind": "numerical"},                          # hours between each START and its COMPLETE
    {"name": "wait", "kind": "numerical"},                          # hours, first scheduled to first started
]


def read_log():
    """Each application, (its amount requested, its events in time order), by id."""
    cases, attrs, events, current = {}, {}, [], None
    for ev, el in ET.iterparse(gzip.open(SOURCE), events=("start", "end")):
        tag = el.tag.split("}")[-1]
        if ev == "start":
            if tag == "trace":
                attrs, events = {}, []
            elif tag == "event":
                current = {}
            continue
        if el.get("key") and tag != "event":
            (current if current is not None else attrs)[el.get("key")] = el.get("value")
        elif tag == "event":
            events.append(current)
            current = None
            el.clear()
        elif tag == "trace":
            cases[attrs["concept:name"]] = (float(attrs["AMOUNT_REQ"]), sorted(events, key=lambda e: e["time:timestamp"]))
            el.clear()
    return cases


def stages(events, unpaired):
    """An application's stages, {step: {scheduled, started, completed, work: {agent: hours}}}: when its work item was
       first scheduled (or started, if never scheduled), first started and last completed, and the hours each agent
       worked on it, each START paired with the item's next COMPLETE. A START with no COMPLETE is counted."""
    found, open_ = {}, {}
    for e in events:
        step = STEP.get(e["concept:name"])
        if step is None:
            continue
        life, t, who = e["lifecycle:transition"], e["time:timestamp"], e.get("org:resource")
        s = found.setdefault(step, {"scheduled": None, "started": None, "completed": None, "work": defaultdict(float)})
        if life == "SCHEDULE" and s["scheduled"] is None:
            s["scheduled"] = t
        elif life == "START":
            if step in open_:
                unpaired[step] += 1
            open_[step] = (t, who)
            s["started"] = s["started"] or t
        elif life == "COMPLETE" and step in open_:
            t0, w = open_.pop(step)
            s["work"][w] += hours(t0, t)
            s["completed"] = t
    unpaired.update(open_.keys())
    kept = {}
    for step, s in found.items():
        if s["started"] and s["completed"]:
            s["scheduled"] = min(s["scheduled"] or s["started"], s["started"])
            kept[step] = s
    return kept


def read_applications():
    unpaired, cases = Counter(), {}
    for i, (amount, events) in read_log().items():
        st = stages(events, unpaired)
        if st:
            cases[i] = {"amount": amount, "stages": st}
    print(f"{len(cases)} applications; starts without a completion: {dict(unpaired)}")
    return cases


def derive():
    """The process, an arc for each move between stages the applications make; the application, with the amount
       requested, and a node for each stage it may reach; each application's stages reached."""
    cases = read_applications()
    made = moves([s for s in ORDER if s in c["stages"]] for c in cases.values())
    build(DATASET_ID,
          process_from_moves([(s, name, j, job) for s, name, j, job, _ in STAGES], made, PRODUCT, METRICS),
          specification(("application", "Application", [], [{"name": "amount", "kind": "numerical"}],
                         [(s, name, [s], [], []) for s, name, *_ in STAGES])),
          {i: instance(i, "application", {"amount": c["amount"]},
                       [instance(i, s) for s in ORDER if s in c["stages"]]) for i, c in cases.items()},
          derive_trace(cases),
          lambda a: f"Resource {a[1:]}", records=RECORDS)


def derive_trace(cases):
    """For each stage reached, dated by when its item was first scheduled: a work record for each agent who worked
       on it, the hours of its sessions, and a turnaround and a wait record naming the agent who first started it."""
    trace = []
    agents = lambda a: [f"r{a}"] if a else None
    for i, c in cases.items():
        for s in ORDER:
            if s not in c["stages"]:
                continue
            st, t = c["stages"][s], c["stages"][s]["scheduled"]
            first = agents(next(iter(st["work"])))
            trace += [record(i, s, t, "work", round(h, 4), agents(a)) for a, h in st["work"].items()]
            trace += [record(i, s, t, "turnaround", hours(t, st["completed"]), first),
                      record(i, s, t, "wait", hours(t, st["started"]), first)]
    return trace


if __name__ == "__main__":
    derive()
