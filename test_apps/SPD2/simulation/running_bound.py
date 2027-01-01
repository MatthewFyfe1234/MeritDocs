"""Running steps counted as at least this long (2026-11-29). A forward fold's past holds only the records of steps
ended before its block began, so a step still running then is missing, and the longest steps are missing most: the
forecasts run short. Here each step running at the fold's start (begun before it, ended after) enters that fold's
past with its elapsed metric (dataset.json's records "elapsed") known only as at least the time it had run, L; its
value drawn from the step's ended values in that past at L or more (the step's own distribution beyond L, as a
survival estimate would read it), L itself where none is that long. Only the model's past changes: the whole-project
baseline learns from the projects closed by then, as before.

Each dataset's main evaluation, contexts off, as it is and with running steps bounded, scored on the projects both
arms' model and the baseline forecast.

The same bound at a cut (Running): testing.forecasting.contracts and testing.forecasting.jobs with "bounded" (2026-12-08).

   py -m simulation.running_bound <dataset>      writes data/<dataset>/prospectingclaude/running-bound.txt"""

import contextlib
import dataclasses
import random
import sys
from datetime import date, datetime

import preparation
from business.implementation import records
from simulation import evaluation, results
from simulation.scoring import error, median, ratio_error

# CAP (2026-12-08): a step counted only while it has run no longer than its CAP quantile of the step's ended values in
# the past; one running longer is taken as a backlog left open, not work under way (HOT's tasks open for months flood
# a weekly fold). None: every running step counted, as before.
CAP = None

# FILL (2026-12-08): how a running step's value is drawn. "draw": from the step's ended values at L or more, each alike.
# "km": from the Kaplan-Meier estimate of the step's values, the ended ones as events and the running ones as
# censored at the time they had run, conditional on L or more; the steps still running thin the ended ones they
# outlast, so each ended value is weighted by how many were still at risk of it. The mass beyond the last ended value
# (only running steps there) has no value to give and is left out, L where no ended value is that long.
FILL = "draw"

RUNS ={"bpic2012": ("turnaround", 300), "wahis": ("days", 300), "msha": ("days", 300), "moodle": ("turnaround", 200),
        "scales": ("duration", 300), "sf-buildings": ("days", 300), "lade": ("minutes", 300),
        "pharma": ("hours", 300), "etp": ("turnaround", 300), "hot": ("work", 300),
        "taipei": ("days", 300), "washington": ("days", 300), "nyc-parks": ("days", 300),
        "cincinnati-fleet": ("days", 300), "llm-training": ("minutes", 300),           # 2026-12-23
        "nyc-trees": ("days", 300)}                                                    # 2026-12-30


def cutoff(name, given):
    """The date a time fold's block began, from its name (preparation._folds names it)."""
    f = given["folds"]
    if f.get("days"):
        return date.fromisoformat(name)
    year, tag = name.split()
    return date(int(year), (int(tag[1:]) - 1) * f.get("months", 6) + 1, 1)


class Running(records.Running):
    """business.implementation.records.Running for a model, its step times as preparation dates them, its running
       steps drawn as FILL and capped at CAP as they stand when added is called (2026-12-08: shared with
       testing.forecasting.contracts and testing.forecasting.jobs, the forward tests whose past is a cut, so the window
       can be removed there too)."""

    def __init__(self, M):
        super().__init__(M["trace"], preparation.step_times(M), M["records"]["elapsed"], M["records"]["hours per unit"])

    def added(self, past, a, tested, rng):
        return super().added(past, a, tested, rng, FILL, CAP)


@contextlib.contextmanager
def capped(q):
    """The bound capped at quantile q (see CAP) for the length of the block."""
    global CAP
    held, CAP = CAP, q
    try:
        yield
    finally:
        CAP = held


@contextlib.contextmanager
def filled(how):
    """Running steps' values drawn as how gives (see FILL) for the length of the block."""
    global FILL
    held, FILL = FILL, how
    try:
        yield
    finally:
        FILL = held


@contextlib.contextmanager
def bounded(dataset):
    original = preparation.folds
    counts = []

    def folds(M, given):
        out = original(M, given)
        if given.get("folds", {}).get("kind") != "time":
            return out
        running = Running(M)
        rng, changed = random.Random(0), []
        for fold in out:
            a = datetime.combine(cutoff(fold.name, given), datetime.min.time())
            added = running.added(fold.past, a, fold.tested, rng)
            counts.append(len(added))
            changed.append(dataclasses.replace(fold, past=list(fold.past) + added))
        print(f"{dataset}: running steps added, a fold: {min(counts)}-{max(counts)}", file=sys.stderr, flush=True)
        return changed
    preparation.folds = folds
    try:
        yield
    finally:
        preparation.folds = original


def main(dataset):
    metric, per_fold = RUNS[dataset]
    runs = {}
    for name in ("as is", "bounded"):
        print(f"{dataset}: {name}", file=sys.stderr, flush=True)
        with bounded(dataset) if name == "bounded" else contextlib.nullcontext():
            e = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)
        runs[name] = {p["project"]: p for p in e["projects"]}
    has = lambda p, kind: p[kind].get(0.5) is not None
    common = sorted(set.intersection(*({q for q, p in ps.items() if has(p, "model") and has(p, "baseline")}
                                       for ps in runs.values())), key=str)
    lines = [f"{dataset} {metric}, contexts off, running steps bounded below in the model's past; on the "
             f"{len(common)} projects both arms' model and the baseline forecast:"]
    for name, ps in runs.items():
        row = []
        for kind in ("model", "baseline"):
            pairs = [(ps[q]["actual"], ps[q][kind]) for q in common]
            row.append(f"{kind} typical {median([error(a, f[0.5]) for a, f in pairs]):.0%}, ratio "
                       f"{median([ratio_error(a, f[0.5]) for a, f in pairs]):.0%}, over at r 0.8 "
                       f"{sum(a > f[0.8] for a, f in pairs) / len(pairs):.2f}")
        lines.append(f"  {name:8} " + "; ".join(row))
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "running-bound.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
