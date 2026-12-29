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

Each arm bounded is also scored against itself as it is by whose median is the closer, with a sign test (2026-12-08),
as the typical error, divided by the forecast, flatters a forecast running long.

   py -m testing.forecasting.baseline_bound <dataset> [metric=<m>] [cap] [km]
                                                  a dataset of simulation.running_bound.RUNS; writes
                                                  data/<dataset>/prospectingclaude/baseline-bound[-<m>][-cap][-km].txt;
                                                  cap, steps and projects counted only while they have run no longer
                                                  than their 90th percentile (simulation.running_bound.CAP); km, the
                                                  running ones' values from the Kaplan-Meier estimate, both arms
                                                  (simulation.running_bound.FILL)
   [contexts] [nodesc]                            (2026-12-09) contexts on, as the dataset gives them; nodesc, no
                                                  descriptor nor node count influencing any metric, in the steps and
                                                  the baseline alike (simulation.descriptors); each tags the file
   [only=<d>[,...][,nodes]] [filed]               only those descriptors (and node counts); filed, each project's
                                                  selection as known when filed (simulation.at_filing)"""

import contextlib
import json
import random
import sys
from bisect import bisect_left
from datetime import datetime

import business
import preparation
from business.analysis.forecasting import percentile
from business.structure.derivation import derive
from simulation import evaluation, results
from simulation.at_filing import at_filing
from simulation.descriptors import Nothing
from simulation.hooks import model
from simulation.progress import Progress, records_by_project
from business.implementation.records import km
from simulation.running_bound import RUNS, bounded, capped, cutoff, filled
from simulation.scoring import error, fold_sign_test, median, ratio_error, sign_test, win

RS = (0.5, 0.8, 0.9)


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


def main(dataset, *options):
    metric, per_fold = RUNS[dataset]
    # metric=<m> (2026-12-08): another elapsed metric than RUNS gives (HOT's turnaround; RUNS reads its work hours);
    # cap: the steps, and the projects, counted only while they have run no longer than their 90th percentile
    metric = next((o.split("=", 1)[1] for o in options if o.startswith("metric=")), metric)
    cap = 0.9 if "cap" in options else None
    fill = "km" if "km" in options else "draw"
    contexts, nodesc = "contexts" in options, "nodesc" in options
    # only=<descriptor>[,...][,nodes] (2026-12-09): only those influencing the metric, and every node's instance count
    # with nodes, in the steps and the baseline alike (simulation.descriptors.only); tags the file -only-<names>
    keep = next((o.split("=", 1)[1].split(",") for o in options if o.startswith("only=")), None)
    if nodesc:
        changed = model(uses=Nothing())
    elif keep:
        changed = model(uses=lambda M: {**M["uses"], metric: {(x.id, d.name) for x in M["T"].nodes.values()
                                                              for d in x.descriptors if d.name in keep}
                                        | ({x.id for x in M["T"].nodes.values()} if "nodes" in keep else set())})
    else:
        changed = contextlib.nullcontext()
    # filed (2026-12-09): each project's selection as known when it was filed (simulation.at_filing), in both arms
    early = "filed" in options
    with capped(cap), filled(fill), changed, at_filing(dataset) if early else contextlib.nullcontext():
        run(dataset, metric, per_fold, cap, fill, contexts, nodesc, keep, early)


def run(dataset, metric, per_fold, cap, fill="draw", contexts=False, nodesc=False, keep=None, early=False):
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    if given.get("timed only"):                          # the projects as the evaluation tests them (2026-12-18)
        M = evaluation.timed_only(M)
    if M["records"].get("elapsed") != metric:
        raise SystemExit(f"{dataset}: {metric} is not its elapsed metric")
    per = M["records"]["hours per unit"]
    print(f"{dataset}: the model as it is", file=sys.stderr, flush=True)
    plain = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=contexts)
    print(f"{dataset}: the model bounded", file=sys.stderr, flush=True)
    with bounded(dataset):
        bound = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=contexts)

    done = finished(M, given, metric)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    known = M["selections"] if evaluation.FILED is None else {**M["selections"], **evaluation.FILED}
    reads = evaluation.baseline_reads(M, given, metric)
    inputs = {i: evaluation.whole(known[i], reads) for i in done}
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
        lows = []
        for q in running:
            low = (a - datetime.combine(filed[q], datetime.min.time())).total_seconds() / 3600 / per
            if cap is not None and values and low > values[min(len(values) - 1, int(cap * len(values)))]:
                continue                                 # open longer than the cap: a backlog, left out
            lows.append((q, low))
        if fill == "km":                                 # see simulation.running_bound.FILL
            at, mass = km(values, sorted(low for _, low in lows))
        for q, low in lows:
            if fill == "km":
                i = bisect_left(at, low)
                value = rng.choices(at[i:], mass[i:])[0] if sum(mass[i:]) > 0 else low
            else:
                longer = values[bisect_left(values, low):]
                value = rng.choice(longer) if longer else low
            others.append((inputs[q], value))
        added.append(len(lows))                          # those counted (2026-12-08: before, every one running)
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
    tag = (f"{'-cap' if cap else ''}{'-km' if fill == 'km' else ''}{'-contexts' if contexts else ''}"
           f"{'-nodesc' if nodesc else ''}{'-only-' + '-'.join(keep) if keep else ''}{'-filed' if early else ''}")
    name = f"baseline-bound{'-' + metric if metric != RUNS[dataset][0] else ''}{tag}.txt"
    if not common:                                       # Taipei at filing (2026-12-22): nearly every selection grew
        text = f"{dataset} {metric}{', selections at filing' if early else ''}: no project forecast by all four arms, so nothing to compare"
        print(text, flush=True)
        (results(dataset) / name).write_text(text + "\n", encoding="utf-8")
        return
    lines = [f"{dataset} {metric}, contexts {'on' if contexts else 'off'}{', descriptors off' if nodesc else ''}{', only ' + ', '.join(keep) if keep else ''}{', selections at filing' if early else ''}; running projects added to the baseline's past, a fold: "
             f"{min(added)}-{max(added)}; on the {len(common)} projects all four forecast: typical error, ratio error, "
             "over at r 0.8"]
    for label, f in arms.items():
        lines.append(f"  {label:17} {median([error(actual[q], f[q][0.5]) for q in common]):.0%}, "
                     f"{median([ratio_error(actual[q], f[q][0.5]) for q in common]):.0%}, "
                     f"{sum(actual[q] > f[q][0.8] for q in common) / len(common):.2f}")
    m, b = arms["model bounded"], arms["baseline bounded"]
    fold = {p["project"]: p["fold"] for p in bound["projects"]}
    signs = [(fold[q], win(ratio_error(actual[q], m[q][0.5]), ratio_error(actual[q], b[q][0.5]))) for q in common]
    w, l = sum(s > 0 for _, s in signs), sum(s < 0 for _, s in signs)
    lines.append(f"  the model bounded against the baseline bounded: closer on {w}, further on {l}, sign test p "
                 f"{sign_test(w, l):.3f}, by fold p {fold_sign_test(signs):.3f} ({len({k for k, _ in signs})} folds)")
    # the bound scored so a forecast running long cannot gain (2026-12-08; the typical error, divided by the forecast,
    # flatters one): each arm bounded against itself as it is, whose median is the closer to the actual
    for side in ("model", "baseline"):
        x, y = arms[f"{side} bounded"], arms[f"{side} as is"]
        w = sum(abs(actual[q] - x[q][0.5]) < abs(actual[q] - y[q][0.5]) for q in common)
        l = sum(abs(actual[q] - x[q][0.5]) > abs(actual[q] - y[q][0.5]) for q in common)
        lines.append(f"  the {side} bounded against as it is: its median closer on {w}, further on {l}, sign test p "
                     f"{sign_test(w, l):.3g}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / name).write_text(text + "\n", encoding="utf-8")
    # both arms bounded, saved for testing.checks.proper_scores (2026-12-08): each project's forecasts at r 0.5, 0.8 and
    # 0.9, the model's and the baseline's, on the projects all four arms forecast
    keep = lambda f: {str(r): f.get(r) for r in RS}
    saved = {"projects": [{"project": q, "actual": actual[q], "model": keep(m[q]), "baseline": keep(b[q])}
                          for q in common]}
    (results(dataset) / f"evaluation-{metric}-both-bounded{tag}.json").write_text(
        json.dumps(saved, default=str), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
