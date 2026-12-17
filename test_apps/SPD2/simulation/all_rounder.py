"""Whether any agent is best at everything: each agent's effect on the metric against its effect on the outcome
(simulation.outcomes effects, every project), agents with MIN or more of both. The rank correlation across agents
(positive where those quicker than forecast also do better on the outcome), and how many of the quickest quarter are
also in the best quarter on the outcome, against the quarter expected were the two unrelated.

   py -m simulation.all_rounder <dataset>|all     writes the dataset's section of data/prospectingclaude/all-rounder.txt"""

import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, effects, expected_outcome, load, outcome, residuals
from simulation.scoring import shown, spearman


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    metric, result = effects(residuals(M, dataset), out, exp)
    agents = [a for a in metric if metric[a][1] >= MIN and a in result and result[a][1] >= MIN]
    if len(agents) < 20:
        say(f"{dataset}: {len(agents)} agents with {MIN}+ of both, too few")
        return
    rho = spearman([metric[a][0] for a in agents], [result[a][0] for a in agents])
    k = len(agents) // 4
    quick = set(sorted(agents, key=lambda a: metric[a][0])[:k])
    good = set(sorted(agents, key=lambda a: result[a][0])[:k])
    first = min(agents, key=lambda a: metric[a][0])
    place = sorted(agents, key=lambda a: result[a][0]).index(first) + 1
    say(f"{dataset}: {len(agents)} agents with {MIN}+ steps and projects; rank correlation of the effect on "
        f"{OUTCOMES[dataset]['metric']} with that on the outcome {shown(rho)}; {len(quick & good)} of the quickest {k} "
        f"also in the best {k} on the outcome ({k * k / len(agents):.1f} were they unrelated); the quickest agent "
        f"ranks {place} of {len(agents)} on the outcome")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("all-rounder.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
