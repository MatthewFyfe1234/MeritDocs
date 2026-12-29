"""Whether the specifier's priorities reorder the agents: each agent's rating on the metric, the model's (simulation.outcomes
ratings, log V(a) at each step, their mean over the steps), and on the outcome, which the model does not forecast, its
projects' outcomes against their expected, log((sum + 0.5) / (expected + 0.5)) (testing.agents.priorities_choice
effects_of), every project, agents with MIN or more of both; valued by the model's priorities at w on the metric and
1 - w on the outcome, V(a) (business choosing.value), lower better, for w in WEIGHTS. Against the even weighting, each
ranking's rank correlation, how many of its top TOP are in the even one's, and who ranks first. 2026-12-28; before,
the median residual and mean outcome, standardised across the agents and summed by hand.

   py -m testing.agents.priorities_rank <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/priorities-rank.txt"""

import math
import sys

from business.analysis.choosing import value
from simulation import across
from simulation.outcomes import (MIN, OUTCOMES, effects, expected_outcome, load, outcome, over_steps, ratings,
                                 residuals)
from simulation.scoring import shown, spearman

WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0)
TOP = 10


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    _, result = effects(res, out, exp)
    rated = over_steps(ratings(M, dataset, res, lambda p: True))
    gave = {}
    for p, _, who, _ in res:
        if p in out:
            gave.setdefault(who, set()).add(p)
    agents = sorted(a for a in rated if a in result and result[a][1] >= MIN)
    if len(agents) < 2 * TOP:
        say(f"{dataset}: {len(agents)} agents with {MIN}+ of both, too few")
        return
    outcome_of = {a: math.log((sum(out[p] for p in gave[a]) + 0.5) / (sum(exp[p] for p in gave[a]) + 0.5))
                  for a in agents}
    score = {w: [value({0: math.exp(rated[a]), 1: math.exp(outcome_of[a])}, {0: w, 1: 1 - w}, {0: 1.0, 1: 1.0}, {})
                 for a in agents] for w in WEIGHTS}
    top = lambda w: {agents[i] for i in sorted(range(len(agents)), key=lambda i: score[w][i])[:TOP]}
    say(f"{dataset}: {len(agents)} agents; w the weight on {OUTCOMES[dataset]['metric']}, 1 - w on the outcome")
    for w in WEIGHTS:
        first = agents[min(range(len(agents)), key=lambda i: score[w][i])]
        say(f"  w {w:.2f}: rank correlation with w 0.50 {shown(spearman(score[w], score[0.5]))}; "
            f"{len(top(w) & top(0.5))} of the top {TOP} shared; first {first}")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("priorities-rank.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
