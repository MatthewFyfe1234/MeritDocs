"""Marks on the calendar (2026-12-30, data/<dataset>/testing-ideas.md, From EVIDENCE.md). EVIDENCE.md finds nothing
in the holidays, though dslib-construction's steps crossing them ran 1.12 times within like spans; and the calendar
holds other marks no importer reads: the fiscal year's end, and 2020. Each a step's span (preparation.step_times) read
against the step's value to its forecast (simulation.agent_view readings, leave-one-out at r 0.5 and 0.8, up to LIMIT
steps evenly spaced), the log ratio:

   holidays   the holiday weekdays within the span (HOLIDAYS: taipei's Lunar New Year, scales' federal court
              holidays, both from knowledge, not the data): within each step and quarter of the span's length, the
              holidays and the log ratio each less the cell's mean, their correlation and the ratio per holiday
              weekday (the slope); above 1, a holiday adds time the forecast does not know
   fiscal     the fiscal year's end (FISCAL, 30 June for the state and city sources, from knowledge): the share of
              steps ending in the WINDOW days before it (its last month, where dates are given by month only)
              against the share of the year those days are, and those
              steps against the rest within each step and year, the median ratio and over at r 0.8; work pushed
              to close before the year's end would end bunched there, and quicker
   covid      2020: steps open between 15 March and the year's end against those ended before and begun after,
              each step's median ratio and over at r 0.8 (nominal 0.20)

   py -m testing.forecasting.calendar_marks <dataset> <metric> holidays|fiscal|covid [limit]
                                writes data/<dataset>/prospectingclaude/calendar-<test>.txt"""

import math
import random
import statistics as st
import sys
from collections import defaultdict
from datetime import date, timedelta

import business
import preparation
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

LIMIT = 6000
WINDOW = 28                                              # days before the fiscal year's end
PLACEBO = (2017, 2018, 2019)                             # covid's window in years without it (2026-12-30)
DRAWS = 20                                               # holidays' placebo days drawn (2026-12-30)

# the Lunar New Year's day (from knowledge); Taiwan's holiday from its eve to the fourth day after
LUNAR = {1995: (1, 31), 1996: (2, 19), 1997: (2, 7), 1998: (1, 28), 1999: (2, 16), 2000: (2, 5), 2001: (1, 24),
         2002: (2, 12), 2003: (2, 1), 2004: (1, 22), 2005: (2, 9), 2006: (1, 29), 2007: (2, 18), 2008: (2, 7),
         2009: (1, 26), 2010: (2, 14), 2011: (2, 3), 2012: (1, 23), 2013: (2, 10), 2014: (1, 31), 2015: (2, 19),
         2016: (2, 8), 2017: (1, 28), 2018: (2, 16), 2019: (2, 5), 2020: (1, 25), 2021: (2, 12), 2022: (2, 1),
         2023: (1, 22), 2024: (2, 10), 2025: (1, 29), 2026: (2, 17)}


def lunar(year):
    if year not in LUNAR:
        return set()
    day = date(year, *LUNAR[year])
    return {day + timedelta(days=k) for k in range(-1, 5)}


def federal(year):
    """The US federal holidays the courts close for, on their dates (not moved off weekends)."""
    nth = lambda month, weekday, n: date(year, month, 1) + timedelta(
        days=(weekday - date(year, month, 1).weekday()) % 7 + 7 * (n - 1))
    last_monday_may = max(date(year, 5, k) for k in range(25, 32) if date(year, 5, k).weekday() == 0)
    out = {date(year, 1, 1), nth(1, 0, 3), nth(2, 0, 3), last_monday_may, date(year, 7, 4), nth(9, 0, 1),
           nth(10, 0, 2), date(year, 11, 11), nth(11, 3, 4), date(year, 12, 25)}
    return out | ({date(year, 6, 19)} if year >= 2021 else set())


HOLIDAYS = {"taipei": lunar, "scales": federal}
FISCAL = {"washington": (6, 30), "nyc-parks": (6, 30), "nyc-trees": (6, 30)}


def scored(M, metric, limit):
    """[(step, start date, end date, log ratio, over r 0.8)] for up to limit steps with a value and forecast."""
    times = preparation.step_times(M)
    value = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and (r.project, r.step) in times:
            value[(r.project, r.step)] += r.value
    keys = sorted(k for k, v in value.items() if v > 0)
    if len(keys) > limit:
        keys = [keys[k * len(keys) // limit] for k in range(limit)]
    f = readings(M, metric, keys, (0.5, 0.8), f"calendar {metric}")
    return [(s, times[(i, s)][0].date(), times[(i, s)][1].date(), math.log(value[(i, s)] / f[(i, s)][0]),
             beyond(value[(i, s)], f[(i, s)][1])) for i, s in keys if (i, s) in f and f[(i, s)][0] > 0]


def holidays(dataset, rows, say):
    """(2026-12-30, a review: within a quarter of span a longer step still holds more weekdays of any kind) beside the
       holidays, DRAWS placebos: in each year as many ordinary weekdays drawn at random, read the same way."""
    of = HOLIDAYS[dataset]
    real = lambda y: {d for d in of(y) if d.weekday() < 5}
    years = range(min(a.year for _, a, *_ in rows), max(b.year for _, _, b, *_ in rows) + 1) if rows else ()
    found = _holidays_read(rows, real)
    if found is None:
        say(f"{dataset}: {len(rows)} steps; too few steps whose holidays vary within like spans")
        return
    corr, slope, n, spanning = found
    say(f"{dataset}: {len(rows)} steps, {spanning} spanning a holiday weekday")
    say(f"  within each step and quarter of the span ({n} steps in cells with holidays varying): correlation of "
        f"holiday weekdays with the log ratio {corr:+.3f}; {math.exp(slope):.3f} times per holiday weekday")
    rng = random.Random(0)
    placebo = []
    for k in range(DRAWS):
        drawn = {}
        for y in years:
            pool = [date(y, 1, 1) + timedelta(days=j) for j in range(365)]
            pool = [d for d in pool if d.weekday() < 5 and d.year == y and d not in real(y)]
            drawn[y] = set(rng.sample(pool, min(len(real(y)), len(pool))))
        got = _holidays_read(rows, lambda y: drawn.get(y, set()))
        if got:
            placebo.append(got)
        print(f"  placebo {k + 1} of {DRAWS}", file=sys.stderr, flush=True)
    if placebo:
        as_high = sum(p[1] >= slope for p in placebo)
        say(f"  placebo, as many ordinary weekdays drawn ({len(placebo)} draws): correlation median "
            f"{st.median(p[0] for p in placebo):+.3f}, {math.exp(st.median(p[1] for p in placebo)):.3f} times per "
            f"day; as high as the holidays' in {as_high} of {len(placebo)}")


def _holidays_read(rows, of):
    """(correlation, slope, steps read, steps spanning a marked day) for marked days of(year), or None."""
    cache = {}
    days = lambda y: cache.setdefault(y, of(y))
    marked = []
    for s, a, b, r, o in rows:
        n = sum(1 for y in range(a.year, b.year + 1) for d in days(y) if a <= d <= b)
        marked.append((s, (b - a).days, n, r, o))
    cuts = defaultdict(list)
    for s, span, *_ in marked:
        cuts[s].append(span)
    cuts = {s: sorted(v) for s, v in cuts.items()}
    quarter = lambda s, x: sum(x > cuts[s][len(cuts[s]) * q // 4] for q in (1, 2, 3))
    cells = defaultdict(list)
    for s, span, n, r, o in marked:
        cells[(s, quarter(s, span))].append((n, r))
    xs, ys = [], []
    for v in cells.values():
        if len(v) >= 10 and len({n for n, _ in v}) > 1:
            mn, mr = st.mean(n for n, _ in v), st.mean(r for _, r in v)
            xs += [n - mn for n, _ in v]
            ys += [r - mr for _, r in v]
    if len(xs) < 30 or st.pstdev(xs) == 0:
        return None
    slope = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
    return st.correlation(xs, ys), slope, len(xs), sum(n > 0 for _, _, n, _, _ in marked)


def fiscal(dataset, rows, say):
    month, day = FISCAL[dataset]
    # dates given by month only (all on the 1st, as nyc-parks') can't fall in the days before the 30th: the window is
    # then the year's last month
    monthly = bool(rows) and all(b.day == 1 for *_, b, _, _ in rows)
    def before_end(d):
        end = date(d.year, month, day)
        end = end if d <= end else date(d.year + 1, month, day)
        return (d.month == month if monthly else (end - d).days < WINDOW), end.year
    tagged = [(s, *before_end(b), r, o) for s, a, b, r, o in rows]
    share = sum(t[1] for t in tagged) / len(tagged) if tagged else 0
    window, part = ("the month before", 1 / 12) if monthly else (f"the {WINDOW} days before", WINDOW / 365)
    say(f"{dataset}: {len(tagged)} steps; ending in {window} the fiscal year's end ({month}/{day}) "
        f"{share:.1%}, against {part:.1%} of the year")
    cells = defaultdict(lambda: ([], []))
    for s, near, y, r, o in tagged:
        cells[(s, y)][near].append((r, o))
    used = [(a, b) for a, b in cells.values() if len(a) >= 10 and len(b) >= 5]
    w = sum(len(b) for _, b in used)
    if w:
        ratio = sum(len(b) * (st.median(r for r, _ in b) - st.median(r for r, _ in a)) for a, b in used) / w
        over = sum(len(b) * (st.mean(o for _, o in b) - st.mean(o for _, o in a)) for a, b in used) / w
        say(f"  within each step and fiscal year ({len(used)} cells, {w} ending before the end): those against the "
            f"rest, median ratio {math.exp(ratio):.2f} times, over at r 0.8 {over:+.3f}")
    for s in sorted({t[0] for t in tagged}):
        v = [t for t in tagged if t[0] == s]
        if len(v) >= 100:
            say(f"    {s}: ending before the end {sum(t[1] for t in v) / len(v):.1%} of {len(v)}")


def covid(dataset, rows, say):
    """(2026-12-30, a review: a step open in the window is likelier a long one, begun before and running through)
       the same window in PLACEBO years beside 2020: what the window's selection alone gives."""
    say(f"{dataset}: steps open between 15 March and 31 December against those ended before and begun after, in 2020 "
        f"and in the placebo years {', '.join(map(str, PLACEBO))}; median ratio of actual to forecast, over at r 0.8 "
        "(nominal 0.20)")
    for s in ["all"] + sorted({r[0] for r in rows}):
        for year in (2020,) + PLACEBO:
            start, end = date(year, 3, 15), date(year, 12, 31)
            group = lambda a, b: "before" if b < start else "after" if a > end else "open"
            cells = []
            for g in ("before", "open", "after"):
                v = [(r, o) for t, a, b, r, o in rows if s in ("all", t) and group(a, b) == g]
                cells.append(f"{g} {math.exp(st.median(r for r, _ in v)):.2f} ({st.mean(o for _, o in v):.2f}, "
                             f"{len(v)})" if len(v) >= 20 else f"{g} {len(v)}")
            say(f"  {s} {year}: " + " | ".join(cells))


TESTS = {"holidays": holidays, "fiscal": fiscal, "covid": covid}


def main(dataset, metric, test, limit=LIMIT):
    M = business.load_model(dataset)
    rows = scored(M, metric, int(limit))
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    TESTS[test](dataset, rows, say)
    (results(dataset) / f"calendar-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
