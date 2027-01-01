"""The past without a kind of project (2026-12-29, data/llm/llm-training/SNN.md 69, after a review): whether a crowd
   of one kind entering the shared records spoils the forecasts of another, or matching keeps them apart. In 2025
   the leaderboard filled with merges; the fine-tunes forecast again with every project taking the node (merge) cut
   from each fold's past, model and baseline alike, against the ordinary run with every descriptor
   (descriptors-on-<metric>.json) on the projects both forecast, none of them taking the node. The median error in
   points of each run, the ordinary less the cut with its 95% interval over the projects, and by fold beside the
   node's share of the fold's past.

   Pass mark, fixed before its run: the ordinary run's error no higher than the cut's, the interval of the ordinary
   less the cut ending below +0.25 points, on each of llm-training's six scores, so the merges in the past cost the
   fine-tunes nothing shown.

   py -m testing.evaluation.past_without <dataset> <node> metric=<m>     saves past-without-<node>-<metric>.json and
                                    writes the section "<dataset> <metric> without <node>" of
                                    data/prospectingclaude/past-without.txt"""

import contextlib
import dataclasses
import json
import sys

import business
import preparation
from simulation import across, results
from simulation.descriptors import named
from simulation.prospecting import evaluate
from simulation.scoring import interval, median

BOUND = 0.25


@contextlib.contextmanager
def cut(out):
    """Each fold's tested projects outside out, forecast from its past without out's projects."""
    original = preparation.folds

    def folds(M, given):
        return [dataclasses.replace(f, tested=[i for i in f.tested if i not in out],
                                    past=[r for r in f.past if r.project not in out],
                                    closed={p for p in f.closed if p not in out})
                for f in original(M, given)]
    preparation.folds = folds
    try:
        yield
    finally:
        preparation.folds = original


def forecasts(path):
    """{project: (actual, the model's r 0.5)}, as saved."""
    e = json.loads(path.read_text(encoding="utf-8"))
    return {p["project"]: (p["actual"], p["model"]["0.5"]) for p in e["projects"]
            if isinstance(p.get("actual"), (int, float)) and (p.get("model") or {}).get("0.5") is not None}


def main(dataset, node, *args):
    metric = named(dataset, next(a.split("=", 1)[1] for a in args if a.startswith("metric=")))
    on = results(dataset) / f"descriptors-on-{metric}.json"
    with across("past-without.txt", f"{dataset} {metric} without {node}", [dataset]):
        if not on.is_file():
            print(f"{dataset}: {on.name} not saved")
            return
        M = business.load_model(dataset)
        out = {i for i, sel in M["selections"].items() if any(x.node == node for x in sel.instances.values())}
        given = preparation.settings(dataset)
        shares = {f.name: (sum(r.project in out for r in f.past if r.metric == metric),
                           sum(1 for r in f.past if r.metric == metric)) for f in preparation.folds(M, given)}
        print(f"{dataset} {metric}: {len(out)} projects taking {node}, cut from every fold's past", flush=True)
        label = f"past-without-{node}-{metric.replace(' ', '-')}"
        with cut(out):
            evaluate(dataset, label, metric, None, contexts=False)
        ordinary, without = forecasts(on), forecasts(results(dataset) / f"{label}.json")
        both = sorted(i for i in set(ordinary) & set(without) if i not in out)
        if len(both) < 20:
            print(f"  {len(both)} projects forecast by both runs, too few")
            return
        err = lambda run, ps: median([abs(run[i][0] - run[i][1]) for i in ps])
        lo, hi = interval(both, lambda ps: err(ordinary, ps) - err(without, ps))
        print(f"  on the {len(both)} projects both forecast, none taking {node}: ordinary {err(ordinary, both):.2f} "
              f"points, without {err(without, both):.2f}; the ordinary less the cut "
              f"{err(ordinary, both) - err(without, both):+.2f} ({lo:+.2f} to {hi:+.2f})")
        fold_of = {}
        for f in preparation.folds(M, given):
            for i in f.tested:
                fold_of[i] = f.name
        print(f"  by fold: {node}'s share of the past's records of {metric}; ordinary / without, n")
        for name, (k, n) in shares.items():
            ids = [i for i in both if fold_of.get(i) == name]
            if ids:
                print(f"    {name}: {k / n if n else 0:.2f}; {err(ordinary, ids):.2f} / {err(without, ids):.2f}, "
                      f"{len(ids)}")
        print(f"  pass mark (SNN.md 69) the interval below +{BOUND:.2f}: {'passed' if hi < BOUND else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
