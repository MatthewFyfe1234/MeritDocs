"""The fit behind a numerical forecast, F_m(theta(D)) over R: least squares on the points' inputs, the residuals
   resampled around the fit at the project's own inputs. Least squares is this implementation's choice of fit; the
   paper leaves it open. Used by forecasting.distribution; nothing here reads the model. The arithmetic is done in
   blocks (NumPy), one row of X a point's inputs after a constant."""

import os
from bisect import bisect_left

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # one thread a process: the tests run side by side

import numpy as np                                       # noqa: E402


def fitted_samples(matching, x, rng, samples):
    """A numerical metric's samples from the matching points: the fit at x with its residuals resampled, or the
       matching values resampled where the points cannot fix the fit."""
    held = _fit([px for px, _ in matching], [y for _, y in matching])
    return _whole(held, x, rng, samples)


def group_samples(memo, gkey, group, i, x, rng, samples):
    """fitted_samples over a group of points, (project, inputs, value) in project order, leaving project i out, with
       the group's fit worked out once and kept in memo, so each project's forecast takes the time of one
       solve, not a refit on every other point. Where i is not in the group, the
       fit is the group's own, exactly as fitted_samples finds it. Where it is, its point is taken out of the group's
       normal equations before they are solved, the same fit to rounding; None, for fitted_samples to refit, where
       taking it out could change which inputs the points separate (an input's own variation, after the inputs
       before it, close to the threshold independent applies) or leaves too few points."""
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
