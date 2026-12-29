"""What ranking options by a weighted sum of metrics misses, and how finely priorities choose (2026-12-20), for SNN's
priorities, "the sum of the metrics in those shares ranks the options". The agents of each step on two things at once,
rated by the model in one random half of the projects and in the other (testing.agents.priorities_choice effects_of, log
ratios to the step's agents), and valued by the model's priorities, V(a) (business choosing.value; 2026-12-28, before,
a weighted sum of residuals over their spread):

   worth having   the agents no other at the step beats on both (business choosing.undominated; 2026-12-28, before,
                  read here)
   never chosen   those of them best under no pair of weights, in steps of GRID: the balanced ones a sum cannot reach
   balanced       the agent whose worse side is least bad, against the one the sum picks at even weights: what each
                  delivers in the other half on its worse side, with the 95% interval of the difference over the steps
   10 points      the share of the best quarter replaced when the priority moves from 50 to 60 points; beside it, the
                  share replaced when the priority stays and the records are the other half's, which is the noise

   py -m testing.agents.weighted_sum <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/weighted-sum.txt"""

import math
import statistics as st
import sys

from business.analysis.choosing import undominated, value
from simulation import across
from simulation.outcomes import MEASURED, half
from testing.agents.priorities_choice import OUTCOME, TWO, effects_of, rows_of
from simulation.scoring import interval

GRID = 0.01


def valued(x, w):
    """V(a) at weight w on the metric (business choosing.value), x the agent's two ratings, log ratios to the step's
       agents."""
    return value({m: math.exp(x[m]) for m in (0, 1)}, {0: w, 1: 1 - w}, {0: 1.0, 1: 1.0}, {})


def best(points, w):
    return min(points, key=lambda k: valued(points[k], w))


def quarter(points, w):
    return set(sorted(points, key=lambda k: valued(points[k], w))[:max(1, len(points) // 4)])


def run(dataset, say):
    second = TWO[dataset]
    M, rows = rows_of(dataset)
    halves = [effects_of(M, dataset, rows, second == OUTCOME, split) for split in (half, lambda p: not half(p))]
    eff = {k: v for k, v in halves[0].items() if k in halves[1]}
    if len(eff) < 20:
        say(f"{dataset}: {len(eff)} agents at a step, too few")
        return
    steps = {}
    for k in sorted(eff):
        steps.setdefault(k[0], ({}, {}))
        for h in (0, 1):
            steps[k[0]][h][k[1]] = halves[h][k][0]       # the model's ratings on that half
    worth = missed = 0
    gaps, moved, noise = [], [], []
    for one, two in steps.values():
        for a, b in ((one, two), (two, one)):            # either half chooses, the other is read
            front = undominated({k: {0: x[0], 1: x[1]} for k, x in a.items()}, {})
            reached = {best(a, j * GRID) for j in range(round(1 / GRID) + 1)}
            worth += len(front)
            missed += sum(k not in reached for k in front)
            fair = min(a, key=lambda k: max(a[k]))
            gaps.append(max(b[fair]) - max(b[best(a, 0.5)]))
            even = quarter(a, 0.5)
            moved.append(1 - len(even & quarter(a, 0.6)) / len(even))
            noise.append(1 - len(even & quarter(b, 0.5)) / len(even))
    low, high = interval(gaps, st.fmean)
    say(f"{dataset}: {len(eff)} agents at {len(steps)} steps, {MEASURED[dataset]['metric']} and {second}")
    say(f"  worth having: {worth / 2 / len(steps):.1f} a step; never chosen by any weights: {missed / worth:.0%} of them")
    say(f"  the balanced pick less the sum's, on its worse side in the other half: {st.fmean(gaps):+.2f} in log "
        f"({low:+.2f} to {high:+.2f})")
    say(f"  10 points more on {MEASURED[dataset]['metric']} replaces {st.fmean(moved):.0%} of the best quarter; other "
        f"records at the same priority {st.fmean(noise):.0%}")


def main(which):
    if which not in ("all", *TWO):
        sys.exit(f"weighted_sum: {which} is not one of {', '.join(TWO)}")
    for dataset in TWO:
        if which in ("all", dataset):
            with across("weighted-sum.txt", dataset, list(TWO)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
