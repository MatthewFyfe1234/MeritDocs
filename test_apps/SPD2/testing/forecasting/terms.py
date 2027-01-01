"""A contract's term against its forecast (2026-12-30, data/cincinnati-fleet/testing-ideas.md, Contract: The due date
as a contract's term). Where the source states a term for a piece of work, a time it is due, whether the model's
forecast at the start tells which pieces will meet it: the chance it gives, its samples at or within the term, against
whether the work was done by then. A term the records show missed most where it is longest marks work deferred, not
urgency alone, so it is read by its group (the priority setting it).

Each term (TERMS, read from the source, since no importer reads one) is a piece of a project, its steps and its term in
the metric's units counted from the first step's start, its group, and whether it was met as the source dates it. The
steps' forecast, each from its fold's past (preparation.folds, business.step_forecast), summed sample by sample as the
model accumulates steps in turn (business.analysis.accumulation total):

   chance       the forecast's share of samples within the term, against met or not: the Brier score, and its skill
                against the base rate (the share met in the group's terms due before the fold)
   at r 0.8     the terms the forecast at r 0.8 overruns, flagged at the start: how many were missed, against the
                share missed among those not flagged

by group and over all.

Each group's calibration too (2026-12-30): the terms binned by the model's chance, each bin's chance against the share
met, to show where a chance worse than the base rate goes wrong.

With term (2026-12-30, after the calibration: the longest terms missed most, which a forecast blind to the term cannot
tell): the term as a descriptor the forecast reads (TERM_USES, added to the dataset's uses for the metric), the
contract's term entering the forecast. taipei and msha hold it as a descriptor the model leaves unread; cincinnati's
term is a fixed allowance by priority, which the model already reads; scales holds none (the judge's date is read from
the dockets), so not there. With extended (msha alone): the term the one in force at the end (LATEST_TERM_DUE_DT), so a
term met after an extension counts as met: the re-issued contract, known only once extended, so an upper bound.

Paced too (2026-12-30, see pacing): how far the term sets the time, beyond what the forecast knows.

With ratio (2026-12-30): no forecast, each term's actual over the term, binned, for a spike at 1.0 (see ratios).

   py -m testing.forecasting.terms <dataset> [limit] [term] [extended] [ratio]
                                     writes data/<dataset>/prospectingclaude/terms[-term][-extended].txt (limit,
                                     default 3000, the terms tested, evenly spaced)

cincinnati-fleet: each order's due date, the unit-in day plus a fixed allowance by priority (source/ARCHITECTURE.md),
over its kind's wait and work, days; where the visit has one order of the kind, so the steps' records are that
order's alone.
msha (2026-12-30): each inspection's abatement, its term the latest original due date the inspector set over its
violations (ORIG_TERM_DUE_DT, read by the importer as the violation's abatement time), days from the inspection's end;
grouped by the days given. Extensions (LATEST_TERM_DUE_DT) are not read, so a term met after an extension counts as
missed.
taipei (2026-12-30): each building's Build against the months its permit allows (Building Act Art 53), from the work's
start; grouped by the months allowed. The extensions are not recorded, so a building finished within one counts as
missed.
scales (2026-12-30): each response to a motion to dismiss or for summary judgment, and the movant's reply, against the
date the judge set for it (testing.sources.scales.deadlines briefing), days from the motion; grouped by the brief and by
whether its term was re-set before the filing, the term read the one in force then, so a re-issued contract is read
as kept or not. The forecast is the motion's, before any term was set.
lade (2026-12-30): each pickup against its package's window, minutes from acceptance to the window's end; grouped by
the window's length. Broken on under 1%, so run with a high limit (forecasting.terms lade 50000). Merged here from
forecasting.term, a second test of the same question, the same day."""

import math
import random
import statistics as st
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta

import business
import preparation
from business.analysis.accumulation import total
from business.analysis.forecasting import percentile
from simulation import results
from simulation.progress import Memo, Progress
from simulation.running_bound import cutoff

R = 0.8
CALIBRATION = (0, 0.2, 0.4, 0.6, 0.8, 1.01)              # bins of the model's chance of meeting the term


def cincinnati(M):
    """[(project, steps, term in days, group, met, begun)] for the orders alone of their kind in a visit, each with a
       due date and both steps dated."""
    from importers import import_cincinnati_fleet as C
    print("reading the work orders", file=sys.stderr, flush=True)
    _, visits, _ = C.read()
    out = []
    for v, orders in visits.items():
        if v not in M["selections"]:
            continue
        kinds = defaultdict(list)
        for r, steps in orders:
            kinds[C.kind(r)].append((r, steps))
        for k, mine in kinds.items():
            if len(mine) != 1:
                continue
            r, steps = mine[0]
            if r["datetime_due"] and "wait" in steps and "work" in steps and r["datetime_finished"]:
                term = C.days(r["datetime_unit_in"], r["datetime_due"])
                if term >= 0:
                    out.append((v, (C.step(k, "wait"), C.step(k, "work")), term,
                                f"priority {r['pri_priority_code'] or 'none'}",
                                r["datetime_finished"][:10] <= r["datetime_due"][:10],
                                date.fromisoformat(r["datetime_unit_in"][:10])))
    return out


def msha(M, extended=False):
    """[(project, steps, term in days, group, met, begun)] for the inspections whose every violation was given a time
       to abate (2026-12-30, data/msha/testing-ideas.md, Contract: The abatement deadline as a contract's term): the
       abatement's term the latest original due date over its violations, in days from the inspection's end, where
       the step's days are counted from (importers.import_msha); met where the last violation was terminated by it.
       Grouped by the days the inspector gave, as Parkinson reads a term by its length. Extended, the latest due date
       (LATEST_TERM_DUE_DT) in its place where later, the group still by the days first given."""
    from importers import import_msha as I
    print("reading the violations", file=sys.stderr, flush=True)
    data = I.extract()
    fields = I.violation_fields(set(data["violations"]))
    latest = {}
    if extended:
        print("reading the extended due dates", file=sys.stderr, flush=True)
        for r in I.rows("Violations", lambda r: r["VIOLATION_NO"] in data["violations"]):
            d = I.day(r.get("LATEST_TERM_DUE_DT"))
            if d:
                latest[r["VIOLATION_NO"]] = date.fromisoformat(str(d)[:10]).toordinal()
    by = defaultdict(list)
    for no, v in data["violations"].items():
        by[v["event"]].append((no, v))
    band = lambda d: next(f"given {a} to {b} days" for a, b in ((0, 1), (2, 3), (4, 7), (8, 14), (15, 30),
                                                                   (31, 10 ** 6)) if d <= b)
    out = []
    for e, vs in by.items():
        i = data["inspections"].get(e)
        if e not in M["selections"] or not i or not i["end"]:
            continue
        due = [date.fromisoformat(v["issued"]).toordinal() + fields[no]["abatement time"]
               for no, v in vs if v["issued"] and "abatement time" in fields.get(no, {})]
        if len(due) != len(vs) or not all(v["terminated"] for _, v in vs):
            continue                                     # an order (no time given) or a violation not terminated
        end = date.fromisoformat(i["end"]).toordinal()
        term, done = max(due) - end, max(date.fromisoformat(v["terminated"]).toordinal() for _, v in vs) - end
        kept = max([term] + [latest[no] - end for no, _ in vs if no in latest])
        if term >= 0:
            out.append((e, ("abate",), kept, band(term), max(0, done) <= kept, date.fromisoformat(i["begin"])))
    return out


def taipei(M):
    """[(project, steps, term in days, group, met, begun)] for the buildings whose permit states the months allowed to
       build (2026-12-30, data/taipei/testing-ideas.md, Contract: The months allowed as a term): Build's term the
       months allowed from the work's start, a month 30.44 days as testing.checks.rule_periods reads it; met where
       Build ended within it. Grouped by the months allowed. The extension of up to a year (Art 53) is not recorded,
       so a building finished within an extension counts as missed."""
    band = lambda m: next(f"{a} to {b} months allowed" for a, b in ((0, 12), (13, 24), (25, 36), (37, 10 ** 6))
                          if m <= b)
    out = []
    for r in M["trace"]:
        if r.step != "build" or r.metric != "days" or r.project not in M["selections"] or not r.time:
            continue
        root = next((x.values for x in M["selections"][r.project].instances.values() if x.node == "building"), {})
        months = root.get("months allowed")
        if isinstance(months, (int, float)) and months > 0 and isinstance(r.value, (int, float)):
            term = months * 30.44
            out.append((r.project, ("build",), term, band(months), r.value <= term,
                        date.fromisoformat(str(r.time)[:10])))
    return out


def scales(M):
    """The briefs' terms the judge set (testing.sources.scales.deadlines briefing)."""
    from testing.sources.scales.deadlines import briefing
    return briefing(M)


def lade(M):
    """[(project, steps, term in minutes, group, met, begun)] for each pickup with a window (2026-12-30,
       data/lade/testing-ideas.md, The window as the contract's term): the term the package's window minutes, from
       acceptance to the window's end, as the pickup's minutes are counted; grouped by the window's length. Broken on
       few (under 1%), so the limit is best set high for it."""
    band = lambda m: next(f"window {a} to {b} minutes" for a, b in ((0, 60), (61, 120), (121, 240), (241, 10 ** 6))
                          if m <= b)
    out = []
    for r in M["trace"]:
        if r.step != "pickup" or r.metric != "minutes" or r.project not in M["selections"] or not r.time:
            continue
        w = next((x.values.get("window minutes") for x in M["selections"][r.project].instances.values()
                  if x.node == "package"), None)
        if isinstance(w, (int, float)) and w > 0 and isinstance(r.value, (int, float)):
            out.append((r.project, ("pickup",), w, band(w), r.value <= w, date.fromisoformat(str(r.time)[:10])))
    return out


TERMS = {"cincinnati-fleet": ("days", cincinnati), "msha": ("days", msha), "taipei": ("days", taipei),
         "scales": ("duration", scales), "lade": ("minutes", lade)}


TERM_USES = {"taipei": {("building", "months allowed")}, "msha": {("violation", "abatement time")}}


RATIO_BINS = (0, 0.5, 0.8, 0.95, 1.0, 1.0, 1.05, 1.25, 2.0, math.inf)   # 1.0 twice: exactly at the term its own bin


def ratios(dataset, M, terms, flags):
    """(2026-12-30, a review: work paced to the deadline, as taipei's Build bunched at its ninth month) each term's
       actual, its steps' records summed, over the term, binned, by group and over all: a spike at 1.0 is work
       finished at the term, which a forecast blind to the term cannot give. No forecast is made."""
    metric = TERMS[dataset][0]
    value = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            value[(r.project, r.step)] += r.value
    rows = [(group, sum(value.get((i, s), 0.0) for s in steps) / term)
            for i, steps, term, group, _, _ in terms if term and term > 0]
    names = []
    for lo, hi in zip(RATIO_BINS, RATIO_BINS[1:]):
        names.append("1.0 exactly" if lo == hi else f"{lo:g}-{hi:g}" if hi < math.inf else f"over {lo:g}")
    def binned(x):
        for k, (lo, hi) in enumerate(zip(RATIO_BINS, RATIO_BINS[1:])):
            if (lo == hi == x) or (lo <= x < hi and not (lo == 1.0 and x == 1.0) and lo != hi):
                return k
        return len(names) - 1
    lines = [f"{dataset} {metric}{''.join(' with the ' + f for f in flags)}: {len(rows)} terms, actual over term, the "
             "share in each bin"]
    for label, part in [("all", rows)] + [(g, [r for r in rows if r[0] == g]) for g in sorted({r[0] for r in rows})]:
        if len(part) < 30:
            continue
        counts = defaultdict(int)
        for _, x in part:
            counts[binned(x)] += 1
        lines.append(f"  {label} (n {len(part)}): " + " | ".join(f"{n} {counts[k] / len(part):.1%}"
                                                                  for k, n in enumerate(names)))
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / f"terms-ratio{''.join('-' + f for f in flags if f != 'ratio')}.txt").write_text(
        text + "\n", encoding="utf-8")


def main(dataset, limit=3000, *flags):
    limit = int(limit)
    unknown = set(flags) - {"term", "extended", "ratio"}
    if unknown or ("term" in flags and dataset not in TERM_USES) or ("extended" in flags and dataset != "msha"):
        raise SystemExit(f"terms: {', '.join(flags)} not for {dataset}")
    metric, read = TERMS[dataset]
    M = business.load_model(dataset)
    if "term" in flags:
        M = {**M, "uses": {**M["uses"], metric: set(M["uses"].get(metric, ())) | TERM_USES[dataset]}}
    given = preparation.settings(dataset)
    terms = read(M, extended=True) if "extended" in flags else read(M)
    if "ratio" in flags:
        return ratios(dataset, M, terms, flags)
    of = defaultdict(list)
    for t in terms:
        of[t[0]].append(t)
    tested = [(f, t) for f in preparation.folds(M, given) for i in f.tested for t in of.get(i, ())]
    if len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    rows, memo, base = [], Memo(), {}
    value = defaultdict(float)                           # each step's recorded value, for paced
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            value[(r.project, r.step)] += r.value
    paced = []                                           # (group, log term, log forecast median, log actual)
    bar = Progress(f"{dataset} terms", len(tested))
    for fold, (i, steps, term, group, met, _) in tested:
        bar.step()
        if fold.name not in base:                        # the share met in each group's terms due before the fold
            # (2026-12-30, after review: terms begun before the fold but still open at it gave the base rate
            # hindsight) only those whose due date had passed, so whether each was met was known
            a, before = cutoff(fold.name, given), defaultdict(list)
            for t in terms:
                if t[5] + timedelta(days=t[2] / 1440 if metric == "minutes" else t[2]) < a:
                    before[t[3]].append(t[4])
            base[fold.name] = {g: st.mean(v) for g, v in before.items() if v}
        found = [business.step_forecast(M, i, s, metric, fold.past, memo=memo.of(fold.past)) for s in steps]
        if not all(found) or group not in base[fold.name]:
            continue
        x = total(dict(enumerate(found)), range(len(found)))
        rows.append((group, met, sum(v <= term for v in x) / len(x), base[fold.name][group], percentile(x, R) > term))
        mid, y = percentile(x, 0.5), sum(value.get((i, s), 0.0) for s in steps)
        if term > 0 and mid > 0 and y > 0:
            paced.append((group, math.log(term), math.log(mid), math.log(y)))
    lines = [f"{dataset} {metric}{''.join(' with the ' + f for f in flags)}: {len(rows)} terms forecast at the start, "
             f"the chance of meeting the term against "
             f"whether it was met; Brier, model | base rate (skill); flagged at r {R}, the forecast past the term"]
    for label, part in [("all", rows)] + [(g, [r for r in rows if r[0] == g]) for g in sorted({r[0] for r in rows})]:
        if len(part) < 30:
            lines.append(f"  {label}: {len(part)}, too few")
            continue
        model = st.mean((p - m) ** 2 for _, m, p, _, _ in part)
        plain = st.mean((b - m) ** 2 for _, m, _, b, _ in part)
        flagged = [r[1] for r in part if r[4]]
        rest = [r[1] for r in part if not r[4]]
        cell = (f"flagged {len(flagged)}, missed {1 - st.mean(flagged):.0%}" if flagged else "none flagged") + \
            (f"; not flagged {len(rest)}, missed {1 - st.mean(rest):.0%}" if rest else "")
        lines.append(f"  {label} (n {len(part)}, met {st.mean(r[1] for r in part):.0%}, mean chance "
                     f"{st.mean(r[2] for r in part):.0%}): Brier {model:.3f} | {plain:.3f} "
                     f"(skill {1 - model / plain if plain else 0:+.2f}); {cell}")
        # where the chance goes wrong (2026-12-30, after the terms ran worse than the base rate in msha, scales and
        # taipei): the terms binned by the model's chance, each bin's mean chance against the share met
        cells = []
        for lo, hi in zip(CALIBRATION, CALIBRATION[1:]):
            b = [r for r in part if lo <= r[2] < hi]
            if b:
                cells.append(f"{lo:.1f}-{min(hi, 1):.1f}: {st.mean(r[2] for r in b):.2f} against {st.mean(r[1] for r in b):.2f}"
                             f" ({len(b)})")
        lines.append("    calibration, chance against met: " + " | ".join(cells))
    lines += pacing(paced)
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / f"terms{''.join('-' + f for f in flags)}.txt").write_text(text + "\n", encoding="utf-8")


def pacing(paced, draws=200):
    """(2026-12-30, for SNN's contracts: scales' briefs filed on the due day, 62%) whether the term sets the time: the
       log actual regressed on the log term and the log forecast median together, within each group (each less the
       group's means), the term's slope with a 95% interval from draws resamples of the terms. 1, the work ends at its
       term whatever the forecast; 0, the term moves nothing the forecast does not know. Where it is near 1, a
       contract's term becomes its time, so a term set at a higher r lengthens the work."""
    def slope(rows):
        by = defaultdict(list)
        for g, t, m, y in rows:
            by[g].append((t, m, y))
        cells = []
        for v in by.values():
            if len(v) >= 5:
                means = [st.mean(r[k] for r in v) for k in range(3)]
                cells += [tuple(r[k] - means[k] for k in range(3)) for r in v]
        stt = sum(t * t for t, _, _ in cells)
        smm = sum(m * m for _, m, _ in cells)
        stm = sum(t * m for t, m, _ in cells)
        sty = sum(t * y for t, _, y in cells)
        smy = sum(m * y for _, m, y in cells)
        det = stt * smm - stm * stm
        return (sty * smm - smy * stm) / det if det > 1e-12 else None
    out = []
    rng = random.Random(0)
    for label, part in [("all", paced)] + [(g, [r for r in paced if r[0] == g]) for g in sorted({r[0] for r in paced})]:
        if len(part) < 30:
            continue
        b = slope(part)
        if b is None:
            continue
        boot = sorted(s for s in (slope([rng.choice(part) for _ in part]) for _ in range(draws)) if s is not None)
        if len(boot) < draws // 2:
            continue
        lo, hi = boot[int(0.025 * len(boot))], boot[int(0.975 * len(boot)) - 1]
        out.append(f"  paced, {label} (n {len(part)}): the log actual on the log term, the forecast held, slope "
                   f"{b:.2f} ({lo:.2f} to {hi:.2f}); 1 the term sets the time, 0 it moves nothing")
    return out


if __name__ == "__main__":
    main(*sys.argv[1:])
