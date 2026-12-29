"""The contact network as the bottleneck of diffusion: whether the givers with fewer contacts adopt more slowly. Each
giver's contacts in a band, the distinct agents named on their projects there (testing.diffusion.diffusion_caregivers
contacts); over the givers with a share in a band and the next, the rank correlation of their contacts with the change
in their share, and the change by third of contacts.

   py -m testing.diffusion.diffusion_bottleneck <dataset>|all     writes the dataset's section of
                                                           data/prospectingclaude/diffusion-bottleneck.txt"""

import sys

from simulation import across
from testing.diffusion.diffusion_caregivers import STAYS, contacts
from simulation.fluids import FLUIDS
from simulation.outcomes import load
from simulation.scoring import q, shown, spearman


def run(dataset, say):
    M = load(dataset)
    bands, share, _, neighbours = contacts(M, dataset)
    rows = [(len(neighbours.get(a, {}).get(b, ())), share[a][c] - share[a][b]) for a in share
            for b, c in zip(bands, bands[1:]) if b in share[a] and c in share[a]]
    if len(rows) < 10:
        say(f"{dataset}: {len(rows)} givers with {STAYS}+ projects in a band and the next, too few")
        return
    lo, hi = q([n for n, _ in rows], 1 / 3), q([n for n, _ in rows], 2 / 3)
    mean = lambda v: sum(v) / len(v) if v else float("nan")
    thirds = [[d for n, d in rows if n < lo], [d for n, d in rows if lo <= n < hi], [d for n, d in rows if n >= hi]]
    one = FLUIDS[dataset]["names"][0]
    say(f"{dataset}: {len(rows)} giver-bands; rank correlation of contacts with the change in {one} share "
        f"{shown(spearman(*zip(*rows)))}; change by contacts, fewest third {mean(thirds[0]):+.3f} ({len(thirds[0])}), "
        f"middle {mean(thirds[1]):+.3f} ({len(thirds[1])}), most {mean(thirds[2]):+.3f} ({len(thirds[2])})")


def main(which):
    for dataset in FLUIDS:
        if which in ("all", dataset):
            with across("diffusion-bottleneck.txt", dataset, list(FLUIDS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
