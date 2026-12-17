"""DSLIB IT with the baseline schedule's planned work as descriptors, as in DSLIB construction: the evaluation of
duration three ways, on the same projects, leave-one-out:

   before      the node counts alone (the subsystems), as until now
   cost        and the planned cost, each step's own and the project's total
   both        and the planned duration too, the planner's own estimate of the metric

   py -m simulation.dslib_it.planned               writes data/dslib-it/prospectingclaude/planned.txt"""

import contextlib
import copy
import sys

import business
from simulation import results
from simulation.prospecting import Tee, common, evaluate, model

DATASET, METRIC = "dslib-it", "duration"


def without(name):
    """The selections with descriptor name unbound in every instance, so each other descriptor is read where its node
       serves the step, as with none named in uses."""
    def drop(M):
        selections = copy.deepcopy(M["selections"])
        for sel in selections.values():
            for x in sel.instances.values():
                x.values.pop(name, None)
        return selections
    return drop


def main():
    T = business.load_model(DATASET)["T"]
    counts = {x.id for x in T.nodes.values()}
    # cost: every descriptor but the planned duration, by leaving it unbound (2026-12-17; before, the planned costs
    # named in uses, which since 2026-12-08 reads a named node's descriptor at every step, so no two projects matched)
    runs = {"before": {"uses": {METRIC: counts}}, "cost": {"selections": without("planned duration")}, "both": {}}
    with open(results(DATASET) / "planned.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        for name, change in runs.items():
            with model(**change):
                evaluate(DATASET, f"evaluation-{METRIC}-planned-{name}", METRIC)
        common(DATASET, {n: f"evaluation-{METRIC}-planned-{n}.json" for n in runs})
        plan()


def plan():
    """The plan as the baseline, the whole-project baseline matching no project (no two select the same nodes): the
       project's planned total, cost or duration, as the other projects' median ratio of actual to planned scales
       it, and as a least-squares line through them, on the projects the runs forecast."""
    import json
    import statistics as st
    from simulation.scoring import typical
    M = business.load_model(DATASET)
    saved = json.loads((results(DATASET) / f"evaluation-{METRIC}-planned-cost.json").read_text(encoding="utf-8"))
    actual = {p["project"]: p["actual"] for p in saved["projects"] if p["model"]["0.5"]}
    model = {p["project"]: p["model"]["0.5"] for p in saved["projects"] if p["model"]["0.5"]}
    root = lambda i, k: next(x.values[k] for x in M["selections"][i].instances.values() if k in x.values
                             and x.node == M["T"].root)
    print(f"\nThe plan as the baseline, on the {len(actual)} projects the runs forecast (typical error)")
    if not actual:                                       # none forecast with the planned cost: nothing to compare
        print("  none forecast")
        return
    print(f"  the model with the planned cost: {typical([(actual[i], model[i]) for i in actual]):.0%}")
    for k in ("planned cost", "planned duration"):
        x = {i: root(i, k) for i in actual}
        ratio = [(actual[i], x[i] * st.median(actual[j] / x[j] for j in actual if j != i)) for i in actual]
        line = []
        for i in actual:
            js = [j for j in actual if j != i]
            mx, my = st.mean(x[j] for j in js), st.mean(actual[j] for j in js)
            b = sum((x[j] - mx) * (actual[j] - my) for j in js) / sum((x[j] - mx) ** 2 for j in js)
            line.append((actual[i], my + b * (x[i] - mx)))
        print(f"  the {k}, scaled by the others' ratio: {typical(ratio):.0%}; on a line through them: "
              f"{typical([(a, f) for a, f in line if f > 0]):.0%}")


if __name__ == "__main__":
    main()
