"""Whether agents' strengths hold: each agent's effect on the metric and on the outcome (simulation.outcomes effects)
in two random halves of the projects, agents with MIN or more in each half; the rank correlation between halves,
against the same with the agents' labels shuffled among the project steps at each step (SHUFFLES times), the share of
shuffles correlating as well (p). Two variants (2026-12-18): "dates", the halves early and late by the projects'
first records, so persistence over time rather than consistency; "within=<by>", each residual taken within its step's
group, by the dataset's band ("band", the era) or a descriptor ("space.borough"), so an agent's effect is not its era's
or place's.

   py -m simulation.effects_hold <dataset>|all [dates] [within=<by>]     writes the dataset's section (with the
                                                    variant named) of data/prospectingclaude/effects-hold.txt"""

import random
import sys

from simulation import across
from simulation.outcomes import (MEASURED, MIN, early, effects, expected_outcome, half, load, outcome, residuals,
                                 within)
from simulation.scoring import shown, spearman

SHUFFLES = 100


def held(res, out, exp, split=half):
    """The rank correlation between halves of the effect on the metric and on the outcome, with the agents counted."""
    a = effects(res, out, exp, split)
    b = effects(res, out, exp, lambda p: not split(p))
    got = []
    for k in (0, 1):
        both = [w for w in a[k] if a[k][w][1] >= MIN and w in b[k] and b[k][w][1] >= MIN]
        got.append((spearman([a[k][w][0] for w in both], [b[k][w][0] for w in both]) if len(both) >= 10 else None,
                    len(both)))
    return got


def shuffled(res, rng):
    at = {}
    for i, (_, s, who, _) in enumerate(res):
        at.setdefault(s, []).append(who)
    for v in at.values():
        rng.shuffle(v)
    taken = {s: iter(v) for s, v in at.items()}
    return [(p, s, next(taken[s]), e) for p, s, _, e in res]


def run(dataset, say, dates=False, by=None):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    if by:
        res = within(M, dataset, res, by)
    split = early(M) if dates else half
    real = held(res, out, exp, split)
    rng, beat = random.Random(0), [0, 0]
    for n in range(SHUFFLES):
        if n % 20 == 0:
            print(f"  shuffles {n} of {SHUFFLES}", flush=True)
        for k, (rho, _) in enumerate(held(shuffled(res, rng), out, exp, split)):
            beat[k] += rho is not None and real[k][0] is not None and rho >= real[k][0]
    metric = MEASURED[dataset]["metric"]
    for k, name in enumerate((metric, "outcome") if out else (metric,)):     # none where no outcome is recorded
        rho, n = real[k]
        say(f"{dataset} {name}: {n} agents with {MIN}+ in each half{' (early and late)' if dates else ''}"
            f"{f', within {by}' if by else ''}; rank correlation between halves {shown(rho)}, shuffled labels as high "
            f"in {beat[k]} of {SHUFFLES} (p {(beat[k] + 1) / (SHUFFLES + 1):.3f})")


def main(which, *how):
    dates = "dates" in how
    by = next((h.split("=", 1)[1] for h in how if h.startswith("within=")), None)
    variant = " ".join(x for x in ("dates" if dates else "", f"within {by}" if by else "") if x)
    for dataset in MEASURED:
        if which in ("all", dataset):
            with across("effects-hold.txt", f"{dataset} {variant}".strip(), list(MEASURED)):
                run(dataset, lambda s="": print(s, flush=True), dates, by)


if __name__ == "__main__":
    main(*sys.argv[1:])
