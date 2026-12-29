"""Diffusion across units, standing in for diffusion between organisations: the adopted practice's share
(simulation.fluids given) in each unit (UNIT, a categorical metric) and year band (simulation.outcomes band), cells of
MIN or more projects; the spread of the units' shares in each band (do they converge); and whether a unit's change by
the next band follows the gap between the other units' share and its own, the rank correlation over unit-bands,
against the units shuffled among the projects of each band (SHUFFLES times), the share of shuffles as high (p).

   py -m testing.diffusion.diffusion_units <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/diffusion-units.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.fluids import FLUIDS, given
from simulation.outcomes import MIN, band, categorical, load
from simulation.scoring import shown, spearman

UNIT = {"mimic-iv-hospital": "ICU unit"}
SHUFFLES = 200


def table(rows, bands):
    """{unit: {band: share}} over cells of MIN or more."""
    cells = {}
    for u, b, x in rows:
        cells.setdefault(u, {}).setdefault(b, []).append(x)
    return {u: {b: sum(v) / len(v) for b, v in bs.items() if len(v) >= MIN} for u, bs in cells.items()}


def follows(share, bands):
    pairs = []
    for b, c in zip(bands, bands[1:]):
        for u in share:
            others = [share[w][b] for w in share if w != u and b in share[w]]
            if b in share[u] and c in share[u] and others:
                pairs.append((st.mean(others) - share[u][b], share[u][c] - share[u][b]))
    return spearman(*zip(*pairs)) if len(pairs) >= 5 else None, len(pairs)


def run(dataset, say):
    M = load(dataset)
    fluid, unit = given(M, dataset), categorical(M, UNIT[dataset])
    rows = [(unit[p], b, fluid[p]) for p in fluid if p in unit and (b := band(M, dataset, p))]
    bands = sorted({b for _, b, _ in rows})
    share = table(rows, bands)
    one = FLUIDS[dataset]["names"][0]
    say(f"{dataset}: {one} share by {UNIT[dataset]} and band ({len(rows)} projects; cells of {MIN}+)")
    for u in sorted(share):
        say(f"  {u}: " + " | ".join(f"{share[u][b]:.0%}" if b in share[u] else "-" for b in bands))
    say("  spread across units (standard deviation): " + " | ".join(
        f"{st.pstdev(v):.2f}" if len(v := [share[u][b] for u in share if b in share[u]]) >= 2 else "-" for b in bands))
    real, n = follows(share, bands)
    if real is None:
        say(f"  follows: {n} unit-bands, too few")
        return
    rng, beat = random.Random(0), 0
    for _ in range(SHUFFLES):
        mixed = []
        for b in bands:
            here = [r for r in rows if r[1] == b]
            us = [u for u, _, _ in here]
            rng.shuffle(us)
            mixed += [(u, b, x) for u, (_, _, x) in zip(us, here)]
        rho, _ = follows(table(mixed, bands), bands)
        beat += rho is not None and rho >= real
    say(f"  follows: a unit's change by the next band against the others' lead, rank correlation {shown(real)} over "
        f"{n} unit-bands; shuffled units as high in {beat} of {SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in UNIT:
        if which in ("all", dataset):
            with across("diffusion-units.txt", dataset, list(UNIT)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
