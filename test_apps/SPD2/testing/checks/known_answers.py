"""Known-answer checks on business/ (2026-11-29): small cases built here, each with an answer worked out by hand, so a
change to the model that alters what it computes shows at once, whatever the datasets do. Nothing is read from data/.

   accumulation    two steps side by side feeding a third: time along the paths is the longer side plus the third,
                   the steps' sum all three
   into star       a step that passes nothing on counts in the project's value: one whose product goes on only to
                   a skipped step, and a tidying step with no outgoing product
   job order       two steps of one job, unordered in the process, run one after the other once the job's order is
                   added; steps of different jobs stay unordered
   skipped step    a step a selection does not bring passes its product on: the path runs through it
   derivation      a selection brings exactly the steps its nodes map to, a child's with its parent's
   descriptor steps  a descriptor naming the step it informs is read at that step and not at its node's other step
   fallback        with no past record at a step, no forecast, unless one is given, which is then taken
   resampling      with too few past records to fit, the forecast is the past values resampled
   checks          a cyclic process, and a derived descriptor reading one not on its node or above it, are
                   rejected

   py -m testing.checks.known_answers      prints each check, passed or failed; exits 1 if any fails"""

import sys

from business.analysis.accumulation import TIME, accumulate, add_job_orders, product_values, total
from business.analysis.forecasting import distribution
from business.analysis.trace import read_trace
from business.checks import check_master_process, check_master_specification
from business.structure.derivation import ProjectProcess, derive
from business.structure.mapping import read_mapping
from business.structure.process import OUTSIDE, read_master_process
from business.structure.specification import read_master_specification, read_selection

PROCESS = {"jobs": [{"id": "J", "name": "J"}, {"id": "K", "name": "K"}],
           "steps": [{"id": "a", "name": "a", "job": "J"}, {"id": "b", "name": "b", "job": "J"},
                     {"id": "c", "name": "c", "job": "K"}],
           "arcs": [{"product": "in", "src": None, "tgt": "a"}, {"product": "in", "src": None, "tgt": "b"},
                    {"product": "pa", "src": "a", "tgt": "c"}, {"product": "pb", "src": "b", "tgt": "c"},
                    {"product": "out", "src": "c", "tgt": None}],
           "metrics": [{"name": "t", "kind": "numerical"}]}
SPEC = {"id": "root", "name": "Root", "steps": ["c"], "descriptors": [{"name": "size", "kind": "numerical"}],
        "children": [{"id": "x", "name": "X", "steps": ["a", "b"],
                      "descriptors": [{"name": "plan a", "kind": "numerical", "steps": ["a"]}], "children": []},
                     {"id": "y", "name": "Y", "steps": [], "descriptors": [], "children": []}]}


def selection(i, size, plan, with_x=True):
    kids = [{"id": f"{i}-x", "node": "x", "values": {"plan a": plan}, "children": []}] if with_x else []
    return read_selection({"id": f"{i}-root", "node": "root", "values": {"size": size}, "children": kids})


def record(i, s, v):
    return {"project": i, "step": s, "time": None, "agents": None, "tools": None, "materials": None, "metric": "t",
            "value": v}


CHECKS = []


def check(f):
    CHECKS.append(f)
    return f


@check
def accumulation():
    p = ProjectProcess({"a", "b", "c"}, {("a", "c"), ("b", "c")})
    own = {"a": [3.0], "b": [5.0], "c": [2.0]}
    products = {(OUTSIDE, "a"): 0, (OUTSIDE, "b"): 0, ("a", "c"): 0, ("b", "c"): 0, ("c", OUTSIDE): 0}
    X, value = accumulate(p, own, products, TIME)
    return value == [7.0] and X["c"] == [7.0] and total(own, {"a", "b", "c"}) == [10.0]


@check
def into_star():
    """X_m(star) takes in each step that passes nothing on. a alone, its product pa going on only to the skipped
       c (as the generic dataset's i3 and i4): the project's time is a's, 3, not 0. And a tidying step d, fed from
       outside and passing nothing on, taking 9 beside a-b-c's 7: the project's time is 9."""
    G = read_master_process(PROCESS)
    alone = ProjectProcess({"a"}, set())
    _, skipped = accumulate(alone, {"a": [3.0]}, product_values(alone, G, "t", TIME, lambda e: None), TIME)
    p = ProjectProcess({"a", "b", "c", "d"}, {("a", "c"), ("b", "c")})
    own = {"a": [3.0], "b": [5.0], "c": [2.0], "d": [9.0]}
    products = {(OUTSIDE, "a"): 0, (OUTSIDE, "b"): 0, (OUTSIDE, "d"): 0, ("a", "c"): 0, ("b", "c"): 0,
                ("c", OUTSIDE): 0}
    _, tidied = accumulate(p, own, products, TIME)
    return skipped == [3.0] and tidied == [9.0]


@check
def job_order():
    G = read_master_process(PROCESS)
    ordered = add_job_orders(ProjectProcess({"a", "b", "c"}, {("a", "c"), ("b", "c")}), G)
    return ("a", "b") in ordered.precedence and ("a", "c") in ordered.precedence and ("c", "a") not in ordered.precedence


@check
def skipped_step():
    G = read_master_process({**PROCESS, "arcs": PROCESS["arcs"] + [{"product": "pc", "src": "a", "tgt": "b"}]})
    p = derive(selection("p", 1, 1), read_mapping(SPEC), G)
    return {"a", "b", "c"} == set(p.steps) and ("a", "b") in p.precedence


@check
def derivation():
    G, mu = read_master_process(PROCESS), read_mapping(SPEC)
    return (set(derive(selection("p", 1, 1), mu, G).steps) == {"a", "b", "c"}
            and set(derive(selection("q", 1, 1, with_x=False), mu, G).steps) == {"c"})


def past(values):
    sels = {f"p{k}": selection(f"p{k}", 1, v) for k, v in enumerate(values)}
    sels["new"] = selection("new", 1, 20)
    trace = read_trace([record(f"p{k}", s, v) for k, v in enumerate(values) for s in ("a", "b")])
    return sels, trace


@check
def descriptor_steps():
    """At a, value = 2 x plan; at b the plan is not read, so b's forecast is the past values' alone."""
    T, mu = read_master_specification(SPEC), read_mapping(SPEC)
    sels, _ = past([10, 20, 30, 40, 50])
    trace = read_trace([record(f"p{k}", "a", 2 * v) for k, v in enumerate([10, 20, 30, 40, 50])]
                       + [record(f"p{k}", "b", v) for k, v in enumerate([10, 20, 30, 40, 50])])
    a = distribution("a", "t", "new", trace, sels, mu, T, samples=200)
    b = distribution("b", "t", "new", trace, sels, mu, T, samples=200)
    return all(abs(x - 40) < 1e-6 for x in a) and set(round(x) for x in b) <= {10, 20, 30, 40, 50}


@check
def fallback():
    T, mu = read_master_specification(SPEC), read_mapping(SPEC)
    sels, _ = past([10, 20])
    empty = read_trace([])
    return (distribution("a", "t", "new", empty, sels, mu, T) is None
            and distribution("a", "t", "new", empty, sels, mu, T, given=7.0, samples=5) == [7.0] * 5)


@check
def resampling():
    """One past project, so nothing to fit: its value, every sample."""
    T, mu = read_master_specification(SPEC), read_mapping(SPEC)
    sels, trace = past([12])
    return set(distribution("b", "t", "new", trace, sels, mu, T, samples=50)) == {12}


@check
def checks():
    rejected = 0
    for bad in ({**PROCESS, "arcs": PROCESS["arcs"] + [{"product": "back", "src": "c", "tgt": "a"}]},):
        try:
            check_master_process(bad)
        except ValueError:
            rejected += 1
    # a derived descriptor reading one on neither its node nor above it (2026-12-07; before, a descriptor
    # informing a step outside its node's subtree, which the paper now allows, D(s, i) taking any instance)
    wrong = {**SPEC, "children": [{**SPEC["children"][0], "descriptors": [{"name": "p", "kind": "numerical",
                                                                         "formula": "2 * nowhere"}]}]}
    try:
        check_master_specification(wrong)
    except ValueError:
        rejected += 1
    return rejected == 2


def main():
    failed = 0
    for f in CHECKS:
        try:
            ok = f()
        except Exception as e:                           # a check that errors has failed
            ok, why = False, f" ({type(e).__name__}: {e})"
        else:
            why = ""
        failed += not ok
        print(f"  {'passed' if ok else 'FAILED'}  {f.__name__}{why}")
    print(f"{len(CHECKS) - failed} of {len(CHECKS)} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
