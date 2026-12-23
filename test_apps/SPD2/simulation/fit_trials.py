"""The trials of conventional techniques in the step forecast (2026-11-29; IMPLEMENTATION.md), kept out of business/:
the model's forecast (business.analysis.forecasting.distribution) as it is, with switches the trials turn on, swapped
in for the model's only while a trial runs (trial). Every switch off, it forecasts exactly as the model does.

   LOG_FIT         the fit on the logarithms (log_fit)
   WIDEN           a fit's residuals scaled by sqrt(n / (n - p)); the matching values resampled where a fit runs
                   through nearly every point
   SHRINK_K        K: a numerical metric's matching points, h, weighted h / (h + K) against the step's points of every
                   kind, as a categorical metric's are; the step's alone where none match
   STEP_FALLBACK   where no past project matches, the step's past values of every kind resampled, not no forecast
   RATIO_FALLBACK  where too few points fix the fit, the step scaled by one input's ratio (_ratio)
   ROBUST          the fit reweighted against outliers (Huber, _fit)
   RECENCY         {"times": {project: date}, "half": days}: past projects weighted by half-life of their age
   RIDGE           lambda: each input's coefficient shrunk towards none in units of its spread (_fit)
   BAG             B: the fit refitted on B resamples of the points, the samples drawn across them
   YEAR            {"times": {project: date}}: the project's filing date, in years, one more numerical input to the
                   step's fit, so the forecast follows a trend over time (2026-12-08; the permits' drift)
   CORRELATE       a project's steps drawn together: ("factor", rho), a shared latent per sample, each step's samples
                   reordered to follow it at rank correlation about rho; "project", each sample's deviations from one
                   past project, the same at every step (_shared)
   CLAMP           a numerical step's samples below zero raised to zero, the rest as they are (2026-12-23; the
                   fleet's 29.5% of step samples below zero, IMPLEMENTATION-CHANGES.md, Keep samples above zero)
   CEILING         with CLAMP, a number the samples above are lowered to (2026-12-23: a score's 100)

   with trial(RATIO_FALLBACK=True): ...      the model's forecast replaced for the length of the block"""

import contextlib
import importlib
import math
import random
from bisect import insort

from business.analysis import forecasting as F
from business.analysis.fitting import independent, least_squares
from business.analysis.forecasting import (BASE_RATE_K, DEPENDS, SAMPLES, _guard, _kept, _names, _points,
                                           descriptor_values, numbers)
from business.structure.derivation import served

LOG_FIT = WIDEN = STEP_FALLBACK = RATIO_FALLBACK = ROBUST = CLAMP = False
SHRINK_K = RECENCY = RIDGE = BAG = CORRELATE = YEAR = CEILING = None
SEEN = None                                             # a list the like cases matched are appended to (hooks.backed_off)
MODEL = F.distribution                                  # the model's forecast, as imported
SWITCHES = ("LOG_FIT", "WIDEN", "SHRINK_K", "STEP_FALLBACK", "RATIO_FALLBACK", "ROBUST", "RECENCY", "RIDGE", "BAG",
            "CORRELATE", "YEAR", "CLAMP", "CEILING")


@contextlib.contextmanager
def trial(**switches):
    """The model's forecast replaced by this one, with the switches given, for the length of the block."""
    unknown = set(switches) - set(SWITCHES)
    if unknown:
        raise ValueError(f"fit_trials: no switch {sorted(unknown)}")
    g = globals()
    saved = {k: g[k] for k in SWITCHES}
    project = importlib.import_module("business.project")     # business.project is also a function's name
    model, held = F.distribution, project.distribution
    g.update(switches)
    F.distribution = distribution                    # forecasting.forecast reads it there
    if held is model:                                # a wrap already in place (simulation.hooks) is kept
        project.distribution = distribution
    try:
        yield
    finally:
        g.update(saved)
        F.distribution = model
        if project.distribution is distribution:
            project.distribution = held


def distribution(s, m, i, trace, selections, mu, T, context=None, uses=None, combine=None,
                 given=None, depends=None, at=None, samples=SAMPLES, seed=0, memo=None, like=None):
    """business.analysis.forecasting.distribution, with the switches (see the module)."""
    out = _switched(s, m, i, trace, selections, mu, T, context, uses, combine, given, depends, at, samples, seed, memo,
                    like)
    if CLAMP and out and not any(isinstance(y, str) for y in out):
        return [min(CEILING, max(0.0, y)) if CEILING is not None else max(0.0, y) for y in out]
    return out


def _switched(s, m, i, trace, selections, mu, T, context=None, uses=None, combine=None,
              given=None, depends=None, at=None, samples=SAMPLES, seed=0, memo=None, like=None):
    """distribution with every switch but CLAMP."""
    if not any(globals()[k] for k in SWITCHES if k not in ("CLAMP", "CEILING")):   # every switch off: the model's own forecast, its kept fits
        return MODEL(s, m, i, trace, selections, mu, T, context, uses, combine, given, depends, at, samples, seed,
                     memo, like)                         # and all (2026-12-16; before, this copy, slower)
    kinds ={(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
    informs = {(x.id, d.name): d.steps for x in T.nodes.values() for d in x.descriptors}
    combine = combine or {}
    # the nodes bearing on the step from elsewhere in the selection, read as the model reads them (2026-12-16; before
    # left out, so "as is" was not the model where a metric reads them: MSHA, SCALES, Taipei)
    also = F.bearing(s, T, uses) -{x.node for x in served(s, selections[i], mu)}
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
    memo = {} if memo is None else memo
    _guard(memo, trace, selections)
    reading = ("grouped", s, m, context, None if depends is None else _names(depends),
               None if uses is None else frozenset(uses), frozenset(combine.items()), id(T), also, "trials")
    state = memo.get(reading) if _kept(context) else None
    if state is None:
        groups, values = {}, []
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
    rows = [(p, px, y) for p, px, y in groups.get(key, ()) if p != i]
    served_i = {x.node for x in served(s, selections[i], mu)}
    unbound = {(x, d.name) for x in served_i for d in T.nodes[x].descriptors
               if (x, d.name) not in own and used((x, d.name))}
    if unbound:
        mine = dict(key[0])
        found = []
        for g, members in groups.items():
            theirs = dict(g[0])
            extra = (set(theirs) - set(mine)) | (set(g[1]) - set(key[1]))
            if g == key or g[2] != key[2] or any(theirs.get(d) != v for d, v in mine.items()) \
                    or not set(key[1]) <= set(g[1]) or not extra <= unbound:
                continue
            at = [g[1].index(d) for d in key[1]] + [len(g[1]) + k for k in range(len(g[2]))]
            found += [(p, [px[k] for k in at], y) for p, px, y in members if p != i]
        if found:
            found += [(p, px, y) for p, px, y in groups.get(key, ()) if p != i]
            rows = sorted(found, key=lambda t: t[0])
    matching = [(px, y) for _, px, y in rows]
    if SEEN is not None:                                 # the like cases matched, for a wrap counting them
        SEEN.append(len(rows))
    if like and uses is not None and len(rows) < like:   # too few like cases: the rarest value let go, as the model
        bound = sorted(d for d in own if d in uses and used(d) and kinds.get(d) == "categorical")
        if bound:
            v = lambda d: tuple(sorted(own[d]))
            shares = lambda d: sum(sum(q != i for q, _, _ in ms) for g, ms in groups.items() if dict(g[0]).get(d) == v(d))
            d = min(bound, key=shares)
            return _switched(s, m, i, trace, selections, mu, T, context, frozenset(uses) - {d}, combine, given,
                             depends, at, samples, seed, memo, like)
    if YEAR and i in YEAR["times"]:                      # the filing date, in years, one more numerical input
        t = YEAR["times"]
        years = lambda q: t[q].year + (t[q].timetuple().tm_yday - 1) / 365.25
        matching = [(list(px) + [years(p)], y) for p, px, y in rows if p in t]
        x = list(x) + [years(i)]

    rng = random.Random(f"{seed}|{s}|{m}")
    if not matching:
        every = [y for p, y in values if p != i] if SHRINK_K or STEP_FALLBACK else []
        if every and not any(isinstance(y, str) for y in every):
            return [rng.choice(every) for _ in range(samples)]
        if given is None:
            return None
        return list(given) if isinstance(given, (list, tuple)) else [given] * samples

    if any(isinstance(y, str) for _, y in matching):
        ys, every = [y for _, y in matching], [y for p, y in values if p != i]
        w = len(ys) / (len(ys) + BASE_RATE_K)
        return [rng.choice(ys) if rng.random() < w else rng.choice(every) for _ in range(samples)]
    weights = None
    if RECENCY:
        t, half = RECENCY["times"], RECENCY["half"]
        weights = [0.5 ** (max(0, (t[i] - t[p]).days) / half) if i in t and p in t else 1.0 for p, _, _ in rows]
    shared = None
    if CORRELATE == "project":
        ids = [p for p, _, _ in rows]                    # the matching points', those of other groups among them
        picks = _shared(seed, i, samples, sorted(q for q in selections if q != i))
        where = {p: k for k, p in enumerate(ids)}
        shared = [where.get(p) for p in picks]
    out = _numerical(matching, x, rng, samples, weights, shared)
    if isinstance(CORRELATE, tuple) and CORRELATE[0] == "factor":
        rho = CORRELATE[1]
        z = _shared(seed, i, samples, None)
        score = [rho * a + math.sqrt(1 - rho * rho) * rng.gauss(0, 1) for a in z]
        ranked = sorted(out)
        order = sorted(range(samples), key=lambda k: score[k])
        out = [0.0] * samples
        for r, k in enumerate(order):
            out[k] = ranked[r]
    if not SHRINK_K:
        return out
    every, w = [y for p, y in values if p != i], len(matching) / (len(matching) + SHRINK_K)
    return [y if rng.random() < w else rng.choice(every) for y in out]


def _shared(seed, i, samples, pool):
    """Draws shared by every step of project i (CORRELATE): a past project from pool for each sample, or, with no
       pool, a standard normal for each."""
    r = random.Random(f"{seed}|{i}|shared")
    return [r.choice(pool) for _ in range(samples)] if pool is not None else [r.gauss(0, 1) for _ in range(samples)]


def _numerical(matching, x, rng, samples, weights=None, shared=None):
    """fitting.fitted_samples with the switches."""
    kept = independent([px for px, _ in matching])
    if LOG_FIT and all(y > 0 for _, y in matching) and all(v > 0 for px, _ in matching for v in px) \
            and all(v > 0 for v in x):
        return log_fit(matching, x, kept, rng, samples)
    if shared is not None:
        draw = lambda vs: [vs[k] if k is not None else rng.choice(vs) for k in shared]
    elif weights is None:
        draw = lambda vs: [rng.choice(vs) for _ in range(samples)]
    else:
        draw = lambda vs: rng.choices(vs, weights=weights, k=samples)
    pick = lambda v: [1] + [v[k] for k in kept]
    ys = [y for _, y in matching]
    b = _fit([pick(px) for px, _ in matching], ys, weights)
    if b is None:
        if RATIO_FALLBACK:
            scaled = _ratio(matching, x, draw)
            if scaled is not None:
                return scaled
        return draw(ys)
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [y - fitted(px) for px, y in matching]
    if BAG:
        out, n = [], len(matching)
        for k in range(BAG):
            idx = [rng.randrange(n) for _ in range(n)]
            bb = _fit([pick(matching[j][0]) for j in idx], [matching[j][1] for j in idx], None) or b
            fx = lambda v: sum(bk * vk for bk, vk in zip(bb, pick(v)))
            res = [matching[j][1] - fx(matching[j][0]) for j in idx]
            centre = fx(x)
            out += [centre + rng.choice(res) for _ in range(samples // BAG + (k < samples % BAG))]
        return out
    if WIDEN:
        n, p = len(matching), len(b)
        if n <= p + 1:
            return draw(ys)
        residuals = [e * math.sqrt(n / (n - p)) for e in residuals]
    centre = fitted(x)
    return [centre + e for e in draw(residuals)]


def _fit(X, y, weights=None):
    """Least squares, weighted where weights are given; with RIDGE shrunk, with ROBUST reweighted (Huber, c 1.345,
       the scale the residuals' median absolute deviation)."""
    w = weights or [1.0] * len(y)
    if RIDGE:
        X, y, w, n = list(X), list(y), list(w), len(y)
        for k in range(1, len(X[0]) if X else 0):
            col = [row[k] for row in X[:n]]
            mean = sum(col) / len(col)
            sd = math.sqrt(sum((c - mean) ** 2 for c in col) / len(col))
            X.append([0.0] * k + [math.sqrt(RIDGE) * sd] + [0.0] * (len(X[0]) - k - 1))
            y.append(0.0)
            w.append(1.0)
        weights = w
    b = least_squares(X, y) if weights is None else _weighted(X, y, w)
    if b is None or not ROBUST:
        return b
    for _ in range(20):
        e = [v - sum(bk * xk for bk, xk in zip(b, row)) for row, v in zip(X, y)]
        a = sorted(abs(v) for v in e)
        scale = 1.4826 * a[len(a) // 2]
        if scale <= 0:
            break
        h = [min(1.0, 1.345 * scale / abs(v)) if v else 1.0 for v in e]
        nb = _weighted(X, y, [wk * hk for wk, hk in zip(w, h)])
        if nb is None:
            break
        done = max(abs(p - q) for p, q in zip(b, nb)) < 1e-9 * max(1.0, max(abs(q) for q in nb))
        b = nb
        if done:
            break
    return b


def _weighted(X, y, w):
    r = [math.sqrt(v) for v in w]
    return least_squares([[rk * xk for xk in row] for rk, row in zip(r, X)], [rk * v for rk, v in zip(r, y)])


def _ratio(matching, x, draw):
    """Where too few points fix the fit, the step scaled by one input: x's first input above zero in every point,
       times the points' ratios of value to it, resampled; None where no input serves."""
    for k in range(len(x)):
        if x[k] > 0 and all(px[k] > 0 for px, _ in matching):
            return [x[k] * v for v in draw([y / px[k] for px, y in matching])]
    return None


def log_fit(matching, x, kept, rng, samples):
    """The fit on the logarithms: log y against the log of each input, so the metric scales in proportion, its
       spread with its size, and no sample falls below zero; the matching values resampled where the points cannot
       fix it."""
    pick = lambda v: [1] + [math.log(v[k]) for k in kept]
    b = least_squares([pick(px) for px, _ in matching], [math.log(y) for _, y in matching])
    if b is None:
        ys = [y for _, y in matching]
        return [rng.choice(ys) for _ in range(samples)]
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [math.log(y) - fitted(px) for px, y in matching]
    centre = fitted(x)
    return [math.exp(centre + rng.choice(residuals)) for _ in range(samples)]
