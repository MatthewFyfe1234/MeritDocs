"""The elapsed value along paths against the calendar span (2026-11-30): a project's actual elapsed value is the
longest path of its recorded step times through the derived process (business.delivered, the time operator), so it
holds no time between steps the records do not, and moves with the master's arcs; the houses' rebuild of 2026-11-30
shortened theirs to a median 0.78 of before. Where the records are dated, each project's span on the ground, its
first step's start to its last step's end (preparation.step_times), in the metric's units, can be read apart from the
process. The houses and DSLIB IT, whose times are working hours on dated days, span in working hours, 8 a day and
weekends off (simulation.lags.spans).

From each dataset's saved evaluation with descriptors on (descriptors-on-<metric>.json, contexts off), and, where
the file differs from git HEAD, the one before: the actual along paths against the span (median ratio, 10th and 90th
percentiles, the share under 0.9), and the model's and the baseline's forecasts scored against the span and against
the actual along paths. Reads only.

   py -m simulation.calendar_span <dataset>|all      writes the dataset's section of data/prospectingclaude/calendar-span.txt"""

import json
import statistics as st
import subprocess
import sys
from datetime import timedelta

import business
import preparation
from simulation import across, results
from simulation.descriptors import RUNS
from simulation.lags import spans as working_spans
from simulation.progress import Progress
from simulation.scoring import beyond, error

ROOT = results(None).parents[1]                     # the SPD2 folder


def working_hours(a, b):
    """8 hours for each weekday from a to b, both counted."""
    n, d = 0, a
    while d <= b:
        n += d.weekday() < 5
        d += timedelta(days=1)
    return 8 * n


def project_spans(M):
    """{project: its span in the elapsed metric's units}."""
    per = (M.get("records") or {}).get("hours per unit")
    if per is None:                                  # working hours on dated days
        first = {}
        for (i, _), (a, b) in working_spans(M).items():
            s, e = first.get(i, (a, b))
            first[i] = (min(s, a), max(e, b))
        return {i: working_hours(a, b) for i, (a, b) in first.items()}
    first = {}
    for (i, _), (a, b) in preparation.step_times(M).items():
        s, e = first.get(i, (a, b))
        first[i] = (min(s, a), max(e, b))
    return {i: (b - a).total_seconds() / 3600 / per for i, (a, b) in first.items()}


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))]


def scored(e, span, label):
    rows = [p for p in e["projects"] if p["project"] in span and span[p["project"]] > 0]
    if not rows:
        print(f"  {label}: no project both forecast and dated")
        return
    ratio = [p["actual"] / span[p["project"]] for p in rows]
    print(f"  {label}: {len(rows)} projects; the actual along paths / the span: median {st.median(ratio):.2f} "
          f"(10th {pct(ratio, 0.1):.2f}, 90th {pct(ratio, 0.9):.2f}), under 0.9 in {sum(r < 0.9 for r in ratio) / len(ratio):.0%}",
          flush=True)
    for kind in ("model", "baseline"):
        f = [p for p in rows if p[kind].get("0.5") is not None and p[kind].get("0.8") is not None]
        if not f:
            continue
        on_span = st.median(error(span[p["project"]], p[kind]["0.5"]) for p in f)
        on_path = st.median(error(p["actual"], p[kind]["0.5"]) for p in f)
        over_span = sum(beyond(span[p["project"]], p[kind]["0.8"]) for p in f) / len(f)
        over_path = sum(beyond(p["actual"], p[kind]["0.8"]) for p in f) / len(f)
        print(f"    {kind} ({len(f)}): against the span {on_span:.0%}, over at r 0.8 {over_span:.2f}; against the "
              f"actual along paths {on_path:.0%}, {over_path:.2f}", flush=True)


def run(dataset, metric):
    bar = Progress(f"{dataset} loading", 1)
    M = business.load_model(dataset)
    bar.step()
    span = project_spans(M)
    print(f"{dataset} {metric}: the actual elapsed along paths against the span, first start to last end; typical "
          "error at r 0.5, share over at r 0.8")
    path = results(dataset) / f"descriptors-on-{metric}.json"
    if not path.exists():
        print(f"  no saved evaluation ({path.name})")
        return
    now = path.read_text(encoding="utf-8")
    scored(json.loads(now), span, "as built")
    old = subprocess.run(["git", "show", f"HEAD:./{path.relative_to(ROOT).as_posix()}"], capture_output=True,
                         text=True, encoding="utf-8", cwd=ROOT)
    if old.returncode == 0 and old.stdout != now:
        scored(json.loads(old.stdout), span, "the saved evaluation at git HEAD")


def main(which):
    names = [d for d, *_ in RUNS]
    for dataset, metric, _ in RUNS:
        if which not in ("all", dataset):
            continue
        with across("calendar-span.txt", dataset, names):
            try:
                run(dataset, metric)
            except Exception as e:
                print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
