"""Proper scores and intervals on the saved whole-project runs: no forecast rerun, each saved evaluation read again.
   The typical error divides by the forecast and the share over reads one r at a time, so a forecast sharper but
   less calibrated, or the reverse, is hard to weigh, and a point or two between model and baseline may be chance.
   For the projects model and baseline both forecast:

   typical       the median |actual - forecast| / forecast at r 0.5, as reported (scoring.error)
   by actual     the median |actual - forecast| / actual at r 0.5, the paper's open choice of divisor
   pinball       the mean quantile score over r 0.5, 0.8 and 0.9, on the log scale (scoring.pinball; until
                 2026-11-28 divided by the actual, which was not proper), a
                 proper score: lower better, sharpness and calibration together
   intervals     the bootstrap 95% interval of the model's difference from the baseline in each, and in the share
                 over at r 0.8, the projects resampled 1,000 times (scoring.interval): a difference whose interval
                 holds zero is not shown

   Each dataset's saved runs: the evaluation with its contexts (evaluation-<metric>.json) and the descriptors on,
   contexts off (descriptors-on-<metric>.json), where saved.

   py -m testing.checks.proper_scores <dataset>|all     writes the dataset's section of data/prospectingclaude/proper-scores.txt"""

import json
import math
import statistics as st
import sys

from simulation import Outdated, across, results, saved_runs
from simulation.descriptors import RUNS
from simulation.progress import Progress
from simulation.running_bound import RUNS as BOUND_RUNS
from simulation.scoring import FLOOR, beyond, error, interval, pinball

RS = ("0.5", "0.8", "0.9")


def measures(ps):
    """{measure: value} over the cases, each (actual, {r: forecast}) for one side."""
    if not ps:
        return {}
    typical = st.median(error(a, f["0.5"]) for a, f in ps)
    by_actual = [abs(a - f["0.5"]) / a for a, f in ps if a > 0]
    scored = [pinball(a, f[r], float(r)) for a, f in ps for r in RS]
    scored = [s for s in scored if s is not None]
    # the median |log(actual / forecast)| at r 0.5: symmetric, a forecast twice too high costing what one half as
    # high does, and unsaturated where the typical error runs past 100% (the blueprint proofs; 2026-11-28)
    logged = [abs(math.log(a / max(f["0.5"], FLOOR * a))) for a, f in ps if a > 0]
    return {"typical": typical, "by actual": st.median(by_actual) if by_actual else None,
            "log error": st.median(logged) if logged else None,
            "pinball": st.mean(scored) if scored else None,
            "over 0.8": st.mean(beyond(a, f["0.8"]) for a, f in ps)}


def difference(name):
    """The model's measure less the baseline's over the cases, each (actual, model, baseline)."""
    def measure(cases):
        m = measures([(a, f) for a, f, _ in cases]).get(name)
        b = measures([(a, g) for a, _, g in cases]).get(name)
        return None if m is None or b is None or m == float("inf") or b == float("inf") else m - b
    return measure


def score(dataset, path):
    try:                                                 # a run made before the dataset's build not scored (2026-12-16)
        saved = saved_runs(dataset, [path.name])[path.name]
    except Outdated as e:
        print(f"\n{path.name}: not scored, {e}")
        return
    full = lambda f: all(f.get(r) is not None for r in RS)
    cases = [(p["actual"], p["model"], p["baseline"]) for p in saved["projects"]
             if isinstance(p["actual"], (int, float)) and full(p["model"]) and full(p["baseline"])]
    print(f"\n{path.name}: {len(cases)} of {len(saved['projects'])} projects both forecast")
    if len(cases) < 10:
        print("  too few to score")
        return
    m = measures([(a, f) for a, f, _ in cases])
    b = measures([(a, g) for a, _, g in cases])
    show = lambda k, x: "-" if x is None else f"{x:.2f}" if k in ("pinball", "over 0.8", "log error") else "inf" \
        if x == float("inf") else f"{100 * x:.0f}%"
    for k in ("typical", "by actual", "log error", "pinball", "over 0.8"):
        lo_hi = interval(cases, difference(k))
        gap = "-" if lo_hi is None else (f"{100 * lo_hi[0]:+.0f} to {100 * lo_hi[1]:+.0f} points"
                                          if k in ("typical", "by actual") else f"{lo_hi[0]:+.3f} to {lo_hi[1]:+.3f}")
        print(f"  {k}: model {show(k, m.get(k))}, baseline {show(k, b.get(k))}; model less baseline, 95% {gap}")


def bounded_run(dataset, metric):
    """The main evaluation, its contexts on, with the steps running at each fold's start in its past at least as long
       as they had run (simulation.running_bound, 2026-12-08), saved as evaluation-<metric>-bounded.json; None where
       the folds are not cut by time, as nothing is running there."""
    from simulation import evaluation
    from simulation.running_bound import bounded
    import preparation
    if preparation.settings(dataset).get("folds", {}).get("kind") != "time":
        return None
    path = results(dataset) / f"evaluation-{metric}-bounded.json"
    try:                                                 # run again where outdated (2026-12-16; before, kept whatever
        saved_runs(dataset, [path.name])                 # its age)
        fresh = True
    except Outdated:
        fresh = False
    if not fresh:
        with bounded(dataset):
            e = evaluation.evaluation(dataset, metric=metric, contexts=True)
        path.write_text(json.dumps(e, indent=1, default=str), encoding="utf-8")
    return path


def main(which, bounded=False, both=False):
    every = [(d, metric) for d, metric, _ in RUNS] + [("etp", "turnaround")]   # the blueprint proofs (2026-11-28)
    if both:                                             # both arms bounded (testing.forecasting.baseline_bound's saved runs,
        for dataset, metric in [(d, m) for d, (m, _) in BOUND_RUNS.items()] + [("hot", "turnaround")]:   # 2026-12-08)
            if which not in ("all", dataset):
                continue
            with across("proper-scores-both.txt", f"{dataset} {metric}", list(BOUND_RUNS) + ["hot turnaround"]):
                for cap in ("", "-cap", "-km", "-cap-contexts", "-cap-nodesc", "-cap-filed"):   # -km: FILL;
                                                                 # -contexts, -nodesc (2026-12-09): baseline_bound
                    path = results(dataset) / f"evaluation-{metric}-both-bounded{cap}.json"
                    if path.is_file():
                        score(dataset, path)
                if not any((results(dataset) / f"evaluation-{metric}-both-bounded{cap}.json").is_file()
                           for cap in ("", "-cap", "-km", "-cap-contexts", "-cap-nodesc", "-cap-filed")):
                    print(f"\nevaluation-{metric}-both-bounded*.json: not saved")
        return
    runs = [(d, metric) for d, metric in every if which in ("all", d)]
    bar = Progress("proper scores", len(runs))
    for dataset, metric in runs:
        if bounded:
            with across("proper-scores-bounded.txt", dataset, [d for d, _ in every]):
                path = bounded_run(dataset, metric)
                if path:
                    score(dataset, path)
                else:
                    print(f"\n{dataset}: leave-one-out, nothing running")
            bar.step()
            continue
        with across("proper-scores.txt", dataset, [d for d, _ in every]):
            for name in (f"evaluation-{metric}.json", f"descriptors-on-{metric}.json"):
                path = results(dataset) / name
                if path.is_file():
                    score(dataset, path)
                else:
                    print(f"\n{name}: not saved")
        bar.step()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all", "bounded" in sys.argv[2:], "both" in sys.argv[2:])
