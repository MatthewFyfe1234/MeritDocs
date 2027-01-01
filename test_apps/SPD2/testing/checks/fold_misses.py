"""The misses over r 0.8 by fold (2026-12-29, SNN.md 47): whether a run's overruns come together in some folds, a
   cause shared across a period, rather than spread through them, as from the spread within like cases. In a saved
   run, each time fold's share of projects over the forecast at r 0.8 (scoring.beyond); the spread of those shares,
   each fold weighted by its projects (the sum of n (share - overall share) squared), against SHUFFLES shuffles of the
   projects among the folds, the folds' sizes kept. Folds with under LEAST projects left out. Reads the saved run, no
   forecast rerun.

   py -m testing.checks.fold_misses <dataset> <metric> [<run>]     the run descriptors-<run>-<metric>.json, "on" (every
                                    descriptor) by default; writes the section "<dataset> <metric>" of
                                    data/prospectingclaude/fold-misses.txt"""

import random
import sys

from simulation import Outdated, across, saved_runs
from simulation.descriptors import named
from simulation.scoring import beyond

LEAST, SHUFFLES = 10, 1000


def spread(rows):
    """The folds' weighted spread of the share over; rows [(fold, over)]."""
    by = {}
    for f, o in rows:
        by.setdefault(f, []).append(o)
    overall = sum(o for _, o in rows) / len(rows)
    return sum(len(v) * (sum(v) / len(v) - overall) ** 2 for v in by.values())


def main(dataset, metric, run="on"):
    metric = named(dataset, metric)
    name = f"descriptors-{run}-{metric}.json"
    with across("fold-misses.txt", f"{dataset} {metric}", [dataset]):
        try:
            saved = saved_runs(dataset, [name])[name]
        except Outdated as e:
            print(f"{dataset} {metric}: {name} not scored, {e}")
            return
        rows = [(p["fold"], beyond(p["actual"], p["model"]["0.8"])) for p in saved["projects"]
                if isinstance(p["actual"], (int, float)) and p["model"].get("0.8") is not None and p.get("fold")]
        sizes = {}
        for f, _ in rows:
            sizes[f] = sizes.get(f, 0) + 1
        rows = [(f, o) for f, o in rows if sizes[f] >= LEAST]
        print(f"{dataset} {metric}: the share over at r 0.8 by fold, {name}; {len(rows)} projects in "
              f"{len({f for f, _ in rows})} folds of {LEAST} or more")
        if len({f for f, _ in rows}) < 2:
            print("  too few folds")
            return
        for f in sorted({f for f, _ in rows}):
            v = [o for g, o in rows if g == f]
            print(f"  {f}: {sum(v) / len(v):.2f} over (n {len(v)})")
        real, rng, folds, over = spread(rows), random.Random(0), [f for f, _ in rows], [o for _, o in rows]
        higher = 0
        for _ in range(SHUFFLES):
            rng.shuffle(over)
            higher += spread(list(zip(folds, over))) >= real
        p = (higher + 1) / (SHUFFLES + 1)
        print(f"  overall {sum(o for _, o in rows) / len(rows):.2f} over; the folds' spread {real:.2f}, p {p:.3f} "
              f"against {SHUFFLES} shuffles among the folds; pass mark above 95% of them: "
              f"{'passed' if p <= 0.05 else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
