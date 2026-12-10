"""Each project's selection as it was known when the project was filed (2026-12-09). The tests read a project's
selection as it ended, so a part added during the work, known only once it happened, is there from the start: an
application with a completion and no offer is one that stopped (the loans' whole-application baseline read its lead
from that). Here a project's selection keeps the instances whose steps' first record came at or before the project's
first record, and those with no steps recorded (the structure), as simulation.reissue reads the selection when a job
began.

Used by simulation.evaluation (FILED): the project tested is forecast from its selection at filing, by the model and
the baseline alike, and the baseline's reference class is the past projects' selections at filing too, so it matches
on what was known then. The model's past keeps its records as they are: the steps the past projects ran.

   with at_filing(dataset): ...                   every evaluation in the block reads the selections at filing"""

import contextlib
import json
import sys

import business
from business import DATA
from business.structure.specification import read_selection
from simulation import evaluation
from simulation.derivations import flatten, partial


def selections(M, dataset):
    """{project: its selection at filing}, and how many projects lost a part."""
    trees = json.loads((DATA / dataset / "selections.json").read_text(encoding="utf-8"))
    first, began = {}, {}
    for r in M["trace"]:
        if r.time:
            t = str(r.time)
            began[r.project] = min(began.get(r.project, t), t)
            k = (r.project, r.step)
            first[k] = min(first.get(k, t), t)
    out, grew = {}, 0
    for i, S in M["selections"].items():
        tree = trees.get(i, trees.get(str(i)))
        if tree is None or i not in began:
            out[i] = S
            continue
        inst = flatten(tree)
        start = lambda x: min((first[(i, s)] for s in M["mu"].steps.get(x["node"], ()) if (i, s) in first),
                              default=None)
        keep = {x["id"] for x, _ in inst if start(x) is None or start(x) <= began[i]}
        if len(keep) == len(inst):
            out[i] = S
        else:
            out[i] = read_selection(partial(tree, keep))
            grew += 1
    return out, grew


def known_by(M, tree, i, t, times):
    """Project i's selection as known at time t (2026-12-09, simulation.as_known): the instances whose steps had
       begun by t (preparation.step_times), and those with no step timed; the selection itself where none is left
       out."""
    inst = flatten(tree)
    start = lambda x: min((times[(i, s)][0] for s in M["mu"].steps.get(x["node"], ()) if (i, s) in times),
                          default=None)
    keep = {x["id"] for x, _ in inst if start(x) is None or start(x) <= t}
    return M["selections"][i] if len(keep) == len(inst) else read_selection(partial(tree, keep))


@contextlib.contextmanager
def at_filing(dataset):
    M = business.load_model(dataset)
    filed, grew = selections(M, dataset)
    print(f"{dataset}: {grew} of {len(filed)} projects grew after filing", file=sys.stderr, flush=True)
    held, evaluation.FILED = evaluation.FILED, filed
    try:
        yield grew
    finally:
        evaluation.FILED = held
