"""Forecasting during progress with and without the running steps counted, on the same checkpoints (2026-12-08). The
unfolding's report scores each run on the checkpoints its arms all forecast, so the two runs can rest on different
projects (HOT's turnaround: 235 checkpoints after one step as is, 50 with the bound). Here both runs are scored on
the checkpoints both models forecast, the model's arm only: typical error at r 0.5, the share over at r 0.8, and
which median is the closer, with a sign test.

With km (2026-12-08) a third run, the running steps' values from the Kaplan-Meier estimate (simulation.running_bound
FILL), scored on the checkpoints all three forecast, against as it is and against the bound's plain draw.

   py -m testing.forecasting.bound_paired <dataset> <metric> [limit] [cap] [km]
                                                               writes data/<dataset>/prospectingclaude/
                                                               bound-paired-<metric>[-cap][-km].txt; cap, see
                                                               simulation.running_bound.CAP (at 0.9)"""

import contextlib
import statistics as st
import sys

from business.analysis.forecasting import percentile
from simulation import results, unfolding
from simulation.running_bound import bounded, capped, filled
from simulation.scoring import beyond, error, sign_test


def main(dataset, metric, limit=None, *options):
    limit = int(limit) if limit else None
    cap = 0.9 if "cap" in options else None              # see simulation.running_bound.CAP
    km = "km" in options
    runs = {}
    for name in ("as is", "bounded") + (("km",) if km else ()):
        print(f"{dataset} {metric}: {name}", file=sys.stderr, flush=True)
        with bounded(dataset) if name != "as is" else contextlib.nullcontext(), capped(cap), \
                filled("km" if name == "km" else "draw"):
            rows = unfolding.unfolding(dataset, metric, limit)
        # only the model's median and r 0.8 kept, not its samples, so the first run's forecasts do not sit in memory
        # through the second (2026-12-08: the runs reached a gigabyte)
        runs[name] = {(row[3], row[0]): (row[1], percentile(row[2]["model"], 0.5), percentile(row[2]["model"], 0.8))
                      for row in rows if row[2].get("model")}
        del rows
    lines = [f"{dataset} {metric}: the amount still to come after k steps done, the model with and without the steps "
             f"running at each fold's start counted, on the checkpoints both forecast; typical error (over at r 0.8)"]
    for name, got in runs.items():
        lines.append(f"  {name}: {len(got)} checkpoints forecast")
    common = set.intersection(*(set(got) for got in runs.values()))
    pairs = [("bounded", "as is")] + ([("km", "as is"), ("km", "bounded")] if km else [])
    for k in sorted({k for _, k in common}):
        keys = sorted(c for c in common if c[1] == k)
        if len(keys) < 5:
            continue
        cells, medians = [], {}
        for name in runs:
            scored = [runs[name][c] for c in keys]
            medians[name] = [m for _, m, _ in scored]
            cells.append(f"{name} {st.median(error(a, m) for a, m, _ in scored):.0%} "
                         f"({sum(beyond(a, m8) for a, _, m8 in scored) / len(scored):.2f})")
        actual = [runs["as is"][c][0] for c in keys]
        tests = []
        for x, y in pairs:
            closer = sum(abs(a - b) < abs(a - m) for a, m, b in zip(actual, medians[y], medians[x]))
            further = sum(abs(a - b) > abs(a - m) for a, m, b in zip(actual, medians[y], medians[x]))
            tests.append(f"{x} against {y} closer in {closer}, further in {further}, sign test p "
                         f"{sign_test(closer, further):.3g}")
        lines.append(f"  after {k} done (n {len(keys)}): " + " | ".join(cells) + "; " + "; ".join(tests))
    text = "\n".join(lines)
    print(text, flush=True)
    name = f"bound-paired-{metric}{'-cap' if cap else ''}{'-km' if km else ''}.txt"
    (results(dataset) / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
