"""Loading a dataset and the calls the rest of sandpit uses.

   Each dataset lives in data/<id>/, in SPD2's formats: master_specification.json (the node, its descriptors and
   the steps it necessitates), master_process.json (the job, its steps, the products between them and the metrics)
   and resources.json (the agents); and, once projects are played, selections.json and trace.json."""

import json
from pathlib import Path

from business.model import Agent, Arc, Descriptor, Job, Metric, Model, Node, Process, Record, Step
from business.ranking import ranking  # noqa: F401
from business.rates import rates, weighted_rates  # noqa: F401

DATA = Path(__file__).resolve().parent.parent / "data"


def datasets():
    """The datasets, by id."""
    return sorted(p.name for p in DATA.iterdir() if (p / "master_process.json").is_file())


def load_model(dataset):
    """The dataset's model, read from its folder."""
    read = lambda file: json.loads((DATA / dataset / file).read_text(encoding="utf-8"))
    t, g, r = read("master_specification.json"), read("master_process.json"), read("resources.json")
    node = Node(t["id"], t["name"], [Descriptor(d["name"], d["kind"], tuple(d["range"]) if "range" in d else None)
                                     for d in t.get("descriptors", [])], t["steps"])
    process = Process([Job(**j) for j in g["jobs"]], [Step(**s) for s in g["steps"]], [Arc(**a) for a in g["arcs"]],
                      [Metric(**m) for m in g.get("metrics", [])])
    present = lambda file: (DATA / dataset / file).is_file()
    selections = {i: s["values"] for i, s in read("selections.json").items()} if present("selections.json") else {}
    trace = [Record(e["project"], e["step"], e["agents"], e["metric"], e["value"])
             for e in read("trace.json")] if present("trace.json") else []
    return Model(node, process, [Agent(**a) for a in r["agents"]], selections, trace)
