"""Filling a missing score (2026-12-29, SNN.md 58): a project's metric from another score it carries, recorded by
   another party, read left out one at a time rather than forward in time, as the scores stand side by side. Each
   project carrying the descriptor (a node's numerical one, on every instance of the node) and the metric: the metric
   as the median among the NEAREST other such projects closest to it on the descriptor, against the median of every
   other; and the copy of the bases' metric (the base node's descriptor of the metric's name, their mean) beside,
   where every base carries it. The median |actual - forecast| in the metric's units, each less the median of every
   other with its 95% interval over the projects resampled. The other score may be a metric of the project, its
   first record (2026-12-30: UGI's models' own leaderboard scores, measures of the model, no longer descriptors).

   py -m testing.forecasting.filled <dataset> <metric> <node.descriptor>|<other metric>     writes the section
                                    "<dataset> <metric> <node.descriptor or other metric>" of
                                    data/prospectingclaude/filled.txt"""

import sys

import business
from simulation import across
from simulation.descriptors import named
from simulation.scoring import interval, median
from testing.forecasting.lineage import SOURCES

NEAREST, LEAST = 10, 20


def main(dataset, metric, key):
    metric, key = named(dataset, metric), named(dataset, key)
    node, name = key.split(".", 1) if "." in key else (None, key)          # no node: another metric
    with across("filled.txt", f"{dataset} {metric} {key}", [dataset]):
        M = business.load_model(dataset)
        actual, other = {}, {}
        for r in M["trace"]:
            if r.metric == metric and isinstance(r.value, (int, float)):
                actual[r.project] = r.value
            elif node is None and r.metric == name and isinstance(r.value, (int, float)):
                other.setdefault(r.project, r.value)
        base = SOURCES.get(dataset, {}).get("base", ("base", None))[0]
        given, copied = {}, {}
        for i, sel in M["selections"].items():
            mine = [other[i]] if node is None and i in other else \
                [x.values.get(name) for x in sel.instances.values() if x.node == node]
            if i in actual and mine and all(isinstance(v, (int, float)) for v in mine):
                given[i] = sum(mine) / len(mine)
                bs = [x.values.get(metric) for x in sel.instances.values() if x.node == base]
                if bs and all(isinstance(v, (int, float)) for v in bs):
                    copied[i] = sum(bs) / len(bs)
        ps = sorted(given)
        print(f"{dataset} {metric}: {len(ps)} projects carrying {key} and {metric}, {len(copied)} of them with every "
              f"base's {metric}")
        if len(ps) < LEAST:
            print(f"  too few (under {LEAST})")
            return
        filled = {}
        for i in ps:
            near = sorted((j for j in ps if j != i), key=lambda j: abs(given[j] - given[i]))[:NEAREST]
            filled[i] = median([actual[j] for j in near])
        plain = {i: median([actual[j] for j in ps if j != i]) for i in ps}
        err = lambda f, qs: median([abs(actual[i] - f[i]) for i in qs])
        lo, hi = interval(ps, lambda qs: err(filled, qs) - err(plain, qs))
        print(f"  the median |actual - forecast|: filled from the {NEAREST} nearest on {key} {err(filled, ps):.2f}, "
              f"the median of every other {err(plain, ps):.2f}; less it {err(filled, ps) - err(plain, ps):+.2f} "
              f"({lo:+.2f} to {hi:+.2f})")
        both = sorted(copied)
        if len(both) >= 10:
            low, high = interval(both, lambda qs: err(filled, qs) - err(copied, qs))
            print(f"  on the {len(both)} with every base's {metric}: filled {err(filled, both):.2f}, the copy of the "
                  f"bases {err(copied, both):.2f}; less it {err(filled, both) - err(copied, both):+.2f} "
                  f"({low:+.2f} to {high:+.2f})")
        print(f"  pass mark below the median of every other, its interval below zero: "
              f"{'passed' if hi < 0 else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
