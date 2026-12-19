"""Descriptors on and off: each dataset's evaluation run twice, contexts off in both, once as it is and once with no
descriptor nor node count influencing any metric (uses empty for every metric, in the steps' forecasts and the
baseline's alike), scored on the projects both runs forecast: the whole project's typical error and share over at
r 0.8, and each step's against its plain median.

   py -m simulation.descriptors <dataset>|all [kinds] [metric=<m>]     writes the dataset's section of
                                    data/prospectingclaude/descriptors.txt (descriptors-kinds.txt); with another metric
                                    than the dataset's usual one, a section "<dataset> <m>" of its own (2026-11-30)
   py -m simulation.descriptors <dataset> without=<descriptor>     the categorical descriptors without that one
                                    (see without), its section of data/prospectingclaude/descriptors-without.txt
   py -m simulation.descriptors <dataset> only=<descriptor>[,...][,nodes]     only those (and every node, with nodes;
                                    see only), its section of data/prospectingclaude/descriptors-only.txt"""

import sys

from simulation import across
from simulation.hooks import leaving_out, reads
from simulation.prospecting import common, evaluate, model

# (dataset, metric, projects a fold) as in the earlier runs
RUNS = [("dslib-it", "duration", None), ("dslib-construction", "duration", None), ("levy", "hours", None),
        ("pharma", "hours", None), ("hot", "work", None), ("moodle", "turnaround", 200),
        ("bpic2012", "turnaround", 300), ("scales", "duration", 300), ("sf-buildings", "days", 300),
        ("msha", "days", 300), ("wahis", "days", 300), ("lade", "minutes", 500),
        ("mimic-iv-hospital", "duration", None), ("taipei", "days", 300), ("nyc-trees", "days", 300),
        ("washington", "days", 300), ("nyc-parks", "days", None)]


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
        kinds = {**{x.id: "numerical" for x in M["T"].nodes.values()},
                 **{(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}}
        return {**M["uses"], metric: {k for k in reads(M, metric) if kinds.get(k) == kind}}
    return change


def kinds(dataset, metric, per_fold):
    for kind in ("numerical", "categorical"):
        with leaving_out(metric, of_kind(metric, kind)):
            evaluate(dataset, f"descriptors-{kind}-{metric}", metric, per_fold, contexts=False)
    common(dataset, {k: f"descriptors-{k}-{metric}.json" for k in ("on", "numerical", "categorical", "off")})


def without(dataset, metric, per_fold, name):
    """The categorical descriptors without one of them (2026-12-02): how much of their gain that one carries, a
       descriptor known only in hindsight, say (mimic-iv-hospital's case type, coded at discharge)."""
    kind = of_kind(metric, "categorical")

    def change(M):
        uses = kind(M)
        return {**uses, metric: {k for k in uses[metric] if not (isinstance(k, tuple) and k[1] == name)}}
    label = f"descriptors-categorical-without-{name.replace(' ', '-')}-{metric}"
    with leaving_out(metric, change):
        evaluate(dataset, label, metric, per_fold, contexts=False)
    common(dataset, {"categorical": f"descriptors-categorical-{metric}.json",
                     f"without {name}": f"{label}.json", "off": f"descriptors-off-{metric}.json"})


def only(dataset, metric, per_fold, names):
    """The forecast reading only the named descriptors, and with "nodes" among them every node's instances
       (2026-12-02): whether the selection adds to a descriptor that stands for it (mimic-iv-hospital's case type
       alone, against the case type and the care nodes), the selection as the reference class."""
    nodes = "nodes" in names
    wanted = [n for n in names if n != "nodes"]

    def change(M):
        keys = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors if d.name in wanted}
        if nodes:
            keys |= {x.id for x in M["T"].nodes.values()}
        return {**M["uses"], metric: keys}
    label = f"descriptors-only-{'-'.join(n.replace(' ', '-') for n in names)}-{metric}"
    with leaving_out(metric, change):
        evaluate(dataset, label, metric, per_fold, contexts=False)


def main(which, split=False, metric=None, leave=None, keep=None):
    for dataset, usual, per_fold in RUNS:
        if which not in ("all", dataset):
            continue
        name = ("descriptors-only.txt" if keep else "descriptors-without.txt" if leave
                else "descriptors-kinds.txt" if split else "descriptors.txt")
        m = metric or usual
        with across(name, f"{dataset} {'+'.join(keep)}" if keep else dataset if m == usual else f"{dataset} {m}",
                    [d for d, *_ in RUNS]):
            if keep:
                only(dataset, m, per_fold, keep)
            elif leave:
                without(dataset, m, per_fold, leave)
            else:
                (kinds if split else run)(dataset, m, per_fold)


if __name__ == "__main__":
    args = sys.argv[2:]
    main(sys.argv[1], "kinds" in args, next((a.split("=", 1)[1] for a in args if a.startswith("metric=")), None),
         next((a.split("=", 1)[1] for a in args if a.startswith("without=")), None),
         next((a.split("=", 1)[1].split(",") for a in args if a.startswith("only=")), None))
