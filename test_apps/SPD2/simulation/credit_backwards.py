"""A late outcome credited back to the steps: at each step, the projects whose step ran longest against its forecast
(the top quarter of its residuals, simulation.outcomes residuals, every project step) against the shortest (the
bottom quarter), the difference in the outcome less its expected value: the step's credit, positive where running
long goes with a worse outcome. Computed in each random half of the projects, steps with STEP or more projects in
each; the rank correlation of the credits between halves, and the steps with most credit.

   py -m simulation.credit_backwards <dataset>|all     writes the dataset's section of
                                                       data/prospectingclaude/credit-backwards.txt"""

import sys

from simulation import across
from simulation.outcomes import OUTCOMES, expected_outcome, half, load, outcome, residuals
from simulation.scoring import q, shown, spearman

STEP, TOP = 60, 5


def credit(rows):
    lo, hi = q([e for e, _ in rows], 0.25), q([e for e, _ in rows], 0.75)
    a = [x for e, x in rows if e >= hi]
    b = [x for e, x in rows if e <= lo]
    return sum(a) / len(a) - sum(b) / len(b)


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    at = {}                                              # step -> half -> [(residual, outcome less expected)]
    for p, s, _, e in residuals(M, dataset, field=None):
        if p in out:
            at.setdefault(s, {True: [], False: []})[half(p)].append((e, out[p] - exp[p]))
    steps = sorted(s for s, v in at.items() if len(v[True]) >= STEP // 2 and len(v[False]) >= STEP // 2)
    if len(steps) < 5:
        say(f"{dataset}: {len(steps)} steps with {STEP // 2}+ projects in each half, too few")
        return
    a = [credit(at[s][True]) for s in steps]
    b = [credit(at[s][False]) for s in steps]
    whole = {s: credit(at[s][True] + at[s][False]) for s in steps}
    say(f"{dataset}: {len(steps)} steps; credit's rank correlation between halves {shown(spearman(a, b))}")
    say("  most credit (bad outcome rate, longest quarter less shortest): " +
        "; ".join(f"{s} {whole[s]:+.3f}" for s in sorted(steps, key=lambda s: -whole[s])[:TOP]))
    say("  least: " + "; ".join(f"{s} {whole[s]:+.3f}" for s in sorted(steps, key=lambda s: whole[s])[:TOP]))


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("credit-backwards.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
