"""Drift: whether a step's elapsed values lengthen or shorten over the years (2026-12-08). Forward in time, the past
always runs behind; where steps grow longer year on year, a forecast from the past runs short even once the steps
still running at the cut are counted (simulation.running_bound), as the permits' and the courts' contracts and jobs
still do. Records only, no forecast.

For each step of the elapsed metric (dataset.json's records "elapsed"), each record's log ratio to the step's median
over every year; by the year the record began, the median of those ratios across every step (a yearly index, as
times the step's usual value), with the records counted; and the rank correlation of the year with the ratio, over
every record, with its 95% interval resampling the records (simulation.scoring.interval). A step's records by year
are read only where the step has MIN or more in the year.

With forecast (2026-12-08), each project step against the model's forecast of it, leave-one-out with its descriptors
(simulation.agent_view.expected; CAP project steps, evenly spaced), not its step's median: a change in the work, not
in the mix of projects. With metric=<m>, another metric than the elapsed; with waiting, the elapsed less the metric
at each project step (HOT's turnaround less its work: the time before a volunteer took the task up).

With spread, the forecast's sample shared evenly across the years, so thin later years are in it.

   py -m testing.forecasting.drift <dataset>|all [forecast [spread]] [metric=<m>] [waiting]
                                            writes the dataset's section of data/prospectingclaude/drift.txt"""

import math
import statistics as st
import sys
from datetime import datetime

import business
from simulation import across
from simulation.agent_view import expected, units
from simulation.progress import Progress
from simulation.scoring import interval, spearman

MIN, CAP = 20, 4000
DATASETS = ("sf-buildings", "scales", "msha", "bpic2012", "moodle", "wahis", "hot", "taipei", "washington",
            "nyc-parks", "cincinnati-fleet", "llm-training")         # the last two 2026-12-23


def when(t):
    try:
        return datetime.fromisoformat(str(t)[:19]) if t else None
    except ValueError:
        return None


def run(dataset, metric=None, forecast=False, waiting=False, spread=False):
    M = business.load_model(dataset)
    elapsed = (M.get("records") or {}).get("elapsed")
    metric = metric or elapsed
    by_step, ratio = {}, None
    if not (forecast or waiting):
        for r in M["trace"]:
            if r.metric == metric and r.time and isinstance(r.value, (int, float)) and r.value > 0:
                w = when(r.time)
                if w:
                    by_step.setdefault(r.step, []).append((w, r.value))
    else:
        # each project step combined (agent_view.units); waiting, the elapsed less the work at the same step
        rows = [(i, s, t, v) for i, s, _, t, v in units(M, elapsed if waiting else metric, field=None)]
        if waiting:
            if forecast:
                raise ValueError("drift: waiting has no forecast of its own; run it against its step's median")
            work = {(i, s): v for i, s, _, _, v in units(M, metric, field=None)}
            rows = [(i, s, t, v - work[(i, s)]) for i, s, t, v in rows if (i, s) in work and v > work[(i, s)]]
            metric = f"{elapsed} less {metric}, waiting"
        rows = [x for x in rows if when(x[2])]
        if forecast:                                     # against the model's forecast, leave-one-out, its
            if len(rows) > CAP and spread:               # descriptors in: a change in the work, not in the mix
                by_year = {}                             # spread: the sample shared evenly across the years, so the
                for x in rows:                           # thin later years are in it (2026-12-08)
                    by_year.setdefault(when(x[2]).year, []).append(x)
                each = CAP // len(by_year)
                rows = [x for xs in by_year.values() for x in
                        (xs if len(xs) <= each else [xs[k * len(xs) // each] for k in range(each)])]
            elif len(rows) > CAP:
                rows = [rows[k * len(rows) // CAP] for k in range(CAP)]
            exp = expected(M, metric, [(i, s) for i, s, _, _ in rows], label=f"{dataset} drift, forecast")
            ratio = {(i, s): v / exp[(i, s)] for i, s, _, v in rows if (i, s) in exp}
            rows = [x for x in rows if (x[0], x[1]) in ratio]
        for i, s, t, v in rows:
            by_step.setdefault(s, []).append((when(t), ratio[(i, s)] if ratio else v))
    # by year; by month where the records span fewer than three years (HOT, 2026-12-08), each period then read as
    # months since the first, so the rank correlation stays one of time
    first = min((w for rs in by_step.values() for w, _ in rs), default=None)
    monthly = first is not None and len({w.year for rs in by_step.values() for w, _ in rs}) < 3
    period = (lambda w: (w.year - first.year) * 12 + w.month - first.month) if monthly else (lambda w: w.year)
    label = (lambda p: f"{first.year + (first.month - 1 + p) // 12}-{(first.month - 1 + p) % 12 + 1:02d}") if monthly \
        else str
    by_step = {s: [(period(w), v) for w, v in rs] for s, rs in by_step.items()}
    points = []                                          # (year, log ratio to the step's median)
    bar = Progress(f"{dataset} drift", len(by_step))
    for s, rs in by_step.items():
        bar.step()
        counts = {}
        for y, _ in rs:
            counts[y] = counts.get(y, 0) + 1
        m = 1.0 if ratio else st.median(v for _, v in rs)     # against the forecast: the ratio itself
        points += [(y, math.log(v / m)) for y, v in rs if counts[y] >= MIN]
    unit = "month" if monthly else "year"
    against = "the model's forecast of it" if ratio else "its step's median"
    kind = "project steps" if forecast or waiting else "records"
    print(f"{dataset} {metric}: {len(points)} {kind} of {len(by_step)} steps; each against {against}, "
          f"by the {unit} it began ({unit}s with {MIN}+ at the step)")
    years = sorted({y for y, _ in points})
    cells = []
    for y in years:
        ls = [l for yy, l in points if yy == y]
        cells.append(f"{label(y)} {math.exp(st.median(ls)):.2f} ({len(ls)})")
    print(f"  {unit}ly index, times the step's usual value (records): " + ", ".join(cells))
    if len(years) >= 2:
        rho = lambda ps: spearman([y for y, _ in ps], [l for _, l in ps])
        sample = points if len(points) <= 20000 else points[::len(points) // 20000 + 1]
        lo, hi = interval(sample, rho, draws=200)
        print(f"  rank correlation of the {unit} with the value: {rho(points):+.3f} (95% {lo:+.3f} to {hi:+.3f}, "
              f"{len(sample)} records resampled)")


def main(which, *options):
    metric = next((o.split("=", 1)[1] for o in options if o.startswith("metric=")), None)
    forecast, waiting, spread = "forecast" in options, "waiting" in options, "spread" in options
    tag = " ".join(x for x in (f"metric={metric}" if metric else "", "forecast" if forecast else "",
                               "waiting" if waiting else "", "spread" if spread else "") if x)
    for dataset in DATASETS:
        if which in ("all", dataset):
            key = f"{dataset} {tag}" if tag else dataset
            with across("drift.txt", key, list(DATASETS)):
                run(dataset, metric, forecast, waiting, spread)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all", *sys.argv[2:])
