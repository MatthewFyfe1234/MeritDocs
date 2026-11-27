"""The ways a test changes the model for the length of a run, without changing business/:

   model(**change)        business.load_model with parts of the model replaced
   forecasting(wrap)      the step forecast (business.project.distribution) replaced by wrap(the forecast)
   credible(own, every, h, k, rng)
                          samples mixed from a group's own forecast and everyone's, own's share h / (h + k) for h of
                          the group's records: the credibility weight the executor, transfer and pooled tests share"""

import contextlib
import importlib

import business


@contextlib.contextmanager
def model(**change):
    """business.load_model with each of change's keys replaced, a value or a function of the model's."""
    load = business.load_model

    def changed(d):
        M = load(d)
        return {**M, **{k: v(M) if callable(v) else v for k, v in change.items()}}

    business.load_model = changed
    try:
        yield
    finally:
        business.load_model = load


@contextlib.contextmanager
def forecasting(wrap):
    """Every step forecast made through wrap(forecast), forecast the one in place before: wrappers nest."""
    project = importlib.import_module("business.project")     # business.project is also a function's name
    forecast = project.distribution
    project.distribution = wrap(forecast)
    try:
        yield
    finally:
        project.distribution = forecast


def mixed(own, every, w, rng):
    """Samples drawn from own with probability w, else from every."""
    return [rng.choice(own) if rng.random() < w else rng.choice(every) for _ in range(len(every))]


def credible(own, every, h, k, rng):
    """own and every mixed at own's share h / (h + k); every alone where own is empty or h is 0."""
    return mixed(own, every, h / (h + k), rng) if own and h else every


def pooled(labels, metric, k=20, alone=False, seed=0, least=1):
    """A wrap for forecasting: each step's forecast of metric from everyone's records mixed with those of its group
       (labels, {(project, step): group}, an agent say), the group's share h / (h + k) for h of the group's other
       projects at the step, only where h is least or more (everyone's alone below it); with alone, the group's
       records only wherever it has any."""
    rng, counts, kept = __import__("random").Random(seed), {}, []

    def wrap(forecast):
        def mixing(s, m, i, trace, selections, mu, T, context=None, **kw):
            every = forecast(s, m, i, trace, selections, mu, T, context, **kw)
            g = labels.get((i, s))
            if every is None or m != metric or g in (None, "?"):
                return every
            if id(trace) not in counts:
                kept.append(trace)                       # held, so its id is not reused
                c = {}
                for r in trace:
                    if r.metric == metric and (r.project, r.step) in labels:
                        c.setdefault((labels[(r.project, r.step)], r.step), set()).add(r.project)
                counts[id(trace)] = c
            h = len(counts[id(trace)].get((g, s), set()) - {i})
            if h < max(least, 1):
                return every
            own = forecast(s, m, i, trace, selections, mu, T, lambda r: labels.get((r.project, r.step)) == g, **kw)
            return (own or every) if alone else credible(own, every, h, k, rng)
        return mixing
    return wrap
