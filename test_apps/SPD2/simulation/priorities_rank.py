"""Whether the specifier's priorities reorder the agents: each agent's effects on the metric and on the outcome
(simulation.outcomes effects, every project, agents with MIN or more of both), each standardised across the agents,
scored w times the one plus (1 - w) times the other, lower better, for w in WEIGHTS. Against the even weighting, each
ranking's rank correlation, how many of its top TOP are in the even one's, and who ranks first.

   py -m simulation.priorities_rank <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/priorities-rank.txt"""

import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, effects, expected_outcome, load, outcome, residuals
from simulation.scoring import shown, spearman

WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0)
TOP = 10


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    metric, result = effects(residuals(M, dataset), out, exp)
    agents = sorted(a for a in metric if metric[a][1] >= MIN and a in result and result[a][1] >= MIN)
    if len(agents) < 2 * TOP:
        say(f"{dataset}: {len(agents)} agents with {MIN}+ of both, too few")
        return
    z = lambda v: [(x - st.mean(v)) / st.pstdev(v) for x in v]
    a, b = z([metric[w][0] for w in agents]), z([result[w][0] for w in agents])
    score = {w: [w * x + (1 - w) * y for x, y in zip(a, b)] for w in WEIGHTS}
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
