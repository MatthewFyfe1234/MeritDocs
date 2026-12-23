"""The forecast value of matching: each agent's effect at each step from the first random half of the projects (the
median residual, shrunk towards none by PULL, n / (n + PULL); simulation.outcomes residuals), agents with MIN or more
there. Each second-half project step done by such an agent, at a step with three or more, falls to the first half's
top quarter of agents at the step or to the rest. The forecast: the gap between the two groups' first-half effects
over those steps; the realised: the gap between their second-half residuals; both as a share of the metric, the same
contrast (2026-12-18; before, the forecast moved every agent to the single best, a different contrast from the
realised). A forecast, not a causal claim: who does which case is not random. "own" and "splits=<n>" (2026-12-22, after
a review) as in simulation.effects_hold: the agents' own pull on the forecast taken out in each half, and the test on n
random halves with the median and range. Pass mark for both: the realised gain stays within half of the plain run's.

   py -m simulation.matching_gain <dataset>|all [own] [splits=<n>]     writes the dataset's section (with the variant
                                                                       named) of data/prospectingclaude/matching-gain.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MEASURED, MIN, load, options, own_halves, residuals, salted, spread_of, variant

PULL = 10


def run(dataset, say, own=False, splits=1):
    M = load(dataset)
    res = residuals(M, dataset)
    got = []
    for k in range(splits):
        if splits > 1:
            print(f"  split {k + 1} of {splits}", flush=True)
        split = salted(k)
        got.append(read(dataset, own_halves(res, split) if own else res, split, say if k == 0 else lambda s="": None,
                        own))
    if splits > 1:
        f, r = spread_of(g and g[0] for g in got), spread_of(g and g[1] for g in got)
        if f and r:
            say(f"  over {splits} random halves: forecast median {f[0]:.0f}% ({f[1]:.0f}% to {f[2]:.0f}%), realised "
                f"median {r[0]:.0f}% ({r[1]:.0f}% to {r[2]:.0f}%)")


def read(dataset, res, half, say, own):
    """(forecast, realised) on the halves half gives, or None where too few."""
    first = {}
    for p, s, who, e in res:
        if half(p):
            first.setdefault(s, {}).setdefault(who, []).append(e)
    effect = {s: {w: st.median(v) * len(v) / (len(v) + PULL) for w, v in agents.items() if len(v) >= MIN}
              for s, agents in first.items()}
    effect = {s: v for s, v in effect.items() if len(v) >= 3}
    top, rest = ([], []), ([], [])                       # (first-half effects, second-half residuals)
    for p, s, who, e in res:
        if half(p) or s not in effect or who not in effect[s]:
            continue
        ranked = sorted(effect[s], key=effect[s].get)
        group = top if who in ranked[:max(1, len(ranked) // 4)] else rest
        group[0].append(effect[s][who])
        group[1].append(e)
    if min(len(top[1]), len(rest[1])) < MIN:
        say(f"{dataset}: {len(top[1])} and {len(rest[1])} second-half steps by top and other agents, too few")
        return None
    less = lambda k: 100 * (1 - math.exp(st.median(top[k]) - st.median(rest[k])))
    metric = MEASURED[dataset]["metric"]
    say(f"{dataset}{', own pull taken out' if own else ''}: {len(effect)} steps with 3+ ranked agents; "
        f"{len(top[1]) + len(rest[1])} second-half project steps by them, {len(top[1])} by the first half's top "
        f"quarter at the step, {len(rest[1])} by the rest")
    say(f"  the top quarter against the rest, {metric} less (medians): forecast from the first half {less(0):.0f}%, "
        f"realised in the second {less(1):.0f}%")
    return less(0), less(1)


def main(which, *how):
    own, splits = options(how)
    for dataset in MEASURED:
        if which in ("all", dataset):
            with across("matching-gain.txt", f"{dataset} {variant(own, splits)}".strip(), list(MEASURED)):
                run(dataset, lambda s="": print(s, flush=True), own, splits)


if __name__ == "__main__":
    main(*sys.argv[1:])
