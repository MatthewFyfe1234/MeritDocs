"""The fit on the logarithms (2026-11-29, a trial; testing.forecasting.log_fit_trial): log y against the log of each
   input, so the metric scales in proportion, its spread with its size, and no sample falls below zero. Where a value
   or an input is not above zero, least squares, with the options set under "log" (see least_squares.OPTIONS)."""

import math

from business.implementation.fitting import least_squares
from business.implementation.fitting.least_squares import independent


def fitted_samples(rows, x, rng, samples, options=None, asked=None):
    """A numerical metric's samples from the matching points, rows (project, inputs, value): the fit on the logarithms
       at x with its residuals resampled, or the matching values resampled where the points cannot fix it."""
    matching = [(px, y) for _, px, y in rows]
    if not (all(y > 0 for _, y in matching) and all(v > 0 for px, _ in matching for v in px) and all(v > 0 for v in x)):
        return least_squares.fitted_samples(rows, x, rng, samples, options, asked)
    kept = independent([px for px, _ in matching])
    pick = lambda v: [1] + [math.log(v[k]) for k in kept]
    b = least_squares.least_squares([pick(px) for px, _ in matching], [math.log(y) for _, y in matching])
    if b is None:
        ys = [y for _, y in matching]
        return [rng.choice(ys) for _ in range(samples)]
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [math.log(y) - fitted(px) for px, y in matching]
    centre = fitted(x)
    return [math.exp(centre + rng.choice(residuals)) for _ in range(samples)]


def group_samples(*_, **__):
    """No group fit is kept: each forecast fits afresh (see fitted_samples)."""
    return None


def coefficients(rows, ys, options=None):
    """None: the weights are on the logarithms, not read as a forecast's linear weights (forecasting.effects)."""
    return None
