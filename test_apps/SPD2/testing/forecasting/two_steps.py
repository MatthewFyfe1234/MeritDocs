"""Two steps along the lineage (2026-12-29, SNN.md 56): whether forecasting through the network beats looking up one
   ancestor. On the chains of a project, its one base and that base's one base (the base node's descriptor naming the
   base's project, testing.forecasting.lineage's SOURCES), the project and its base forecast in the saved run with
   every descriptor and the grandparent scored: the project forecast through the chain, its base's forecast plus the
   project's forecast change over its base's score (each at r 0.5), so the base's own score unused, against the copy
   of the grandparent's score. The one-step forecast, the project's own, and the copy of the base's score beside. The
   median |actual - forecast| in the score's points, each less the copy of the grandparent with its 95% interval over
   the chains resampled. Reads the saved run, no forecast rerun.

   py -m testing.forecasting.two_steps <dataset> <metric>     writes the section "<dataset> <metric>" of
                                    data/prospectingclaude/two-steps.txt"""

import sys

import business
from simulation import Outdated, across, saved_runs
from simulation.descriptors import named
from simulation.scoring import interval, median
from testing.forecasting.lineage import SOURCES
from testing.forecasting.siblings import bases

LEAST = 20                                               # chains, the fewest read


def main(dataset, metric):
    metric = named(dataset, metric)
    name = f"descriptors-on-{metric}.json"
    with across("two-steps.txt", f"{dataset} {metric}", [dataset]):
        try:
            run = saved_runs(dataset, [name])[name]
        except Outdated as e:
            print(f"{dataset} {metric}: {name} not scored, {e}")
            return
        M = business.load_model(dataset)
        of = bases(M, SOURCES[dataset])
        actual = {}                                      # each project's score, as its records give it
        for r in M["trace"]:
            if r.metric == metric and isinstance(r.value, (int, float)):
                actual[r.project] = r.value
        forecast = {p["project"]: p["model"]["0.5"] for p in run["projects"]
                    if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None}
        one = lambda i: next(iter(of[i])) if len(of.get(i, ())) == 1 else None
        chains = [(i, b, g) for i in forecast if (b := one(i)) in forecast and (g := one(b)) in actual
                  and i in actual and b in actual]
        print(f"{dataset} {metric}: {len(chains)} chains of a project, its one base and that base's one base, the "
              f"project and its base forecast in {name}, the grandparent scored")
        if len(chains) < LEAST:
            print(f"  too few (under {LEAST})")
            return
        rules = {"through the chain": lambda i, b, g: forecast[b] + forecast[i] - actual[b],
                 "one step": lambda i, b, g: forecast[i],
                 "copy of the base": lambda i, b, g: actual[b],
                 "copy of the grandparent": lambda i, b, g: actual[g]}
        err = lambda rule, cs: median([abs(actual[i] - rules[rule](i, b, g)) for i, b, g in cs])
        first = "copy of the grandparent"
        print(f"  the median |actual - forecast| in points, each less the {first}:")
        for rule in rules:
            line = f"    {rule}: {err(rule, chains):.2f}"
            if rule != first:
                lo, hi = interval(chains, lambda cs: err(rule, cs) - err(first, cs))
                line += f"; {err(rule, chains) - err(first, chains):+.2f} ({lo:+.2f} to {hi:+.2f})"
                if rule == "through the chain":
                    mark = "passed" if hi < 0 else "not passed"
            print(line)
        print(f"  pass mark through the chain below the copy of the grandparent, its interval below zero: {mark}")


if __name__ == "__main__":
    main(*sys.argv[1:])
