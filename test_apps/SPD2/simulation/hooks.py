"""The ways a test changes the model for the length of a run, without changing business/:

   model(**change)        business.load_model with parts of the model replaced
   leaving_out(metric, change)
                          some descriptors left out of a metric's forecast, the rest read where they were
   forecasting(wrap)      the step forecast (business.project.distribution) replaced by wrap(the forecast)
   backing_off(k)         the rarest categorical descriptors left out of a step's forecast until k like cases match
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
def bearing_as_given(kept):
    """Naming a node's descriptor in uses also reads it at every step, wherever the node sits
       (business.analysis.forecasting.bearing, 2026-12-08), so a test that leaves descriptors out by naming the rest
       would add those to steps their nodes do not serve, where the dataset itself names none (2026-12-17). Here, for
       each (uses a test names, the dataset's own) in kept, the nodes read from elsewhere stay the dataset's own."""
    from business.analysis import forecasting as F
    bearing = F.bearing

    def as_given(s, T, named=None):
        return bearing(s, T, next((own for out, own in kept if named is not None and named == out), named))
    F.bearing = as_given
    try:
        yield
    finally:
        F.bearing = bearing


def reads(M, metric):
    """What the metric's forecast reads: the dataset's own uses, or every descriptor, (node, name), and node id where it
       names none."""
    given = M["uses"].get(metric)
    return set(given) if given is not None else \
        {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors} | set(M["T"].nodes)


@contextlib.contextmanager
def leaving_out(metric, change):
    """model(uses=change) for a test that leaves descriptors out of the metric's forecast, the rest read where they
       were (see bearing_as_given); change: a function of the model giving its uses, or the name of a descriptor, or
       several, to leave out."""
    kept, names = [], () if callable(change) else {change} if isinstance(change, str) else set(change)

    def uses(M):
        out = change(M) if callable(change) else {**M["uses"], metric: {
            k for k in reads(M, metric) if not (isinstance(k, tuple) and k[1] in names)}}
        kept[:] = [(out[metric], M["uses"].get(metric))]
        return out
    with bearing_as_given(kept), model(uses=uses):
        yield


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
       (the steps' forecasts only where none match). Several descriptors (2026-12-18) are dropped one after another,
       in the order given, until a forecast is had: one call more for each, where nesting them doubled the calls."""
    from simulation import evaluation
    names = (descriptor,) if isinstance(descriptor, str) else tuple(descriptor)

    def wrap(forecast):
        def tried(s, m, i, trace, selections, mu, T, context=None, **kw):
            samples = forecast(s, m, i, trace, selections, mu, T, context, **kw)
            uses = kw.get("uses")
            for d in names:
                if samples is not None or not uses:
                    break
                if d in uses:
                    uses = uses - {d}
                    samples = forecast(s, m, i, trace, selections, mu, T, context, **{**kw, "uses": uses})
            return samples
        return tried

    base = evaluation.baseline

    def baseline(info, others, kinds, *a, **kw):
        few = least > 1 and set(names) & set(info[0]) and evaluation.matches(info, others, kinds) < least
        samples = None if few else base(info, others, kinds, *a, **kw)
        for d in names:
            if samples is not None:
                break
            if d in info[0]:
                drop = lambda x, d=d: ({k: v for k, v in x[0].items() if k != d}, x[1])
                info, others = drop(info), [(drop(x), y) for x, y in others]
                samples = base(info, others, kinds, *a, **kw)
        return samples
    evaluation.baseline = baseline
    try:
        with forecasting(wrap):
            yield
    finally:
        evaluation.baseline = base


def backed_off(k):
    """A wrap for forecasting (2026-12-23, a review): where a step's forecast has fewer than k like cases, the
       categorical descriptor whose value in the project the fewest of the step's past projects share is left out,
       one at a time, until k match or none is left; the numbers then scale the cases that remain. Each
       descriptor's values at the step are tallied once for each trace and step."""
    from business.analysis import forecasting as F
    from simulation import fit_trials
    tallies = {}

    def tally(trace, s, m, selections, mu, T, uses):
        key = (id(trace), s, m)
        held = tallies.get(key)
        if held is None or held[0] is not trace:
            out = {}
            for p in {r.project for r in trace if r.step == s and r.metric == m}:
                also = F.bearing(s, T, uses) - {x.node for x in F.served(s, selections[p], mu)}
                for d, v in F.descriptor_values(s, p, selections, mu, also).items():
                    out[(d, tuple(sorted(map(str, v))))] = out.get((d, tuple(sorted(map(str, v)))), 0) + 1
            held = tallies[key] = (trace, out)
        return held[1]

    def wrap(forecast):
        def tried(s, m, i, trace, selections, mu, T, context=None, **kw):
            uses, first = kw.get("uses"), kw.get("uses")
            while True:
                seen, matching = [], F._matching

                def counted(*a):
                    out = matching(*a)
                    seen.append(sum(1 for t in out[0] if t[0] != i))
                    return out
                F._matching = counted
                fit_trials.SEEN = seen                   # a trial's copy of the forecast counts them itself
                try:
                    samples = forecast(s, m, i, trace, selections, mu, T, context, **{**kw, "uses": uses})
                finally:
                    F._matching, fit_trials.SEEN = matching, None
                if (seen[-1] if seen else 0) >= k or not uses:
                    return samples
                kinds = {(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
                also = F.bearing(s, T, uses) - {x.node for x in F.served(s, selections[i], mu)}
                own = F.descriptor_values(s, i, selections, mu, also)
                bound = sorted(d for d in own if d in uses and kinds.get(d) == "categorical")
                if not bound:
                    return samples
                shared = tally(trace, s, m, selections, mu, T, first)
                d = min(bound, key=lambda d: shared.get((d, tuple(sorted(map(str, own[d])))), 0))
                uses = frozenset(uses) - {d}
        return tried
    return wrap


@contextlib.contextmanager
def backing_off(k):
    """Every step forecast through backed_off(k)."""
    with forecasting(backed_off(k)):
        yield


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
