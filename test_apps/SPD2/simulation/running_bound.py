"""Running steps counted as at least this long (2026-11-29). A forward fold's past holds only the records of steps
ended before its block began, so a step still running then is missing, and the longest steps are missing most: the
forecasts run short. Here each step running at the fold's start (begun before it, ended after) enters that fold's
past with its elapsed metric (dataset.json's records "elapsed") known only as at least the time it had run, L; its
value drawn from the step's ended values in that past at L or more (the step's own distribution beyond L, as a
survival estimate would read it), L itself where none is that long. Only the model's past changes: the whole-project
baseline learns from the projects closed by then, as before.

Each dataset's main evaluation, contexts off, as it is and with running steps bounded, scored on the projects both
arms' model and the baseline forecast.

   py -m simulation.running_bound <dataset>      writes data/<dataset>/prospectingclaude/running-bound.txt"""

import contextlib
import dataclasses
import random
import sys
from bisect import bisect_left
from datetime import date, datetime

import business
import preparation
from simulation import evaluation, results
from simulation.scoring import error, ratio_error

RUNS = {"bpic2012": ("turnaround", 300), "wahis": ("days", 300), "msha": ("days", 300), "moodle": ("turnaround", 200),
        "scales": ("duration", 300), "sf-buildings": ("days", 300)}


def cutoff(name, given):
    """The date a time fold's block began, from its name (preparation._folds names it)."""
    f = given["folds"]
    if f.get("days"):
        return date.fromisoformat(name)
    year, tag = name.split()
    return date(int(year), (int(tag[1:]) - 1) * f.get("months", 6) + 1, 1)


@contextlib.contextmanager
def bounded(dataset):
    original = preparation.folds
    counts = []

    def folds(M, given):
        out = original(M, given)
        if given.get("folds", {}).get("kind") != "time":
            return out
        elapsed, per = M["records"]["elapsed"], M["records"]["hours per unit"]
        times = preparation.step_times(M)
        one = {}                                         # the step's one record of the elapsed metric, where it has one
        for r in M["trace"]:
            if r.metric == elapsed and isinstance(r.value, (int, float)):
                one[(r.project, r.step)] = None if (r.project, r.step) in one else r
        spans = sorted((s, e, k) for k, (s, e) in times.items() if one.get(k))
        starts = [s for s, _, _ in spans]
        rng, changed = random.Random(0), []
        for fold in out:
            a = datetime.combine(cutoff(fold.name, given), datetime.min.time())
            ended = {}
            for r in fold.past:
                if r.metric == elapsed and isinstance(r.value, (int, float)):
                    ended.setdefault(r.step, []).append(r.value)
            for v in ended.values():
                v.sort()
            added = []
            for s, e, k in spans[:bisect_left(starts, a)]:
                if e.date() < a.date() or k[0] in fold.tested:
                    continue                             # ended by then (in the past already), or tested here
                low = (a - s).total_seconds() / 3600 / per
                beyond = ended.get(k[1], [])
                longer = beyond[bisect_left(beyond, low):]
                added.append(dataclasses.replace(one[k], value=rng.choice(longer) if longer else low))
            counts.append(len(added))
            changed.append(dataclasses.replace(fold, past=list(fold.past) + added))
        print(f"{dataset}: running steps added, a fold: {min(counts)}-{max(counts)}", file=sys.stderr, flush=True)
        return changed
    preparation.folds = folds
    try:
        yield
    finally:
        preparation.folds = original


def median(v):
    v, n = sorted(v), len(v)
    return None if not n else v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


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
