"""The ways a test changes the model for the length of a run, without changing business/:

   model(**change)        business.load_model with parts of the model replaced
   forecasting(wrap)      the step forecast (business.project.distribution) replaced by wrap(the forecast)
   credible(own, every, h, k, rng)
                          samples mixed from a group's own forecast and everyone's, own's share h / (h + k) for h of
                          the group's records, by the model's own rule (business.project.mix): the weighting the
                          executor, transfer and pooled tests share

   A hook varies what the model is given, or runs a variant of it across an evaluation; the business rationale
   (fits, contexts, weighting, accumulation, eligibility) is always the model's, in business/."""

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


@contextlib.contextmanager
def descriptor_fallback(descriptor, least=1):
    """Where a categorical descriptor's value has no past match, so the step (or the whole project, for the
       baseline) gets no forecast, forecast it again without that descriptor: the descriptor separates like work
       where its value has a past, and leaves no project without the forecast it would have without it. least:
       the baseline also drops it where fewer than this many past projects match, as a context falls back below 20
       (the steps' forecasts only where none match)."""
    from simulation import evaluation

    def wrap(forecast):
        def tried(s, m, i, trace, selections, mu, T, context=None, **kw):
            samples = forecast(s, m, i, trace, selections, mu, T, context, **kw)
            uses = kw.get("uses")
            if samples is None and uses and descriptor in uses:
                samples = forecast(s, m, i, trace, selections, mu, T, context, **{**kw, "uses": uses - {descriptor}})
            return samples
        return tried

    drop = lambda info: ({k: v for k, v in info[0].items() if k != descriptor}, info[1])
    base = evaluation.baseline

    def baseline(info, others, kinds, *a, **kw):
        few = least > 1 and descriptor in info[0] and evaluation.matches(info, others, kinds) < least
        samples = None if few else base(info, others, kinds, *a, **kw)
        if samples is None and descriptor in info[0]:
            samples = base(drop(info), [(drop(x), y) for x, y in others], kinds, *a, **kw)
        return samples
    evaluation.baseline = baseline
    try:
        with forecasting(wrap):
            yield
    finally:
        evaluation.baseline = base


@contextlib.contextmanager
def seeded(n):
    """Every random draw from seed n rather than 0 (2026-11-28): each step's distribution (its seed) and the
       whole-project baseline (its seed), the only draws a forecast makes, so a run's Monte Carlo spread can be read."""
    from simulation import evaluation
    base = evaluation.baseline

    def wrap(forecast):
        def drawn(s, m, i, trace, selections, mu, T, context=None, **kw):
            return forecast(s, m, i, trace, selections, mu, T, context, **{**kw, "seed": n})
        return drawn

    def reseeded(info, others, kinds, samples=evaluation.SAMPLES, seed=0, *rest, **kw):
        return base(info, others, kinds, samples, n, *rest, **kw)
    evaluation.baseline = reseeded
    try:
        with forecasting(wrap):
            yield
    finally:
        evaluation.baseline = base


@contextlib.contextmanager
def finished_only():
    """Each fold's past cut to the records of the projects finished by then (Fold.closed), as the whole-project
       baseline learns: the model then has no records of projects still running, so a comparison under it is on the
       same information."""
    import dataclasses
    import preparation
    original = preparation.folds

    def folds(M, given):
        return [dataclasses.replace(f, past=[r for r in f.past if r.project in f.closed]) for f in original(M, given)]
    preparation.folds = folds
    try:
        yield
    finally:
        preparation.folds = original


def credible(own, every, h, k, rng):
    """own and every mixed at own's share h / (h + k), every alone where own is empty or h is 0: the model's own
       weighting of a context's parts (business.project.mix; 2026-12-07, before, a rule kept here), rng giving
       the draw's seed."""
    from business.project import mix
    return mix(own or None, every, h, k, rng.random())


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
