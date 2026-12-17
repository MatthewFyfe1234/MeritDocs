"""The forecast value of matching: each agent's effect at each step from the first random half of the projects (the
median residual, shrunk towards none by PULL, n / (n + PULL); simulation.outcomes residuals), agents with MIN or more
there. Each second-half project step done by such an agent, at a step with three or more: the forecast gap between
its agent's effect and the step's best agent's, as a share of the metric. Beside it, the realised gap in the second
half between the steps done by the first half's top quarter at the step and by the rest, so the forecast gain is
checked against what happened. A forecast, not a causal claim: who does which case is not random.

   py -m simulation.matching_gain <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/matching-gain.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, half, load, residuals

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
    gaps, top, rest = [], [], []
    for p, s, who, e in res:
        if half(p) or s not in effect or who not in effect[s]:
            continue
        gaps.append(effect[s][who] - min(effect[s].values()))
        ranked = sorted(effect[s], key=effect[s].get)
        (top if who in ranked[:max(1, len(ranked) // 4)] else rest).append(e)
    if len(gaps) < MIN:
        say(f"{dataset}: {len(gaps)} second-half steps by ranked agents, too few")
        return
    metric = OUTCOMES[dataset]["metric"]
    say(f"{dataset}: {len(effect)} steps with 3+ ranked agents; {len(gaps)} second-half project steps by them")
    say(f"  forecast: the best ranked agent at each would take {100 * (1 - math.exp(-st.mean(gaps))):.0f}% less "
        f"{metric} on average (median step {100 * (1 - math.exp(-st.median(gaps))):.0f}%)")
    say(f"  realised: the first half's top quarter took {100 * (1 - math.exp(st.median(top) - st.median(rest))):.0f}% "
        f"less than the rest in the second half (medians, {len(top)} and {len(rest)} steps)")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("matching-gain.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
