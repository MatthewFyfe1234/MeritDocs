"""SPD2 business layer.

Each dataset lives in data/<id>/, or in a group's folder, data/<group>/<id>/ (folders): dataset.json (its name and
settings, such as which metrics accumulate along paths) and the model's JSON files, PARTS, written with write_model().

list_datasets()        the datasets, as [{id, name, credit}]
load_model(id)         one dataset's model, checked (see checks) and read
load_derivation(id, i) project i's process G_T-hat, derived from its selection
load_project(id, i, r) project i of a dataset as offered, an Offer (see project.project)
offer(M, selections, i, r)  project i's Offer from a loaded model, at time t given what is committed
choose(M, candidates, r, pi)  alternatives or process variants in order of preference by priorities pi
step_forecast(M, i, s, m)  one step's forecast as the offer makes it, in an agent's or another context if asked
rank_agents(M, i, s, agents)  agents in order of preference at a step, as the offer ranks a job's eligible agents
delivered(M, i, order) project i's recorded values, accumulated (see project.delivery)
deviated(M, i, r)      project i's complete steps that deviate, each judged as known when its inputs were recorded
exposure(M)            each agent's exposure n_a(s) so far at each step

A project as the model holds it, Project_i = (T-hat, {(C(j), a_j)}, tau_i), is project.Project (see
project.holding); its Offer and Delivery are derived from it.
"""

import gc
import hashlib
import importlib
import json
import os
import pickle
import statistics
from pathlib import Path

from business import implementation
from business.implementation import contexts
from business.implementation.combining import Weighted
from business.implementation.contexts import CONTEXT_K
from business.implementation.fitting.refining import refined
from business.analysis.accumulation import TIME
from business.analysis.exposure import exposure_table
from business.analysis.trace import read_trace
from business.checks import check_dataset
from business.project import deviations, delivery, project
from business.analysis.forecasting import DEPENDS, DrawnOn, delivered_value, descriptor_values, recorded_value
from business.implementation.sampling import SAMPLES
from business.structure.derivation import derive
from business.structure.mapping import read_mapping
from business.structure.process import OUTSIDE, evaluate, read_master_process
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
                M = {**M, "operators": _operators(settings), "combine": _combine(settings)}
                _fitting(M, settings)
                return M
    except (OSError, EOFError, pickle.UnpicklingError):
        pass
    M = _read_model(dataset_id, path)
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


def _fitting(M, settings):
    """The dataset's implementation choices (business.implementation: fitting, sampling, risk), on T, where the
       forecast reads them wherever it is called (see distribution), with the like cases each metric's forecast needs
       and the heuristic weight, k, a given forecast refined by the records (see refining), replaced by them where
       none."""
    M["T"].implementation = {k: settings[k] for k in implementation.PARTS if k in settings}
    fitting = settings.get("fitting", {})
    like = fitting.get("matching", {}).get("like cases", {})
    M["like"] = {m: like for m in M["G"].metrics} if isinstance(like, int) else like
    M["heuristic"] = fitting.get("refining", {}).get("heuristic weight")


def _operators(settings):
    """Each accumulated metric's Operators, named in dataset.json."""
    return {m: OPERATORS[name] for m, name in settings.get("operators", {}).items()}


# how a numerical descriptor's values over several instances of its node combine for a metric (see distribution)
COMBINE = {"sum": sum, "mean": statistics.fmean, "max": max, "min": min,
           "recipe": Weighted("recipe weight")}          # 2026-12-29, SNN.md 105: by a merge's recipe (combining)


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
    M = {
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
        "floors": read_floors(parts.get("floors", {}), "descriptor"),   # on exposure, {node: [(descriptor, floor)]}
        "performance": read_floors(parts.get("floors", {}), "metric"),  # on performance, {node: [(metric, floor)]}
        "credited": parts.get("credited", {}),           # n-tilde_a(s), exposure credited by hand: {agent: {step: amount}}
        "given": parts.get("given", {}),                 # given forecasts: {step: {metric: value}}
        "operators": _operators(settings),
        "combine": _combine(settings),
        "drawn": (drawn := read_drawn(settings.get("uses", {}), settings.get("drawn", {}), G)),   # P(s): the
                                                         # products each metric's fit draws on
        "uses": read_uses(settings.get("uses", {}), G, drawn),
        "contexts": settings.get("contexts", {}).get("steps", {}),     # {step: context name} (see contexts.CONTEXTS)
        "least": settings.get("contexts", {}).get("least", 1),         # the past projects a context needs, the wider
                                                         # one's forecast below it (see contexts.in_context_or_wider)
        "records": settings.get("records", {}),          # how the records are dated
    }
    # a time context reads a past record's time as when its step became ready, as the current project's ready time
    # is read (see deviated): so only where the records are dated at their step's start (2026-12-29)
    if M["contexts"] and M["records"].get("dated") != "start":
        raise ValueError(f"{dataset_id}: time contexts need records dated at their step's start (dataset.json records)")
    _fitting(M, settings)                                # like cases and the heuristic weight among them
    return M


def read_uses(given, G, drawn=None):
    """What influences each metric, from dataset.json's {metric: [input]}, where none is given all that
       the step's nodes carry: each input a descriptor, "node.descriptor", the metric it depends on, by
       its name, or a node, by its id, for the number of its instances (see distribution); with the metrics
       of the products it draws on, drawn (see read_drawn)."""
    uses = {}
    for m, inputs in given.items():
        if m not in G.metrics:
            raise ValueError(f"dataset.json uses: {m!r} is not a metric")
        uses[m] = {(DEPENDS, k) if k == G.metrics[m].depends else tuple(k.split(".", 1)) if "." in k else k
                   for k in inputs if isinstance(k, str)}
        uses[m] |= {(DEPENDS, d) for d in (drawn or {}).get(m, ())}
    return uses


def read_drawn(uses, given, G):
    """P(s) for each metric, {metric: [DrawnOn]}, from dataset.json's "drawn", {metric: [input]}, each input
       {"product": name, "metric": name} naming a product whose metric the fit draws on, a DrawnOn for each step
       delivering it; an empty list, none (2026-12-29). A metric drawn leaves out: an input of that form among its
       uses, as before; else every metric the products carry (every_drawn; 2026-12-29, as SNN's Fit: before,
       none)."""
    found = {}
    for m in G.metrics:
        if m in given:
            named = [d for k in given[m] for d in drawn_on(m, k, G)]
        else:
            named = [d for k in uses.get(m, ()) if isinstance(k, dict) for d in drawn_on(m, k, G)] or every_drawn(G)
        if named:
            found[m] = named
    return found


def every_drawn(G):
    """Every numerical metric each product carries (Arc.carries), as DrawnOns: P(s) where a dataset narrows it
       to none; each joins the fit at the steps its product reaches (see project.drawn_at)."""
    return sorted({DrawnOn(e.src, c, e.product, True) for e in G.arcs if e.src is not OUTSIDE
                   for c in e.carries if c in G.metrics and G.metrics[c].kind == "numerical"})


def drawn_on(m, k, G):
    """The DrawnOns one input of metric m's uses names (see read_drawn)."""
    if G.metrics.get(k.get("metric")) is None or G.metrics[k["metric"]].kind != "numerical":
        raise ValueError(f"dataset.json uses: {m!r} draws on {k.get('metric')!r}, not a numerical metric")
    found = {DrawnOn(e.src, k["metric"], k["product"], k["metric"] in e.carries) for e in G.arcs
             if e.product == k.get("product") and e.src is not OUTSIDE}
    if not found:
        raise ValueError(f"dataset.json uses: {m!r} draws on {k.get('product')!r}, which no step delivers")
    return sorted(found)


def read_floors(given, kind):
    """The criteria of one kind from floors.json, {node: [(name, floor)]}: kind "descriptor", floors on exposure,
       or "metric", floors on performance. A node's entry is one criterion, {descriptor or metric, floor}, or a
       list of them, such as an exposure floor beside performance floors."""
    found = {}
    for x, f in given.items():
        for c in (f if isinstance(f, list) else [f]):
            if kind in c:
                found.setdefault(x, []).append((c[kind], c["floor"]))
    return found


def load_derivation(dataset_id, i):
    """Project i's process G_T-hat, derived from its selection."""
    M = load_model(dataset_id)
    return derive(M["selections"][i], M["mu"], M["G"])


def load_project(dataset_id, i, r):
    """Project i of a dataset as offered, its Offer, read at the tolerated risk 1 - r."""
    M = load_model(dataset_id)
    return offer(M, M["selections"], i, r)


def offer(M, selections, i, r, memo=None, ready=None, holders=None, committed=None, step_contexts=None, least=1,
          weigh=None, priorities=None):
    """Project i's Offer from a loaded model M, its selection among selections (a new project's
       included), read at the tolerated risk 1 - r, with the dataset's floors lambda_x,d, credited exposure
       n-tilde_a(s), given forecasts and contexts, each step with a context c forecast in it once ready,
       ready giving when its steps became ready, {step: time}, holders each job's contract holder a_j
       once taken, {job: agent}, and committed the values recorded at the steps complete, K_t, {step:
       {metric: value}}, for the project's forecasts at time t, X_m^t, and step_contexts further
       contexts read from the trace at a step, filtered with a fallback below least past projects or
       weighted against the wider context at h / (h + weigh) (see project.project), and priorities pi,
       {metric: share}, putting each job's eligible agents in order of preference. A given
       forecast is a number, or a formula over descriptors read at the step's values in this project,
       D(s, i), as an estimate that scales with size, refined by the records where the dataset sets a
       heuristic weight. The products each fit draws on, P(s), floors on performance, and the tools and
       materials qualified at each step are the dataset's."""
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
                   weigh=weigh, drawn=M.get("drawn"), heuristic=M.get("heuristic"),
                   performance=M.get("performance"), priorities=priorities, tools=M.get("tools"),
                   materials=M.get("materials"))


def drawn_inputs(M, i, s, m, memo=None):
    """P(s) for metric m at step s of project i from its records, ([DrawnOn], [value]): each DrawnOn the dataset's
       drawn names for m whose product reaches s from another of the project's steps (as project.drawn_at), with
       its value there, the project's own records at the delivering step (forecasting.delivered_value), those not
       recorded left out. memo, where given, keeps the project's process and own records."""
    drawn = M.get("drawn", {}).get(m)
    if not drawn:
        return [], []
    memo = {} if memo is None else memo
    key = ("drawn inputs", id(M), i)
    if key not in memo:
        memo[key] = (derive(M["selections"][i], M["mu"], M["G"]), [r for r in M["trace"] if r.project == i])
    process, own = memo[key]
    P = importlib.import_module("business.project")
    names, values = [], []
    for d in sorted(set(drawn), key=lambda d: (d.step, d.metric, str(d.product))):
        if not any(e.product == d.product and e.src == d.step and e.src in process.steps and e.src != s
                   and P.reaches(e, s, process.steps, M["G"]) for e in M["G"].arcs):
            continue
        y = delivered_value(own, d, i, M["selections"])
        if isinstance(y, (int, float)):
            names.append(d)
            values.append(y)
    return names, values


def step_forecast(M, i, s, m, trace=None, context=None, agent=None, memo=None, samples=SAMPLES, seed=0, at=None,
                  k=CONTEXT_K, further=()):
    """y_m(s) for step s of project i, sample by sample, as the offer forecasts one step: from trace (the model's
       where not given), with the dataset's uses, combine and like cases, its given forecast (refined by the records
       where it sets a heuristic weight), and the metric depended on read at its value recorded at the step in
       project i, or at; in context, a context(record), where given; with agent, in that agent's context, its
       records weighted against everyone's at h / (h + k) (see contexts.agent_samples); then each of further, [(name,
       context(record))], a further context such as who handed the work on, weighted in turn against what came
       before at h / (h + k), h its past projects at the step, as the offer weighs step_contexts (see
       contexts.weighted); name keeps each context's records in the memo. None where there is none. The products
       drawn on, P(s), as the offer reads them once their steps are complete (2026-12-29; before, read by the offer
       alone): the project's own records at the steps delivering them, before s in its process, each joining the
       fit where recorded (see drawn_inputs). The forecast is read through business.project's distribution, so a
       test's change to it applies."""
    P = importlib.import_module("business.project")
    trace = M["trace"] if trace is None else trace
    metric = M["G"].metrics[m]
    given = M["given"].get(s, {}).get(m)
    if isinstance(given, str):
        given = evaluate(given, descriptor_values(s, i, M["selections"], M["mu"]))
    if metric.depends is not None and at is None:
        own = [r for r in M["trace"] if r.project == i and r.step == s]
        at = tuple(recorded_value(own, s, i, d) for d in P._dependence(metric.depends))
        if None in at:
            return None
        at = at[0] if len(at) == 1 else at
    depends = metric.depends
    names, values = drawn_inputs(M, i, s, m, memo)
    if names:
        before = P._dependence(depends)
        depends = tuple(before) + tuple(names)
        at = (tuple(at) if len(before) > 1 else (at,) if before else ()) + tuple(values)
    options = dict(uses=M["uses"].get(m), combine=M.get("combine", {}).get(m), like=M.get("like", {}).get(m),
                   given=given, depends=depends, at=at)
    found = P.distribution(s, m, i, trace, M["selections"], M["mu"], M["T"], context, memo=memo, samples=samples,
                           seed=seed, **options)
    if found is not None and given is not None and M.get("heuristic") is not None:
        found = refined(found, given, contexts.matching(s, None, i, trace, {} if memo is None else memo, m),
                        M["heuristic"], f"heuristic|{s}|{m}")
    memo = {} if memo is None else memo
    if found is not None and agent is not None:
        found = contexts.agent_samples(s, m, agent, found, i, trace, M["selections"], M["mu"], M["T"], context, memo,
                                       k, **options)
    for name, test in further:
        if found is None:
            break
        joined = contexts.context_of(memo, ("further", s, name), test, context)
        found = contexts.weighted(s, m, found, joined, contexts.matching(s, joined, i, trace, memo, m), i, trace,
                                  M["selections"], M["mu"], M["T"], memo, k, f"{name} {s}", **options)
    return found


def rank_agents(M, i, s, agents, r=0.5, priorities=None, trace=None, memo=None, also=None):
    """The agents in order of preference at step s of project i, [(agent, V(a))], lowest first, as the offer puts
       a job's eligible agents (see project.project's priorities): each one's forecast of each metric in pi at the
       step in its own context (see step_forecast's agent), read at r (1 - r where more is better), valued against
       everyone's forecast there by priorities pi (see choosing.value); pi the metric the dataset lists first
       alone where not given. also gives what is known of each agent beyond the step's metrics, {agent: {name:
       value}}, such as its projects' outcomes, each valued against the agents' median, less being better. An
       agent without a forecast of every metric in pi is left out."""
    from business.analysis.choosing import preferred
    from business.analysis.forecasting import level, percentile
    G, also = M["G"], also or {}
    pi = priorities or {next(m for m in G.metrics if G.metrics[m].kind == "numerical"): 1.0}
    better = {m: G.metrics[m].better if m in G.metrics else "less" for m in pi}
    memo = {} if memo is None else memo
    read = lambda f, m: None if f is None else percentile(f, level(r, better[m]))
    typical = {m: read(step_forecast(M, i, s, m, trace, memo=memo), m) for m in pi if m in G.metrics}
    for m in pi:
        if m not in G.metrics and (ys := [also[a][m] for a in agents if m in also.get(a, {})]):
            typical[m] = statistics.median(ys)
    options = {}
    for a in agents:
        found = {m: read(step_forecast(M, i, s, m, trace, agent=a, memo=memo), m) for m in pi if m in G.metrics}
        if all(v is not None for v in found.values()):
            options[a] = {**found, **{m: v for m, v in also.get(a, {}).items() if m in pi}}
    return preferred(options, pi, better, typical)


def choose(M, candidates, r, pi, memo=None):
    """The alternatives a need leaves open, or process variants (an option node beside another, with steps of
       its own), in order of preference, [(name, V(o))]: candidates gives each alternative's selection, {name:
       Selection}, each offered as a new project from the trace, and valued by the project's own value for
       each metric, read at r, against the alternatives' median (see choosing.preferred). A variant trialled
       beside the work it would replace is valued on the same trace, so neither gains from the period."""
    from business.analysis.choosing import preferred
    options = {}
    memo = {} if memo is None else memo
    for name, S in candidates.items():
        i = f"choice {name}"
        found = offer(M, {**M["selections"], i: with_derived(S, M["T"])}, i, r, memo)
        options[name] = found.value
    better = {m: M["G"].metrics[m].better for m in M["G"].metrics}
    return preferred(options, pi, better)


def delivered(M, i, order=None, holders=None):
    """Project i's Delivery from a loaded model M: its records tau_i, accumulated with the dataset's
       operators, its steps executed in order, each job's steps by its contract holder a_j where holders
       gives them, {job: agent}."""
    process = derive(M["selections"][i], M["mu"], M["G"])
    return delivery(i, process, M["G"], M["mu"], M["selections"], M["trace"], M["operators"], order,
                    M["floors"], holders)


def deviated(M, i, r, memo=None):
    """The complete steps of project i that deviate, {step: [metric]} (see project.deviations), each judged in
       the context known when its inputs were recorded: forecast with the values recorded at the steps before
       it in G_T-hat committed, and, where it has a context, ready at its own first record, its start, as a past
       record's time is read (2026-12-29; before, the last record of its inputs, their start, not their delivery)."""
    G, d = M["G"], delivered(M, i)
    process = derive(M["selections"][i], M["mu"], G)
    into = {v: {u for u, w in process.precedence if w == v} for v in process.steps}
    before = {}

    def ancestors(v):
        if v not in before:
            before[v] = set().union(*({u} | ancestors(u) for u in into[v])) if into[v] else set()
        return before[v]
    times = {}
    for rec in M["trace"]:
        if rec.project == i and rec.time is not None and rec.step in process.steps:
            times[rec.step] = min(times.get(rec.step, rec.time), rec.time)
    groups = {}                                          # the steps judged on the same records, forecast once
    for s in d.recorded:
        groups.setdefault(frozenset(ancestors(s) & set(d.recorded)), []).append(s)
    memo = {} if memo is None else memo
    found = {}
    for known, steps in sorted(groups.items(), key=lambda kv: sorted(kv[1])):
        ready = {s: times[s] for s in steps if s in times}
        offered = offer(M, M["selections"], i, r, memo, ready=ready or None,
                        committed={u: d.recorded[u] for u in known})
        found.update(deviations(offered, {s: d.recorded[s] for s in steps}, r, G))
    return found


def exposure(M):
    """Each agent's exposure so far at each step, from a loaded model M, in what eligibility measures
       it in, with what is credited by hand (see exposure_table)."""
    credited = {(a, s): n for a, steps in M["credited"].items() for s, n in steps.items()}
    return exposure_table(M["agents"], M["G"].steps, M["trace"], M["floors"], credited,
                          M["selections"], M["mu"])


def write_model(dataset_id, **parts):
    path = folders().get(dataset_id, DATA / dataset_id)
    for part, obj in parts.items():
        if part not in PARTS:
            raise ValueError(f"unknown model part {part!r}")
        (path / f"{part}.json").write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
