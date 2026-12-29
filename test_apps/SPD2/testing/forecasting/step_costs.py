"""Whether a step's cost depends on the metric: each step's share of the metric (its records' total over every step's)
against its share of the excess bad outcomes, the outcome less its expected value (simulation.outcomes) summed over
the projects through the step. The rank correlation across steps with STEP or more projects, how many of each
ranking's top TOP the other shares, and each top.

   py -m testing.forecasting.step_costs <dataset>|all     writes the dataset's section of data/prospectingclaude/step-costs.txt"""

import sys

from simulation import across
from simulation.agent_view import units
from simulation.outcomes import OUTCOMES, expected_outcome, load, outcome
from simulation.scoring import shown, spearman

STEP, TOP = 30, 5


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    total, excess, n = {}, {}, {}
    for p, s, _, _, v in units(M, OUTCOMES[dataset]["metric"], field=None):
        total[s] = total.get(s, 0.0) + v
        if p in out:
            excess[s] = excess.get(s, 0.0) + out[p] - exp[p]
            n[s] = n.get(s, 0) + 1
    steps = sorted(s for s in total if n.get(s, 0) >= STEP)
    if len(steps) < 2 * TOP:
        say(f"{dataset}: {len(steps)} steps with {STEP}+ projects, too few")
        return
    whole = sum(total[s] for s in steps)
    a = sorted(steps, key=lambda s: -total[s])[:TOP]
    b = sorted(steps, key=lambda s: -excess[s])[:TOP]
    say(f"{dataset}: {len(steps)} steps; rank correlation of {OUTCOMES[dataset]['metric']} with excess bad outcomes "
        f"{shown(spearman([total[s] for s in steps], [excess[s] for s in steps]))}; {len(set(a) & set(b))} of the top "
        f"{TOP} shared")
    say(f"  most {OUTCOMES[dataset]['metric']}: " + "; ".join(f"{s} {100 * total[s] / whole:.0f}%" for s in a))
    say(f"  most excess bad outcomes: " + "; ".join(f"{s} {excess[s]:+.0f} ({n[s]} projects)" for s in b))


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("step-costs.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
