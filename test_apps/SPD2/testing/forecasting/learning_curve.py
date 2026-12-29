"""Less history needed: forecasts from N past projects, N growing, the model's steps against the whole-project
   baseline. The claim (the checklist's "Less history needed"): a forecast built from each step's records needs
   fewer past projects than one for the whole project, a step's records pooling across projects that differ
   elsewhere, where the whole project needs past projects matching it whole.

   A fixed set of up to TESTED projects, evenly spaced by id, each forecast from N past projects drawn at random
   from the rest (their records the model's past, the same projects the baseline's), DRAWS draws of each N, contexts
   off; time left aside, so the test window does not enter (simulation.window). Where a dataset has too few projects
   to keep the tested apart, each project draws its own N from the others. The tested projects' own records are left
   out of the past, so each N is exactly the history given.

   At each N: how many projects each forecasts (the baseline needs a past project matching in every categorical value
   and node), the model's typical error on all it forecasts, and on those both forecast the typical error and share
   over at r 0.8, model against baseline.

   With "forward" (2026-11-28): the latest third of the projects by filing tested, each N drawn only from the
   projects finished before the first of them, so no later project forecasts an earlier one (MIMIC left out, its
   dates shifted).

   With "descriptors=<name>[,...]" (2026-12-09): the metric reads those categorical descriptors, in the model's steps
   and the baseline's match alike (as simulation.descriptors only), where the dataset sets none (Moodle's type and
   priority), or with "descriptors=categorical" every categorical descriptor added to those it reads; with "n=<N>", that N and the full past only; with "cap", the running steps capped at their 0.9
   quantile, or with "cap=<q>" at q (simulation.running_bound.capped), forward and bounded; with "fallback", each categorical descriptor
   read dropped where its value has no past match, the baseline's where fewer than 20 match
   (simulation.hooks.descriptor_fallback).

   py -m testing.forecasting.learning_curve <dataset>|all [forward] [bounded] [cap] [descriptors=...] [n=N] [fallback]
        writes the dataset's section of
        data/prospectingclaude/learning-curve[-bounded][-cap][-<descriptors>][-fallback][-n<N>].txt"""

import contextlib
import random
import sys

import business
import preparation
from simulation import across, evaluation
from simulation.progress import records_by_project
from simulation.prospecting import pct, two
from simulation.scoring import typical
from simulation.window import apart

NS, TESTED, DRAWS = (10, 30, 100, 300, 1000, 3000), 200, 2

# (dataset, metric), as in simulation.descriptors
RUNS = [("dslib-it", "duration"), ("dslib-construction", "duration"), ("levy", "hours"), ("pharma", "hours"),
        ("hot", "work"), ("moodle", "turnaround"), ("bpic2012", "turnaround"), ("scales", "duration"),
        ("sf-buildings", "days"), ("msha", "days"), ("wahis", "days"), ("lade", "minutes"),
        ("mimic-iv-hospital", "duration"), ("taipei", "days"), ("washington", "days"), ("nyc-parks", "days"),
        ("nyc-trees", "days"), ("cincinnati-fleet", "days"), ("llm-training", "minutes")]   # the last two 2026-12-23
# scored by steps, the plain one the step's past values


@contextlib.contextmanager
def given_folds(folds):
    """preparation.folds replaced for a run by the folds given."""
    cut = preparation.folds
    preparation.folds = lambda M, given: folds
    try:
        yield
    finally:
        preparation.folds = cut


def reading(metric, names):
    """uses with the metric reading only the named descriptors (as simulation.descriptors.only); with "categorical",
       every categorical descriptor added to what the dataset already reads."""
    def change(M):
        if names == ["categorical"]:
            if M["uses"].get(metric) is None:            # none set: every descriptor and node read already
                return M["uses"]
            keys = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors if d.kind == "categorical"}
            return {**M["uses"], metric: set(M["uses"][metric]) | keys}
        keys = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors if d.name in names}
        return {**M["uses"], metric: keys}
    return change


def run(dataset, metric, forward=False, bounded=False, sizes=NS):
    M = business.load_model(dataset)
    kept = preparation.projects(M, preparation.settings(dataset))
    own = records_by_project(M["trace"])
    small = len(kept) < 2 * TESTED
    tested = kept if small else [kept[k * len(kept) // TESTED] for k in range(TESTED)]
    group = apart(dataset)                               # a tested run's siblings not drawn (simulation.window GROUP)
    out = {group(p) for p in tested}
    pool = [p for p in kept if group(p) not in out]
    if forward:                                          # the latest third tested, the past finished before them
        times = preparation.step_times(M)
        filed = preparation.filed(M)
        ended = {}
        for (p, _), (_, e) in times.items():
            ended[p] = max(ended.get(p, e), e)
        by_filing = sorted((p for p in kept if p in filed and p in ended), key=lambda p: filed[p])
        late = by_filing[2 * len(by_filing) // 3:]
        tested = late if len(late) <= TESTED else [late[k * len(late) // TESTED] for k in range(TESTED)]
        cutoff = min(filed[p] for p in tested)
        pool = [p for p in by_filing if ended[p].date() < cutoff]
        small = False
        print(f"{dataset} {metric}, forward: {len(tested)} of the latest third tested, filed from {cutoff}; "
              f"{len(pool)} projects finished before then to draw the past from", flush=True)
    most = len(kept) - 1 if small else len(pool)
    ns = [n for n in sizes if n < most] + [most]
    rng = random.Random(0)
    running = []
    if forward and bounded:                              # the steps running at the cutoff, at least as long as they
        from datetime import datetime, time              # had run (simulation.running_bound, 2026-12-08), added to
        from simulation.running_bound import Running     # the full past only, so N stays the projects drawn
        running = Running(M).added([r for p in pool for r in own.get(p, [])],
                                   datetime.combine(cutoff, time.min), set(tested), random.Random(0))
        print(f"{dataset} {metric}, forward: {len(running)} steps running at the cutoff added at N {most}", flush=True)
    past = lambda chosen: [r for p in chosen for r in own.get(p, [])] + (running if len(chosen) == most else [])
    print(f"{dataset} {metric}: {len(tested)} projects tested, from N past projects, {DRAWS} draws each; "
          f"typical error (share over at r 0.8)")
    for n in ns:
        projects, steps = [], []
        for d in range(DRAWS if n < most else 1):            # every project drawn at the most: one draw
            if small:
                folds = []
                for i in tested:
                    chosen = rng.sample([p for p in kept if group(p) != group(i)], n)
                    folds.append(preparation.Fold(f"N {n} draw {d} {i}", [i], past(chosen), set(chosen)))
            else:
                chosen = rng.sample(pool, n)
                folds = [preparation.Fold(f"N {n} draw {d}", tested, past(chosen), set(chosen))]
            with given_folds(folds):
                got = evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)
            projects += got["projects"]
            if got.get("every_step"):
                steps.append(got["every_step"])
        if steps:                                        # scored by steps (dataset.json's "score": "steps")
            mean = lambda kind: (lambda v: sum(v) / len(v) if v else None)(
                [s["typical"][kind] for s in steps if s["typical"].get(kind) is not None])
            counts = {k: sum(s["forecast"][k] for s in steps) for k in ("model", "baseline", "both")}
            print(f"  N {n}: steps forecast by the model {counts['model']}, the plain one {counts['baseline']}, both "
                  f"{counts['both']}; typical error on both, model {pct(mean('model'))}, plain {pct(mean('baseline'))}",
                  flush=True)
            continue
        s = evaluation.scores(projects, evaluation.RS)
        c, t, o = s["forecast"], s["typical"], s["summary"][0.8]
        alone = typical([(p["actual"], p["model"][0.5]) for p in projects])
        both = (f"model {pct(t.get('model'))} ({two(o['model'])}), baseline {pct(t.get('baseline'))} "
                f"({two(o['baseline'])})") if c["both"] else "none both forecast"
        print(f"  N {n}: forecast by the model {c['model']}, the baseline {c['baseline']}, both {c['both']}, of "
              f"{len(projects)}; the model on all it forecast {pct(alone)}; on both: {both}", flush=True)


def main(which, forward=False, bounded=False, cap=False, names=None, sizes=NS, fall=False, chosen=None):
    from simulation.hooks import descriptor_fallback, model
    from simulation.running_bound import capped
    for dataset, metric in RUNS:
        if which in ("all", dataset) and not (forward and dataset == "mimic-iv-hospital"):    # dates shifted
            metric = chosen or metric                    # metric=<m>, another of the dataset's (2026-12-23)
            key = (f"{dataset} forward" if forward else dataset) + (f" {metric}" if chosen else "")
            q = 0.9 if cap is True else cap
            name = ("learning-curve" + ("-bounded" if bounded else "")
                    + ("" if not cap else "-cap" if q == 0.9 else f"-cap{q}")
                    + ("-" + "-".join(n.replace(" ", "-") for n in names) if names else "")
                    + ("-fallback" if fall else "")
                    # a short run its own file, not over the full curve (2026-12-16)
                    + ("" if tuple(sizes) == NS else "-n" + "-".join(map(str, sizes))) + ".txt")
            with contextlib.ExitStack() as stack:
                stack.enter_context(across(name, key, [d for d, _ in RUNS]))
                if cap:
                    stack.enter_context(capped(q))
                    print(f"{dataset} {metric}: running steps capped at the {q} quantile", flush=True)
                if names:
                    stack.enter_context(model(uses=reading(metric, names)))
                    print(f"{dataset} {metric}: reading {', '.join(names)}", flush=True)
                if fall:                                 # each categorical descriptor read dropped where its value
                    M = business.load_model(dataset)     # has no past (the baseline: fewer than 20 match), as
                    kinds = {(x.id, d.name) for x in M["T"].nodes.values()    # testing.forecasting.new_descriptors
                             for d in x.descriptors if d.kind == "categorical"}
                    read = M["uses"].get(metric)
                    given = sorted(kinds if read is None else kinds & set(read))
                    print(f"{dataset} {metric}: the fallback on {', '.join(n for _, n in given) or 'none'}",
                          flush=True)
                    for d in given:
                        stack.enter_context(descriptor_fallback(d, least=20))
                run(dataset, metric, forward, bounded, sizes)


if __name__ == "__main__":
    args = sys.argv[2:]
    value = lambda key: next((a.split("=", 1)[1] for a in args if a.startswith(key + "=")), None)
    main(sys.argv[1] if len(sys.argv) > 1 else "all", "forward" in args, "bounded" in args,
         float(value("cap")) if value("cap") else "cap" in args,
         value("descriptors").split(",") if value("descriptors") else None,
         (int(value("n")),) if value("n") else NS, "fallback" in args,
         value("metric").replace("_", " ") if value("metric") else None)
