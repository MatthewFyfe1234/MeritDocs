"""Context: the context c a step's forecast is read in, and how a narrower context draws on a wider one where its
   records are few. dataset.json's "contexts":

   steps    {step: the context it is forecast in once ready}, by name in CONTEXTS
   least    the past projects a context needs, the wider context's forecast below it (in_context_or_wider), 1 where
            none

   The parts of a context are weighed at h / (h + k), h the narrower one's past projects (weighted, mix): k CONTEXT_K
   for an agent's records, or the eligible agents'; a further context at a step is filtered, with the fallback, or
   weighed where the caller gives a k (further). The forecasts are read through business.project's distribution, so
   a test's change to it applies, and who used what at a step through analysis.exposure's executed: the one place
   this folder calls back into the model."""

import importlib
import random
from datetime import datetime

from business.analysis.exposure import executed

CONTEXT_K = 20                                   # a context's records, h projects of them, weighted h / (h + K)
                                                 # against the wider context's

# The contexts a dataset.json may name for a step, each read from a record's time, its step's start (time
# contexts need records dated at the start, business._read_model), taken as when the step became ready: the
# weekday, say, an issue joined a weekly cycle's queue, or the month, for work with seasons
CONTEXTS = {"weekday": lambda time: datetime.fromisoformat(time).strftime("%a"),
            "hour": lambda time: datetime.fromisoformat(time).strftime("%H"),
            "month": lambda time: datetime.fromisoformat(time).strftime("%b")}
_contexts = {}
_labels = {}                                     # each reading's label of a plain time string, read once (a time that
                                                 # is not a plain string is read afresh)


def in_context(name, value):
    """c, as context(record): the records whose time reads value under the named context (see CONTEXTS). The
       same function for the same context, so a memo can keep the records matching it (see forecasting.points); a
       new one where the name has been given a different reading since."""
    read = CONTEXTS[name]
    if (name, value) not in _contexts or _contexts[(name, value)][0] is not read:
        seen = _labels.setdefault(read, {})

        def label(time):
            if type(time) is not str:
                return read(time)
            if time not in seen:
                seen[time] = read(time)
            return seen[time]
        _contexts[(name, value)] = (read, lambda r: r.time is not None and label(r.time) == value)
    return _contexts[(name, value)][1]


def named(context):
    """Whether a context is one of these, the same function every time: of CONTEXTS (in_context), or marked kept
       (context_of)."""
    return getattr(context, "kept", False) or any(context is f for _, f in _contexts.values())


def context_of(memo, name, test, step_context=None):
    """A context as one function per name and step context, kept in the memo so its records are read once:
       test(record) joined with the step's own context c, any time context once it is ready. Where test names the
       projects it can match (its projects, see records_in), so does the context."""
    key = ("context", name, step_context)
    if key not in memo:
        memo[key] = lambda rec, t=test, c=step_context: t(rec) and (c is None or c(rec))
        memo[key].kept = True                            # so the fits in it are kept too (see sampling.kept)
        if getattr(test, "projects", None) is not None:
            memo[key].projects = test.projects
    return memo[key]


def step_records(trace, s, memo):
    """The records at step s by project, {project: [record]} in the trace's order, read once a memo."""
    at = memo.get(("records", s, None))
    if at is None:
        at = memo[("records", s, None)] = {}
        for r in trace:
            if r.step == s:
                at.setdefault(r.project, []).append(r)
    return at


def records_in(trace, s, context, memo):
    """The records at step s matching context, by project, {project: [record]} in the trace's order. A context
       naming the projects it can match, context.projects, is read on theirs alone, from the step's records
       (step_records): a context matching few projects at a step of many records, such as one giver's work for
       others, then costs those few."""
    among = getattr(context, "projects", None)
    if context is None:
        return step_records(trace, s, memo)
    if among is not None:
        every = step_records(trace, s, memo)
        return {p: kept for p in among if p in every and (kept := [r for r in every[p] if context(r)])}
    at = {}
    for r in trace:
        if r.step == s and context(r):
            at.setdefault(r.project, []).append(r)
    return at


def matching(s, context, i, trace, memo, m=None):
    """The number of past projects, other than i, with records at step s matching context (every record where
       None), of metric m where given, read once a memo for each context function."""
    key = ("matching", s, context, m)
    found = memo.get(key)
    if found is None:
        found = memo[key] = {p for p, rs in records_in(trace, s, context, memo).items()
                             if m is None or any(r.metric == m for r in rs)}
    return len(found - {i})


def in_context_or_wider(s, m, i, trace, selections, mu, T, context, least, memo, **options):
    """y_m(s) in context, drawing on the wider context, the empty one, where fewer than least past projects
       have records of m at the step matching it, or where none matches the project's categories: the
       fallback, so a context leaves no project without the forecast the wider one gives, nor forecasts on a
       handful of records."""
    distribution = _distribution()
    if context is not None and least > 1 and matching(s, context, i, trace, memo, m) < least:
        context = None
    samples = distribution(s, m, i, trace, selections, mu, T, context, memo=memo, **options)
    if samples is None and context is not None:
        samples = distribution(s, m, i, trace, selections, mu, T, None, memo=memo, **options)
    return samples


def weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, k=CONTEXT_K, seed="", **options):
    """y_m(s) in a context drawing on a wider one, weighted by what its records tell: the step's forecast from
       the records matching context mixed with everyone, the wider context's samples, at the narrower one's
       share h / (h + k), h its past projects with records at the step; the wider alone where it has none.
       context must be the same function from call to call for the memo to keep its records once (see
       context_of)."""
    if not h:
        return everyone
    narrow = _distribution()(s, m, i, trace, selections, mu, T, context, memo=memo, **options)
    return mix(narrow, everyone, h, k, f"weighted|{seed}|{s}|{m}")


def further(s, m, base, context, i, trace, selections, mu, T, memo, least, k=None, seed="", **options):
    """y_m(s) in a further context at the step, such as one a caller reads from the trace, joined with the step's
       own: weighed against base, the step's forecast without it, at h / (h + k) where k is given (see weighted);
       else the context's own forecast where at least least past projects match it, base where it gives none;
       None below least, the step's forecast then as it was."""
    h = matching(s, context, i, trace, memo, m)
    if k is not None:
        return weighted(s, m, base, context, h, i, trace, selections, mu, T, memo, k, seed, **options)
    if h < least:
        return None
    narrow = _distribution()(s, m, i, trace, selections, mu, T, context, memo=memo, **options)
    return narrow if narrow is not None else base


def mix(narrow, wide, h, k=CONTEXT_K, seed=""):
    """A narrower context's samples drawn on at its share h / (h + k), the wider context's otherwise, sample by
       sample: the weighting of a context's parts by what its records tell, h its past projects. The wider
       alone where the narrower has no forecast or no records."""
    if narrow is None or not h:
        return wide
    w = h / (h + k)
    draw = random.Random(seed).random                    # looked up once: the loop runs once a sample
    return [a if draw() < w else b for a, b in zip(narrow, wide)]


def agent_samples(s, m, a, everyone, i, trace, selections, mu, T, step_context, memo, k=CONTEXT_K, **options):
    """y_m(s) with agent a as context: its own records at the step mixed with everyone's at its share
       h / (h + k), h its past projects there (see weighted). The forecast an implementation reads for a
       named agent: its performance for a criterion, or the trace's ranking of the agents eligible for a
       job."""
    h = len(executed(s, trace, memo).get(a, set()) - {i})
    context = context_of(memo, ("agent", a), lambda rec, a=a: bool(rec.agents and a in rec.agents), step_context)
    return weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, k, f"agent {a}", **options)


def used_samples(s, m, field, g, everyone, i, trace, selections, mu, T, step_context, memo, k=CONTEXT_K, **options):
    """y_m(s) with tool or material g as context (field "tools" or "materials"): the records at the step naming it
       mixed with everyone's at its share h / (h + k), h the past projects that used it there (see weighted), as an
       agent's are (agent_samples). The forecast a tool or material is weighed by among those qualified at a step."""
    h = len(executed(s, trace, memo, field).get(g, set()) - {i})
    context = context_of(memo, (field, g), lambda rec, f=field, g=g: bool(getattr(rec, f) and g in getattr(rec, f)),
                         step_context)
    return weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, k, f"{field} {g}", **options)


def eligible_samples(s, m, everyone, elig, i, trace, selections, mu, T, step_context, memo, **options):
    """y_m(s) with the agents in Elig(j) as context, since one of them will do the work: the step's forecast
       from the records naming an eligible agent, drawing on everyone's where they are few (see weighted);
       everyone's alone where every agent recorded at the step is eligible, the two then the same.
       step_context is the step's own context c, any time context once it is ready, which the
       eligible context joins."""
    named = executed(s, trace, memo)
    if not elig or set(named) <= set(elig):
        return everyone
    h = len(set().union(*(named.get(a, set()) for a in elig)) - {i})
    e = frozenset(elig)
    context = context_of(memo, ("eligible", e), lambda rec, e=e: bool(rec.agents and rec.agents & e), step_context)
    return weighted(s, m, everyone, context, h, i, trace, selections, mu, T, memo, seed="eligible", **options)


def _distribution():
    """business.project's distribution, the model's forecast or a test's change to it (simulation.hooks.forecasting),
       read at the call."""
    return importlib.import_module("business.project").distribution
