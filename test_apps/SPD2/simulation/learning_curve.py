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

   py -m simulation.learning_curve <dataset>|all [forward]    writes the dataset's section of
                                                              data/prospectingclaude/learning-curve.txt"""

import contextlib
import random
import sys

import business
import preparation
from simulation import across, evaluation
from simulation.progress import records_by_project
from simulation.prospecting import pct, two
from simulation.scoring import typical

NS, TESTED, DRAWS = (10, 30, 100, 300, 1000, 3000), 200, 2

# (dataset, metric), as in simulation.descriptors
RUNS = [("dslib-it", "duration"), ("dslib-construction", "duration"), ("levy", "hours"), ("pharma", "hours"),
        ("hot", "work"), ("moodle", "turnaround"), ("bpic2012", "turnaround"), ("scales", "duration"),
        ("sf-buildings", "days"), ("msha", "days"), ("wahis", "days"), ("lade", "minutes"), ("mimic-iv", "duration")]


@contextlib.contextmanager
def given_folds(folds):
    """preparation.folds replaced for a run by the folds given."""
    cut = preparation.folds
    preparation.folds = lambda M, given: folds
    try:
        yield
    finally:
        preparation.folds = cut


def run(dataset, metric, forward=False):
    M = business.load_model(dataset)
    kept = preparation.projects(M, preparation.settings(dataset))
    own = records_by_project(M["trace"])
    small = len(kept) < 2 * TESTED
    tested = kept if small else [kept[k * len(kept) // TESTED] for k in range(TESTED)]
    pool = [p for p in kept if p not in set(tested)]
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
    ns = [n for n in NS if n < most] + [most]
    rng = random.Random(0)
    past = lambda chosen: [r for p in chosen for r in own.get(p, [])]
    print(f"{dataset} {metric}: {len(tested)} projects tested, from N past projects, {DRAWS} draws each; "
          f"typical error (share over at r 0.8)")
    for n in ns:
        projects = []
        for d in range(DRAWS if n < most else 1):            # every project drawn at the most: one draw
            if small:
                folds = []
                for i in tested:
                    chosen = rng.sample([p for p in kept if p != i], n)
                    folds.append(preparation.Fold(f"N {n} draw {d} {i}", [i], past(chosen), set(chosen)))
            else:
                chosen = rng.sample(pool, n)
                folds = [preparation.Fold(f"N {n} draw {d}", tested, past(chosen), set(chosen))]
            with given_folds(folds):
                projects += evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)["projects"]
        s = evaluation.scores(projects, evaluation.RS)
        c, t, o = s["forecast"], s["typical"], s["summary"][0.8]
        alone = typical([(p["actual"], p["model"][0.5]) for p in projects])
        both = (f"model {pct(t.get('model'))} ({two(o['model'])}), baseline {pct(t.get('baseline'))} "
                f"({two(o['baseline'])})") if c["both"] else "none both forecast"
        print(f"  N {n}: forecast by the model {c['model']}, the baseline {c['baseline']}, both {c['both']}, of "
              f"{len(projects)}; the model on all it forecast {pct(alone)}; on both: {both}", flush=True)


def main(which, forward=False):
    for dataset, metric in RUNS:
        if which in ("all", dataset) and not (forward and dataset == "mimic-iv"):    # MIMIC's dates are shifted
            key = f"{dataset} forward" if forward else dataset
            with across("learning-curve.txt", key, [d for d, _ in RUNS]):
                run(dataset, metric, forward)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all", "forward" in sys.argv[2:])
