"""Contexts beyond the calendar, each read from the trace at the moment a step becomes ready, and recency.

   load       how many other projects were open at the same step then (started and not yet finished), in thirds
              of the step's own range: low, mid, high
   agentday   how many steps the same agent had begun earlier that day, in thirds
   elapsed    the time since the project's first record, in thirds of the step's range
   holiday    within a public holiday period or not, by region (us, cn)
   recency    not a context: each step forecast from the past records of the last N days before the project
              began, the whole past where fewer than 20 projects fall in that window

A context's value at a record is looked up by the record's project and step, so every record's time is replaced
by a Stamp, a time that carries them. Every context runs with prospecting's fallback: a step is forecast in its
context only where 20 past projects share the value, so no project goes without a forecast. Domain-specific
contexts are built in the dataset's folder and passed in as further labels."""

import bisect
import contextlib
from collections import defaultdict
from dataclasses import replace
from datetime import date, datetime, timedelta

import business
from business.analysis import forecasting
from simulation import hooks
from simulation.prospecting import common, evaluate, fallback, model


class Stamp(str):
    """A record's time that carries its project, step and agents."""
    def __new__(cls, time, project, step, agents):
        s = super().__new__(cls, time)
        s.project, s.step, s.agents = project, step, agents
        return s


def stamped(M):
    return [replace(r, time=Stamp(r.time, r.project, r.step, r.agents)) if r.time else r for r in M["trace"]]


def first_records(M, metric):
    """{(project, step): the step's first dated record of the metric}: where a context is read, the step ready."""
    first = {}
    for r in sorted((r for r in M["trace"] if r.metric == metric and r.time), key=lambda r: str(r.time)):
        first.setdefault((r.project, r.step), r)
    return first


def labels(M, metric, kind):
    """{(project, step): value} of a context read from each step's first record: "hour" (00-23), "weekday" (Mon-Sun),
       "month" (01-12), "year", "week" (of the year, 01-53), "agent" (the first named, "?" where none) or "tool" ("none" where none). The time read is
       when the step began (preparation.began), whether the importer dates a record at its step's start or end."""
    import preparation
    start = lambda r: preparation.began(M, r.project, r.step) or str(r.time)
    read = {"hour": lambda r: start(r)[11:13],
            "weekday": lambda r: datetime.fromisoformat(start(r)[:19]).strftime("%a"),
            "month": lambda r: start(r)[5:7],
            "year": lambda r: start(r)[:4],
            "week": lambda r: f"{datetime.fromisoformat(start(r)[:19]).isocalendar()[1]:02d}",
            "agent": lambda r: min(r.agents) if r.agents else "?",
            "tool": lambda r: min(r.tools) if r.tools else "none"}[kind]
    return {k: read(r) for k, r in first_records(M, metric).items()}


def thirds(raw):
    """{(project, step): value} as low, mid or high within each step's own values."""
    by_step = defaultdict(list)
    for (p, s), v in raw.items():
        by_step[s].append(v)
    cuts = {}
    for s, vs in by_step.items():
        vs.sort()
        cuts[s] = (vs[len(vs) // 3], vs[2 * len(vs) // 3])

    def label(v, low, high):
        if low == high:                                  # a value most share, as 0: it against the rest
            return "low" if v <= low else "high"
        return "low" if v < low else "mid" if v < high else "high"
    return {(p, s): label(v, *cuts[s]) for (p, s), v in raw.items()}


def spans(M, metric, unit):
    """{(project, step): (start, end)} of the steps with records of the time metric: as the importer dates its
       records (preparation.step_times), a record dated at its step's end read back to its start; where the dataset
       declares no calendar unit, the step's first record's time plus the metric's summed value in unit."""
    import preparation
    if (M.get("records") or {}).get("hours per unit"):
        steps = {(r.project, r.step) for r in M["trace"] if r.metric == metric and r.time}
        times = preparation.step_times(M)
        return {k: times[k] for k in steps if k in times}
    per = {}
    for r in M["trace"]:
        if r.metric == metric and r.time and isinstance(r.value, (int, float)) and r.value >= 0:
            t, v = per.get((r.project, r.step), (r.time, 0.0))
            per[(r.project, r.step)] = (min(t, r.time), v + r.value)
    out = {}
    for k, (t, v) in per.items():
        a = datetime.fromisoformat(str(t)[:19])
        out[k] = (a, a + timedelta(**{unit: v}))
    return out


def load(M, metric, unit):
    by_step = defaultdict(list)
    for (p, s), (a, b) in spans(M, metric, unit).items():
        by_step[s].append((p, a, b))
    raw = {}
    for s, rows in by_step.items():
        starts, ends = sorted(a for _, a, _ in rows), sorted(b for *_, b in rows)
        for p, a, b in rows:
            raw[(p, s)] = bisect.bisect_right(starts, a) - bisect.bisect_right(ends, a) - 1
    return thirds(raw)


def agentday(M, metric, unit):
    import preparation
    first = {}
    for r in M["trace"]:
        if r.time and r.agents:
            k = (r.project, r.step)
            t = preparation.began(M, r.project, r.step) or str(r.time)     # when the step began
            if k not in first or t < first[k][0]:
                first[k] = (t, min(r.agents))
    days = defaultdict(list)
    for k, (t, a) in first.items():
        days[(a, t[:10])].append((t, k))
    raw = {}
    for rows in days.values():
        for n, (t, k) in enumerate(sorted(rows)):
            raw[k] = n
    return thirds(raw)


def elapsed(M, metric, unit):
    """The time from the project's first step's start to this step's start (not its end, where the importer dates
       a record at its step's end)."""
    import preparation
    began = {}
    for (p, _), (a, _) in preparation.step_times(M).items():
        began[p] = min(began.get(p, a), a)
    raw = {}
    for (p, s), (a, b) in spans(M, metric, unit).items():
        raw[(p, s)] = (a - began[p]).total_seconds()
    return thirds(raw)


def us_holiday(d):
    """Around the US federal holidays courts and offices close for: the year's end, Thanksgiving, Independence Day,
       Memorial Day and Labor Day."""
    nth = lambda year, month, weekday, n: date(year, month, 1) + timedelta(
        days=(weekday - date(year, month, 1).weekday()) % 7 + 7 * (n - 1))
    last_monday_may = max(date(d.year, 5, k) for k in range(25, 32) if date(d.year, 5, k).weekday() == 0)
    thanksgiving = nth(d.year, 11, 3, 4)
    return ((d.month == 12 and d.day >= 20) or (d.month == 1 and d.day <= 3)
            or thanksgiving <= d <= thanksgiving + timedelta(days=3)
            or (d.month == 7 and 3 <= d.day <= 5)
            or abs((d - last_monday_may).days) <= 1 or abs((d - nth(d.year, 9, 0, 1)).days) <= 1)


CN_2022 = [(date(2022, 4, 30), date(2022, 5, 4)), (date(2022, 6, 3), date(2022, 6, 5)),
           (date(2022, 9, 10), date(2022, 9, 12)), (date(2022, 10, 1), date(2022, 10, 7))]


def holiday(region):
    def build(M, metric, unit):
        test = us_holiday if region == "us" else lambda d: any(a <= d <= b for a, b in CN_2022)
        return {k: "holiday" if test(a.date()) else "no" for k, (a, b) in spans(M, metric, unit).items()}
    return build


BUILDERS = {"load": load, "agentday": agentday, "elapsed": elapsed, "holiday-us": holiday("us"),
            "holiday-cn": holiday("cn")}


def recent(dataset_id, days, least=20, placebo=None):
    """Each step forecast from the past records of the days before its project began, the whole past where
       fewer than least projects fall in the window: a record in the window where its step ended in it, as a value
       is known only once its step has ended (preparation.step_times). With placebo, a seed, as many past projects
       drawn at random from all those ended before the project began, so the past is thinned alike and only its
       recency goes."""
    import random
    import preparation
    M0 = business.load_model(dataset_id)
    began, times = {}, preparation.step_times(M0)
    for (p, _), (a, _) in times.items():
        began[p] = min(began.get(p, a.isoformat()), a.isoformat())
    end_of = lambda r: (times[(r.project, r.step)][1].isoformat() if (r.project, r.step) in times else str(r.time))

    def wrap(forecast):
        index, kept = {}, []

        def windowed(s, m, i, trace, selections, mu, T, context=None, **kw):
            if id(trace) not in index:
                kept.append(trace)
                by = defaultdict(list)
                for r in trace:
                    if r.time:
                        by[r.step].append(r)
                index[id(trace)] = {}
                for st, rs in by.items():
                    rs = sorted(rs, key=end_of)
                    index[id(trace)][st] = (rs, [end_of(r) for r in rs])
            rs, times = index[id(trace)].get(s, ([], []))
            if i in began:
                end = began[i][:19]
                start = (datetime.fromisoformat(end) - timedelta(days=days)).isoformat()
                known = bisect.bisect_left(times, end)
                window = rs[bisect.bisect_left(times, start):known]
                inside = {r.project for r in window if r.metric == m}
                if len(inside) >= least:
                    if placebo is not None:
                        every = sorted({r.project for r in rs[:known] if r.metric == m})
                        drawn = set(random.Random(f"{placebo}|{s}|{i}").sample(every, len(inside)))
                        window = [r for r in rs[:known] if r.project in drawn]
                    return forecast(s, m, i, window, selections, mu, T, context, **{**kw, "memo": None})
            return forecast(s, m, i, trace, selections, mu, T, context, **kw)
        return windowed
    return hooks.forecasting(wrap)


@contextlib.contextmanager
def delivered_once():
    """business.delivered remembered by project: a run's contexts and windows change no project's delivered value,
       and working them out is the slow part of an evaluation on a large dataset."""
    delivered, seen = business.delivered, {}
    business.delivered = lambda M, i: seen[i] if i in seen else seen.setdefault(i, delivered(M, i))
    try:
        yield
    finally:
        business.delivered = delivered


def explore(dataset_id, metric, unit, per_fold, none_file, names, days=None, labels=None):
    """Each named context (BUILDERS, or labels: {name: {(project, step): value}} built for the dataset), with the
       fallback, then recency over days if given; every run scored on common projects with the saved none_file."""
    M = business.load_model(dataset_id)
    trace = stamped(M)
    steps = sorted({r.step for r in M["trace"] if r.metric == metric})
    built = {**{n: BUILDERS[n](M, metric, unit) for n in names}, **(labels or {})}
    runs = {"none": none_file}
    with delivered_once(), model(trace=trace):
        for name, values in built.items():
            counts = defaultdict(int)
            for v in values.values():
                counts[v] += 1
            print(f"\n{name}: {dict(counts)}")
            forecasting.CONTEXTS[name] = (lambda vs: lambda t: vs.get(
                (getattr(t, "project", None), getattr(t, "step", None)), "?"))(values)
            with fallback(), model(trace=trace, contexts={s: name for s in steps}):
                evaluate(dataset_id, f"evaluation-{metric}-{name}", metric, per_fold)
            runs[name] = f"evaluation-{metric}-{name}.json"
        if days:
            with recent(dataset_id, days), model(trace=trace, contexts={}):
                evaluate(dataset_id, f"evaluation-{metric}-recent{days}", metric, per_fold, contexts=False)
            runs[f"last {days} days"] = f"evaluation-{metric}-recent{days}.json"
    common(dataset_id, runs)


if __name__ == "__main__":
    # py -m simulation.contexting <dataset> <metric> <none file> <context> [<context> ...]     (2026-12-02) each a
    # builder (BUILDERS) or a label read from the step's first record (labels: hour, weekday, month, year, week, agent,
    # tool), run with the fallback against the saved run with no context (none file, in prospectingclaude/)
    import sys
    dataset, metric, none_file, names = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    M0 = business.load_model(dataset)
    explore(dataset, metric, None, None, none_file, [n for n in names if n in BUILDERS],
            labels={n: labels(M0, metric, n) for n in names if n not in BUILDERS})
