"""Working time against elapsed time (2026-12-08): is a step's own work more predictable than the time it took on the
calendar? Each record of the elapsed metric runs from its start to its end (as the importer dates it,
preparation.step_times); read through a working calendar, it is the working time between them. The model fits and
forecasts either way (business distribution, leave-one-out, everyone's records, the descriptors the metric uses,
simulation.agent_view.readings); only the calendar and the trim are the test's.

   elapsed    the model as it stands, on the elapsed records: the baseline
   working    every record's value its working time; each step's forecast, in working time, carried forward from the
              step's actual start through the calendar to an elapsed end, and scored against the elapsed record
   trimmed    as working, the records over K times their step's median working time left out of the fit and of the
              scoring: a forecast of typical working time, not of when a step finishes; the share trimmed shown, and
              the other arms scored on the same records beside it

The calendars, set per source from when its records run:

   office     Monday to Friday, 09:00 to 17:00, no holidays: the sources timed to the hour (Moodle, the loans; the
              machine shop a check, its hours possibly logged work already; HOT, ETP and MIMIC-IV, much of whose work
              falls at weekends, controls, where the calendar should help less or hurt)
   weekdays   Monday to Friday, the whole day: the sources timed to the day, or round the clock on weekdays (the
              permits, the mines, the courts; the tablets a check)

Left out: LaDe and the machine shop's night shifts keep no office hours; the outbreaks' measures run seven days;
DSLIB's times are working hours already.

The unit is a project step with one record of the metric (a step recorded several times has no single start to carry
a forecast from), at most CAP of them, evenly spaced. Scored on the steps every arm forecast: typical error (median
|actual - forecast| / forecast at r 0.5) and the share over r 0.8 (nominal 0.20), the whole and each step with 30 or
more, with how many steps start outside the calendar. Moodle also: whether the weekday's gain at Testing (a context
with the model's fallback, business.project.in_context_or_wider) remains in working time.

With "starts", the records only (2026-12-08): when each step's work starts, and whether its agents keep the
calendar's hours or hours of their own (Moodle's Testing worse in working time, its integration review better).

   py -m simulation.working_time <dataset>|all [cap=N]     writes data/<dataset>/prospectingclaude/working-time.txt
With "clocks" (2026-12-08): the same calendar moved to the clock each step's work keeps, and each agent's, against the
records' clock (simulation.working_time.clocks).

   py -m simulation.working_time <dataset> starts          writes data/<dataset>/prospectingclaude/working-time-starts.txt
   py -m simulation.working_time <dataset> clocks [cap=N]  writes data/<dataset>/prospectingclaude/working-time-clocks.txt
   py -m simulation.working_time <dataset> clocks past draws=N   the clocks fitted before the median start, the steps
                                                   after it scored, N placebos: working-time-clocks-past-placeboN.txt"""

import dataclasses
import math
import statistics as st
import sys
from datetime import datetime, timedelta

import business
from business.analysis.forecasting import percentile
from business.project import context_of, in_context_or_wider
from simulation import results
from simulation.agent_view import readings
from simulation.progress import Progress
from simulation.scoring import beyond, error

CAP, K, LEAST, EACH, AGENT = 1000, 5, 20, 30, 10
CALENDARS = {"office": (9, 17), "weekdays": (0, 24)}    # the working hours of each weekday, Monday to Friday
RUNS = {"moodle": ("office", "test"), "bpic2012": ("office", "test"), "levy": ("office", "check"),
        "hot": ("office", "control"), "etp": ("office", "control"), "mimic-iv-hospital": ("office", "control"),
        "sf-buildings": ("weekdays", "test"), "msha": ("weekdays", "test"), "scales": ("weekdays", "test"),
        "pharma": ("weekdays", "check")}
EPOCH = datetime(2000, 1, 3)                             # a Monday


class Calendar:
    """Working hours Monday to Friday between open and close: W(t), the working hours from EPOCH to t, and its
       inverse, so the working time between two times and the time a given working time on from a start are read
       in constant time."""

    def __init__(self, name, offset=0):
        self.open, self.close = CALENDARS[name]
        self.day = self.close - self.open
        self.week = 5 * self.day
        self.offset = offset                             # hours the agents' own clock runs ahead of the records'

    def W(self, t):
        h = (t - EPOCH).total_seconds() / 3600 + self.offset
        weeks = math.floor(h / 168)
        rest = h - 168 * weeks
        d, hour = int(rest // 24), rest % 24
        within = 0.0 if d >= 5 else min(max(hour - self.open, 0), self.day)
        return weeks * self.week + min(d, 5) * self.day + within

    def worked(self, a, b):
        return max(self.W(b) - self.W(a), 0.0)

    def on(self, a, w):
        """The time w working hours on from a: the first moment the calendar has counted them."""
        if w <= 0:
            return a
        target = self.W(a) + w
        weeks = math.floor(target / self.week)
        rest = target - weeks * self.week
        d = min(int(rest // self.day), 4)
        hour = self.open + (rest - d * self.day)
        return EPOCH + timedelta(hours=168 * weeks + 24 * d + hour - self.offset)

    def inside(self, t):
        t = t + timedelta(hours=self.offset)
        return t.weekday() < 5 and self.open <= t.hour + t.minute / 60 < self.close


def fitted(name, times):
    """The calendar on the clock that puts the most of times inside it: offset by whole hours, -12 to +11."""
    best = max(range(-12, 12), key=lambda o: (sum(Calendar(name, o).inside(t) for t in times), -abs(o)))
    return Calendar(name, best)


def spans(M, metric):
    """{record index: (start, end)} for each timed record of the elapsed metric with a value, as the importer dates
       it (preparation.step_times reads a step's span the same way)."""
    info = M.get("records") or {}
    per, dated = info.get("hours per unit"), info.get("dated", "start")
    out = {}
    for n, r in enumerate(M["trace"]):
        if r.metric == metric and r.time and isinstance(r.value, (int, float)) and r.value > 0:
            try:
                t = datetime.fromisoformat(str(r.time)[:19])
            except ValueError:
                continue
            span = timedelta(hours=r.value * per)
            out[n] = (t, t + span) if dated == "start" else (t - span, t)
    return out


def run(dataset, cap, say):
    M = business.load_model(dataset)
    info = M.get("records") or {}
    metric, per = info.get("elapsed"), info.get("hours per unit")
    calendar, role = RUNS[dataset]
    cal = Calendar(calendar)
    span = spans(M, metric)
    working = {n: cal.worked(a, b) / per for n, (a, b) in span.items()}
    trace_w = [dataclasses.replace(r, value=working[n]) if n in working else r for n, r in enumerate(M["trace"])]
    by_step = {}
    for n, w in working.items():
        by_step.setdefault(M["trace"][n].step, []).append(w)
    usual = {s: st.median(ws) for s, ws in by_step.items()}
    trimmed = {n for n, w in working.items() if usual[M["trace"][n].step] > 0 and w > K * usual[M["trace"][n].step]}
    trace_t = [r for n, r in enumerate(trace_w) if n not in trimmed]
    # the units: project steps with one record of the metric, timed
    count = {}
    for n, r in enumerate(M["trace"]):
        if r.metric == metric and isinstance(r.value, (int, float)):
            count.setdefault((r.project, r.step), []).append(n)
    units = sorted((k, ns[0]) for k, ns in count.items() if len(ns) == 1 and ns[0] in span
                   and k[0] in M["selections"])
    if len(units) > cap:
        units = [units[j * len(units) // cap] for j in range(cap)]
    keys = [k for k, _ in units]
    at = dict(units)
    outside = sum(not cal.inside(span[n][0]) for _, n in units) / len(units) if units else 0
    say(f"{dataset} {metric} ({role}), the {calendar} calendar {cal.open:02d}:00-{cal.close:02d}:00 Monday to "
        f"Friday: {len(units)} project steps with one record, {outside:.0%} starting outside the calendar; working "
        f"time a median {st.median(working[n] / M['trace'][n].value for _, n in units):.2f} of elapsed; trimmed over "
        f"{K} times the step's median working time: {len(trimmed) / len(working):.1%} of the records")
    M_w, M_t = {**M, "trace": trace_w}, {**M, "trace": trace_t}
    f_e = readings(M, metric, keys, (0.5, 0.8), f"{dataset} elapsed")
    f_w = readings(M_w, metric, keys, (0.5, 0.8), f"{dataset} working")
    f_t = readings(M_t, metric, keys, (0.5, 0.8), f"{dataset} trimmed")

    def back(k, w):
        """A forecast in working time carried forward from the step's actual start to an elapsed value."""
        a = span[at[k]][0]
        return (cal.on(a, w * per) - a).total_seconds() / 3600 / per

    actual = {k: M["trace"][at[k]].value for k in keys}
    arms = {"elapsed": {k: v for k, v in f_e.items()},
            "working": {k: (back(k, v[0]), back(k, v[1])) for k, v in f_w.items()},
            "trimmed": {k: (back(k, v[0]), back(k, v[1])) for k, v in f_t.items()}}

    def score(names, ks):
        cells = []
        for a in names:
            err = st.median(error(actual[k], arms[a][k][0]) for k in ks)
            over = st.mean(beyond(actual[k], arms[a][k][1]) for k in ks)
            cells.append(f"{a} {err:.0%} ({over:.2f})")
        return ", ".join(cells)

    both = [k for k in keys if k in arms["elapsed"] and k in arms["working"]]
    kept = [k for k in both if at[k] not in trimmed and k in arms["trimmed"]]
    say(f"  typical error (share over r 0.8), the steps both forecast (n {len(both)}): "
        f"{score(('elapsed', 'working'), both)}")
    say(f"  the steps not trimmed (n {len(kept)}): {score(('elapsed', 'working', 'trimmed'), kept)}")
    for s in sorted({k[1] for k in both}):
        ks = [k for k in both if k[1] == s]
        if len(ks) >= EACH:
            ks_kept = [k for k in kept if k[1] == s]
            say(f"    step {s} (n {len(ks)}): {score(('elapsed', 'working'), ks)}"
                + (f"; not trimmed (n {len(ks_kept)}): {score(('elapsed', 'working', 'trimmed'), ks_kept)}"
                   if len(ks_kept) >= EACH else ""))
    if dataset == "moodle":
        weekday(M, M_w, metric, [k for k in both if k[1] == "test"], span, at, back, actual, say)


def weekday(M, M_w, metric, keys, span, at, back, actual, say):
    """Moodle's Testing with the weekday of its start as a context, the fallback below LEAST past projects, in
       elapsed and in working time."""
    day = lambda rec: datetime.fromisoformat(str(rec.time)[:19]).strftime("%a") if rec.time else None
    out = {}
    for name, model in (("elapsed", M), ("working", M_w)):
        memo, found = {}, {}
        bar = Progress(f"moodle testing by weekday, {name}", len(keys))
        for k in keys:
            bar.step()
            d = span[at[k]][0].strftime("%a")
            context = context_of(memo, ("weekday", d), lambda rec, d=d: day(rec) == d)
            f = in_context_or_wider(k[1], metric, k[0], model["trace"], model["selections"], model["mu"],
                                    model["T"], context, LEAST, memo, uses=model["uses"].get(metric))
            if f:
                m5, m8 = percentile(f, 0.5), percentile(f, 0.8)
                found[k] = (m5, m8) if name == "elapsed" else (back(k, m5), back(k, m8))
        out[name] = found
    ks = [k for k in keys if all(k in f for f in out.values())]
    cells = []
    for name, found in out.items():
        err = st.median(error(actual[k], found[k][0]) for k in ks)
        over = st.mean(beyond(actual[k], found[k][1]) for k in ks)
        cells.append(f"{name} with the weekday {err:.0%} ({over:.2f})")
    say(f"  Testing with the weekday as context (n {len(ks)}): " + ", ".join(cells))


def starts(dataset, say):
    """When each step's work starts, read from the records only (2026-12-08): whether one calendar fits a step's
       agents, or they keep hours of their own (other time zones, say). For each step, the share of its records
       starting inside the calendar, the starts by three-hour block, and for each agent with AGENT or more starts
       there, the share of theirs inside the calendar, quartiles across agents."""
    M = business.load_model(dataset)
    metric = (M.get("records") or {}).get("elapsed")
    calendar, _ = RUNS[dataset]
    cal = Calendar(calendar)
    span = spans(M, metric)
    by_step = {}
    for n, (a, _) in span.items():
        r = M["trace"][n]
        by_step.setdefault(r.step, []).append((a, min(r.agents) if r.agents and len(r.agents) == 1 else None))
    say(f"{dataset} {metric}, when the work starts, the {calendar} calendar {cal.open:02d}:00-{cal.close:02d}:00 "
        f"Monday to Friday: the share starting inside it, starts by three-hour block (weekdays | weekends), and "
        f"agents with {AGENT}+ starts at the step, the share of theirs inside, quartiles across agents")
    for s, found in sorted(by_step.items()):
        inside = st.mean(cal.inside(a) for a, _ in found)
        blocks = lambda weekend: " ".join(
            f"{sum(1 for a, _ in found if (a.weekday() >= 5) == weekend and a.hour // 3 == b) / len(found):.0%}"
            for b in range(8))
        mine = {}
        for a, who in found:
            if who is not None:
                mine.setdefault(who, []).append(cal.inside(a))
        shares = sorted(st.mean(v) for v in mine.values() if len(v) >= AGENT)
        q = (f"{len(shares)} agents, {shares[len(shares) // 4]:.0%} / {shares[len(shares) // 2]:.0%} / "
             f"{shares[3 * len(shares) // 4]:.0%}, {sum(x < 0.5 for x in shares)} with under half inside"
             if len(shares) >= 4 else f"{len(shares)} agents, too few")
        say(f"  step {s} (n {len(found)}): inside {inside:.0%}; by block from 00:00 {blocks(False)} | "
            f"{blocks(True)}; {q}")


def clocks(dataset, cap, say, past=False, draws=0):
    """The calendar moved to the clock the work keeps (2026-12-08): the source's calendar, the same hours, offset by
       whole hours to put the most starts inside it, fitted for each step on its records' starts, and for each agent
       on their starts at the step (AGENT or more, else the step's). Each record's working time read on its own
       calendar, the forecast carried back on the unit's; scored as run, beside elapsed and the records' own clock.
       The offsets are fitted on every record, the unit's own among thousands at a step, at least AGENT for an
       agent: a description of the clocks, not a forecast of them.

       With past, the offsets fitted on the records begun before the median start alone, and only the steps begun
       after it scored, so a clock is never fitted on the record it is scored on; with draws, as many placebos, each
       agent given the clock of another agent at the step at random (the step's agents' offsets shuffled among
       them): an agent's own clock gains only where it beats its placebos."""
    import random
    M = business.load_model(dataset)
    info = M.get("records") or {}
    metric, per = info.get("elapsed"), info.get("hours per unit")
    name, _ = RUNS[dataset]
    span = spans(M, metric)
    plain = Calendar(name)
    who = lambda n: min(M["trace"][n].agents) if M["trace"][n].agents and len(M["trace"][n].agents) == 1 else None
    cut = sorted(a for a, _ in span.values())[len(span) // 2] if past else None
    at_step, at_agent = {}, {}
    for n, (a, _) in span.items():
        if cut is not None and a >= cut:
            continue                                     # fitted on the records before the cut alone
        s = M["trace"][n].step
        at_step.setdefault(s, []).append(a)
        if who(n) is not None:
            at_agent.setdefault((s, who(n)), []).append(a)
    step_cal = {s: fitted(name, ts) for s, ts in at_step.items()}
    agent_cal = {k: fitted(name, ts) for k, ts in at_agent.items() if len(ts) >= AGENT}
    say(f"{dataset} {metric}, the {name} calendar on the clock the work keeps: each step's offset (starts inside, "
        f"the records' clock against the step's), and its agents' offsets (agents with {AGENT}+ starts, quartiles)"
        + (f"; fitted on the records begun before {cut:%Y-%m-%d}, the steps begun after it scored" if past else "")
        + (f"; {draws} placebos, the agents' clocks shuffled among each step's agents" if draws else ""))
    for s, c in sorted(step_cal.items()):
        offs = sorted(agent_cal[k].offset for k in agent_cal if k[0] == s)
        q = f"{len(offs)} agents, {offs[len(offs) // 4]:+d} / {offs[len(offs) // 2]:+d} / {offs[3 * len(offs) // 4]:+d}" \
            if len(offs) >= 4 else f"{len(offs)} agents"
        say(f"  step {s}: {c.offset:+d} hours ({st.mean(plain.inside(t) for t in at_step[s]):.0%} against "
            f"{st.mean(c.inside(t) for t in at_step[s]):.0%}); {q}")
    step_of = lambda n: step_cal.get(M["trace"][n].step, plain)
    ways = {"records' clock": lambda n: plain, "step's clock": step_of,
            "agent's clock": lambda n: agent_cal.get((M["trace"][n].step, who(n)), step_of(n))}
    rng = random.Random(0)
    for d in range(draws):                               # each agent another agent's clock at the step, at random
        swapped = {}
        for s in {k[0] for k in agent_cal}:
            ks = sorted(k for k in agent_cal if k[0] == s)
            cs = [agent_cal[k] for k in ks]
            rng.shuffle(cs)
            swapped.update(zip(ks, cs))
        ways[f"placebo {d + 1}"] = lambda n, w=swapped: w.get((M["trace"][n].step, who(n)), step_of(n))
    count = {}
    for n, r in enumerate(M["trace"]):
        if r.metric == metric and isinstance(r.value, (int, float)):
            count.setdefault((r.project, r.step), []).append(n)
    units = sorted((k, ns[0]) for k, ns in count.items() if len(ns) == 1 and ns[0] in span
                   and k[0] in M["selections"] and (cut is None or span[ns[0]][0] >= cut))
    if len(units) > cap:
        units = [units[j * len(units) // cap] for j in range(cap)]
    keys, at = [k for k, _ in units], dict(units)
    actual = {k: M["trace"][at[k]].value for k in keys}
    arms = {"elapsed": readings(M, metric, keys, (0.5, 0.8), f"{dataset} elapsed")}
    for label, cal_of in ways.items():
        trace = [dataclasses.replace(r, value=cal_of(n).worked(*span[n]) / per) if n in span else r
                 for n, r in enumerate(M["trace"])]
        f = readings({**M, "trace": trace}, metric, keys, (0.5, 0.8), f"{dataset} {label}")

        def back(k, w, c=cal_of):
            a = span[at[k]][0]
            return (c(at[k]).on(a, w * per) - a).total_seconds() / 3600 / per
        arms[label] = {k: (back(k, v[0]), back(k, v[1])) for k, v in f.items()}

    def score(ks):
        cells = []
        for a, f in arms.items():
            err = st.median(error(actual[k], f[k][0]) for k in ks)
            over = st.mean(beyond(actual[k], f[k][1]) for k in ks)
            cells.append(f"{a} {err:.0%} ({over:.2f})")
        return ", ".join(cells)

    every = [k for k in keys if all(k in f for f in arms.values())]
    say(f"  typical error (share over r 0.8), the steps every arm forecast (n {len(every)}): {score(every)}")
    for s in sorted({k[1] for k in every}):
        ks = [k for k in every if k[1] == s]
        if len(ks) >= EACH:
            say(f"    step {s} (n {len(ks)}): {score(ks)}")


def main(which, cap):
    for dataset in RUNS:
        if which not in ("all", dataset):
            continue
        lines = []
        say = lambda s="": (print(s, flush=True), lines.append(s))
        try:
            run(dataset, cap, say)
        except Exception as e:
            say(f"{dataset}: failed, {type(e).__name__}: {e}")
        (results(dataset) / "working-time.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if "starts" in sys.argv[2:]:                         # when the work starts, the records only, its own file
        out = []
        starts(sys.argv[1], lambda s="": (print(s, flush=True), out.append(s)))
        (results(sys.argv[1]) / "working-time-starts.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    elif "clocks" in sys.argv[2:]:                       # the calendar on the clock the work keeps, its own file
        out = []
        cap = next((int(a[4:]) for a in sys.argv[2:] if a.startswith("cap=")), CAP)
        draws = next((int(a[6:]) for a in sys.argv[2:] if a.startswith("draws=")), 0)
        past = "past" in sys.argv[2:]
        clocks(sys.argv[1], cap, lambda s="": (print(s, flush=True), out.append(s)), past, draws)
        tag = ("-past" if past else "") + (f"-placebo{draws}" if draws else "")
        (results(sys.argv[1]) / f"working-time-clocks{tag}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    else:
        cap = next((int(a[4:]) for a in sys.argv[2:] if a.startswith("cap=")), CAP)
        main(sys.argv[1], cap)
