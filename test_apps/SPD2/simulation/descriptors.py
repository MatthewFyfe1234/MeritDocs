"""Descriptors on and off: each dataset's evaluation run twice, contexts off in both, once as it is and once with no
descriptor nor node count influencing any metric (uses empty for every metric, in the steps' forecasts and the
baseline's alike), scored on the projects both runs forecast: the whole project's typical error and share over at
r 0.8, and each step's against its plain median.

   py -m simulation.descriptors <dataset>|all [kinds]     writes the dataset's section of
                                                          data/prospectingclaude/descriptors.txt (descriptors-kinds.txt)"""

import sys

from simulation import across
from simulation.prospecting import common, evaluate, model

# (dataset, metric, projects a fold) as in the earlier runs
RUNS = [("dslib-it", "duration", None), ("dslib-construction", "duration", None), ("levy", "hours", None),
        ("pharma", "hours", None), ("hot", "work", None), ("moodle", "turnaround", 200),
        ("bpic2012", "turnaround", 300), ("scales", "duration", 300), ("sf-buildings", "days", 300),
        ("msha", "days", 300), ("wahis", "days", 300), ("lade", "minutes", 500), ("mimic-iv", "duration", None)]


class Nothing(dict):
    """uses for every metric: nothing influences it."""
    def get(self, key, default=None):
        return frozenset()

    def __getitem__(self, key):
        return frozenset()

    def __contains__(self, key):
        return True

    def __bool__(self):                          # not read as no setting at all (uses or {})
        return True


def run(dataset, metric, per_fold):
    evaluate(dataset, f"descriptors-on-{metric}", metric, per_fold, contexts=False)
    with model(uses=Nothing()):
        evaluate(dataset, f"descriptors-off-{metric}", metric, per_fold, contexts=False)
    common(dataset, {"descriptors on": f"descriptors-on-{metric}.json",
                     "descriptors off": f"descriptors-off-{metric}.json"})


def of_kind(metric, kind):
    """uses with the metric influenced only by the descriptors of one kind: "numerical" (with the number of each
       node's instances, which scale as numbers do) or "categorical"; within those the dataset names, if any."""
    def change(M):
        given = M["uses"].get(metric)
        keys = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors if d.kind == kind}
        if kind == "numerical":
            keys |= {x.id for x in M["T"].nodes.values()}
        return {**M["uses"], metric: keys if given is None else {k for k in given if k in keys}}
    return change


def kinds(dataset, metric, per_fold):
    for kind in ("numerical", "categorical"):
        with model(uses=of_kind(metric, kind)):
            evaluate(dataset, f"descriptors-{kind}-{metric}", metric, per_fold, contexts=False)
    common(dataset, {k: f"descriptors-{k}-{metric}.json" for k in ("on", "numerical", "categorical", "off")})


def main(which, split=False):
    for dataset, metric, per_fold in RUNS:
        if which not in ("all", dataset):
            continue
        name = "descriptors-kinds.txt" if split else "descriptors.txt"
        with across(name, dataset, [d for d, *_ in RUNS]):
            (kinds if split else run)(dataset, metric, per_fold)


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "kinds")
