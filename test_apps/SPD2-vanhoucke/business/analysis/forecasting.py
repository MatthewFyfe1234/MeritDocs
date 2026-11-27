"""Forecasts of a metric at a step or on a product, from the descriptors and the trace.

   A distribution is a list of samples, so forecasts and their accumulation run as a Monte Carlo
   simulation, each sample one run of the project."""

import math
import random
from datetime import datetime

from business.structure.derivation import served
from business.structure.process import OUTSIDE, evaluate

SAMPLES = 10000                                  # samples drawn for each distribution
LOG_FIT = False                                  # the fit on the logarithms, on trial (see log_fit)
BASE_RATE_K = 20                                # a categorical metric's matching records, h, weighted h / (h + K)
                                                 # against the step's records of every kind


def descriptor_values(s, i, selections, mu):
    """D(s, i): the values bound on the node instances step s serves in project i and on their
       ancestors, {(node id, descriptor name): list of values}, a value for each instance of the node.
       Each descriptor is its node's own, so nodes' descriptors sharing a name stay apart."""
    D = {}
    for x in sorted(served(s, selections[i], mu), key=lambda x: x.id):
        for name, value in x.values.items():
            D.setdefault((x.node, name), []).append(value)
    return D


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


def in_context(name, value):
    """c, as context(record): the records whose time reads value under the named context. The same
       function for the same context, so a memo can keep the records matching it (see points); a new one
       where the name has been given a different reading since (a placebo's second draw, say)."""
    read = CONTEXTS[name]
    if (name, value) not in _contexts or _contexts[(name, value)][0] is not read:
        _contexts[(name, value)] = (read, lambda r: r.time is not None and read(r.time) == value)
    return _contexts[(name, value)][1]


def points(trace, s, m, i, selections, mu, context=None, depends=None, memo=None):
    """R: a point for each past project i' in I_c(s, m), those other than i with records of metric m at
       step s matching the context, each as (D(s, i'), the number of each node's instances, y_m(s, i')).
       Where m depends on other metrics, a name or several, each one's value at the step joins D, under
       (DEPENDS, its name), and a project lacking any is left out. memo, if given, keeps each past project's D and
       numbers at the step, {(s, i'): (D, numbers)}, and the step's records by project, i's included but
       not read, for the other metrics forecast for project i, and any other project, on the same trace
       and selections."""
    memo = {} if memo is None else memo
    known = lambda p: memo[(s, p)] if (s, p) in memo else memo.setdefault(
        (s, p), (descriptor_values(s, p, selections, mu), numbers(s, p, selections, mu)))
    at = memo.get(("records", s, context))
    if at is None:
        at = {}                                          # the step's records by project, read once
        for r in trace:
            if r.step == s and (context is None or context(r)):
                at.setdefault(r.project, []).append(r)
        memo[("records", s, context)] = at
    result = []
    for p in sorted(q for q, rs in at.items() if q != i and any(r.metric == m for r in rs)):
        D, n = known(p)
        if depends is not None:
            vs = {d: recorded_value(at[p], s, p, d) for d in _names(depends)}
            if None in vs.values():
                continue
            D = {**D, **{(DEPENDS, d): [v] for d, v in vs.items()}}
        result.append((D, n, recorded_value(at[p], s, p, m)))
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
    combine = combine or {}
    own = descriptor_values(s, i, selections, mu)
    if depends is not None:
        if at is None:
            return None
        for d, v in zip(_names(depends), _names(at)):
            kinds[(DEPENDS, d)] = "numerical"
            own[(DEPENDS, d)] = [v]
    used = lambda k: uses is None or k in uses

    def describe(D, n):
        names = [d for d in sorted(D) if used(d)]
        group = tuple((d, tuple(sorted(D[d]))) for d in names if kinds[d] == "categorical")
        numerical = [d for d in names if kinds[d] == "numerical"]
        counted = [x for x in sorted(n) if used(x)]
        inputs = [combine.get(d, sum)(D[d]) for d in numerical] + [n[x] for x in counted]
        return (group, tuple(numerical), tuple(counted)), inputs

    key, x = describe(own, numbers(s, i, selections, mu))
    found = points(trace, s, m, i, selections, mu, context, depends, memo)
    matching = [(px, y) for D, n, y in found for pkey, px in [describe(D, n)] if pkey == key]

    rng = random.Random(f"{seed}|{s}|{m}")               # each step and metric its own draws: one seed for all
                                                         # would draw like-sized steps alike, their samples, summed
                                                         # sample by sample, moving together
    if not matching:
        if given is None:
            return None
        return list(given) if isinstance(given, (list, tuple)) else [given] * samples

    if any(isinstance(y, str) for _, y in matching):     # a categorical metric: the matching values as they are,
        ys, every = [y for _, y in matching], [y for _, _, y in found]
        w = len(ys) / (len(ys) + BASE_RATE_K)            # mixed with the step's base rate where few match
        return [rng.choice(ys) if rng.random() < w else rng.choice(every) for _ in range(samples)]
    kept = independent([px for px, _ in matching])
    if LOG_FIT and all(y > 0 for _, y in matching) and all(v > 0 for px, _ in matching for v in px) \
            and all(v > 0 for v in x):
        return log_fit(matching, x, kept, rng, samples)
    pick = lambda v: [1] + [v[k] for k in kept]
    b = least_squares([pick(px) for px, _ in matching], [y for _, y in matching])
    if b is None:
        ys = [y for _, y in matching]
        return [rng.choice(ys) for _ in range(samples)]
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [y - fitted(px) for px, y in matching]
    centre = fitted(x)
    return [centre + rng.choice(residuals) for _ in range(samples)]


def log_fit(matching, x, kept, rng, samples):
    """The fit made on the logarithms (LOG_FIT, on trial): log y against the log of each input, so the metric scales
       in proportion, its spread with its size, and no sample falls below zero; the matching values resampled where
       the points cannot fix it."""
    pick = lambda v: [1] + [math.log(v[k]) for k in kept]
    b = least_squares([pick(px) for px, _ in matching], [math.log(y) for _, y in matching])
    if b is None:
        ys = [y for _, y in matching]
        return [rng.choice(ys) for _ in range(samples)]
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [math.log(y) - fitted(px) for px, y in matching]
    centre = fitted(x)
    return [math.exp(centre + rng.choice(residuals)) for _ in range(samples)]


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


def forecast(s, m, r, i, trace, selections, mu, T, context=None, **options):
    """forecast(s, m, r, c): Q_r of the distribution of metric m at step s in project i, None where there
       is none. options are those of distribution."""
    samples = distribution(s, m, i, trace, selections, mu, T, context, **options)
    return None if samples is None else percentile(samples, r)


def product_value(e, m, i, selections, mu):
    """y_m(e): product e's metric m in project i, its formula read at its source step's descriptor
       values, D(src(e), i), or its target's for a product from outside; None where it has no formula
       for m, or a descriptor it reads is not bound in the project (see evaluate)."""
    if m not in e.formulas:
        return None
    s = e.tgt if e.src is OUTSIDE else e.src
    return evaluate(e.formulas[m], descriptor_values(s, i, selections, mu))
