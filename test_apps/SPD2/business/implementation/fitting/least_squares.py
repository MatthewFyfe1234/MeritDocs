"""Least squares, the default fit behind a numerical forecast, F_m(theta(D)) over R: least squares on the points'
   inputs, the residuals resampled around the fit at the project's own inputs. Read by forecasting.distribution and
   effects through the fitting setting (see business.implementation.fitting). The arithmetic is done in blocks
   (NumPy), one row of X a point's inputs after a constant.

   OPTIONS, dataset.json's "fitting" "least squares", each off where not set (2026-11-29, trials; IMPLEMENTATION.md):

   robust    true: the fit reweighted against outliers (Huber, c 1.345, the scale the residuals' median absolute
             deviation)
   ridge     lambda: each input's coefficient shrunk towards none in units of its spread
   widen     true: the residuals scaled by sqrt(n / (n - p)), the matching values resampled where a fit runs through
             nearly every point
   bag       B: the fit refitted on B resamples of the points, the samples drawn across them
   ratio     true: where too few points fix the fit, the step scaled by one input's ratio, not its values resampled
   recency   {"half": days}: the past projects weighted by the half-life of their age at the project's time
   year      {}: the project's time, in years, one more input, so the forecast follows a trend (2026-12-08; the permits'
             drift)

   A project's time, for recency and year, is the "times" given with them, {project: date}, else its first record's
   in the trace. With any option, or a project's steps drawn together (sampling), the fit is worked out afresh for
   each forecast, without NumPy."""

import math
import os
from bisect import bisect_left
from datetime import datetime

from business.implementation import sampling

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # one thread a process: the tests run side by side

import numpy as np                                       # noqa: E402

OPTIONS = ("robust", "ridge", "widen", "bag", "ratio", "recency", "year")


def fitted_samples(rows, x, rng, samples, options=None, asked=None):
    """A numerical metric's samples from the matching points, rows (project, inputs, value): the fit at x with its
       residuals resampled, or the matching values resampled where the points cannot fix the fit. options, the
       dataset's (see OPTIONS), and asked, the forecast asked for (fitting.Asked), read where options are set."""
    shared = None if asked is None else sampling.positions(asked, [p for p, _, _ in rows], samples)
    if options or shared is not None:
        return _optioned(rows, x, rng, samples, options or {}, asked, shared)
    held = _fit([px for _, px, _ in rows], [y for _, _, y in rows])
    return _whole(held, x, rng, samples)


def group_samples(memo, gkey, group, i, x, rng, samples, options=None, asked=None):
    """fitted_samples over a group of points, (project, inputs, value) in project order, leaving project i out, with
       the group's fit worked out once and kept in memo, so each project's forecast takes the time of one
       solve, not a refit on every other point. Where i is not in the group, the
       fit is the group's own, exactly as fitted_samples finds it. Where it is, its point is taken out of the group's
       normal equations before they are solved, the same fit to rounding; None, for fitted_samples to refit, where
       taking it out could change which inputs the points separate (an input's own variation, after the inputs
       before it, close to the threshold independent applies) or leaves too few points, and where options are set or
       a project's steps are drawn together, the fit then worked out afresh."""
    if options or (asked is not None and sampling.correlation(asked.T) == "project"):
        return None
    held = memo.get(("fit", gkey))
    if held is None or len(held["ys"]) != len(group):    # the group grows as projects join it (see distribution)
        held = memo[("fit", gkey)] = _fit([px for _, px, _ in group], [y for _, _, y in group])
        held["ids"] = [p for p, _, _ in group]
    at = bisect_left(held["ids"], i)
    if at == len(held["ids"]) or held["ids"][at] != i:   # i not among them: the whole group, as fitted_samples
        return _whole(held, x, rng, samples)
    X, ys, k = held["X"], held["ys"], len(held["kept"]) + 1
    if len(ys) - 1 <= k:
        return None
    row = X[at]
    A = held["A"] - np.outer(row, np.append(row, ys[at]))
    # each kept input's variation left after the constant and the inputs before it: well clear of the threshold
    # independent applies (1e-9 of its size), so that leaving i's point out keeps the same inputs
    size, b = np.diag(A).copy(), np.empty(k)
    for c in range(k):                                   # elimination in order, the pivots that variation
        if A[c, c] <= (1e-6 * max(size[c], 1) if c else 0):
            return None
        A[c + 1:] -= (A[c + 1:, c] / A[c, c])[:, None] * A[c]
    for c in reversed(range(k)):
        b[c] = (A[c, k] - A[c, c + 1:k] @ b[c + 1:]) / A[c, c]
    drawn = _draws(rng, len(ys) - 1, samples)
    drawn += drawn >= at                                 # i's own residual passed over
    return _around(held, b, x, drawn)


def coefficients(rows, ys, options=None):
    """The fit's weights, read whole: the inputs kept, by position (see independent), and the coefficients, the
       constant first; None where the points cannot fix them. With options, robust and ridge change them; the
       others change the draws, not the weights read here."""
    if options and (options.get("robust") or options.get("ridge")):
        kept = independent(rows)
        b = _optioned_fit([[1] + [v[k] for k in kept] for v in rows], list(ys), None, options)
        return None if b is None else (kept, b)
    held = _fit(rows, ys)
    if len(held["X"]) <= held["X"].shape[1]:
        return None
    b = _solve(held["A"].tolist())
    return None if b is None else (held["kept"], b)


def independent(rows):
    """The inputs, by position, that each add something to a constant and the inputs kept before them,
       across the points' rows. An input alike in every point, or fixed by others, such as a sum of
       equal values and their number, is one the points cannot separate."""
    if not len(rows):
        return []
    R = np.asarray(rows, dtype=float).reshape(len(rows), -1)
    basis, kept = [np.full(len(R), len(R) ** -0.5)], []
    for k in range(R.shape[1]):
        v = R[:, k]
        size = v @ v
        for b in basis:                              # remove what the inputs kept already explain
            v = v - (v @ b) * b
        rest = v @ v
        if rest > 1e-9 * max(size, 1):
            basis.append(v / rest ** 0.5)
            kept.append(k)
    return kept


def least_squares(X, y):
    """The coefficients b minimising the squared error of X b against y, or None where the points
       cannot fix them, being too few or all alike in some descriptor."""
    if len(X) <= len(X[0]):
        return None
    X = np.asarray(X, dtype=float)
    return _solve(_normal(X, np.asarray(y, dtype=float)).tolist())


def _fit(rows, ys):
    """The points' fit: the inputs kept, X (a constant and those inputs), the values, the normal equations and,
       worked out when first read (see _whole), the coefficients."""
    R = np.asarray(rows, dtype=float).reshape(len(rows), -1)
    kept, ys = independent(R), np.asarray(ys, dtype=float)
    X = np.column_stack([np.ones(len(R)), R[:, kept]])
    return {"kept": kept, "X": X, "ys": ys, "A": _normal(X, ys)}


def _whole(held, x, rng, samples):
    """Samples from every point of a fit: the fit at x with its residuals resampled, or the values where the points
       cannot fix it."""
    X, ys = held["X"], held["ys"]
    if "b" not in held:
        held["b"] = _solve(held["A"].tolist()) if len(X) > X.shape[1] else None
    drawn = _draws(rng, len(ys), samples)
    return ys[drawn].tolist() if held["b"] is None else _around(held, np.array(held["b"]), x, drawn)


def _around(held, b, x, drawn):
    """The fit b read at x, plus the residuals of the points drawn."""
    centre = b[0] + sum(b[1:] * [x[k] for k in held["kept"]])
    return (centre + (held["ys"][drawn] - held["X"][drawn] @ b)).tolist()


def _draws(rng, n, samples):
    """The positions of samples points drawn from n, the ones rng.choice would draw one by one: a random word each,
       cut to n's bits, those past n passed over."""
    bits, drawn = n.bit_length(), np.empty(0, dtype=np.int64)
    while len(drawn) < samples:
        words = int((samples - len(drawn)) * 2 ** bits / n * 1.05) + 32
        found = np.frombuffer(rng.getrandbits(32 * words).to_bytes(4 * words, "little"), dtype="<u4") >> (32 - bits)
        drawn = np.concatenate([drawn, found[found < n].astype(np.int64)])
    return drawn[:samples]


def _normal(X, y):
    """The normal equations of X b = y, k rows of k + 1: X'X beside X'y."""
    return np.column_stack([X.T @ X, X.T @ y])


def _solve(A):
    """Gauss-Jordan elimination with partial pivoting on the normal equations A (k rows of k + 1), None where a
       pivot vanishes. A is not changed."""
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


def _optioned(rows, x, rng, samples, options, asked, shared):
    """fitted_samples with the options set, or with each sample's residual drawn from a shared past project, shared
       (its position among the points, None where it is not among them)."""
    if options.get("year") is not None and asked is not None:
        t = _times(options["year"], asked)
        dated = [(p, px, y) for p, px, y in rows if p in t]
        if asked.i in t and dated:
            years = lambda q: t[q].year + (t[q].timetuple().tm_yday - 1) / 365.25
            rows, x = [(p, list(px) + [years(p)], y) for p, px, y in dated], list(x) + [years(asked.i)]
            if shared is not None:
                shared = sampling.positions(asked, [p for p, _, _ in rows], samples)
    weights = None
    if options.get("recency") and asked is not None:
        t, half = _times(options["recency"], asked), options["recency"]["half"]
        weights = [0.5 ** (max(0, (t[asked.i] - t[p]).days) / half) if asked.i in t and p in t else 1.0
                   for p, _, _ in rows]
    matching = [(px, y) for _, px, y in rows]
    kept = independent([px for px, _ in matching])
    if shared is not None:
        draw = lambda vs: [vs[k] if k is not None else rng.choice(vs) for k in shared]
    elif weights is None:
        draw = lambda vs: [rng.choice(vs) for _ in range(samples)]
    else:
        draw = lambda vs: rng.choices(vs, weights=weights, k=samples)
    pick = lambda v: [1] + [v[k] for k in kept]
    ys = [y for _, y in matching]
    b = _optioned_fit([pick(px) for px, _ in matching], ys, weights, options)
    if b is None:
        if options.get("ratio"):
            scaled = _ratio(matching, x, draw)
            if scaled is not None:
                return scaled
        return draw(ys)
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [y - fitted(px) for px, y in matching]
    if options.get("bag"):
        bags, out, n = options["bag"], [], len(matching)
        for k in range(bags):
            idx = [rng.randrange(n) for _ in range(n)]
            bb = _optioned_fit([pick(matching[j][0]) for j in idx], [matching[j][1] for j in idx], None, options) or b
            fx = lambda v: sum(bk * vk for bk, vk in zip(bb, pick(v)))
            res = [matching[j][1] - fx(matching[j][0]) for j in idx]
            centre = fx(x)
            out += [centre + rng.choice(res) for _ in range(samples // bags + (k < samples % bags))]
        return out
    if options.get("widen"):
        n, p = len(matching), len(b)
        if n <= p + 1:
            return draw(ys)
        residuals = [e * math.sqrt(n / (n - p)) for e in residuals]
    centre = fitted(x)
    return [centre + e for e in draw(residuals)]


def _optioned_fit(X, y, weights, options):
    """Least squares on rows X (a constant first), weighted where weights are given; with ridge shrunk, with robust
       reweighted."""
    w = weights or [1.0] * len(y)
    if options.get("ridge"):
        X, y, w, n = list(X), list(y), list(w), len(y)
        for k in range(1, len(X[0]) if X else 0):
            col = [row[k] for row in X[:n]]
            mean = sum(col) / len(col)
            sd = math.sqrt(sum((c - mean) ** 2 for c in col) / len(col))
            X.append([0.0] * k + [math.sqrt(options["ridge"]) * sd] + [0.0] * (len(X[0]) - k - 1))
            y.append(0.0)
            w.append(1.0)
        weights = w
    b = least_squares(X, y) if weights is None else _weighted(X, y, w)
    if b is None or not options.get("robust"):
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
    """Weighted least squares: each row and value scaled by its weight's square root."""
    r = [math.sqrt(v) for v in w]
    return least_squares([[rk * xk for xk in row] for rk, row in zip(r, X)], [rk * v for rk, v in zip(r, y)])


def _ratio(matching, x, draw):
    """Where too few points fix the fit, the step scaled by one input: x's first input above zero in every point,
       times the points' ratios of value to it, resampled; None where no input serves."""
    for k in range(len(x)):
        if x[k] > 0 and all(px[k] > 0 for px, _ in matching):
            return [x[k] * v for v in draw([y / px[k] for px, y in matching])]
    return None


_first = [None, {}]                                      # the last trace's first record time of each project


def _times(option, asked):
    """Each project's time, {project: date}: the times the option gives, else each project's first record's in the
       trace, read once for the last trace."""
    if option.get("times") is not None:
        return option["times"]
    if _first[0] is not asked.trace:
        t = {}
        for r in asked.trace:
            if r.time is not None:
                when = datetime.fromisoformat(r.time) if isinstance(r.time, str) else r.time
                if r.project not in t or when < t[r.project]:
                    t[r.project] = when
        _first[:] = [asked.trace, t]
    return _first[1]
