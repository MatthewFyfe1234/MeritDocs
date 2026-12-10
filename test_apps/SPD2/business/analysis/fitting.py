"""The fit behind a numerical forecast, F_m(theta(D)) over R: least squares on the points' inputs, the residuals
   resampled around the fit at the project's own inputs. Least squares is this implementation's choice of fit; the
   paper leaves it open. Used by forecasting.distribution; nothing here reads the model."""

from bisect import bisect_left


class _Leaving:
    """The residuals of a group's points but one, at position left, each worked out when drawn: the sequence
       fitted_samples resamples, without building it for every project forecast."""

    def __init__(self, X, ys, b, left):
        self.X, self.ys, self.b, self.left = X, ys, b, left

    def __len__(self):
        return len(self.ys) - (self.left is not None)

    def __getitem__(self, j):
        if self.left is not None and j >= self.left:
            j += 1
        return self.ys[j] - sum(bk * vk for bk, vk in zip(self.b, self.X[j]))


def fitted_samples(matching, x, rng, samples):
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


def group_samples(memo, gkey, group, i, x, rng, samples):
    """fitted_samples over a group of points, (project, inputs, value) in project order, leaving project i out, with
       the group's fit worked out once and kept in memo, so each project's forecast takes the time of one
       solve, not a refit on every other point. Where i is not in the group, the
       fit is the group's own, exactly as fitted_samples finds it. Where it is, its point is taken out of the group's
       normal equations before they are solved, the same fit to rounding; None, for fitted_samples to refit, where
       taking it out could change which inputs the points separate (an input's own variation, after the inputs
       before it, close to the threshold independent applies) or the solve's pivots."""
    held = memo.get(("fit", gkey))
    if held is None or held["n"] != len(group):          # the group grows as projects join it (see distribution)
        rows = [px for _, px, _ in group]
        kept = independent(rows)
        X = [[1] + [px[k] for k in kept] for px in rows]
        ys = [y for _, _, y in group]
        held = memo[("fit", gkey)] = {"n": len(group), "ids": [p for p, _, _ in group], "kept": kept, "X": X,
                                      "ys": ys, "A": _normal(X, ys), "whole": None}
    kept, X, ys = held["kept"], held["X"], held["ys"]
    at = bisect_left(held["ids"], i)
    left = at if at < len(held["ids"]) and held["ids"][at] == i else None
    centre = lambda b: sum(bk * vk for bk, vk in zip(b, [1] + [x[k] for k in kept]))
    if left is None:                                     # i not among them: the whole group, as fitted_samples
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
    if len(X) <= len(X[0]):
        return None
    return _solve(_normal(X, y))


def _normal(X, y):
    """The normal equations of X b = y, k rows of k + 1: X'X beside X'y."""
    k = len(X[0])
    return [[sum(row[p] * row[q] for row in X) for q in range(k)] + [sum(row[p] * v for row, v in zip(X, y))]
            for p in range(k)]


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
