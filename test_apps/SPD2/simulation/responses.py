"""Metrics depending on others at the same step, through the model's own forecast (business.analysis.forecasting,
depends): each case is a project's step with the metric's value and the values it depends on; the metric is
forecast from every other project's records at the step, leave-one-out, at the case's own values, with each set of
dependencies named, against the plain median. Scored by the median absolute error and the share over the forecast at
r 0.8 (nominal 0.20).

   py -m simulation.responses <test> [cases]    writes data/<dataset>/prospectingclaude/responses-<test>.txt

Tests:
   tools          MIMIC-IV: haemodialysis and CRRT, the change in creatinine, urea, potassium and phosphate over a
                  run, depending on its hours and the level before
   propofol       MIMIC-IV: the fall in MAP after propofol starts, depending on the dose and the MAP before
   heparin        MIMIC-IV: the next PTT after a heparin rate is set, depending on the rate, the PTT before and the
                  previous rate; inverse, the rate whose forecast lands nearest the range's middle, against the rate
                  set, and the share reaching the range
   heparin-rate   MIMIC-IV: the rate set at an adjustment, depending on the PTT before and the previous rate, against
                  keeping the rate and the weight-based nomogram on the same cases, paired
   norepinephrine MIMIC-IV: the change in MAP within the hour after norepinephrine starts, depending on the rate, the
                  MAP before and its trend over the hour before that
   doses          MIMIC-IV: the state of the product setting the material, each material's first dose in a stay
                  (as responses_model) depending on the level before it
   moodle-queue   Moodle: the turnaround at peer review, integration and testing, depending on how many issues are
                  already waiting at the step when the issue joins it
   pharma        tablet batches: each step's waste, depending on the hours the step took
   levy           machine shop: each step's rejected parts, depending on the hours the step took"""

import math
import statistics as st
import sys
from datetime import datetime, timedelta

import polars as pl

import business
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.analysis.trace import Record
from simulation import results
from simulation.progress import Progress
from simulation.scoring import beyond, sign_test

SAMPLES = 2000


def forward(M, cases, metric, base, sets, limit, say, inverse=None, test=None, kept=None, rules=None):
    """cases: [(project, step, time, {dependency: value}, y)]. Each set in sets, a tuple of dependency names, is
       forecast at the case's values; () is the base descriptors alone. inverse(case, forecast at values), if given,
       is called per case with a function reading the full set's forecast median at other values. test(case), if
       given, picks the cases tested, all the cases still learnt from. kept, a dependency's name, if given: that
       value carried over as the forecast (the rate kept); rules, {name: rule(case) -> forecast or None}, plain rules:
       each scored on the same cases, and each case paired against the full set's median, which is closer
       (2026-11-30). A case's values may hold more than the dependencies, for a rule to read."""
    rules = {**({f"the {kept} kept": lambda case: case[3][kept]} if kept else {}), **(rules or {})}
    names = sorted({d for s in sets for d in s})
    # each case a point of its own: a project with several cases at a step (a stay's adjustments, its filters) would
    # otherwise be one point, its values summed. Each case is named apart, sharing its project's selection, and is
    # forecast with all its project's cases left out.
    several = len({(p, s) for p, s, *_ in cases}) < len(cases)
    ids = [f"{p}#{k}" if several else p for k, (p, *_) in enumerate(cases)]
    selections = {**M["selections"], **{c: M["selections"][p] for c, (p, *_) in zip(ids, cases)}}
    trace, owner = [], {}
    for c, (p, s, t, deps, y) in zip(ids, cases):
        owner[c] = p
        trace += [Record(c, s, t, None, None, None, d, deps[d]) for d in names]
        trace.append(Record(c, s, t, None, None, None, metric, y))
    pool = [(c, case) for c, case in zip(ids, cases) if not test or test(case)]
    tested = pool if len(pool) <= limit else [pool[k * len(pool) // limit] for k in range(limit)]
    memo, rows, carried = {}, [], {name: [] for name in rules}
    bar = Progress(metric, len(tested))
    for c, case in tested:
        bar.step()
        p, s, t, deps, y = case
        past = [r for r in trace if owner[r.project] != p] if several else trace
        shared = None if several else memo                  # the memo holds one trace's records
        fs = []
        for ds in sets:
            kw = dict(depends=ds, at=tuple(deps[d] for d in ds)) if ds else {}
            fs.append(distribution(s, metric, c, past, selections, M["mu"], M["T"],
                                   uses=base | {(DEPENDS, d) for d in ds}, samples=SAMPLES, memo=shared, **kw))
        if all(fs):
            rows.append((y, fs, p))
            for name, rule in rules.items():
                f = rule(case)
                if f is not None:
                    carried[name].append((y, f, percentile(fs[-1], 0.5)))
            if inverse:
                full = sets[-1]
                read = lambda **v: (lambda f: percentile(f, 0.5) if f else None)(distribution(
                    s, metric, c, past, selections, M["mu"], M["T"], uses=base | {(DEPENDS, d) for d in full},
                    depends=full, at=tuple(v.get(d, deps[d]) for d in full), samples=SAMPLES, memo=shared))
                inverse(case, read)
    if not rows:
        say("  no cases forecast")
        return
    ys = [y for y, _, _ in rows]
    plain = st.median(ys)
    cells = []
    for k, ds in enumerate(sets):
        med = [percentile(fs[k], 0.5) for _, fs, _ in rows]
        over = sum(beyond(y, percentile(fs[k], 0.8)) for y, fs, _ in rows) / len(rows)
        cells.append(f"{' + '.join(ds) or 'descriptors only'} {st.median(abs(y - m) for y, m in zip(ys, med)):.2f} "
                     f"({over:.2f})")
    # the plain median of every case but those of the same project, as the model's forecast leaves the project out
    import bisect
    every, mine = sorted(c[4] for c in cases), {}
    for c in cases:
        mine.setdefault(c[0], []).append(c[4])
    def others(p):
        rest = list(every)
        for v in mine.get(p, []):
            del rest[bisect.bisect_left(rest, v)]
        return st.median(rest) if rest else None
    plains = {p: others(p) for p in {p for _, _, p in rows}}
    errs = [abs(y - plains[p]) for y, _, p in rows if plains[p] is not None]
    say(f"  {len(rows)} of {len(cases)} cases tested; median {metric} {plain:+.2f}; median absolute error (over at r "
        f"0.8): " + " | ".join(cells) + f" | plain median {st.median(errs):.2f} (the project's own cases left out)")
    for name, got in carried.items():
        if not got:
            say(f"  {name}: no case it applies to")
            continue
        model, plain = [abs(y - m) for y, _, m in got], [abs(y - f) for y, f, _ in got]
        wins = sum(a < b for a, b in zip(model, plain))
        losses = sum(a > b for a, b in zip(model, plain))
        say(f"  {name}, on the same {len(got)} cases: {st.median(plain):.2f} off, against "
            f"{' + '.join(sets[-1])} {st.median(model):.2f}; that forecast closer in {wins}, {name} in "
            f"{losses}, tied {len(got) - wins - losses}; sign test p {sign_test(wins, losses):.3g}")


# --- MIMIC-IV --------------------------------------------------------------------------------------------------------

def mimic():
    M = business.load_model("mimic-iv")
    with_icu = {r.project for r in M["trace"] if r.step == "icu"}
    return M, {int(p.rsplit("-", 1)[1]): p for p in with_icu}, {("patient", "age"), ("patient", "weight")}


def maps():
    from simulation.mimic_iv.source import vitals
    return (vitals().filter(pl.col("name").is_in(["MAP (arterial)", "MAP (cuff)"]))
            .select("hadm_id", pl.col("time").str.to_datetime().cast(pl.Datetime("us")), "value").sort("time"))


def tools(limit, say):
    from simulation.mimic_iv.source import episodes, more_labs, timed_labs
    M, stays, base = mimic()
    labs = pl.concat([timed_labs().select("hadm_id", pl.col("lab").alias("name"),
                                          pl.col("time").cast(pl.Datetime("us")), "value"),
                      more_labs().select("hadm_id", "name", pl.col("time").str.to_datetime().cast(pl.Datetime("us")),
                                         "value")])
    for tool in ("Hemodialysis", "Dialysis - CRRT"):
        ep = (episodes(tool).filter(pl.col("hadm_id").is_in(list(stays)))
              .with_columns(pl.col("start").cast(pl.Datetime("us")), pl.col("end").cast(pl.Datetime("us"))))
        ep = ep.sort("start").group_by("hadm_id").agg(pl.all().first())          # the stay's first run
        for lab in ("creatinine", "urea", "potassium", "phosphate"):
            v = labs.filter(pl.col("name") == lab).select("hadm_id", pl.col("time").alias("t"), "value").sort("t")
            o = (ep.sort("start").join_asof(v.rename({"t": "bt", "value": "before"}), left_on="start", right_on="bt",
                                            by="hadm_id", strategy="backward", tolerance=timedelta(hours=24))
                 .sort("end").join_asof(v.rename({"t": "at", "value": "after"}), left_on="end", right_on="at",
                                        by="hadm_id", strategy="forward", tolerance=timedelta(hours=24))
                 .drop_nulls(["before", "after"]))
            cases = [(stays[r["hadm_id"]], "icu", str(r["start"]), {"hours": r["hours"], "before": r["before"]},
                      r["after"] - r["before"]) for r in o.iter_rows(named=True)]
            say(f"== {tool}, the change in {lab} over the stay's first run (median {o['hours'].median():.1f} hours)")
            forward(M, cases, f"{lab} change", base, [(), ("hours",), ("before",), ("hours", "before")], limit, say)
    return "mimic-iv"


def propofol(limit, say):
    M, _, base = mimic()
    m = maps()
    rec = {}
    for r in M["trace"]:
        if r.metric in ("MAP fall", "propofol dose"):
            rec.setdefault((r.project, r.step), {})[r.metric] = r
    rows = [(p, s, d["MAP fall"].time, d["propofol dose"].value, d["MAP fall"].value)
            for (p, s), d in rec.items() if len(d) == 2]
    df = (pl.DataFrame(rows, schema=["project", "step", "time", "dose", "fall"], orient="row")
          .with_columns(pl.col("project").str.split("-").list.last().cast(pl.Int64).alias("hadm_id"),
                        pl.col("time").str.to_datetime().cast(pl.Datetime("us")).alias("t")).sort("t")
          .join_asof(m.rename({"time": "mt", "value": "before"}), left_on="t", right_on="mt", by="hadm_id",
                     strategy="backward", tolerance=timedelta(hours=1)).drop_nulls("before"))
    cases = [(r["project"], r["step"], r["time"], {"dose": r["dose"], "MAP before": r["before"]}, r["fall"])
             for r in df.iter_rows(named=True)]
    say("== propofol, the fall in MAP within the hour after it starts")
    forward(M, cases, "MAP fall", base, [(), ("dose",), ("MAP before",), ("dose", "MAP before")], limit, say)
    return "mimic-iv"


def ventilation(limit, say):
    """Telemetry within a step: the ventilation after bypass, from arriving from theatre to extubation. At each
       checkpoint hours in, the stays still ventilated: the hours left forecast from the other stays at the same
       checkpoint, knowing only the time elapsed (the base descriptors), then also the ventilator's settings and the
       sedation charted in the two hours before (the latest FiO2, PEEP, RASS and breathing rate)."""
    from simulation.mimic_iv.source import vitals
    M, _, base = mimic()
    vent = {r.project: (r.time, r.value) for r in M["trace"]
            if r.step == "ventilate" and r.metric == "duration" and r.time and r.value}
    names = {"FiO2": "FiO2", "PEEP": "PEEP", "sedation (RASS)": "RASS", "respiratory rate": "breathing rate"}
    hadm = {int(p.split("-")[1]): p for p in vent}
    v = (vitals().filter(pl.col("hadm_id").is_in(list(hadm)) & pl.col("name").is_in(list(names)))
         .with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us"))))
    readings = {}
    for h, n, t, x in v.select("hadm_id", "name", "time", "value").iter_rows():
        readings.setdefault(hadm[h], []).append((t, names[n], x))
    for p in readings:
        readings[p].sort()
    say(f"== ventilation after bypass, the hours left at each checkpoint ({len(vent)} stays ventilated)")
    for c in (2, 4, 6, 8):
        cases = []
        for p, (t0, hours) in vent.items():
            if hours <= c:
                continue
            start = datetime.fromisoformat(t0)
            at, since = start + timedelta(hours=c), start + timedelta(hours=c - 2)
            last = {}
            for t, n, x in readings.get(p, []):
                if since < t <= at:
                    last[n] = x
            if len(last) == len(names):
                cases.append((p, "ventilate", t0, last, hours - c))
        say(f"-- {c} hours in: {len(cases)} stays still ventilated with every reading")
        if len(cases) >= 30:
            forward(M, cases, "hours left", base, [(), ("FiO2", "PEEP"), ("RASS", "breathing rate"),
                                                   ("FiO2", "PEEP", "RASS", "breathing rate")], limit, say)
    return "mimic-iv"


def heparin(limit, say):
    from simulation.mimic_iv.decisions import icu_decisions, state
    from simulation.mimic_iv.source import patients, timed_labs
    M, stays, base = mimic()
    labs = timed_labs()
    d = (state(icu_decisions().filter(pl.col("decision") == "heparin infusion start"), labs, patients())
         .filter(pl.col("previous").is_not_null() & pl.col("value").is_not_null()
                 & pl.col("hadm_id").is_in(list(stays))))
    nxt = (labs.filter(pl.col("lab") == "ptt").select("hadm_id", pl.col("time").alias("nt"), pl.col("value").alias("next"))
           .sort("nt"))
    d = (d.sort("time").join_asof(nxt, left_on="time", right_on="nt", by="hadm_id", strategy="forward",
                                  tolerance=timedelta(hours=12)).drop_nulls("next")
         .sort("time").group_by("hadm_id").agg(pl.all().first()))                 # the stay's first adjustment
    cases = [(stays[r["hadm_id"]], "icu", str(r["time"]),
              {"rate": r["dose"], "PTT before": r["value"], "previous rate": r["previous"]}, r["next"])
             for r in d.iter_rows(named=True)]
    out = []

    def inverse(case, read):
        _, _, _, deps, y = case
        grid = [deps["previous rate"] * (0.5 + 0.1 * k) for k in range(11)]
        meds = [(abs(m - 80), g) for g in grid for m in [read(rate=g)] if m is not None]
        if meds:
            best = min(meds)[1]
            given = deps["rate"]
            kind = "as forecast" if abs(given / best - 1) <= 0.1 else "above" if given > best else "below"
            out.append((kind, 60 <= y <= 100))

    say("== heparin, the next PTT within 12 hours of a rate set, the stay's first adjustment")
    forward(M, cases, "PTT next", base, [(), ("PTT before",), ("rate", "PTT before"),
                                         ("rate", "PTT before", "previous rate")], limit, say, inverse)
    if out:
        say("  inverse, the rate whose forecast median lands nearest 80 (from half to one and a half the previous): "
            + ", ".join(f"{k} {sum(1 for x, _ in out if x == k) / len(out):.0%} (in range "
                        f"{sum(ok for x, ok in out if x == k) / max(1, sum(1 for x, _ in out if x == k)):.0%})"
                        for k in ("as forecast", "above", "below")))
    return "mimic-iv"


def heparin_rate(limit, say):
    """The product's state setting a material, through the model: the heparin rate set at each adjustment, forecast
       when it is decided from the patient's state then (the PTT before, the rate before), against the rate the
       prescriber set. The stay's other adjustments are left out of its forecast, as the stay is the project."""
    from simulation.mimic_iv.decisions import icu_decisions, state
    from simulation.mimic_iv.source import patients, timed_labs
    M, stays, base = mimic()
    d = (state(icu_decisions().filter(pl.col("decision") == "heparin infusion start"), timed_labs(), patients())
         .filter(pl.col("previous").is_not_null() & pl.col("value").is_not_null() & pl.col("dose").is_not_null()
                 & pl.col("hadm_id").is_in(list(stays))))
    cases = [(stays[r["hadm_id"]], "icu", str(r["time"]),
              {"PTT before": r["value"], "previous rate": r["previous"], "weight": r["weight"]}, r["dose"])
             for r in d.iter_rows(named=True)]
    say("== heparin, the rate set at an adjustment, forecast when it is decided")
    forward(M, cases, "heparin rate", base, [(), ("previous rate",), ("PTT before",), ("PTT before", "previous rate")],
            limit, say, kept="previous rate", rules={"the weight-based nomogram": nomogram})
    return "mimic-iv"


# The weight-based heparin nomogram (Raschke et al., Annals of Internal Medicine 1993): the rate changed by the PTT
# before, in units per kilogram an hour, by band of the PTT in seconds; above 90, held an hour and lowered. The rule
# the bedside follows where no other is set, the published one, its bands in seconds as published (2026-11-30). A
# stay whose weight is not recorded has no nomogram rate.
NOMOGRAM = [(35, +4), (46, +2), (71, 0), (91, -2), (float("inf"), -3)]   # (PTT below, change per kg an hour)


def nomogram(case):
    """The rate the nomogram sets from the case's PTT before, previous rate and weight; None without a weight."""
    deps = case[3]
    if not deps.get("weight") or deps.get("previous rate") is None or deps.get("PTT before") is None:
        return None
    change = next(c for below, c in NOMOGRAM if deps["PTT before"] < below)
    return max(0.0, deps["previous rate"] + change * deps["weight"])


def norepinephrine(limit, say):
    from simulation.mimic_iv.decisions import icu_decisions
    M, stays, base = mimic()
    m = maps()
    d = (icu_decisions().filter(pl.col("decision") == "norepinephrine start")
         .with_columns(pl.col("hadm_id").cast(pl.Int64), pl.col("time").cast(pl.Datetime("us")))
         .filter(pl.col("hadm_id").is_in(list(stays))).sort("time").group_by("hadm_id").agg(pl.all().first())
         .sort("time"))
    d = d.join_asof(m.rename({"time": "bt", "value": "before"}), left_on="time", right_on="bt", by="hadm_id",
                    strategy="backward", tolerance=timedelta(minutes=60))
    d = (d.with_columns((pl.col("bt") - timedelta(minutes=60)).alias("back")).sort("back")
         .join_asof(m.rename({"time": "et", "value": "earlier"}), left_on="back", right_on="et", by="hadm_id",
                    strategy="backward", tolerance=timedelta(minutes=60)))
    after = (d.select("hadm_id", "time").join(m, on="hadm_id", suffix="_m")
             .filter((pl.col("time_m") > pl.col("time") + timedelta(minutes=15))
                     & (pl.col("time_m") <= pl.col("time") + timedelta(minutes=60)))
             .group_by("hadm_id").agg(pl.col("value").median().alias("after")))
    d = d.join(after, on="hadm_id").drop_nulls(["before", "earlier", "after"])
    cases = [(stays[r["hadm_id"]], "icu", str(r["time"]),
              {"rate": r["dose"], "MAP before": r["before"], "trend": r["before"] - r["earlier"]},
              r["after"] - r["before"]) for r in d.iter_rows(named=True)]
    say("== norepinephrine, the change in MAP (median 15-60 minutes after the start, against the last before)")
    forward(M, cases, "MAP change", base, [(), ("rate",), ("MAP before", "trend"), ("rate", "MAP before", "trend")],
            limit, say)
    return "mimic-iv"


def doses(limit, say):
    from simulation.mimic_iv.responses_model import MATERIALS, cases as orders_with, levels
    M, stays, base = mimic()
    all_levels = levels()
    for name, label, unit, per, level, kind, *_ in MATERIALS:
        o = orders_with(label, unit, per, level, kind, all_levels, stays)
        cases = [(stays[r["hadm_id"]], "icu", str(r["time"]), {f"{level} before": r["before"]}, r["units"])
                 for r in o.iter_rows(named=True)]
        say(f"== {name}: the dose given (units of {per:g} {unit}), depending on the {level} before")
        forward(M, cases, "dose", base, [(), (f"{level} before",)], limit, say)
    return "mimic-iv"


# --- Other datasets --------------------------------------------------------------------------------------------------

def within_step(dataset, metric, by, base, limit, say):
    M = business.load_model(dataset)
    rec = {}
    for r in M["trace"]:
        if r.metric in (metric, by):
            rec.setdefault((r.project, r.step), {})[r.metric] = r
    steps = sorted({s for _, s in rec})
    for s in steps:
        cases = [(p, q, d[metric].time, {by: d[by].value}, d[metric].value)
                 for (p, q), d in rec.items() if q == s and len(d) == 2]
        if len(cases) < 30:
            continue
        say(f"== {s}: {metric} depending on the {by} the step took")
        forward(M, cases, metric, base, [(), (by,)], limit, say)
    return dataset


def pharma(limit, say):
    base = {("batch", "code"), ("batch", "strength"), ("batch", "tablets"), ("batch", "opens campaign")}
    return within_step("pharma", "waste", "hours", base, limit, say)


def levy(limit, say):
    return within_step("levy", "rejected", "hours", {("part", "type"), ("order", "quantity")}, limit, say)


def moodle_queue(limit, say):
    """The queue a step joins (2026-11-30): an issue's turnaround at peer review, integration and testing is 96-98%
       waiting, so how many issues are already waiting there when it becomes ready, known at that moment, is the
       likeliest thing to tell it apart. Each record dates the step's start, when the issue joined the queue, and its
       wait the hours to its work beginning; the queue an issue joins, the others waiting at the step then. The
       turnaround forecast from the issue's type and priority alone, and with the queue, against the plain median."""
    import bisect
    M = business.load_model("moodle")
    rec = {}
    for r in M["trace"]:
        if r.metric in ("turnaround", "wait") and r.time:
            rec.setdefault((r.project, r.step), {})[r.metric] = r
    base = {("issue", "type"), ("issue", "priority")}
    for s in ("peer-review", "integrate", "test"):
        at = [(datetime.fromisoformat(str(d["turnaround"].time)[:19]), d) for (p, q), d in rec.items()
              if q == s and len(d) == 2]
        starts = sorted(t for t, _ in at)
        ends = sorted(t + timedelta(hours=d["wait"].value or 0) for t, d in at)
        cases = []
        for (p, q), d in rec.items():
            if q != s or len(d) != 2:
                continue
            t = datetime.fromisoformat(str(d["turnaround"].time)[:19])
            waiting = bisect.bisect_right(starts, t) - bisect.bisect_right(ends, t) - 1   # the others, not itself
            n = max(0, waiting)                 # and on a log scale, the waits skewed (2026-11-30; dependencies
            cases.append((p, s, d["turnaround"].time, {"queue": n, "log queue": math.log1p(n)},   # fit as numbers)
                          d["turnaround"].value))
        queues = sorted(c[3]["queue"] for c in cases)
        say(f"== {s}: the turnaround depending on the queue it joins ({len(cases)} issues; queue median "
            f"{queues[len(queues) // 2]}, 90th {queues[9 * len(queues) // 10]})")
        forward(M, cases, "turnaround", base, [(), ("queue",), ("log queue",)], limit, say)
    return "moodle"


TESTS = {"tools": tools, "propofol": propofol, "heparin": heparin, "norepinephrine": norepinephrine,
         "doses": doses, "pharma": pharma, "levy": levy, "ventilation": ventilation, "heparin-rate": heparin_rate,
         "moodle-queue": moodle_queue}


def main(test, limit=1000):
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    dataset = TESTS[test](limit, say)
    (results(dataset) / f"responses-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
