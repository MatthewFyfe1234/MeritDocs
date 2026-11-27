"""A categorical metric forecast through the model (business.analysis.forecasting.distribution): at each step, the
   share of each value among the matching past projects' records, the categorical descriptors separating them, on the
   dataset's folds. Scored for one value at a time, its forecast share against whether the project's record took it:
   the Brier score against the base rate (the value's share at the step in the past, no descriptors), and calibration,
   the projects binned by forecast share, each bin's forecast against the share that took the value.

   py -m simulation.categorical <dataset> <metric> <step:value,...>     writes the dataset's section of
                                                                        data/prospectingclaude/categorical.txt"""

import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import distribution, recorded_value
from simulation import across
from simulation.progress import Memo, Progress, plan, records_by_project

BINS = (0, 0.1, 0.2, 0.3, 0.5, 1.01)


def run(dataset, metric, targets, say):
    M = business.load_model(dataset)
    S, mu, T = M["selections"], M["mu"], M["T"]
    own = records_by_project(M["trace"])
    actual = {(i, s): recorded_value(rs, s, i, metric) for i, rs in own.items() for s in {r.step for r in rs}
              if any(r.metric == metric and r.step == s for r in rs)}
    given = preparation.settings(dataset)
    planned = plan(preparation.folds(M, given), lambda i: any((i, s) in actual for s in targets))
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    rows = {s: [] for s in targets}                      # (forecast share, base rate, took the value)
    memo = Memo()
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        past = {s: [r.value for r in fold.past if r.metric == metric and r.step == s] for s in targets}
        held = {}                                        # each project's own values in the past, (project, step)
        for r in fold.past:
            if r.metric == metric and r.step in targets:
                held.setdefault((r.project, r.step), []).append(r.value)
        for i in chosen:
            bar.step()
            for s, value in targets.items():
                if (i, s) not in actual or not past[s]:
                    continue
                samples = distribution(s, metric, i, fold.past, S, mu, T, uses=M["uses"].get(metric), memo=shared)
                if samples is None:
                    continue
                # the base rate without the project's own value, which the leave-one-out folds' past holds
                others = list(past[s])
                for v in held.get((i, s), []):
                    others.remove(v)
                if not others:
                    continue
                rows[s].append((samples.count(value) / len(samples), others.count(value) / len(others),
                                actual[(i, s)] == value))
    say(f"{dataset} {metric}, at most {sum(len(c) for _, c in planned)} projects")
    for s, value in targets.items():
        r = rows[s]
        if not r:
            say(f"  {s}, {value}: no forecast")
            continue
        brier = lambda k: st.mean((x[k] - x[2]) ** 2 for x in r)
        model, base = brier(0), brier(1)
        say(f"  {s}, {value} ({len(r)} forecast, {st.mean(x[2] for x in r):.0%} took it): Brier model {model:.3f}, "
            f"base rate {base:.3f}, skill {1 - model / base:+.2f}")
        cells = []
        for lo, hi in zip(BINS, BINS[1:]):
            b = [x for x in r if lo <= x[0] < hi]
            if b:
                cells.append(f"{lo:.1f}-{min(hi, 1):.1f}: forecast {st.mean(x[0] for x in b):.2f}, "
                             f"took {st.mean(x[2] for x in b):.2f} (n {len(b)})")
        say("    calibration: " + " | ".join(cells))


def main(dataset, metric, targets):
    targets = dict(t.split(":", 1) for t in targets.split(","))
    with across("categorical.txt", dataset, [dataset]):
        run(dataset, metric, targets, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:4])
