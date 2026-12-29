"""A late outcome credited back to the steps: at each step, the projects whose step ran longest against its forecast
(the top quarter of its residuals, simulation.outcomes residuals, every project step) against the shortest (the
bottom quarter), the difference in the outcome less its expected value: the step's credit, positive where running
long goes with a worse outcome. Computed in each random half of the projects, steps with STEP or more projects in
each; the rank correlation of the credits between halves, and the steps with most credit.

Read net of the case (2026-12-22, after a review: a case that is severe beyond what its like cases show runs long at
every step and ends worse, so each step read alone takes the credit, positive at every step): at each step, the
outcome less its expected value fitted on the project's quarter there (+1 its longest, −1 its shortest, 0 between)
beside how the case ran at its other steps, their mean residual, the project's own step left out of it so the control
takes none of the credit; projects with that step alone left out. The same rank correlation between halves, and how
many steps' credit is positive alone and net. Pass mark, fixed before its first run: where the credit read alone held
between halves (+0.5 or more), read net it does too.

   py -m testing.handovers.credit_backwards <dataset>|all     writes the dataset's section of
                                                       data/prospectingclaude/credit-backwards.txt"""

import sys

import numpy as np

from simulation import across
from simulation.outcomes import OUTCOMES, expected_outcome, half, load, outcome, residuals
from simulation.scoring import q, shown, spearman

STEP, TOP = 60, 5


def credit(rows):
    lo, hi = q([e for e, _ in rows], 0.25), q([e for e, _ in rows], 0.75)
    a = [x for e, x in rows if e >= hi]
    b = [x for e, x in rows if e <= lo]
    return sum(a) / len(a) - sum(b) / len(b)


def together(own, gap, steps, keep):
    """{step: its credit} net of how the case ran at its other steps, for the projects keep allows, None where too
       few; own {project: {step: its mean residual there}}, gap {project: outcome less expected}. The quarters cut
       on the kept projects alone (2026-12-22, after a review: cut on both halves, each half's reading saw the
       other's)."""
    cuts = {}
    for s in steps:
        v = [x[s] for p, x in own.items() if s in x and keep(p)]
        cuts[s] = (q(v, 0.25), q(v, 0.75))
    got = {}
    for s in steps:                                      # at each step, its projects with other steps as well
        X, y = [], []
        for p, x in own.items():
            if keep(p) and s in x and len(x) > 1:
                lo, hi = cuts[s]
                X.append((1.0, 1.0 if x[s] >= hi else -1.0 if x[s] <= lo else 0.0,
                          (sum(x.values()) - x[s]) / (len(x) - 1)))
                y.append(gap[p])
        got[s] = (2 * float(np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0][1])
                  if len(X) >= STEP // 2 else None)        # longest quarter less shortest, as credit reads it
    return got


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    at, sums = {}, {}                                    # step -> half -> [(residual, outcome less expected)]
    for p, s, _, e in residuals(M, dataset, field=None):
        if p in out:
            at.setdefault(s, {True: [], False: []})[half(p)].append((e, out[p] - exp[p]))
            sums.setdefault(p, {}).setdefault(s, []).append(e)
    own = {p: {s: sum(v) / len(v) for s, v in x.items()} for p, x in sums.items()}
    gap = {p: out[p] - exp[p] for p in own}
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
    ja, jb = together(own, gap, steps, half), together(own, gap, steps, lambda p: not half(p))
    joint = together(own, gap, steps, lambda p: True)
    both = [s for s in steps if None not in (ja[s], jb[s], joint[s])]
    say(f"  net of how the case ran at its other steps, {len(both)} steps: rank correlation between halves "
        f"{shown(spearman([ja[s] for s in both], [jb[s] for s in both]) if len(both) >= 5 else None)}; credit "
        f"positive at {sum(whole[s] > 0 for s in both)} of {len(both)} alone, {sum(joint[s] > 0 for s in both)} net")
    say("    most credit net: " +
        "; ".join(f"{s} {joint[s]:+.3f}" for s in sorted(both, key=lambda s: -joint[s])[:TOP]))


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("credit-backwards.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
