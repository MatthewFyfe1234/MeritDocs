"""The test window: whether forecasts forward in time run long because each fold's past lacks the long projects. A
   fold learns only from the records whose steps had ended before it, and the baseline only from the projects whole
   by then, so over a window of a few years the long projects are missing from the early folds' past, and fewer than
   their share even from the late. Two readings of each dataset's evaluation, contexts off:

   by fold       the forward run scored in thirds of its tested projects, in fold order: if the window drives the
                 overrun, it falls from the first third to the last as the past fills
   others        the same projects each forecast from every other project's records (leave-one-out), the future
                 included: what a history long enough to hold the long projects would give, an upper bound, since
                 the data still hold only the projects finished by the export

   Where the model and the baseline both run long forward and near nominal on the others, the overrun is the window,
   not the model. Each scored on the projects both forecast (simulation.evaluation.scores).

   py -m simulation.window <dataset>|all     writes the dataset's section of data/prospectingclaude/window.txt,
                                             the runs as window-<metric>-forward.json and -others.json"""

import contextlib
import json
import sys

import business
import preparation
from simulation import across, evaluation, results
from simulation.prospecting import pct, two

# (dataset, metric, projects a fold), the datasets tested forward in time, as in simulation.descriptors
RUNS = [("sf-buildings", "days", 300), ("scales", "duration", 300), ("wahis", "days", 300),
        ("bpic2012", "turnaround", 300), ("msha", "days", 300), ("moodle", "turnaround", 200), ("hot", "work", None),
        ("lade", "minutes", 500), ("pharma", "hours", None), ("etp", "turnaround", None),
        ("taipei", "days", 300), ("washington", "days", 300), ("nyc-parks", "days", None),
        ("cincinnati-fleet", "days", 300), ("llm-training", "minutes", None),        # 2026-12-23
        ("nyc-trees", "days", 300)]                                                  # 2026-12-30


# the projects left out together (2026-12-23): MLPerf's runs of one submission, which share every descriptor and differ
# by seed, so that a run is not forecast from its siblings ("<submission>--<run>")
GROUP = {"llm-training": lambda p: p.split("--")[0]}


def apart(dataset):
    """project -> the group it is left out with (GROUP), else itself."""
    return GROUP.get(dataset, lambda p: p)


@contextlib.contextmanager
def others(ids, dataset=None):
    """preparation.folds replaced for a run: each of ids tested on every other project's records, its group's left
       out with it (GROUP)."""
    cut = preparation.folds
    group = apart(dataset)

    def leave_one_out(M, given):
        every = set(M["selections"])
        mine = {}
        for p in every:
            mine.setdefault(group(p), set()).add(p)
        if all(len(v) == 1 for v in mine.values()):
            return [preparation.Fold(i, [i], M["trace"], every - {i}) for i in ids]
        siblings = lambda i: mine.get(group(i), {i}) - {i}          # in the trace's order, the siblings' records out
        return [preparation.Fold(i, [i], [r for r in M["trace"] if r.project not in (s := siblings(i))], every - s - {i})
                for i in ids]
    preparation.folds = leave_one_out
    try:
        yield
    finally:
        preparation.folds = cut


def line(label, ps):
    s = evaluation.scores(ps, evaluation.RS)
    c, t, o = s["forecast"], s["typical"], s["summary"][0.8]
    n = c["both"] if c["baseline"] else c["model"]
    return (f"  {label}: {n} scored, model {pct(t.get('model'))} ({two(o['model'])} over at r 0.8), baseline "
            f"{pct(t.get('baseline'))} ({two(o['baseline'])})")


def run(dataset, metric, per_fold):
    M = business.load_model(dataset)
    order = {f.name: (k, len(f.closed)) for k, f in enumerate(preparation.folds(M, preparation.settings(dataset)))}
    forward = evaluation.evaluation(dataset, metric=metric, per_fold=per_fold, contexts=False)
    ids = [p["project"] for p in forward["projects"]]
    with others(ids, dataset):
        loo =evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)
    for tag, e in (("forward", forward), ("others", loo)):
        (results(dataset) / f"window-{metric}-{tag}.json").write_text(json.dumps(e, indent=1, default=str),
                                                                      encoding="utf-8")
    ranked = sorted(forward["projects"], key=lambda p: order[p["fold"]][0])
    thirds = [ranked[k * len(ranked) // 3:(k + 1) * len(ranked) // 3] for k in range(3)]
    by_id = {p["project"]: p for p in loo["projects"]}
    print(f"{dataset} {metric}: {len(ids)} projects; typical error (share over at r 0.8, nominal 0.20)")
    print(line("forward, all", forward["projects"]))
    print(line("others, all", list(by_id.values())))
    for k, part in enumerate(thirds):
        if not part:
            continue
        folds = sorted({p["fold"] for p in part}, key=lambda f: order[f][0])
        closed = sorted(order[f][1] for f in folds)
        print(f"  third {k + 1}, folds {folds[0]} to {folds[-1]}, the baseline's past {closed[0]} to {closed[-1]} "
              f"projects whole")
        print("  " + line("forward", part))
        print("  " + line("others", [by_id[p["project"]] for p in part if p["project"] in by_id]))


def main(which):
    for dataset, metric, per_fold in RUNS:
        if which in ("all", dataset):
            with across("window.txt", dataset, [d for d, *_ in RUNS]):
                run(dataset, metric, per_fold)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
