"""The calendar as a qualification of time (2026-12-30, data/dslib-construction/testing-ideas.md, The calendar as a
qualification of time). The houses' agenda is weekdays only, 8-hour days and no holidays, so ProTrack counts every
weekday as working, and a step spanning the building industry's holidays records the holiday as work. The Step
definition's qualifications include a time within working hours, set by the party: does a step whose span crosses the
holidays run over the model's forecast, as a calendar without them would make it?

The holiday weeks read from DSLIB's own agendas, those of its other projects that carry holidays (5 or more
weekdays): a week of the year is a holiday week where, of the agendas whose holidays span that week, at least half
take 3 or more of its weekdays off, with 3 or more agendas spanning it.

Each house's step (the duration's records combined, simulation.agent_view units with no agent), its span on the
calendar (testing.forecasting.lags spans: its first start to the last record's start plus its working days) and the
weekdays of holiday weeks within it; its value against the model's forecast (simulation.agent_view readings,
leave-one-out, at r 0.5 and 0.8). Crossing (CROSS or more holiday weekdays) against not: the median ratio of actual to
forecast and the share over r 0.8 (nominal 0.20), and the same within BANDS bands of the span, since a longer step
crosses more holidays and may run over for its length alone; among those crossing, the rank correlation of the holiday weekdays
spanned with the log ratio, and the holiday's hours (8 a weekday) as a median share of the step's value, the most a
calendar with the holidays could take off; and the crossing steps again with those hours taken out.

   py -m testing.sources.dslib_construction.holidays dslib-construction
                                     writes data/dslib-construction/prospectingclaude/holidays.txt"""

import math
import statistics as st
import sys
from collections import Counter
from datetime import date, timedelta

import business
from importers.import_dslib_construction import SOURCE
from importers.xlsx import workbook
from simulation import results
from simulation.agent_view import readings, units
from simulation.scoring import beyond, spearman
from testing.forecasting.lags import spans

DATASET = "dslib-construction"
CROSS = 3                                                # holiday weekdays a step's span needs to count as crossing
BANDS = 4                                                # bands of the step's span, its length held
FEW = 5                                                  # steps of each kind a band needs


def holiday_weeks():
    """The weeks of the year DSLIB's agendas take off, and how many agendas were read."""
    spanned, off, n = Counter(), Counter(), 0
    files = sorted(SOURCE.glob("*.xls*"))
    for k, f in enumerate(files):
        print(f"reading agendas, {k + 1} of {len(files)}", file=sys.stderr, flush=True)
        try:
            sheets, rows = workbook(f)
        except Exception:                                # an unreadable workbook has no agenda to give
            continue
        if "Agenda" not in sheets:
            continue
        days = set()
        for x in rows("Agenda")[1:]:
            try:
                d = date(1899, 12, 30) + timedelta(days=int(float(x[6])))
            except (IndexError, TypeError, ValueError):
                continue
            if d.weekday() < 5:
                days.add(d)
        if len(days) < 5:
            continue
        n += 1
        per = Counter(d.isocalendar()[:2] for d in days)
        seen, d = set(), min(days)
        while d <= max(days):
            year_week = d.isocalendar()[:2]
            if year_week not in seen:
                seen.add(year_week)
                spanned[year_week[1]] += 1
                off[year_week[1]] += per.get(year_week, 0) >= 3
            d += timedelta(days=1)
    return {w for w in spanned if spanned[w] >= 3 and 2 * off[w] >= spanned[w]}, n


def main():
    weeks, n = holiday_weeks()
    M = business.load_model(DATASET)
    S = spans(M)
    value = {(i, s): v for i, s, _, _, v in units(M, "duration", field=None)}
    f = readings(M, "duration", sorted(value), (0.5, 0.8), f"{DATASET} duration")
    rows = []
    for k, (y, (m, h)) in ((k, (value[k], f[k])) for k in sorted(value) if k in f and k in S):
        a, b = S[k]
        held = sum(1 for j in range((b - a).days + 1) if (d := a + timedelta(days=j)).weekday() < 5
                   and d.isocalendar()[1] in weeks)
        if y > 0 and m > 0:
            rows.append((held, math.log(y / m), beyond(y, h), 8 * held / y, (b - a).days, y - 8 * held, m, h))
    lines = [f"{DATASET}: holiday weeks from {n} DSLIB agendas: {', '.join(str(w) for w in sorted(weeks))}; "
             f"{len(rows)} house steps with a forecast, against it"]
    for label, part in (("crossing", [r for r in rows if r[0] >= CROSS]), ("not", [r for r in rows if r[0] < CROSS])):
        if len(part) < 10:
            lines.append(f"  {label}: {len(part)}, too few")
            continue
        lines.append(f"  {label} ({len(part)}): median actual / forecast {math.exp(st.median(r[1] for r in part)):.2f}, "
                     f"over at r 0.8 {sum(r[2] for r in part) / len(part):.2f}")
    # a longer step crosses more holiday weekdays and may run over for its length alone: crossing against not
    # within bands of the span, weighted by the crossing steps
    cuts = sorted(r[4] for r in rows)
    band = lambda d: sum(d > cuts[len(cuts) * q // BANDS] for q in range(1, BANDS))
    cells = {}
    for r in rows:
        cells.setdefault(band(r[4]), ([], []))[r[0] >= CROSS].append(r)
    used = [(a, b) for a, b in cells.values() if len(a) >= FEW and len(b) >= FEW]
    w = sum(len(b) for _, b in used)
    if w:
        ratio = sum(len(b) * (st.median(r[1] for r in b) - st.median(r[1] for r in a)) for a, b in used) / w
        over = sum(len(b) * (st.mean(r[2] for r in b) - st.mean(r[2] for r in a)) for a, b in used) / w
        lines.append(f"  within {len(used)} of {BANDS} bands of the span with {FEW}+ of each ({w} crossing): crossing "
                     f"against not, actual / forecast {math.exp(ratio):.2f} times, over at r 0.8 {over:+.3f}")
    else:
        lines.append(f"  within bands of the span: none with {FEW}+ of each")
    cross = [r for r in rows if r[0] >= CROSS]
    if len(cross) >= 10:
        rho = spearman([r[0] for r in cross], [r[1] for r in cross])
        lines.append(f"  crossing: holiday weekdays spanned against the log ratio, rank correlation "
                     f"{'-' if rho is None else f'{rho:+.2f}'}; the holiday's hours a median "
                     f"{st.median(r[3] for r in cross):.0%} of the step's value")
        # the holidays taken out (2026-12-30, after crossing ran 1.12 times within bands): each crossing step's value
        # less its holiday weekdays' hours, as a calendar with the holidays would count it, against the same forecast
        # (whose records still count the holidays as work, so the forecast runs a little high): does over at r 0.8
        # fall back to its nominal 0.20?
        out = [r for r in cross if r[5] > 0]
        if len(out) >= 10:
            lines.append(f"  crossing, the holidays' hours taken out ({len(out)}): median actual / forecast "
                         f"{math.exp(st.median(math.log(r[5] / r[6]) for r in out)):.2f}, over at r 0.8 "
                         f"{sum(beyond(r[5], r[7]) for r in out) / len(out):.2f}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(DATASET) / "holidays.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
