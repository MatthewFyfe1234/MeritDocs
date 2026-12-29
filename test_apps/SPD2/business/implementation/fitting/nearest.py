"""The nearest like cases (2026-12-29, a review): of the matching points, the K whose inputs lie nearest the project's,
   each input in units of its spread over the points, their values resampled; so the centre and the spread both come
   from like cases with a similar incoming value (a base's score, a checkpoint's), not a line through every point.
   Where the project has no numerical input, the matching values resampled, as least squares does with too few points.

   OPTIONS, dataset.json's "fitting" "nearest":

   k         the like cases drawn on, K (20 where not set)"""

import statistics as st

K = 20
OPTIONS = ("k",)


def fitted_samples(rows, x, rng, samples, options=None, asked=None):
    """A numerical metric's samples from the matching points, rows (project, inputs, value): the values of the k
       points nearest x resampled, ties by project."""
    k = (options or {}).get("k", K)
    near = rows
    if x and len(rows) > k:
        spread = [st.pstdev(c) or 1.0 for c in zip(*(px for _, px, _ in rows))]
        far = lambda px: sum(((a - b) / s) ** 2 for a, b, s in zip(px, x, spread))
        near = sorted(rows, key=lambda r: (far(r[1]), r[0]))[:k]
    ys = [y for _, _, y in near]
    return [rng.choice(ys) for _ in range(samples)]


def group_samples(*_, **__):
    """No group fit is kept: each forecast finds its own nearest (see fitted_samples)."""
    return None


def coefficients(rows, ys, options=None):
    """None: no weights, so none read as a forecast's linear weights (forecasting.effects)."""
    return None
