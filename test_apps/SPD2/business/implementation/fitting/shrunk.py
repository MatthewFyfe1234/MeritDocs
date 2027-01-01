"""The change fitted, each weight shrunk (2026-12-29, a trial; data/llm/llm-training/SNN.md 62): where a product carries
   the metric into the step (as pooled.carried reads it), its value enters at a weight of 1 and the change from it is
   fitted over every past point at the step that carries it, not the like cases alone: a weighted sum of the other
   numerical inputs, the nodes counted and each categorical value (1 where the point holds it, else 0), each
   standardised over the points, with a ridge penalty pulling every weight towards zero, a weight the points say
   little about the most. The penalty is chosen by FOLDS-fold cross-validation over those past points alone, from
   PENALTIES, the least median absolute error. The spread is the residuals of that fit, resampled. Where nothing
   carried is read, or fewer than LEAST points carry it, least squares over the like cases, as the model's.

   OPTIONS, dataset.json's "fitting" "shrunk": none."""

import numpy as np

from business.implementation.fitting import least_squares
from business.implementation.fitting.pooled import carried

OPTIONS = ()
PENALTIES = (0.01, 0.1, 1.0, 3.0, 10.0, 30.0, 100.0, 1000.0)
FOLDS, LEAST = 5, 20


def features(key, px, wanted):
    """A point's features by name, {name: value}: its numerical inputs and nodes counted by name, and 1 for each
       categorical value it holds; wanted, the carried input's name, left out."""
    group, numerical, counted = key
    out = {("n", d): v for d, v in zip(numerical, px) if d != wanted and v is not None}
    out.update({("c", x): v for x, v in zip(counted, px[len(numerical):])})
    out.update({("v", d, v): 1.0 for d, values in group for v in values})
    return out


def ridge(X, y, penalty):
    """The weights and intercept of a ridge fit over standardised columns (the intercept not shrunk)."""
    mean, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = (X - mean) / sd
    centre = y.mean()
    w = np.linalg.solve(Z.T @ Z + penalty * np.eye(Z.shape[1]), Z.T @ (y - centre))
    return lambda Xn: centre + ((Xn - mean) / sd) @ w


def chosen(X, y, rng):
    """The penalty with the least median absolute error over FOLDS folds of the points."""
    order = rng.permutation(len(y))
    parts = np.array_split(order, FOLDS)
    best = None
    for penalty in PENALTIES:
        errors = []
        for k in range(FOLDS):
            held = parts[k]
            kept = np.concatenate([parts[j] for j in range(FOLDS) if j != k])
            errors.extend(np.abs(ridge(X[kept], y[kept], penalty)(X[held]) - y[held]))
        score = float(np.median(errors))
        if best is None or score < best[0]:
            best = (score, penalty)
    return best[1]


def fitted_samples(rows, x, rng, samples, options=None, asked=None):
    """A numerical metric's samples: the carried value plus the fitted change, its residuals resampled; least
       squares over the like cases, rows, where nothing carried is read or too few points carry it."""
    at = carried(asked.inputs, asked.m) if asked is not None and asked.m is not None and asked.key else []
    at = [a for a in at if a < len(x) and x[a] is not None]
    if not at or asked.everyone is None:
        return least_squares.fitted_samples(rows, x, rng, samples, None, asked)
    a = at[-1]
    name = asked.inputs[a]
    points = []
    for key, px, y in asked.everyone(whole=True):
        if name in key[1] and px[key[1].index(name)] is not None:
            points.append((features(key, px, name), y - px[key[1].index(name)]))
    if len(points) < LEAST:
        return least_squares.fitted_samples(rows, x, rng, samples, None, asked)
    mine = features(asked.key, x, name)
    columns = sorted({f for fs, _ in points for f in fs} | set(mine), key=str)
    X = np.array([[fs.get(c, 0.0) for c in columns] for fs, _ in points], dtype=float)
    y = np.array([d for _, d in points], dtype=float)
    draw = np.random.default_rng(rng.randrange(2 ** 32))
    fit = ridge(X, y, chosen(X, y, draw))
    residuals = y - fit(X)
    change = float(fit(np.array([[mine.get(c, 0.0) for c in columns]], dtype=float))[0])
    return [x[a] + change + float(rng.choice(residuals)) for _ in range(samples)]


def group_samples(*_, **__):
    """No group fit is kept: each forecast fits afresh over every past point (see fitted_samples)."""
    return None


def coefficients(rows, ys, options=None):
    """None: no weights read by forecasting.effects."""
    return None
