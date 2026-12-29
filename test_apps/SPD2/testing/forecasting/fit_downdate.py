"""The group fit with a project's point taken out (business.implementation.fitting.least_squares.group_samples, 2026-12-07) against
the refit on every other point it replaced: the same forecasts, leave-one-out, at evenly spaced project steps of a
dataset, both ways. Reports how many sample lists are identical, the worst relative difference between samples
where they are not, how many readings at r 0.2, 0.5 and 0.8 agree within 1e-9 (rounding, not a sample drawn in
another order), and the time each way.

   py -m testing.forecasting.fit_downdate <dataset> <metric> [forecasts]     prints"""

import sys
import time

import business
from business.analysis import forecasting as F
from business.implementation.fitting import least_squares
from simulation.agent_view import units


def run(M, metric, keys, fast):
    """Each key's samples, the group fit on or off, and the seconds taken."""
    kept = least_squares.group_samples               # where distribution reads it
    if not fast:
        least_squares.group_samples = lambda *a, **k: None
    memo, out, start = {}, {}, time.time()
    try:
        for i, s in keys:
            out[(i, s)] = F.distribution(s, metric, i, M["trace"], M["selections"], M["mu"], M["T"],
                                         uses=M["uses"].get(metric), samples=201, memo=memo)
    finally:
        least_squares.group_samples = kept
    return out, time.time() - start


def main(dataset, metric, n=1000):
    M = business.load_model(dataset)
    keys = [(p, s) for p, s, *_ in units(M, metric, field=None)]
    from simulation import evenly
    keys = evenly(keys, n)
    old, t_old = run(M, metric, keys, False)
    new, t_new = run(M, metric, keys, True)
    same = sum(old[k] == new[k] for k in keys)
    worst = max((max(abs(a - b) / max(abs(a), 1e-9) for a, b in zip(old[k], new[k]))
                 for k in keys if old[k] and new[k] and old[k] != new[k]), default=0.0)
    read = [k for k in keys if old[k] and not isinstance(old[k][0], str)]
    close = lambda a, b: abs(a - b) <= 1e-9 * max(abs(a), 1e-9)
    equal = sum(close(F.percentile(old[k], r), F.percentile(new[k], r)) for k in read for r in (0.2, 0.5, 0.8))
    print(f"{dataset} {metric}: {len(keys)} forecasts, identical {same}, worst relative difference {worst:.1e}, "
          f"readings within 1e-9 {equal} of {3 * len(read)}; refit {t_old:.1f}s, group fit {t_new:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1000)
