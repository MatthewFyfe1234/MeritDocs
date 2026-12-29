"""Do forecasts combined under independence hold at the job? For each job of several steps in a project, the job's
forecast is set against its recorded total two ways:

   independent   the model's own: the distribution behind the contract's phi(j) (business.offer's job samples),
                 the steps' samples accumulated as independent, in the eligible agents' context
   together      an extension the model does not make: the steps' samples summed rank by rank (the k-th smallest
                 of each), as if the steps ran long or short together (2026-12-07; before, independent was
                 resampled here from the step samples rather than read from the model)

Scored by the share of jobs over the forecast at r, against 1 - r, and the typical error at r 0.5. Where the steps
of a job tend to run long together, the independent sum understates the spread and is exceeded too often at high r.
The job's total is the sum of its steps' values: right for a metric totalled over the steps, and for time where a
job's steps run one after another.

   py -m testing.forecasting.jobs <dataset> <metric> [projects]     writes data/<dataset>/jobs-<metric>.txt
   py -m testing.forecasting.jobs <dataset> <metric> others [n]     leave-one-out on n projects (1000), jobs-<metric>-others.txt
   py -m testing.forecasting.jobs <dataset> <metric> bounded [projects]     forward, the steps running at each fold's start in
                                                   its past at least as long as they had run (simulation.running_bound,
                                                   2026-12-08), jobs-<metric>-bounded.txt"""

import statistics as st
import sys

import business
from simulation import ran, results
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, error
import preparation
from business.analysis.forecasting import percentile
from business.structure.derivation import derive

SAMPLES = 1000
RS = (0.5, 0.8, 0.9)


def main(dataset_id, metric, limit=None, tag=""):
    M = business.load_model(dataset_id)
    G = M["G"]
    given = preparation.settings(dataset_id)
    tested = []
    for fold in preparation.folds(M, given):
        tested += [(fold, i) for i in fold.tested]
    if limit and len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    rows = []                                            # (steps in the job, actual, {forecast: samples})
    records = records_by_project(M["trace"])             # each project's delivery reads only its own records
    bar, memo = Progress(f"{dataset_id} {metric}", len(tested)), Memo()   # the bar to stderr, the queue's log
    for n, (fold, i) in enumerate(tested):
        bar.step()
        d = business.delivered({**M, "trace": records.get(i, [])}, i)
        steps = derive(M["selections"][i], M["mu"], G).steps
        if not d.recorded or len(d.recorded) != len(steps):
            continue
        offered = business.offer({**M, "trace": fold.past}, M["selections"], i, 0.5, memo=memo.of(fold.past))
        by_job = {}
        for s in sorted(steps):                          # sorted: a set's order varies between runs, and the draws
                                                         # below follow it (2026-11-29; before, not reproducible)
            by_job.setdefault(G.steps[s].job, []).append(s)
        for j, ss in by_job.items():
            if len(ss) < 2 or not all(metric in d.recorded[s] for s in ss):
                continue
            own = [offered.step_samples.get(s, {}).get(metric) for s in ss]
            independent = (offered.job_samples or {}).get(j, {}).get(metric)
            if any(not o for o in own) or not independent:
                continue
            actual = sum(d.recorded[s][metric] for s in ss)
            ranked = [sorted(o) for o in own]
            together = [sum(o[k * len(o) // SAMPLES] for o in ranked) for k in range(SAMPLES)]
            rows.append((len(ss), actual, {"independent": independent, "together": together}))
    lines = [ran(),
             f"{dataset_id} {metric}: {len(rows)} jobs of two or more steps, each job's total against its steps'",
             "forecasts combined; share over the forecast at r 0.5 / 0.8 / 0.9 (nominal 0.50 / 0.20 / 0.10), typical",
             "error at r 0.5"]
    for label, part in [("all jobs", rows)] + [(f"jobs of {k} steps", [r for r in rows if r[0] == k])
                                                for k in sorted({r[0] for r in rows})]:
        if len(part) < 20:
            continue
        cells = []
        for name in ("independent", "together"):
            over = [sum(beyond(a, percentile(f[name], r)) for _, a, f in part) / len(part) for r in RS]
            err = st.median(error(a, percentile(f[name], 0.5)) for _, a, f in part)       # 0 or less a miss
            cells.append(f"{name}: over {' / '.join(f'{o:.2f}' for o in over)}, error {err:.0%}")
        lines.append(f"  {label} (n {len(part)}): " + " | ".join(cells))
    text = "\n".join(lines)
    print(text)
    (results(dataset_id) / f"jobs-{metric}{tag}.txt").write_text(text + "\n", encoding="utf-8")


def leave_one_out(dataset_id, metric, n=1000):
    """main on n projects evenly spaced, each forecast from every other project's records (simulation.window), so
       the test window's short past does not enter: whether jobs still run over with the window effect gone."""
    from simulation.window import others
    M = business.load_model(dataset_id)
    kept = preparation.projects(M, preparation.settings(dataset_id))
    ids = [kept[k * len(kept) // n] for k in range(min(n, len(kept)))]
    with others(ids):
        main(dataset_id, metric, tag="-others")


if __name__ == "__main__":
    if "bounded" in sys.argv[3:]:                        # the steps running at each fold's start in its past, at
        from simulation.running_bound import bounded     # least as long as they had run (2026-12-08)
        args = [a for a in sys.argv[3:] if a != "bounded"]
        with bounded(sys.argv[1]):
            main(sys.argv[1], sys.argv[2], int(args[0]) if args else None, tag="-bounded")
    elif "others" in sys.argv[3:]:
        args = [a for a in sys.argv[3:] if a != "others"]
        leave_one_out(sys.argv[1], sys.argv[2], int(args[0]) if args else 1000)
    else:
        main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
