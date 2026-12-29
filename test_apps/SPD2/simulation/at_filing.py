"""Each project's selection as it was known when the project was filed (2026-12-09). The tests read a project's
selection as it ended, so a part added during the work, known only once it happened, is there from the start: an
application with a completion and no offer is one that stopped (the loans' whole-application baseline read its lead
from that). Here a project's selection keeps the instances whose steps' first record came at or before the project's
first record, and those with no steps recorded (the structure), as testing.forecasting.reissue reads the selection when a job
began.

Used by simulation.evaluation (FILED): the project tested is forecast from its selection at filing, by the model and
the baseline alike, and the baseline's reference class is the past projects' selections at filing too, so it matches
on what was known then. The model's past keeps its records as they are: the steps the past projects ran.

   with at_filing(dataset): ...                   every evaluation in the block reads the selections at filing

Or as known some days after a step ended (2026-12-18), for a dataset whose source dates what was expected before its
work began (source/arrivals.json, written by its importer: Washington's intents): a part is known from the day it was
expected or its work began, whichever came first, with the values planned by then; a part expected then and never
done is in, and a node left with nothing under it is out (see expected). The evaluation then shows how the forecast of
the whole project improves as its parts arrive; the work done by that day is not read, only the selection.

   py -m simulation.at_filing <dataset> <metric> <per_fold> after=<step> [days=<n>]
                                                  the evaluation from the selections as known then, saved as
                                                  known-<metric>-after-<step>[-<n>].json in prospectingclaude/
   py -m simulation.at_filing <dataset> <metric> compare
                                                  those saved, beside evaluation-<metric>.json (the selections as they
                                                  ended), on the projects every run forecast"""

import contextlib
import json
import sys
from datetime import datetime, timedelta

import business
import preparation
from business import DATA
from business.structure.specification import read_selection
from simulation import evaluation, results
from testing.checks.derivations import flatten, partial


def selections(M, dataset):
    """{project: its selection at filing}, and how many projects lost a part."""
    trees = json.loads((business.dataset_dir(dataset) /"selections.json").read_text(encoding="utf-8"))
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
        # only what the selection the test reads holds (2026-12-21: "timed only" takes untimed work out, which the
        # tree, read whole, would put back)
        keep = {x["id"] for x, _ in inst if (start(x) is None or start(x) <= began[i]) and x["id"] in S.instances}
        if len(keep) == len(S.instances):
            out[i] = S
        else:
            out[i] = read_selection(partial(tree, keep))
            grew += 1
    return out, grew


def known_by(M, tree, i, t, times):
    """Project i's selection as known at time t (2026-12-09, testing.forecasting.as_known): the instances whose steps had
       begun by t (preparation.step_times), and those with no step timed; the selection itself where none is left
       out."""
    inst = flatten(tree)
    start = lambda x: min((times[(i, s)][0] for s in M["mu"].steps.get(x["node"], ()) if (i, s) in times),
                          default=None)
    keep = {x["id"] for x, _ in inst if start(x) is None or start(x) <= t}
    return M["selections"][i] if len(keep) == len(inst) else read_selection(partial(tree, keep))


def expected(M, tree, i, t, times, events, without=()):
    """Project i's selection as expected at time t, where the source dates what was planned (2026-12-18): events, its
       [{from, node, parent, values}] in order of date. A node is in from its first event or its step's start, with the
       values of its last event by t (none where only its work has begun); one never done is added under its parent;
       one with nothing known of it and nothing under it is out, the root aside. without: nodes left out whatever is
       known of them. One instance a node, as these datasets have."""
    planned = {}
    for e in events:
        if datetime.fromisoformat(e["from"]) <= t and e["node"] not in without:
            planned[e["node"]] = e
    begun = {n for n, ss in M["mu"].steps.items()
             if n not in without and any((i, s) in times and times[(i, s)][0] <= t for s in ss)}

    def walk(x, root=False):
        kids = [k for c in x.get("children", []) if (k := walk(c))]
        n = x["node"]
        if not (root or kids or n in planned or n in begun):
            return None
        return {**x, "children": kids,
                "values": x.get("values", {}) if root else planned[n]["values"] if n in planned else {}}
    out = walk(tree, True)
    have = {x["node"]: x for x, _ in flatten(out)}
    for n, e in planned.items():
        if n not in have:
            over = out
            if e["parent"]:
                if e["parent"] not in have:
                    have[e["parent"]] = {"id": f"{i}-{e['parent']}", "node": e["parent"], "values": {}, "children": []}
                    out["children"].append(have[e["parent"]])
                over = have[e["parent"]]
            have[n] = {"id": f"{i}-{n}", "node": n, "values": e["values"], "children": []}
            over["children"].append(have[n])
    return read_selection(out)


def known_after(dataset, step, days):
    """{project: its selection as expected the given days after the step ended}, the selection as it ended where the
       step is untimed."""
    M = business.load_model(dataset)
    trees = json.loads((business.dataset_dir(dataset) /"selections.json").read_text(encoding="utf-8"))
    events = json.loads((business.dataset_dir(dataset) /"source" / "arrivals.json").read_text(encoding="utf-8"))
    times = preparation.step_times(M)
    given = preparation.settings(dataset)
    timed = evaluation.timed_only(M)["selections"] if given.get("timed only") else M["selections"]
    out = {}
    for i, S in timed.items():
        if (i, step) not in times:
            out[i] = S
            continue
        untimed = {x.node for x in M["selections"][i].instances.values()} - {x.node for x in S.instances.values()}
        out[i] = expected(M, trees[i], i, times[(i, step)][1] + timedelta(days=days), times, events[i], untimed)
    return out


def main(dataset, metric, *how):
    from simulation.prospecting import common, evaluate
    if how == ("compare",):
        saved = sorted(f.name for f in results(dataset).glob(f"known-{metric}-after-*.json"))
        common(dataset, {**{f[len(f"known-{metric}-"):-len(".json")].replace("-", " "): f for f in saved},
                         "as it ended": f"evaluation-{metric}.json"})
        return
    options = dict(h.split("=", 1) for h in how if "=" in h)
    per_fold = next((int(h) for h in how if h.isdigit()), None)
    step, days = options["after"], int(options.get("days", 0))
    known = known_after(dataset, step, days)
    parts = lambda S: sum(bool(M["mu"].steps.get(x.node)) for x in S.instances.values())
    M = business.load_model(dataset)
    print(f"{dataset}: the selections as known {days} days after {step}: {sum(map(parts, known.values())):,} parts "
          f"with steps, {sum(map(parts, M['selections'].values())):,} as they ended")
    held, evaluation.FILED = evaluation.FILED, known
    try:
        evaluate(dataset, f"known-{metric}-after-{step}{f'-{days}' if days else ''}", metric, per_fold)
    finally:
        evaluation.FILED = held


@contextlib.contextmanager
def at_filing(dataset):
    given = preparation.settings(dataset)
    M = evaluation.leaving_out(business.load_model(dataset), given.get("leave out"))   # as the evaluation reads it
    if given.get("timed only"):
        M = evaluation.timed_only(M)
    filed, grew = selections(M, dataset)
    print(f"{dataset}: {grew} of {len(filed)} projects grew after filing", file=sys.stderr, flush=True)
    held, evaluation.FILED = evaluation.FILED, filed
    try:
        yield grew
    finally:
        evaluation.FILED = held


if __name__ == "__main__":
    main(*sys.argv[1:])
