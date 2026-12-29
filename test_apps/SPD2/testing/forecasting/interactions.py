"""How much of a project's outcome comes from its steps and how much from what happens between them (2026-12-20), for SNN's
"outcomes largely depend on their interactions". A project's overrun, its time from the first step's start to the last
one's end against that forecast (each step at its median, simulation.agent_view View, carried along its process), in
parts that add to it exactly:

   the steps       each step's own overrun put into the forecast process alone, the others as forecast, summed
   their meeting   every step's overrun put in at once, beyond that sum: what paths hide or bring out where they join
   between them    the time the dates show beyond the steps' own times along the process: waits, less any overlap

Each part over the sum of the actual and forecast times, so no long project decides. A part's share of the overruns is its
covariance with the whole over the whole's variance, the shares adding to one, with 95% intervals over the projects.

   run together    the spread (variance) of the steps' summed overruns over the sum of their own spreads, 1 where a step
                   running long says nothing of the others; p against each step's overruns dealt afresh among the
                   projects with the step

Where the process is one chain whose steps' times are read from the same dates (the courts, the permits, Taipei), the steps
are all there is by the make of the records; the first two parts tell something only where steps run side by side.

The later half of the dates, CAP projects evenly spaced, whose every step is recorded and forecast.

   py -m testing.forecasting.interactions <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/interactions.txt"""

import statistics as st
import sys

import numpy as np

import preparation
from business.analysis.accumulation import along
from business.implementation.ordering import ordering
from business.structure.derivation import derive
from simulation import across, evenly
from simulation.agent_view import View, read
from testing.forecasting.process_shape import RUNS
from simulation.progress import Progress
from simulation.scoring import interval

CAP, DEALS = 1200, 500
PARTS = ("the steps", "their meeting", "between them")


def whole(own, before, order):
    X = {}
    for s in order:
        X[s] = own[s] + max((X[u] for u in before[s]), default=0.0)
    return max(X.values())


def run(dataset, say):
    metric = RUNS[dataset]
    view = View(dataset, metric)
    M, S = view.M, view.M["selections"]
    G, ops = M["G"], M["operators"][metric]
    hours = (M["records"] or {}).get("hours per unit") or 24
    times, actual = preparation.step_times(M), {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            actual[r.project, r.step] = actual.get((r.project, r.step), 0.0) + r.value
    can = []
    for p in sorted(preparation.projects(M, preparation.settings(dataset))):
        if not view.first(p):
            x = derive(S[p], M["mu"], G)
            if len(x.steps) > 1 and all((p, s) in actual and (p, s) in times for s in x.steps):
                can.append((p, x))
    rows, singles = [], []                               # each project's (whole, parts); {step: its overrun's effect}
    can = evenly(can, CAP)
    bar = Progress(f"{dataset} projects", len(can))
    for p, x in can:
        bar.step()
        process = along(x, G, ops)
        order = ordering(process)
        f = {s: read(view.forecast(p, (s,)), 0.5) for s in order}
        if any(v is None for v in f.values()):
            continue
        f = {s: max(v, 0.0) for s, v in f.items()}       # a fit can dip below zero, which a path would read as a join
        before = {s: [u for u, v in process.precedence if v == s and u in f] for s in order}
        span = (max(times[p, s][1] for s in order) - min(times[p, s][0] for s in order)).total_seconds() / 3600 / hours
        planned, done = whole(f, before, order), whole({s: actual[p, s] for s in order}, before, order)
        scale = span + planned
        if scale <= 0 or span <= 0:
            continue
        one = {s: (whole({**f, s: actual[p, s]}, before, order) - planned) / scale for s in order}
        total = sum(one.values())
        rows.append(((span - planned) / scale, total, (done - planned) / scale - total, (span - done) / scale))
        singles.append(one)
    if len(rows) < 100:
        say(f"{dataset} {metric}: {len(rows)} projects with every step recorded and forecast, too few")
        return
    X = np.array(rows)

    def share(k):
        return lambda ks: (lambda c: c[0, 1] / c[0, 0])(np.cov(X[np.asarray(ks)][:, 0], X[np.asarray(ks)][:, k]))
    every = list(range(len(X)))
    say(f"{dataset} {metric}: {len(X)} later projects, a median of {st.median(len(x) for x in singles):.0f} steps")
    cells = []
    for k, name in enumerate(PARTS, 1):
        low, high = interval(every, share(k), draws=500)
        cells.append(f"{name} {share(k)(every):.0%} ({low:.0%} to {high:.0%})")
    say("  of the overruns: " + "; ".join(cells))
    by = {}
    for k, x in enumerate(singles):
        for s, v in x.items():
            by.setdefault(s, ([], []))[0].append(k)
            by[s][1].append(v)
    by = {s: (np.array(a), np.array(b) - np.mean(b)) for s, (a, b) in by.items()}
    own = sum(float((b ** 2).sum()) for _, b in by.values())

    def together(deal=None):
        total = np.zeros(len(X))
        for a, b in by.values():
            total[a] += deal.permutation(b) if deal else b
        return float((total ** 2).sum()) / own if own else 1.0
    real, rng = together(), np.random.default_rng(0)
    far = sum(together(rng) >= real for _ in range(DEALS))
    say(f"  the steps run together: {real:.2f} times the spread of steps apart (p {(far + 1) / (DEALS + 1):.3f})")


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"interactions: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("interactions.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
