"""The forward overrun as the test window (2026-12-08). A forward fold's past holds only what had ended by its start, so
the projects filed shortly before it are there only where they were quick: the past runs short. Here each fold's past,
for the model and the baseline alike, keeps only the projects filed long enough before its start that nearly all
like them had finished: filed before the start less the 90th percentile of the spans (filing to last end) of the
projects closed by then. Where the forward overrun goes, it was the window, not the forecast; the cost is the recent
past.

On the projects both runs' model and baseline forecast: each arm as it is and settled, typical error, ratio error and
over at r 0.8; the settled model against the settled baseline, and each arm settled against itself as it is, by
whose median is the closer, with a sign test.

   py -m testing.forecasting.settled <dataset> [metric=<m>]      a dataset of simulation.running_bound.RUNS; writes
                                                         data/<dataset>/prospectingclaude/settled[-<m>].txt"""

import contextlib
import dataclasses
import sys
from datetime import datetime, timedelta

import business
import preparation
from simulation import evaluation, results
from simulation.running_bound import RUNS, cutoff
from simulation.scoring import error, median, ratio_error, sign_test

Q = 0.9                                                  # the share of like projects finished by the horizon


@contextlib.contextmanager
def settled(dataset):
    original = preparation.folds
    held = []

    def folds(M, given):
        out = original(M, given)
        if given.get("folds", {}).get("kind") != "time":
            return out
        times = preparation.step_times(M)
        first, last = {}, {}
        for (p, _), (s, e) in times.items():
            first[p] = min(first.get(p, s), s)
            last[p] = max(last.get(p, e), e)
        changed = []
        for fold in out:
            a = datetime.combine(cutoff(fold.name, given), datetime.min.time())
            spans = sorted((last[p] - first[p]).total_seconds() for p in fold.closed if p in first)
            if not spans:
                changed.append(fold)
                continue
            horizon = a - timedelta(seconds=spans[min(len(spans) - 1, int(Q * len(spans)))])
            old = lambda p: p in first and first[p] < horizon
            past = [r for r in fold.past if old(r.project)]
            held.append((len(past), len(fold.past)))
            changed.append(dataclasses.replace(fold, past=past, closed={p for p in fold.closed if old(p)}))
        print(f"{dataset}: past records kept, a fold: {min(k / n for k, n in held if n):.0%}-"
              f"{max(k / n for k, n in held if n):.0%}", file=sys.stderr, flush=True)
        return changed
    preparation.folds = folds
    try:
        yield held
    finally:
        preparation.folds = original


def main(dataset, *options):
    metric, per_fold = RUNS[dataset]
    metric = next((o.split("=", 1)[1] for o in options if o.startswith("metric=")), metric)
    print(f"{dataset}: as it is", file=sys.stderr, flush=True)
    plain = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)
    print(f"{dataset}: settled", file=sys.stderr, flush=True)
    with settled(dataset) as held:
        late = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)
    arms = {"model as is": {p["project"]: p["model"] for p in plain["projects"]},
            "baseline as is": {p["project"]: p["baseline"] for p in plain["projects"]},
            "model settled": {p["project"]: p["model"] for p in late["projects"]},
            "baseline settled": {p["project"]: p["baseline"] for p in late["projects"]}}
    actual = {p["project"]: p["actual"] for p in plain["projects"]}
    has = lambda f: f is not None and f.get(0.5) is not None
    common = sorted((q for q in actual if all(q in a and has(a[q]) for a in arms.values())), key=str)
    kept = [k / n for k, n in held if n]
    lines = [f"{dataset} {metric}, contexts off; each fold's past only the projects filed before its start less the "
             f"{Q:.0%} span of those closed by then (past records kept, a fold: {min(kept):.0%}-{max(kept):.0%}); on "
             f"the {len(common)} projects all four forecast: typical error, ratio error, over at r 0.8"]
    for label, f in arms.items():
        lines.append(f"  {label:17} {median([error(actual[q], f[q][0.5]) for q in common]):.0%}, "
                     f"{median([ratio_error(actual[q], f[q][0.5]) for q in common]):.0%}, "
                     f"{sum(actual[q] > f[q][0.8] for q in common) / len(common):.2f}")

    def closer(x, y, label):
        w = sum(abs(actual[q] - x[q][0.5]) < abs(actual[q] - y[q][0.5]) for q in common)
        l = sum(abs(actual[q] - x[q][0.5]) > abs(actual[q] - y[q][0.5]) for q in common)
        lines.append(f"  {label}: its median closer on {w}, further on {l}, sign test p {sign_test(w, l):.3g}")
    closer(arms["model settled"], arms["baseline settled"], "the model settled against the baseline settled")
    for side in ("model", "baseline"):
        closer(arms[f"{side} settled"], arms[f"{side} as is"], f"the {side} settled against as it is")
    text = "\n".join(lines)
    print(text, flush=True)
    name = f"settled{'-' + metric if metric != RUNS[dataset][0] else ''}.txt"
    (results(dataset) / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
