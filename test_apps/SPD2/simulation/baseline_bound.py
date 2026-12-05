"""The baseline given running projects too (2026-11-29): simulation.running_bound lets the model's steps learn from steps
still running at a fold's start, each at least as long as it had run, and the model's forward lead grew; the
whole-project baseline learns from finished projects only, so part of that lead may be the bound, not the steps. Here
the baseline is bounded alike: each project begun before the fold's start and not finished by it enters the baseline's
past at least as long as it had run, L (the fold's start less its filing, in the metric's units), its value drawn from
the finished projects' values that long or longer, L itself where none is; its selection as it is known at the end,
as the model's past carries it (a limit stated in the write-up). An elapsed metric only (dataset.json's records).

On the projects the bounded model's evaluation tests: the model and the baseline each as it is and bounded, typical
error, ratio error and over at r 0.8 on the projects all four forecast, and the bounded model against the bounded
baseline project by project (ratio error, a two-sided sign test).

   py -m simulation.baseline_bound <dataset>      a dataset of simulation.running_bound.RUNS; writes
                                                  data/<dataset>/prospectingclaude/baseline-bound.txt"""

import random
import sys
from bisect import bisect_left
from datetime import datetime

import business
import preparation
from business.analysis.forecasting import percentile
from business.structure.derivation import derive
from simulation import evaluation, results
from simulation.progress import Progress, records_by_project
from simulation.running_bound import RUNS, bounded, cutoff
from simulation.scoring import error, ratio_error, sign_test

RS = (0.5, 0.8)


def median(v):
    v, n = sorted(v), len(v)
    return None if not n else v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def finished(M, given, metric):
    """{project: its value of metric}, the projects whose recorded steps are all their derived steps, as the
       evaluation's done."""
    own, out = records_by_project(M["trace"]), {}
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) and d.value \
                and metric in d.value:
            out[i] = d.value[metric]
    return out


def main(dataset):
    metric, per_fold = RUNS[dataset]
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    if M["records"].get("elapsed") != metric:
        raise SystemExit(f"{dataset}: {metric} is not its elapsed metric")
    per = M["records"]["hours per unit"]
    print(f"{dataset}: the model as it is", file=sys.stderr, flush=True)
    plain = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)
    print(f"{dataset}: the model bounded", file=sys.stderr, flush=True)
    with bounded(dataset):
        bound = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)

    done = finished(M, given, metric)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    inputs = {i: evaluation.whole(M["selections"][i], M["uses"].get(metric)) for i in done}
    filed = preparation.filed(M)
    folds = {f.name: f for f in preparation.folds(M, given)}
    rng, added = random.Random(0), []
    bar = Progress(f"{dataset} baseline bounded", len(bound["projects"]))
    by_fold = {}
    for p in bound["projects"]:
        by_fold.setdefault(p["fold"], []).append(p)
    bounded_baseline = {}
    for name, tested in by_fold.items():
        fold = folds[name]
        a = datetime.combine(cutoff(name, given), datetime.min.time())
        closed = sorted(q for q in fold.closed if q in done)
        values = sorted(done[q] for q in closed)
        others = [(inputs[q], done[q]) for q in closed]
        running = sorted(q for q in done if q not in fold.closed and q not in fold.tested and q in filed
                         and filed[q] < a.date())
        for q in running:
            low = (a - datetime.combine(filed[q], datetime.min.time())).total_seconds() / 3600 / per
            longer = values[bisect_left(values, low):]
            others.append((inputs[q], rng.choice(longer) if longer else low))
        added.append(len(running))
        for p in tested:
            bar.step()
            samples = evaluation.baseline(inputs[p["project"]], others, kinds)
            bounded_baseline[p["project"]] = None if samples is None else {r: percentile(samples, r) for r in RS}

    arms = {"model as is": {p["project"]: p["model"] for p in plain["projects"]},
            "baseline as is": {p["project"]: p["baseline"] for p in plain["projects"]},
            "model bounded": {p["project"]: p["model"] for p in bound["projects"]},
            "baseline bounded": bounded_baseline}
    actual = {p["project"]: p["actual"] for p in bound["projects"]}
    has = lambda f: f is not None and f.get(0.5) is not None
    common = sorted((q for q in actual if all(q in a and has(a[q]) for a in arms.values())), key=str)
    lines = [f"{dataset} {metric}, contexts off; running projects added to the baseline's past, a fold: "
             f"{min(added)}-{max(added)}; on the {len(common)} projects all four forecast: typical error, ratio error, "
             "over at r 0.8"]
    for label, f in arms.items():
        lines.append(f"  {label:17} {median([error(actual[q], f[q][0.5]) for q in common]):.0%}, "
                     f"{median([ratio_error(actual[q], f[q][0.5]) for q in common]):.0%}, "
                     f"{sum(actual[q] > f[q][0.8] for q in common) / len(common):.2f}")
    m, b = arms["model bounded"], arms["baseline bounded"]
    w = sum(ratio_error(actual[q], m[q][0.5]) < ratio_error(actual[q], b[q][0.5]) for q in common)
    l = sum(ratio_error(actual[q], m[q][0.5]) > ratio_error(actual[q], b[q][0.5]) for q in common)
    lines.append(f"  the model bounded against the baseline bounded: closer on {w}, further on {l}, sign test p "
                 f"{sign_test(w, l):.3f}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "baseline-bound.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
