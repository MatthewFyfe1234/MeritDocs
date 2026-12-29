"""A spreading practice joined to its measured gain (2026-12-18): whether projects did better where and when the practice
had spread. Each practice's share (PRACTICES: restrictive transfusion, testing.diffusion.transfusion; the balanced fluid,
simulation.fluids) in each unit and year band, cells of MIN or more; every project of the cell, given the practice's
step or not, read against the cell's share, the unit's level and the band's fitted together and taken out, so it is the
unit's own change beyond the other units' over the same years:

   outcome     the project's outcome less its expected value among like cases (simulation.outcomes), for the bad
               outcome, in points for each ten points of the practice's share
   metric      the mean of the project's residuals against the model's forecast, in %, for the same
   used        the share of projects recording the practice's step at all, where given, as a practice of doing less
               also leaves projects out of its own count

Its 95% interval over the projects resampled within their cells, and p, how often the cells' shares dealt afresh among
the cells go with the outcome as strongly (SHUFFLES times): with so few cells, the p is the one to read. Where and when a
practice spread was not drawn by lot, so a slope is no proof of its effect.

   py -m testing.diffusion.practice_gain <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/practice-gain.txt"""

import math
import random
import statistics as st
import sys

import numpy as np

from simulation import across
from testing.diffusion.diffusion_units import UNIT, table
from simulation.fluids import given
from testing.agents.learning import apart
from simulation.outcomes import MEASURED, band, categorical, expected_outcome, load, outcome, residuals
from testing.diffusion.transfusion import TRANSFUSION, restrictive

BOOT, SHUFFLES = 500, 1000
PRACTICES = {"mimic-iv-hospital": (("restrictive transfusion", restrictive, lambda M, d: {
    r.project for r in M["trace"] if r.metric == TRANSFUSION[d][0]}), ("balanced fluid", given, None))}


def gain(rows, share):
    """rows [((unit, band), value)], share {cell: the practice's}: the slope on the share, unit and band taken out."""
    cells = sorted({c for c, _ in rows})
    at = {c: k for k, c in enumerate(cells)}
    k = np.array([at[c] for c, _ in rows])
    n = np.bincount(k).astype(float)
    units, bands = [c[0] for c, _ in rows], [c[1] for c, _ in rows]
    y = np.array([v for _, v in rows])
    per = lambda s: apart(np.array([s[c] for c in cells])[k], units, bands)
    ours = lambda x, y: float((x * y).sum() / (x * x).sum())
    x, left = per(share), apart(y, units, bands)
    real = ours(x, left)
    rng, wide = np.random.default_rng(0), []
    order = [np.flatnonzero(k == j) for j in range(len(cells))]
    for _ in range(BOOT):                                # the projects of each cell drawn again
        drawn = np.concatenate([rng.choice(o, len(o)) for o in order])
        wide.append(ours(x[np.concatenate(order)], y[drawn]))
    wide.sort()
    # over the share's own spread once unit and band are out: dealt afresh it keeps more, which would flatten its slopes
    strength = lambda x: abs(ours(x, left)) * float((x * x).sum()) ** 0.5
    far, deal = 0, random.Random(0)
    for _ in range(SHUFFLES):
        moved = list(share[c] for c in cells)
        deal.shuffle(moved)
        far += strength(per(dict(zip(cells, moved)))) >= strength(x)
    return real, wide[int(0.025 * BOOT)], wide[int(0.975 * BOOT) - 1], (far + 1) / (SHUFFLES + 1), len(cells), int(n.sum())


def run(dataset, say):
    M = load(dataset)
    unit, out = categorical(M, UNIT[dataset]), outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    cell = {p: (unit[p], b) for p in unit if (b := band(M, dataset, p))}
    by = {}
    for p, _, _, e in residuals(M, dataset, field=None):
        by.setdefault(p, []).append(e)
    say(f"{dataset}: each unit's own change beyond the other units' over the same years, for ten points more of the practice")
    for name, read, used in PRACTICES[dataset]:
        does = read(M, dataset)
        bands = sorted({c[1] for c in cell.values()})
        share = {(u, b): x for u, bs in table([(*cell[p], does[p]) for p in does if p in cell], bands).items()
                 for b, x in bs.items()}
        # a unit needs two bands and a band two units for a change of its own
        for _ in range(3):
            share = {c: x for c, x in share.items() if sum(d[0] == c[0] for d in share) >= 2
                     and sum(d[1] == c[1] for d in share) >= 2}
        if len(share) < 6:
            say(f"  {name}: {len(share)} cells, too few")
            continue
        say(f"  {name}: share in {len(share)} cells, {len({c[0] for c in share})} units, {min(share.values()):.0%} to "
            f"{max(share.values()):.0%}")
        values = [("outcome (bad)", {p: out[p] - exp[p] for p in out}, lambda b: f"{10 * b:+.1f} points"),
                  (MEASURED[dataset]["metric"], {p: st.mean(v) for p, v in by.items()},
                   lambda b: f"{math.exp(b / 10) - 1:+.1%}")]
        if used:
            had = used(M, dataset)
            values.append(("share given any", {p: float(p in had) for p in cell}, lambda b: f"{10 * b:+.1f} points"))
        for label, value, tell in values:
            rows = [(cell[p], value[p]) for p in sorted(value) if cell.get(p) in share]
            real, low, high, p, _, n = gain(rows, share)
            say(f"    {label} ({n} projects): {tell(real)} (95% {tell(low)} to {tell(high)}; p {p:.3f})")


def main(which):
    if which not in ("all", *PRACTICES):
        sys.exit(f"practice_gain: {which} is not one of {', '.join(PRACTICES)}")
    for dataset in PRACTICES:
        if which in ("all", dataset):
            with across("practice-gain.txt", dataset, list(PRACTICES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
