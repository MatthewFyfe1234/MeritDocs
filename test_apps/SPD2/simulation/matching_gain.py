"""The forecast value of matching: each agent's effect at each step from the first random half of the projects (the
median residual, shrunk towards none by PULL, n / (n + PULL); simulation.outcomes residuals), agents with MIN or more
there. Each second-half project step done by such an agent, at a step with three or more, falls to the first half's
top quarter of agents at the step or to the rest. The forecast: the gap between the two groups' first-half effects
over those steps; the realised: the gap between their second-half residuals; both as a share of the metric, the same
contrast (2026-12-18; before, the forecast moved every agent to the single best, a different contrast from the
realised). A forecast, not a causal claim: who does which case is not random.

   py -m simulation.matching_gain <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/matching-gain.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MEASURED, MIN, half, load, residuals

PULL = 10


def run(dataset, say):
    M = load(dataset)
    res = residuals(M, dataset)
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
        return
    less = lambda k: 100 * (1 - math.exp(st.median(top[k]) - st.median(rest[k])))
    metric = MEASURED[dataset]["metric"]
    say(f"{dataset}: {len(effect)} steps with 3+ ranked agents; {len(top[1]) + len(rest[1])} second-half project "
        f"steps by them, {len(top[1])} by the first half's top quarter at the step, {len(rest[1])} by the rest")
    say(f"  the top quarter against the rest, {metric} less (medians): forecast from the first half {less(0):.0f}%, "
        f"realised in the second {less(1):.0f}%")


def main(which):
    for dataset in MEASURED:
        if which in ("all", dataset):
            with across("matching-gain.txt", dataset, list(MEASURED)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
