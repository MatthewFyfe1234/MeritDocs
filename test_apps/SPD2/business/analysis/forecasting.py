"""Forecasts of a metric at a step or on a product, from the descriptors and the trace.

   A distribution is a list of samples, so forecasts and their accumulation run as a Monte Carlo
   simulation, each sample one run of the project."""

import math
import random
from bisect import bisect_left, insort
from datetime import datetime

from business.structure.derivation import served
from business.structure.process import OUTSIDE, evaluate

SAMPLES = 10000                                  # samples drawn for each distribution
BASE_RATE_K = 20                                # a categorical metric's matching records, h, weighted h / (h + K)
                                                 # against the step's records of every kind
# The trials of conventional techniques in the fit (IMPLEMENTATION.md) are in simulation/fit_trials.py, not here.


def descriptor_values(s, i, selections, mu, also=frozenset()):
    """D(s, i): the values of the descriptors chosen as bearing on step s in project i, {(node id,
       descriptor name): list of values}, a value for each instance of the node. Those of the instances the
       step serves and their ancestors, and of every instance of the nodes in also, from anywhere in the
       selection (2026-12-07), such as a node whose descriptor names the step or that a metric's uses
       names (see distribution). Each descriptor is its node's own, so nodes' descriptors sharing a name
       stay apart."""
    found = {x.id: x for x in served(s, selections[i], mu)}
    if also:
        found.update({x.id: x for x in selections[i].instances.values() if x.node in also})
    D = {}
    for x in sorted(found.values(), key=lambda x: x.id):
        for name, value in x.values.items():
            D.setdefault((x.node, name), []).append(value)
    return D


def bearing(s, T, uses=None):
    """The nodes beyond those step s serves whose descriptors are chosen as bearing on it: any whose
       descriptor names s among the steps it informs, and any a metric's uses names by one of its
       descriptors, (node id, name). Their instances join D(s, i) wherever they sit in the selection."""
    nodes = {x.id for x in T.nodes.values() for d in x.descriptors if d.steps is not None and s in d.steps}
    nodes |= {k[0] for k in (uses or ()) if isinstance(k, tuple) and k[0] != DEPENDS and k[0] in T.nodes}
    return frozenset(nodes)


def numbers(s, i, selections, mu):
    """The number of instances of each node step s serves in project i, {node id: number}, ancestors
       included."""
    n = {}
    for x in served(s, selections[i], mu):
        n[x.node] = n.get(x.node, 0) + 1
    return n


def recorded_value(trace, s, i, m, context=None):
    """y_m(s, i): step s's records for metric m in project i combined, keeping only those that match the
       context; None where there are none. context(record) says whether a record matches c, and None is
       the empty context. A numerical metric's records are summed; a categorical one's give their most
       common value, the first recorded among equals."""
    ys = [r.value for r in trace
          if r.project == i and r.step == s and r.metric == m and (context is None or context(r))]
    if not ys:
        return None
    if all(isinstance(y, (int, float)) for y in ys):
        return sum(ys)
    return max(dict.fromkeys(ys), key=ys.count)


DEPENDS = ""                                     # the node id under which a metric depended on joins D
_names = lambda x: tuple(x) if isinstance(x, (tuple, list)) else (x,)   # one metric depended on, or several

# The contexts a dataset.json may name for a step, each read from a record's time, when its step became
# ready: the weekday, say, an issue joined a weekly cycle's queue, or the month, for work with seasons
CONTEXTS = {"weekday": lambda time: datetime.fromisoformat(time).strftime("%a"),
            "hour": lambda time: datetime.fromisoformat(time).strftime("%H"),
            "month": lambda time: datetime.fromisoformat(time).strftime("%b")}
_contexts = {}
_labels = {}                                     # each reading's label of a plain time string, read once (a tagged
                                                 # time, contexting's Stamp, is read afresh: a reading may use its tags)


def in_context(name, value):
    """c, as context(record): the records whose time reads value under the named context. The same
       function for the same context, so a memo can keep the records matching it (see points); a new one
       where the name has been given a different reading since (a placebo's second draw, say)."""
    read = CONTEXTS[name]
    if (name, value) not in _contexts or _contexts[(name, value)][0] is not read:
        seen = _labels.setdefault(read, {})

        def label(time):
            if type(time) is not str:
                return read(time)
            if time not in seen:
                seen[time] = read(time)
            return seen[time]
        _contexts[(name, value)] = (read, lambda r: r.time is not None and label(r.time) == value)
    return _contexts[(name, value)][1]


def _kept(context):
    """Whether working read in a context is kept in a memo: with none, or a context of CONTEXTS (in_context, the
       same function each time); not a test's own, often a new function each call, whose working would pile up
       unread."""
    return context is None or any(context is f for _, f in _contexts.values())


def _guard(memo, trace, selections):
    """A memo holds for one trace and one set of selections (2026-11-29): where the trace is another object, or a
       project's selection is (a test thinning the trace or shuffling selections), it is emptied and starts afresh.
       The selections are checked by one project's, so containers holding the same selections share a memo."""
    key = next(iter(selections), None)
    seen = (trace, key, None if key is None else selections[key])
    held = memo.get(("guard",))
    if held is None or held[0] is not trace or held[1] != key or held[2] is not seen[2]:
        if held is not None:
            memo.clear()
        memo[("guard",)] = seen


def points(trace, s, m, i, selections, mu, context=None, depends=None, memo=None, also=frozenset()):
    """R: a point for each past project i' in I_c(s, m), those other than i with records of metric m at
       step s matching the context, each as (D(s, i'), the number of each node's instances, y_m(s, i')), D
       taking in the nodes in also (see descriptor_values). Where m depends on other metrics, a name or
       several, each one's value at the step joins D, under (DEPENDS, its name), and a project lacking any is
       left out. memo, if given, keeps each past project's D and numbers at the step, {(s, i', also): (D,
       numbers)}, and the step's records by project, i's included but not read, for the other metrics
       forecast for project i, and any other project, on the same trace and selections."""
    return [(D, n, y) for _, D, n, y in _points(trace, s, m, i, selections, mu, context, depends, memo, also)]


def _points(trace, s, m, i, selections, mu, context=None, depends=None, memo=None, also=frozenset()):
    """points, each with its project, (i', D, numbers, y). The step's projects with records of m, and each one's
       recorded values, are kept in memo once read (2026-11-28), the same for every project forecast from it; each
       past project's D and numbers as before, read when first used, so a project's own D is never read."""
    memo = {} if memo is None else memo
    _guard(memo, trace, selections)
    key_of = (lambda p: (s, p)) if not also else (lambda p: (s, p, also))   # as before where nothing more bears
    known = lambda p: memo[key_of(p)] if key_of(p) in memo else memo.setdefault(
        key_of(p), (descriptor_values(s, p, selections, mu, also), numbers(s, p, selections, mu)))
    at = memo.get(("records", s, context))
    if at is None:
        at = {}                                          # the step's records by project, read once
        for r in trace:
            if r.step == s and (context is None or context(r)):
                at.setdefault(r.project, []).append(r)
        memo[("records", s, context)] = at
    key = ("values", s, m, context, None if depends is None else _names(depends))
    values = memo.get(key) if _kept(context) else None
    if values is None:                                   # each project's value at the step, and those depended on
        values = []
        for p in sorted(q for q, rs in at.items() if any(r.metric == m for r in rs)):
            vs = None
            if depends is not None:
                vs = {d: recorded_value(at[p], s, p, d) for d in _names(depends)}
                if None in vs.values():
                    continue
            values.append((p, vs, recorded_value(at[p], s, p, m)))
        if _kept(context):
            memo[key] = values
    result = []
    for p, vs, y in values:
        if p == i:
            continue
        D, n = known(p)
        if vs is not None:
            D = {**D, **{(DEPENDS, d): [v] for d, v in vs.items()}}
        result.append((p, D, n, y))
    return result


def distribution(s, m, i, trace, selections, mu, T, context=None, uses=None, combine=None,
                 given=None, depends=None, at=None, samples=SAMPLES, seed=0, memo=None):
    """y_m(s) ~ F_m(theta(D), s, c): samples of metric m at step s in project i, from a fit over R read
       at D(s, i).

       uses       what influences the metric, None for all: descriptors as (node id, name), and a node
                  id for the number of its instances; paint colour, say, need not influence time
       combine    how a numerical descriptor's values over several instances of its node combine for
                  this metric, {(node id, name): function}, sum where none is given
       given      a forecast taken in place of the trace where it has no points, a number or samples
       depends    the metric m depends on during execution, if any, such as the dose a fall in blood
                  pressure follows: its value at the step joins the descriptors in the fit; a tuple of
                  names where it depends on several, such as a dose and the level before it
       at         the value of the metric depended on at which the forecast is read, a chosen dose, a
                  tuple of values matching depends where several; with none there is no forecast
       memo       the past projects' D and numbers, shared across the metrics forecast (see points)

       D(s, i) takes the instances the step serves and their ancestors, and those of any node bearing on
       the step from elsewhere in the selection (see bearing). A descriptor naming the steps it informs
       (Descriptor.steps) is read only at those. A descriptor an
       instance leaves unbound drops out of that project's description: project i is matched and scaled on
       the descriptors it binds, and a past project counts where it binds those with the same categorical values.
       Categorical descriptors separate the points, keeping those that match the project's values, and
       numerical ones scale them, with the number of instances of each node, by least squares. An input
       that adds nothing to the others in the points is left out (see independent). The spread is the fit's
       residuals, resampled. With too few points for the fit, the matching points' values are
       resampled as they are. With no points and no given forecast, there is no forecast, None. A
       categorical metric's samples are the matching points' values resampled, the categorical
       descriptors separating them and nothing scaling them, mixed with the values of every point at the
       step where few match (BASE_RATE_K); its share of each value is the forecast
       (it cannot be read at a percentile or accumulated, see NOTES)."""
    kinds = {(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
    informs = {(x.id, d.name): d.steps for x in T.nodes.values() for d in x.descriptors}   # None: every step served
    combine = combine or {}
    also = bearing(s, T, uses) - {x.node for x in served(s, selections[i], mu)}   # nodes off the step's path
    own = descriptor_values(s, i, selections, mu, also)
    if depends is not None:
        if at is None:
            return None
        for d, v in zip(_names(depends), _names(at)):
            kinds[(DEPENDS, d)] = "numerical"
            own[(DEPENDS, d)] = [v]
    used = lambda k: (uses is None or k in uses) and (informs.get(k) is None or s in informs[k])

    def describe(D, n):
        names = [d for d in sorted(D) if used(d)]
        group = tuple((d, tuple(sorted(D[d]))) for d in names if kinds[d] == "categorical")
        numerical = [d for d in names if kinds[d] == "numerical"]
        counted = [x for x in sorted(n) if used(x)]
        inputs = [combine.get(d, sum)(D[d]) for d in numerical] + [n[x] for x in counted]
        return (group, tuple(numerical), tuple(counted)), inputs

    key, x = describe(own, numbers(s, i, selections, mu))
    # the step's past projects described once for this reading and grouped by what they match on, in the memo
    # (2026-11-28): their D and numbers are fixed there, so each forecast reads only its own group, in the same
    # order, leaving out project i
    memo = {} if memo is None else memo
    _guard(memo, trace, selections)
    reading = ("grouped", s, m, context, None if depends is None else _names(depends),
               None if uses is None else frozenset(uses), frozenset(combine.items()), id(T), also)
    state = memo.get(reading) if _kept(context) else None
    if state is None:                                    # the projects but i; i joins once another is forecast, its
        groups, values = {}, []                          # D read then, as points would read it
        for p, D, n, y in _points(trace, s, m, i, selections, mu, context, depends, memo, also):
            pkey, px = describe(D, n)
            groups.setdefault(pkey, []).append((p, px, y))
            values.append((p, y))
        state = (groups, values, {i})
        if _kept(context):
            memo[reading] = state
    groups, values, held = state
    if held - {i}:
        for p in sorted(held - {i}):
            for q, D, n, y in _points(trace, s, m, i, selections, mu, context, depends, memo, also):
                if q == p:
                    pkey, px = describe(D, n)
                    insort(groups.setdefault(pkey, []), (p, px, y), key=lambda t: t[0])
                    insort(values, (p, y), key=lambda t: t[0])
            held.discard(p)
    matching = [(px, y) for p, px, y in groups.get(key, ()) if p != i]
    plain = True                                         # matching is key's group, i left out
    served_i = {x.node for x in served(s, selections[i], mu)}
    unbound = {(x, d.name) for x in served_i for d in T.nodes[x].descriptors
               if (x, d.name) not in own and used((x, d.name))}
    if unbound:                                          # descriptors i's own instances leave unbound (2026-11-29):
        mine = dict(key[0])                              # i matched on those it binds, the unbound ones read nowhere
        found = []
        for g, members in groups.items():
            theirs = dict(g[0])
            extra = (set(theirs) - set(mine)) | (set(g[1]) - set(key[1]))
            if g == key or g[2] != key[2] or any(theirs.get(d) != v for d, v in mine.items()) \
                    or not set(key[1]) <= set(g[1]) or not extra <= unbound:
                continue                                 # a value differs, one i reads is unbound there, or the
                                                         # group reads a descriptor i lacks for want of its node
            at = [g[1].index(d) for d in key[1]] + [len(g[1]) + k for k in range(len(g[2]))]
            found += [(p, [px[k] for k in at], y) for p, px, y in members if p != i]
        if found:                                        # in project order, as one group's points are
            found += [(p, px, y) for p, px, y in groups.get(key, ()) if p != i]
            matching = [(px, y) for _, px, y in sorted(found, key=lambda t: t[0])]
            plain = False

    rng = random.Random(f"{seed}|{s}|{m}")               # each step and metric its own draws: one seed for all
                                                         # would draw like-sized steps alike, their samples, summed
                                                         # sample by sample, moving together
    if not matching:
        if given is None:
            return None
        return list(given) if isinstance(given, (list, tuple)) else [given] * samples

    if any(isinstance(y, str) for _, y in matching):     # a categorical metric: the matching values as they are,
        ys, every = [y for _, y in matching], [y for p, y in values if p != i]
        w = len(ys) / (len(ys) + BASE_RATE_K)            # mixed with the step's base rate where few match
        return [rng.choice(ys) if rng.random() < w else rng.choice(every) for _ in range(samples)]
    if plain and _kept(context):                         # the group's fit kept, i's point taken out of it
        found = _numerical_group(memo, (reading, key), groups[key], i, x, rng, samples)
        if found is not None:
            return found
    return _numerical(matching, x, rng, samples)


class _Leaving:
    """The residuals of a group's points but one, at position left, each worked out when drawn: the sequence
       _numerical resamples, without building it for every project forecast."""

    def __init__(self, X, ys, b, left):
        self.X, self.ys, self.b, self.left = X, ys, b, left

    def __len__(self):
        return len(self.ys) - (self.left is not None)

    def __getitem__(self, j):
        if self.left is not None and j >= self.left:
            j += 1
        return self.ys[j] - sum(bk * vk for bk, vk in zip(self.b, self.X[j]))


def _solve(A):
    """least_squares' elimination on its normal equations A (k rows of k + 1), None where a pivot vanishes."""
    A = [row[:] for row in A]
    k = len(A)
    for c in range(k):
        pivot = max(range(c, k), key=lambda r: abs(A[r][c]))
        if abs(A[pivot][c]) < 1e-12:
            return None
        A[c], A[pivot] = A[pivot], A[c]
        for r in range(k):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [a - f * ac for a, ac in zip(A[r], A[c])]
    return [A[c][k] / A[c][c] for c in range(k)]


def _numerical_group(memo, gkey, group, i, x, rng, samples):
    """_numerical over a group of points, (project, inputs, value) in project order, leaving project i out, with
       the group's fit worked out once and kept in memo (2026-12-07; before, refitted on every other point for
       each project forecast, the time growing with the square of the group). Where i is not in the group, the
       fit is the group's own, exactly as _numerical finds it. Where it is, its point is taken out of the group's
       normal equations before they are solved, the same fit to rounding; None, for _numerical to refit, where
       taking it out could change which inputs the points separate (an input's own variation, after the inputs
       before it, close to the threshold independent applies) or the solve's pivots."""
    held = memo.get(("fit", gkey))
    if held is None or held["n"] != len(group):          # the group grows as projects join it (see distribution)
        rows = [px for _, px, _ in group]
        kept = independent(rows)
        X = [[1] + [px[k] for k in kept] for px in rows]
        ys = [y for _, _, y in group]
        k = len(kept) + 1
        A = [[sum(row[p] * row[q] for row in X) for q in range(k)] + [sum(row[p] * v for row, v in zip(X, ys))]
             for p in range(k)]
        held = memo[("fit", gkey)] = {"n": len(group), "ids": [p for p, _, _ in group], "kept": kept, "X": X,
                                      "ys": ys, "A": A, "whole": None}
    kept, X, ys = held["kept"], held["X"], held["ys"]
    at = bisect_left(held["ids"], i)
    left = at if at < len(held["ids"]) and held["ids"][at] == i else None
    centre = lambda b: sum(bk * vk for bk, vk in zip(b, [1] + [x[k] for k in kept]))
    if left is None:                                     # i not among them: the whole group, as _numerical
        if held["whole"] is None:
            held["whole"] = (least_squares(X, ys),)
        b = held["whole"][0]
        if b is None:
            return [rng.choice(ys) for _ in range(samples)]
        return [centre(b) + rng.choice(_Leaving(X, ys, b, None)) for _ in range(samples)]
    k = len(kept) + 1
    if len(ys) - 1 <= k:
        return None
    row, y = X[left], ys[left]
    A = [[held["A"][p][q] - row[p] * row[q] for q in range(k)] + [held["A"][p][k] - row[p] * y] for p in range(k)]
    # each kept input's variation left after the constant and the inputs before it, from A: well clear of the
    # threshold independent applies (1e-9 of its size), so that leaving i's point out keeps the same inputs
    for c in range(1, k):
        sub = [[A[p][q] for q in range(c)] + [A[p][c]] for p in range(c)]
        w = _solve(sub)
        if w is None:
            return None
        rest = A[c][c] - sum(wq * A[q][c] for q, wq in enumerate(w))
        if rest <= 1e-6 * max(A[c][c], 1):
            return None
    b = _solve(A)
    if b is None:
        return None
    return [centre(b) + rng.choice(_Leaving(X, ys, b, left)) for _ in range(samples)]


def _numerical(matching, x, rng, samples):
    """A numerical metric's samples from the matching points: the fit at x with its residuals resampled, or the
       matching values resampled where the points cannot fix the fit."""
    kept = independent([px for px, _ in matching])
    pick = lambda v: [1] + [v[k] for k in kept]
    b = least_squares([pick(px) for px, _ in matching], [y for _, y in matching])
    if b is None:
        ys = [y for _, y in matching]
        return [rng.choice(ys) for _ in range(samples)]
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [y - fitted(px) for px, y in matching]
    centre = fitted(x)
    return [centre + rng.choice(residuals) for _ in range(samples)]


def independent(rows):
    """The inputs, by position, that each add something to a constant and the inputs kept before them,
       across the points' rows. An input alike in every point, or fixed by others, such as a sum of
       equal values and their number, is one the points cannot separate."""
    basis, kept = [[1.0] * len(rows)], []
    for k in range(len(rows[0]) if rows else 0):
        v = [float(row[k]) for row in rows]
        size = sum(a * a for a in v)
        for b in basis:                              # remove what the inputs kept already explain
            f = sum(a * c for a, c in zip(v, b)) / sum(c * c for c in b)
            v = [a - f * c for a, c in zip(v, b)]
        if sum(a * a for a in v) > 1e-9 * max(size, 1):
            basis.append(v)
            kept.append(k)
    return kept


def least_squares(X, y):
    """The coefficients b minimising the squared error of X b against y, or None where the points
       cannot fix them, being too few or all alike in some descriptor."""
    k = len(X[0])
    if len(X) <= k:
        return None
    A = [[sum(row[p] * row[q] for row in X) for q in range(k)] + [sum(row[p] * v for row, v in zip(X, y))]
         for p in range(k)]
    for c in range(k):
        pivot = max(range(c, k), key=lambda r: abs(A[r][c]))
        if abs(A[pivot][c]) < 1e-12:
            return None
        A[c], A[pivot] = A[pivot], A[c]
        for r in range(k):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [a - f * ac for a, ac in zip(A[r], A[c])]
    return [A[c][k] / A[c][c] for c in range(k)]


def percentile(samples, r):
    """Q_r: the r-percentile of a distribution, so that 1 - r is the tolerated risk of overrun."""
    ordered = sorted(samples)
    return ordered[min(len(ordered) - 1, int(r * len(ordered)))]


def level(r, better="less"):
    """The percentile a forecast is read at for a tolerated risk of overrun 1 - r: r where less is better,
       1 - r where more is (a yield falling short), so the risk is the same either way (2026-12-07)."""
    return 1 - r if better == "more" else r


def overrun(y, limit, better="less"):
    """Whether a recorded value y deviates from a forecast read at the tolerated risk: above it where less
       is better, below it where more is."""
    return y < limit if better == "more" else y > limit


def forecast(s, m, r, i, trace, selections, mu, T, context=None, better="less", **options):
    """forecast(s, m, r, c): the distribution of metric m at step s in project i read at the tolerated
       risk 1 - r (see level), None where there is none. options are those of distribution."""
    samples = distribution(s, m, i, trace, selections, mu, T, context, **options)
    return None if samples is None else percentile(samples, level(r, better))


def product_value(e, m, i, selections, mu):
    """y_m(e) ~ psi_m,e(D(src(e), i)): product e's metric m in project i, its formula read at its source
       step's descriptor values, or its target's for a product from outside; None where it has no formula
       for m, or a descriptor it reads is not bound in the project (see evaluate)."""
    if m not in e.formulas:
        return None
    s = e.tgt if e.src is OUTSIDE else e.src
    return evaluate(e.formulas[m], descriptor_values(s, i, selections, mu))
