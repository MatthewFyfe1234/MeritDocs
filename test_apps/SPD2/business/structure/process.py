"""The master process G = (N_s, A_sp), its products, the job grouping J, and the qualifications its steps
   require."""

import ast
from dataclasses import dataclass
from types import SimpleNamespace

OUTSIDE = None                                   # the star: source or target outside the process


@dataclass(frozen=True, order=True)
class Qualification:
    """What a step may require of its context to be eligible to execute it, Qual_c(s): one of a kind of
       context, by name, such as a tool's function, a material's certificate or an agent's licence. A
       time's qualification is a window of hours (MasterProcess.windows)."""
    context: str                                 # the kind of context that holds it: "agent", "tool",
                                                 # "material", "time", or any other a dataset names
    name: str


@dataclass
class Step:
    """The smallest unit of work the model forecasts: one step s of N_s, requiring qualifications Qual_c(s)
       of its context. An agent's skillset is its job's, J(s), held as the agent's qualifications (see
       resources.Agent); every other qualification is in requires."""
    id: str
    name: str
    job: str                                     # J(s), the id of its job
    requires: frozenset = frozenset()            # Qual_c(s) beyond the skillset, Qualifications

    @property
    def functions(self):
        """F(s): the tool functions it requires, its tools' qualifications."""
        return frozenset(q.name for q in self.requires if q.context == "tool")


@dataclass
class Job:
    """A group of steps that define one skillset, such as a trade's or a role's: one job j of N_j."""
    id: str
    name: str


@dataclass
class Metric:
    """A recorded property m applicable across the master process's steps and products, and the materials
       and tools they use, numerical or categorical. A step's values y are recorded in the trace, against
       the step executed, and a product's start from a heuristic, a function of descriptors (Arc.heuristics)."""
    name: str
    kind: str                                    # "numerical" or "categorical"
    steps: set | None = None                     # the steps it is measured at, None for every step
    depends: str | None = None                   # the metric it depends on during execution, whose value
                                                 # at the step joins the descriptors in its fit, as a fall
                                                 # in blood pressure on the dose given
    better: str = "less"                         # "less" (time, cost) or "more" (a yield): which way is
                                                 # overrun, so read at Q_r or Q_1-r


@dataclass
class Arc:
    """One arc e of A_sp: carries a product from src(e) to tgt(e), either possibly the star, OUTSIDE."""
    product: str
    src: str | None                              # src(e)
    tgt: str | None                              # tgt(e)
    heuristics: dict                             # {metric name: the function of descriptors giving y_m(e)}, its
                                                 # formula, refined by the product's own records
    carries: frozenset = frozenset()             # the metrics the product carries (2026-12-29): at src(e), a
                                                 # record of one is the product's value, naming the product only
                                                 # where the step also records its own value of that metric, or
                                                 # delivers two products


@dataclass
class MasterProcess:
    """G = (N_s, A_sp): an acyclic directed graph of steps N_s and the step products A_sp between them."""
    steps: dict                                  # N_s, each step by its id
    arcs: list                                   # A_sp
    metrics: dict                                # the metrics, each by its name
    jobs: dict                                   # N_j, each job by its id
    windows: dict = None                         # each time qualification's window, {name: (start hour, end
                                                 # hour)}, a time holding it where its hour lies within


def requirements(steps):
    """Qual(j): the qualifications a set of steps requires, such as a job's, the union of each step's, by the
       kind of context, {context: {name}}; the agents' skillsets under "agent" as the jobs' ids."""
    found = {}
    for s in steps:
        found.setdefault("agent", set()).add(s.job)
        for q in s.requires:
            found.setdefault(q.context, set()).add(q.name)
    return {c: frozenset(names) for c, names in found.items()}


# --------------------------------------------------------------------------------------------------


# A formula is arithmetic over descriptors, each named alone, d, where only one node at the step has a
# descriptor of that name, or with its node, x.d. These functions combine a list of values, a single
# value counting as a list of one
as_list = lambda v: v if isinstance(v, list) else [v]
FUNCTIONS = {"max": lambda v: max(as_list(v)), "min": lambda v: min(as_list(v)),
             "sum": lambda v: sum(as_list(v)), "len": lambda v: len(as_list(v))}


def read_master_process(data):
    """Builds G from its JSON form, {jobs: [{id, name}], steps: [{id, name, job, functions, requires}],
       arcs: [{product, src, tgt, heuristics, carries}], metrics: [{name, kind, steps, depends, better}],
       windows: {name: [start hour, end hour]}}, with src or tgt null for OUTSIDE; a step's functions (its
       tool qualifications, by name) and requires ([{context, name}]), heuristics, the metrics a product
       carries, a metric's steps, what it depends on, which way is better and the windows optional."""
    jobs = {item["id"]: Job(item["id"], item["name"]) for item in data["jobs"]}
    steps = {item["id"]: Step(item["id"], item["name"], item["job"],
                              frozenset(Qualification("tool", f) for f in item.get("functions", []))
                              | {Qualification(q["context"], q["name"]) for q in item.get("requires", [])})
             for item in data["steps"]}
    metrics = {item["name"]: Metric(item["name"], item["kind"],
                                    set(item["steps"]) if "steps" in item else None, item.get("depends"),
                                    item.get("better", "less"))
               for item in data.get("metrics", [])}
    arcs = [Arc(a["product"], a["src"], a["tgt"], a.get("heuristics", {}), frozenset(a.get("carries", ())))
            for a in data["arcs"]]
    carried = {}                                 # a product, its source and name, carries the same on every arc
    for e in arcs:
        if carried.setdefault((e.src, e.product), e.carries) != e.carries:
            raise ValueError(f"master process: {e.product!r} from {e.src!r} carries different metrics on its arcs")
    windows = {name: tuple(hours) for name, hours in data.get("windows", {}).items()}
    return MasterProcess(steps, arcs, metrics, jobs, windows)


def formula_names(formula):
    """The descriptors a formula reads, each as (node id, descriptor name): one named alone, d, as
       (None, d), and one named with its node, x.d, as (x, d)."""
    tree = ast.parse(formula, mode="eval")
    qualified = [n for n in ast.walk(tree) if isinstance(n, ast.Attribute)]
    nodes = {id(n.value) for n in qualified}
    return ({(n.value.id, n.attr) for n in qualified}
            | {(None, n.id) for n in ast.walk(tree)
               if isinstance(n, ast.Name) and n.id not in FUNCTIONS and id(n) not in nodes})


def evaluate(formula, D):
    """A formula evaluated at descriptor values D, {(node id, descriptor name): list of values}, a
       value for each instance that binds it, a single value given alone. None where a descriptor it
       reads is not bound in D. The formula is taken to be only arithmetic, as checks.check_formula
       ensures on loading."""
    values = {}
    for x, d in formula_names(formula):
        found = [v for (y, name), v in D.items() if name == d and x in (None, y)]
        if len(found) != 1:
            return None
        value = found[0][0] if len(found[0]) == 1 else found[0]
        if x is None:
            values[d] = value
        else:
            setattr(values.setdefault(x, SimpleNamespace()), d, value)
    return eval(formula, {"__builtins__": {}, **FUNCTIONS}, values)
