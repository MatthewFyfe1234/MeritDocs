"""Errors in points (2026-12-23): a score (a benchmark's) judged by how far the forecast is from it in the score's own
   units, not as a ratio, which breaks near zero (a MATH Lvl 5 of 2 forecast at 4 is 50% off, one of 40 forecast at
   44 10%). Reads saved whole-project runs, no forecast rerun; on the projects every run forecast:

   points        the median |actual - forecast| at r 0.5
   over 0.8      the share over the forecast at r 0.8
   difference    each run less the first, in points, with its 95% interval, the projects resampled (scoring.interval)

   py -m testing.forecasting.points <dataset> <metric> <run> <run> [...]     each run a saved descriptors run named by its
                                    label's middle ("on", "off", "less-base.IFEval": descriptors-<it>-<metric>.json);
                                    writes the section "<dataset> <metric>" of data/prospectingclaude/points.txt"""

import sys

from simulation import Outdated, across, results, saved_runs
from simulation.descriptors import named
from simulation.scoring import beyond, interval, median


def main(dataset, metric, *names):
    metric = named(dataset, metric)
    # as simulation.descriptors names them: the run's names with dashes for spaces, the metric as it is
    files = {n: f"descriptors-{n.replace('_', '-').replace(' ', '-')}-{metric}.json" for n in names}
    with across("points.txt", f"{dataset} {metric}", [dataset]):
        runs = {}
        for n, f in files.items():
            if not (results(dataset) / f).is_file():
                print(f"{dataset} {metric}: {f} not saved")
                return
            try:
                runs[n] = {p["project"]: (p["actual"], p["model"]) for p in saved_runs(dataset, [f])[f]["projects"]
                           if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None
                           and p["model"].get("0.8") is not None}
            except Outdated as e:
                print(f"{dataset} {metric}: {f} not scored, {e}")
                return
        shared = sorted(set.intersection(*(set(r) for r in runs.values())))
        print(f"{dataset} {metric}, in points: {len(shared)} projects every run forecast; the median |actual - "
              f"forecast| at r 0.5, the share over at r 0.8")
        if len(shared) < 10:
            print("  too few")
            return
        err = lambda n, ps: median([abs(runs[n][p][0] - runs[n][p][1]["0.5"]) for p in ps])
        first = names[0]
        for n in names:
            over = sum(beyond(runs[n][p][0], runs[n][p][1]["0.8"]) for p in shared) / len(shared)
            line = f"  {n}: {err(n, shared):.2f} points, over {over:.2f}"
            if n != first:
                lo, hi = interval(shared, lambda ps: err(n, ps) - err(first, ps))
                line += f"; less {first} {err(n, shared) - err(first, shared):+.2f} ({lo:+.2f} to {hi:+.2f})"
            print(line)


if __name__ == "__main__":
    main(*sys.argv[1:])
