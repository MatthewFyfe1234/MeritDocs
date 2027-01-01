"""The change pooled (2026-12-29, a review; data/llm/llm-training/SNN.md 60): where a product carries the metric into the
   step (an input of the metric's own name, a base's score, or a metric drawn on, P(s)), its value enters at a weight of
   1 and only the change from it is forecast. The like cases' change is shrunk towards the wider group's, every past
   point at the step carrying it, and that towards none, each at n / (n + K), n its points, the contexts' rule
   (business.implementation.contexts.mix). So a like group with few points falls back to the copy and one whose points
   show a steady move keeps it. The spread is the changes' about their mean, drawn from the like cases at their share,
   from the wider group at its, else none. Where nothing carried is read, least squares.

   OPTIONS, dataset.json's "fitting" "pooled":

   k         K (the contexts' CONTEXT_K where not set)
   towards   "zero", the wider group's change shrunk towards none (the default); or "fit" (2026-12-29, a trial;
             data/llm/llm-training/SNN.md 61), the like cases' change shrunk towards least squares' forecast change
             from the carried value, and its spread drawn from least squares' samples where not from the like cases'"""

import statistics as st

from business.implementation.contexts import CONTEXT_K
from business.implementation.fitting import least_squares

OPTIONS = ("k", "towards")


def carried(names, m):
    """The positions of the inputs carrying metric m: a descriptor named m, or a metric m drawn on."""
    def named(d):
        name = d[1] if isinstance(d, tuple) and len(d) == 2 else d
        return name == m if isinstance(name, str) else getattr(name, "metric", None) == m
    return [k for k, d in enumerate(names) if named(d)]


def shrunk(changes, towards, k):
    """The changes' mean shrunk towards towards at n / (n + k); towards where there are none."""
    n = len(changes)
    return (sum(changes) + k * towards) / (n + k) if n else towards


def fitted_samples(rows, x, rng, samples, options=None, asked=None):
    """A numerical metric's samples from the matching points, rows (project, inputs, value): the carried value plus the
       pooled change, its spread drawn as the module says; least squares where no input carries the metric."""
    k = (options or {}).get("k", CONTEXT_K)
    at = carried(asked.inputs, asked.m) if asked is not None and asked.m is not None else []
    at = [a for a in at if a < len(x) and x[a] is not None]
    if not at:
        return least_squares.fitted_samples(rows, x, rng, samples, None, asked)
    a, name = at[-1], asked.inputs[at[-1]]               # the latest carried, where several (checkpoints in turn)
    own = [y - px[a] for _, px, y in rows if px[a] is not None]
    if (options or {}).get("towards", "zero") == "fit":
        fitted = least_squares.fitted_samples(rows, x, rng, samples, None, asked)
        middle = st.median(fitted)
        centre = shrunk(own, middle - x[a], k)
        own_mean = st.fmean(own) if own else 0.0
        w_own = len(own) / (len(own) + k)
        return [x[a] + centre + (rng.choice(own) - own_mean if own and rng.random() < w_own else f - middle)
                for f in fitted]
    wide = []
    for names, px, y in (asked.everyone() if asked.everyone else []):
        if name in names and px[names.index(name)] is not None:
            wide.append(y - px[names.index(name)])
    centre = shrunk(own, shrunk(wide, 0.0, k), k)
    own_mean = st.fmean(own) if own else 0.0
    wide_mean = st.fmean(wide) if wide else 0.0
    w_own, w_wide = len(own) / (len(own) + k), len(wide) / (len(wide) + k)

    def spread():
        u = rng.random()
        if own and u < w_own:
            return rng.choice(own) - own_mean
        if wide and u < w_own + (1 - w_own) * w_wide:
            return rng.choice(wide) - wide_mean
        return 0.0
    return [x[a] + centre + spread() for _ in range(samples)]


def group_samples(*_, **__):
    """No group fit is kept: each forecast pools afresh (see fitted_samples)."""
    return None


def coefficients(rows, ys, options=None):
    """None: no linear weights to read (forecasting.effects)."""
    return None
