"""Looser matches for a forecast with few past projects to go on, for the tests: the past projects a forecast is fitted on
must share every categorical value with the project, so where fewer than LEAST do, categorical descriptors are dropped
one at a time, the one whose loss leaves the most matches first, until LEAST match or none is left. Only the count of
past projects decides, never an outcome."""

from functools import reduce
from operator import and_

from business.analysis.forecasting import bearing, descriptor_values
from business.structure.derivation import served

LEAST = 50


class Looser:
    """The descriptors a metric's forecast at a step reads for each project, from base, its set of (node, name)."""

    def __init__(self, M, selections, step, metric, past, base, least=LEAST):
        self.S, self.mu, self.T, self.step, self.base, self.least = selections, M["mu"], M["T"], step, set(base), least
        self.kind = {(x.id, d.name): d.kind for x in self.T.nodes.values() for d in x.descriptors
                     if d.steps is None or step in d.steps}
        self.also = bearing(step, self.T, self.base)
        self.projects = sorted({r.project for r in past if r.step == step and r.metric == metric})
        self.all = (1 << len(self.projects)) - 1
        self.binds, self.holds = {}, {}                  # the past projects, a bit each, by descriptor, and by value
        for n, p in enumerate(self.projects):
            for k, v in self._values(p).items():
                self.binds[k] = self.binds.get(k, 0) | 1 << n
                if self.kind[k] == "categorical":
                    self.holds[k, v] = self.holds.get((k, v), 0) | 1 << n

    def _values(self, p):
        also = self.also - {x.node for x in served(self.step, self.S[p], self.mu)}
        return {k: tuple(sorted(v, key=str)) for k, v in descriptor_values(self.step, p, self.S, self.mu, also).items()
                if k in self.base and k in self.kind}

    def uses(self, p):
        """(the descriptors to read, the past projects matching on them, the number dropped)."""
        own = self._values(p)
        fixed = reduce(and_, (self.binds.get(k, 0) for k in own if self.kind[k] != "categorical"), self.all)
        kept = {k: self.holds.get((k, v), 0) for k, v in sorted(own.items()) if self.kind[k] == "categorical"}
        count = lambda ks: reduce(and_, (kept[k] for k in ks), fixed).bit_count()
        n, dropped = count(kept), set()
        while n < self.least and kept:
            k = max(kept, key=lambda k: count([j for j in kept if j != k]))
            del kept[k]
            dropped.add(k)
            n = count(kept)
        return frozenset(self.base - dropped), n, len(dropped)
