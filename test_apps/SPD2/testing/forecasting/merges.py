"""How a merge inherits (2026-12-29, data/llm/llm-training/SNN.md 65): a merged model's score against its parents'
   scores, the bases' as the dataset carries them (known by the merge's record), on the merges whose every base, two
   or more, carries the score. The copy of their mean, as the forecast combines them (dataset.json's combine), against
   the copy of the best parent, and of the worst. The median |actual - copy| in the score's points, the best and the
   worst each less the mean with its 95% interval over the merges resampled; and the share of merges landing above
   their best parent, and below their worst. Reads the records, no forecast.

   Pass mark, fixed before its run: the best parent below the mean, its interval below zero, on 4 or more of
   llm-training's six scores and UGI's W/10 and NatInt, so the forecast should combine a merge's parents by their best
   (66).

   py -m testing.forecasting.merges <dataset> <metric>     writes the section "<dataset> <metric>" of
                                    data/prospectingclaude/merges.txt"""

import statistics as st
import sys

import business
from simulation import across
from simulation.descriptors import named
from simulation.scoring import interval, median

LEAST = 20                                               # merges, the fewest read
MERGE = "merge"                                          # the merge's node, in llm-training and UGI alike


def main(dataset, metric):
    metric = named(dataset, metric)
    with across("merges.txt", f"{dataset} {metric}", [dataset]):
        M = business.load_model(dataset)
        actual = {r.project: r.value for r in M["trace"]
                  if r.metric == metric and isinstance(r.value, (int, float))}
        merges = {}
        for i, sel in M["selections"].items():
            nodes = [x.node for x in sel.instances.values()]
            parents = [x.values.get(metric) for x in sel.instances.values() if x.node == "base"]
            if i in actual and MERGE in nodes and len(parents) >= 2 \
                    and all(isinstance(v, (int, float)) for v in parents):
                merges[i] = parents
        print(f"{dataset} {metric}: {len(merges)} merges, each base, two or more, carrying the score")
        if len(merges) < LEAST:
            print(f"  too few (under {LEAST})")
            return
        rules = {"mean": st.fmean, "best parent": max, "worst parent": min}
        err = lambda rule, ms: median([abs(actual[i] - rules[rule](merges[i])) for i in ms])
        ids = sorted(merges)
        print("  the median |actual - copy| in points, each less the mean's (95% over the merges):")
        for rule in rules:
            line = f"    {rule}: {err(rule, ids):.2f}"
            if rule != "mean":
                lo, hi = interval(ids, lambda ms: err(rule, ms) - err("mean", ms))
                line += f"; less the mean {err(rule, ids) - err('mean', ids):+.2f} ({lo:+.2f} to {hi:+.2f})"
            print(line)
        above = sum(actual[i] > max(merges[i]) for i in ids) / len(ids)
        below = sum(actual[i] < min(merges[i]) for i in ids) / len(ids)
        print(f"  above the best parent {above:.2f}, below the worst {below:.2f}, between {1 - above - below:.2f}")
        lo, hi = interval(ids, lambda ms: err("best parent", ms) - err("mean", ms))
        print(f"  the best parent below the mean, the interval too: {'yes' if hi < 0 else 'no'} (SNN.md 65 counts "
              f"the scores)")


if __name__ == "__main__":
    main(*sys.argv[1:])
