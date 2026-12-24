"""SPD2 business layer.

Each dataset lives in data/<id>/, or in a group's folder, data/<group>/<id>/ (folders): dataset.json (its name and
settings, such as which metrics accumulate along paths) and the model's JSON files, PARTS, written with write_model().

list_datasets()        the datasets, as [{id, name, credit}]
load_model(id)         one dataset's model, checked (see checks) and read
load_derivation(id, i) project i's process G_T-hat, derived from its selection
load_project(id, i, r) project i of a dataset as offered, an Offer (see project.project)
offer(M, selections, i, r)  project i's Offer from a loaded model, at time t given what is committed
delivered(M, i, order) project i's recorded values, accumulated (see project.delivery)
experience(M)          each agent's experience n_a(s) so far at each step

A project as the model holds it, Project_i = (T-hat, {(C(j), a_j)}, tau_i), is project.Project (see
project.holding); its Offer and Delivery are derived from it.
"""

import gc
import hashlib
import json
import os
import pickle
import statistics
from pathlib import Path

from business.analysis.accumulation import TIME
from business.analysis.experience import experience_table
from business.analysis.trace import read_trace
from business.checks import check_dataset
from business.project import delivery, project
from business.analysis.forecasting import DEPENDS, descriptor_values
from business.structure.derivation import derive
from business.structure.mapping import read_mapping
from business.structure.process import evaluate, read_master_process
from business.structure.resources import read_resources
from business.structure.specification import read_master_specification, read_selection, with_derived

DATA = Path(__file__).resolve().parent.parent / "data"
PARTS = ["master_specification", "master_process", "resources", "selections", "trace", "floors",
         "credited", "given"]
REQUIRED = ["master_specification", "master_process"]
OPERATORS = {"time": TIME}                       # the operators a dataset.json may name for a metric


def folders():
    """{dataset id: its folder}: each folder of data holding a dataset.json, or within a group, a folder of data
       holding none (2026-12-24: data/llm, the three LLM sources), its id the folder's name."""
    out = {}
    for d in DATA.iterdir():
        if (d / "dataset.json").is_file():
            out[d.name] = d
        elif d.is_dir():
            out.update({g.name: g for g in d.iterdir() if (g / "dataset.json").is_file()})
    return out


def dataset_dir(dataset_id):
    path = folders().get(dataset_id)
    if path is None:
        raise KeyError(dataset_id)
    return path.resolve()


# The order the datasets are listed in: the generic one, Vanhoucke's, the hospital, software, then cases handled
# in an office, construction and manufacturing, then work in the field. Any not listed follow, by id.
ORDER = ["generic", "dslib-it", "dslib-construction", "mimic-iv-hospital", "moodle", "bpic2012", "scales", "sf-buildings",
         "taipei", "levy",
         "pharma", "msha", "hot", "wahis", "lade"]


def list_datasets():
    """The datasets, in ORDER, each with its name and its credit (its source and citation), if any."""
    rank = lambda d: (ORDER.index(d.name) if d.name in ORDER else len(ORDER), d.name)
    return [{"id": d.name, **{k: v for k, v in read(d / "dataset.json").items() if k in ("name", "credit")}}
            for d in sorted(folders().values(), key=rank)]


def dataset_info(dataset_id):
    """A dataset's dataset.json: its name, description, credit and settings."""
    return read(dataset_dir(dataset_id) / "dataset.json")


_loaded = {}                                     # each dataset's model, with its files' times when read


def load_model(dataset_id):
    """A dataset's model: its JSON parts checked, then read. A part other than REQUIRED may be absent.
       Kept until one of its files changes, so it is read once, not on every request; callers do not
       change it, copying what they vary ({**M, "trace": ...})."""
    path = dataset_dir(dataset_id)
    stamp = tuple(sorted((f.name, f.stat().st_mtime) for f in path.glob("*.json")))
    if dataset_id in _loaded and _loaded[dataset_id][0] == stamp:
        return _loaded[dataset_id][1]
    M = _saved_model(dataset_id, path, stamp)
    _loaded[dataset_id] = (stamp, M)
    return M


def _saved_model(dataset_id, path, stamp):
    """The model as last read and checked, from data/<id>/cache/model.pickle, where the dataset's files and the code
       that reads them are as they were; else read and checked afresh, and saved for the next process. The
       operators, functions, are named again from dataset.json."""
    h = hashlib.sha256(repr(stamp).encode())
    for f in sorted(Path(__file__).parent.rglob("*.py")):
        h.update(f.read_bytes())
    file, mark = path / "cache" / "model.pickle", h.digest()
    try:
        with open(file, "rb") as f:
            if f.read(len(mark)) == mark:
                gc.disable()                             # many small objects at once: no use looking for garbage
                try:
                    M = pickle.load(f)
                finally:
                    gc.enable()
                settings = read(path / "dataset.json")
                M = {**M, "operators": _operators(settings), "combine": _combine(settings),
                     "like": settings.get("like cases", {})}
                M["T"].like = M["like"]                  # read by the forecast wherever it is called (see distribution)
                return M
    except (OSError, EOFError, pickle.UnpicklingError):
        pass
    M = _read_model(dataset_id, path)
    M["T"].like = M["like"]                              # read by the forecast wherever it is called (see distribution)
    beside = file.with_name(f"model-{os.getpid()}.new")  # written beside and put in its place whole
    try:
        file.parent.mkdir(exist_ok=True)
        with open(beside, "wb") as f:
            f.write(mark)
            pickle.dump({k: v for k, v in M.items() if k not in ("operators", "combine", "like")}, f, 5)
        os.replace(beside, file)
    except OSError:                                      # another process has it open: saved another time
        beside.unlink(missing_ok=True)
    return M


def _operators(settings):
    """Each accumulated metric's Operators, named in dataset.json."""
    return {m: OPERATORS[name] for m, name in settings.get("operators", {}).items()}


# how a numerical descriptor's values over several instances of its node combine for a metric (see distribution)
COMBINE = {"sum": sum, "mean": statistics.fmean, "max": max, "min": min}


def _combine(settings):
    """Each metric's combine, from dataset.json's {metric: {"node.descriptor": "sum"|"mean"|"max"|"min"}} (2026-12-23:
       a merge's bases' scores averaged, not summed), {metric: {(node, descriptor): function}}; sum where none."""
    return {m: {tuple(k.split(".", 1)): COMBINE[name] for k, name in given.items()}
            for m, given in settings.get("combine", {}).items()}


def _read_model(dataset_id, path):
    parts = {part: read(path / f"{part}.json") for part in PARTS if (path / f"{part}.json").is_file()}
    for part in REQUIRED:
        if part not in parts:
            raise ValueError(f"dataset {dataset_id!r} has no {part}.json")
    try:
        check_dataset(parts)
    except KeyError as field:
        raise ValueError(f"dataset {dataset_id!r}: a JSON file is missing the field {field}") from None

    agents, tools, materials = read_resources(parts.get("resources", {}))
    settings = read(path / "dataset.json")
    G = read_master_process(parts["master_process"])
    T = read_master_specification(parts["master_specification"])
    return {
        "id": dataset_id,                                # the dataset it was read from
        "T": T,
        "G": G,
        "mu": read_mapping(parts["master_specification"]),
        "agents": agents,
        "tools": tools,
        "materials": materials,
        "selections": {i: with_derived(read_selection(tree), T)            # derived descriptors' values filled
                       for i, tree in parts.get("selections", {}).items()},
        "trace": read_trace(parts.get("trace", [])),
        "floors": {x: (f["descriptor"], f["floor"]) for x, f in parts.get("floors", {}).items()},
        "credited": parts.get("credited", {}),           # n-tilde_a(s), exposure credited by hand: {agent: {step: amount}}
        "given": parts.get("given", {}),                 # given forecasts: {step: {metric: value}}
        "operators": _operators(settings),
        "combine": _combine(settings),
        "like": settings.get("like cases", {}),          # {metric: the like cases its forecast needs} (see distribution)
        "uses": read_uses(settings.get("uses", {}), G),
        "contexts": settings.get("contexts", {}),        # {step: context name} (see CONTEXTS)
        "least": settings.get("least", 1),               # the past projects a context needs, the wider one's
                                                         # forecast below it (see project.in_context_or_wider)
        "records": settings.get("records", {}),          # how the records are dated
    }


def read_uses(given, G):
    """What influences each metric, from dataset.json's {metric: [input]}, where none is given all that
       the step's nodes carry: each input a descriptor, "node.descriptor", the metric it depends on, by
       its name, or a node, by its id, for the number of its instances (see distribution)."""
    uses = {}
    for m, inputs in given.items():
        if m not in G.metrics:
            raise ValueError(f"dataset.json uses: {m!r} is not a metric")
        uses[m] = {(DEPENDS, k) if k == G.metrics[m].depends else tuple(k.split(".", 1)) if "." in k else k
                   for k in inputs}
    return uses


def load_derivation(dataset_id, i):
    """Project i's process G_T-hat, derived from its selection."""
    M = load_model(dataset_id)
    return derive(M["selections"][i], M["mu"], M["G"])


def load_project(dataset_id, i, r):
    """Project i of a dataset as offered, its Offer, read at the tolerated risk 1 - r."""
    M = load_model(dataset_id)
    return offer(M, M["selections"], i, r)


def offer(M, selections, i, r, memo=None, ready=None, holders=None, committed=None, step_contexts=None, least=1,
          weigh=None):
    """Project i's Offer from a loaded model M, its selection among selections (a new project's
       included), read at the tolerated risk 1 - r, with the dataset's floors lambda_x,d, credited exposure
       n-tilde_a(s), given forecasts and contexts, each step with a context c forecast in it once ready,
       ready giving when its steps became ready, {step: time}, holders each job's contract holder a_j
       once taken, {job: agent}, and committed the values recorded at the steps complete, K_t, {step:
       {metric: value}}, for the project's forecasts at time t, X_m^t, and step_contexts further
       contexts read from the trace at a step, filtered with a fallback below least past projects or
       weighted against the wider context at h / (h + weigh) (see project.project). A given
       forecast is a number, or a formula over descriptors read at the step's values in this project,
       D(s, i), as an estimate that scales with size."""
    credited = {(a, s): n for a, steps in M["credited"].items() for s, n in steps.items()}
    given = {}
    for s, metrics in M["given"].items():
        D = descriptor_values(s, i, selections, M["mu"])
        for m, y in metrics.items():
            y = evaluate(y, D) if isinstance(y, str) else y      # a formula, None if not bound here
            if y is not None:
                given[(s, m)] = y
    return project(i, r, M["T"], M["G"], M["mu"], selections, M["agents"], M["trace"],
                   floors=M["floors"], credited=credited, given=given, operators=M["operators"],
                   uses=M["uses"], combine=M.get("combine"), like=M.get("like"), memo=memo, contexts=M["contexts"], ready=ready,
                   holders=holders,
                   committed=committed, step_contexts=step_contexts, least=max(least, M.get("least", 1)),
                   weigh=weigh)


def delivered(M, i, order=None, holders=None):
    """Project i's Delivery from a loaded model M: its records tau_i, accumulated with the dataset's
       operators, its steps executed in order, each job's steps by its contract holder a_j where holders
       gives them, {job: agent}."""
    process = derive(M["selections"][i], M["mu"], M["G"])
    return delivery(i, process, M["G"], M["mu"], M["selections"], M["trace"], M["operators"], order,
                    M["floors"], holders)


def experience(M):
    """Each agent's experience so far at each step, from a loaded model M, in what eligibility measures
       it in, with what is credited by hand (see experience_table)."""
    credited = {(a, s): n for a, steps in M["credited"].items() for s, n in steps.items()}
    return experience_table(M["agents"], M["G"].steps, M["trace"], M["floors"], credited,
                            M["selections"], M["mu"])


def write_model(dataset_id, **parts):
    path = folders().get(dataset_id, DATA / dataset_id)
    for part, obj in parts.items():
        if part not in PARTS:
            raise ValueError(f"unknown model part {part!r}")
        (path / f"{part}.json").write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
