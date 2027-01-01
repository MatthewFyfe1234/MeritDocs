"""Product lags: a product carrying time of its own between steps, the next step unable to start until it has passed
(a screed drying before the flooring). The houses (DSLIB construction) record each activity's start and its working
hours, so the gap on each arc of the process, from the source step's end to the target's first start, can be read:
the source's end its records' starts plus their working days (8 hours a day, weekends off).

For each arc the houses take: the gap's median and spread in calendar days, and the share of the house's calendar
span it takes. Each gap forecast leave-one-out, the other houses' median gap on the arc, against none (the model
today, which accumulates the steps' own time only): the error in days. For the drying arcs, whether the gap follows
the season (the month the source step ended): with 16 houses, a reading, not a test.

With planned (2026-12-30, data/dslib-construction/testing-ideas.md, Planned lags): the lags the baseline schedules set
on their links (a wait of two weeks, an overlap of one), which could not be told from the gaps without them. Each
finish-to-start link between an activity of one step and one of another, its lag in working days (a week 5, a day 1),
the longest where a house has several on an arc; the gap read in working days (the weekdays strictly between the
source's end and the target's start, an overlap counted back from the source's end). On each house and arc with a
planned lag, the gap forecast three ways: the planned lag, none (the model today) and the other houses' median gap on
the arc (leave-one-out); the median absolute error of each in working days, arc by arc and over every one, and how
often the plan is the closest. The drying arcs marked: a planned lag there is the product's own time, set ahead.

   py -m testing.forecasting.lags [planned]     writes data/dslib-construction/prospectingclaude/lags[-planned].txt"""

import math
import re
import statistics as st
import sys
from datetime import date, timedelta

import business
from simulation import results

DATASET = "dslib-construction"
DRYING = [("screed", "flooring"), ("plaster", "plaster-finish"), ("plaster", "painting"), ("foundations", "shell")]


def working_end(a, days):
    """The date a run of days working days starting on a ends, weekends skipped."""
    d, left = a, max(1, days)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    while left > 1:
        d += timedelta(days=1)
        if d.weekday() < 5:
            left -= 1
    return d


def spans(M):
    """{(house, step): (first start, end)}, calendar dates, the end the latest record's start plus its working days."""
    out = {}
    for r in M["trace"]:
        if r.metric != "duration" or not r.time:
            continue
        a = date.fromisoformat(str(r.time)[:10])
        b = working_end(a, math.ceil(r.value / 8))
        k = (r.project, r.step)
        s, e = out.get(k, (a, b))
        out[k] = (min(s, a), max(e, b))
    return out


def main():
    M = business.load_model(DATASET)
    S = spans(M)
    houses = sorted({i for i, _ in S})
    span = {i: (max(e for (h, _), (_, e) in S.items() if h == i) - min(s for (h, _), (s, _) in S.items()
                                                                       if h == i)).days for i in houses}
    arcs = sorted({(a.src, a.tgt) for a in M["G"].arcs if a.src and a.tgt})
    gaps = {}
    for u, v in arcs:
        g = {i: (S[(i, v)][0] - S[(i, u)][1]).days for i in houses
             if (i, u) in S and (i, v) in S}
        if len(g) >= 5:
            gaps[(u, v)] = g
    lines = [f"{DATASET}: {len(houses)} houses, calendar span median {st.median(span.values())} days. Gap on each arc, "
             f"the target's first start less the source's end, in calendar days (negative: overlapping)"]
    lines.append("Arcs with a median gap of 5 days or more: median (quartiles), houses, share of the house's span; "
                 "leave-one-out, the other houses' median gap against none, median absolute error in days")
    rows = []
    for (u, v), g in gaps.items():
        vs = sorted(g.values())
        med = st.median(vs)
        loo = [abs(g[i] - st.median([g[k] for k in g if k != i])) for i in g]
        none = [abs(g[i]) for i in g]                    # no gap forecast: an overlap (below 0) missed by its size too
        rows.append((med, u, v, vs, st.median(loo), st.median(none),
                     st.median(max(0, g[i]) / span[i] for i in g)))
    for med, u, v, vs, loo, none, share in sorted(rows, reverse=True):
        if med >= 5 or (u, v) in DRYING:
            lines.append(f"  {u} -> {v}: {med:.0f} ({vs[len(vs) // 4]} / {vs[3 * len(vs) // 4]}), {len(vs)} houses, "
                         f"{share:.0%} of the span; error, the past median {loo:.0f} against none {none:.0f}"
                         + ("  [drying]" if (u, v) in DRYING else ""))
    lines.append("The drying arcs by the season their source ended (Oct-Mar against Apr-Sep), median gap in days:")
    for u, v in DRYING:
        g = gaps.get((u, v))
        if not g:
            continue
        end = {i: S[(i, u)][1] for i in g}
        cold = [g[i] for i in g if end[i].month in (10, 11, 12, 1, 2, 3)]
        warm = [g[i] for i in g if end[i].month not in (10, 11, 12, 1, 2, 3)]
        lines.append(f"  {u} -> {v}: cold months {st.median(cold) if cold else '-'} (n {len(cold)}), warm "
                     f"{st.median(warm) if warm else '-'} (n {len(warm)})")
    total = [sum(max(0, g[i]) for g in gaps.values() if i in g) for i in houses]
    lines.append(f"Gaps on all arcs, summed along every arc (an upper bound, parallel arcs counted each): median "
                 f"{st.median(total)} days against a span of {st.median(span.values())}")
    text = "\n".join(lines)
    print(text)
    (results(DATASET) / "lags.txt").write_text(text + "\n", encoding="utf-8")


LINK = re.compile(r"(\d+)(FS|SS|FF|SF)([+-][\dwdh ]+)?")
UNIT = {"w": 5, "d": 1, "h": 1 / 8}                      # working days in each of a lag's units


def lag_days(text):
    """A lag's working days, "+1w 3d" 8, "-4d" -4; none 0."""
    if not text:
        return 0.0
    days = sum(int(n) * UNIT[u] for n, u in re.findall(r"(\d+)\s*([wdh])", text))
    return -days if text.strip().startswith("-") else days


def planned_lags(M):
    """{(house, (u, v)): working days}: the baseline schedule's lag on each finish-to-start link from an activity of
       step u to one of step v, the longest where several; links within a step, and of other kinds, left out. The
       activities mapped to steps as the importer maps them (importers.import_dslib_construction)."""
    from importers.import_dslib_construction import PROJECTS, SOURCE, norm, step_of
    from importers.xlsx import workbook
    out = {}
    for code in PROJECTS:
        print(f"reading {code}'s schedule", file=sys.stderr, flush=True)
        house = next(p for p in M["selections"] if p.startswith(code) or code in p)
        _, rows = workbook(next(SOURCE.glob(f"{code}*.xlsx")))
        schedule = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None and r[2]]
        codes = [str(r[2]) for r in schedule]
        phase = {str(r[2]): norm(r[1]) for r in schedule if str(r[2]).count(".") == 1}
        step = {str(r[0]): step_of(norm(r[1]), phase.get(".".join(str(r[2]).split(".")[:2])))
                for r in schedule if not any(c.startswith(str(r[2]) + ".") for c in codes)}
        for r in schedule:
            v = step.get(str(r[0]))
            for m in LINK.finditer(str(r[3] or "")):
                u = step.get(m.group(1))
                if v and u and u != v and m.group(2) == "FS":
                    k = (house, (u, v))
                    out[k] = max(out.get(k, -math.inf), lag_days(m.group(3)))
    return out


def working_gap(end, start):
    """Working days from a source's last day to a target's first: the weekdays strictly between them, or, where the
       target began on or before the source's last day, the weekdays from its start to that day, counted back."""
    a, b, sign = (end, start, 1) if start > end else (start, end, -1)
    first, last = (a + timedelta(days=1), b - timedelta(days=1)) if sign > 0 else (a, b)
    return sign * sum((first + timedelta(days=k)).weekday() < 5 for k in range((last - first).days + 1))


def planned():
    M = business.load_model(DATASET)
    S, plan = spans(M), planned_lags(M)
    gap = {}
    for (i, (u, v)) in {k for k in plan} | {(i, (a.src, a.tgt)) for a in M["G"].arcs if a.src and a.tgt
                                             for i in {h for h, _ in S}}:
        if (i, u) in S and (i, v) in S:
            gap[(i, (u, v))] = working_gap(S[(i, u)][1], S[(i, v)][0])
    lines = [f"{DATASET}: the lags planned on finish-to-start links between steps, against the gaps recorded, in "
             f"working days; {len(plan)} house-arcs linked, {sum(1 for x in plan.values() if x)} with a lag"]
    rows = []                                            # (arc, error of the plan, of none, of the others' median)
    for (i, arc), lag in sorted(plan.items()):
        if not lag or (i, arc) not in gap:
            continue
        others = [g for (h, a), g in gap.items() if a == arc and h != i]
        if not others:
            continue
        y = gap[(i, arc)]
        rows.append((arc, abs(y - lag), abs(y), abs(y - st.median(others)), lag, y))
    if not rows:
        lines.append("  no house-arc with a planned lag and a recorded gap")
    for arc in sorted({r[0] for r in rows}):
        v = [r for r in rows if r[0] == arc]
        lines.append(f"  {arc[0]} -> {arc[1]} ({len(v)} houses): planned {st.median(r[4] for r in v):+.0f}, recorded "
                     f"{st.median(r[5] for r in v):+.0f}; error, the plan {st.median(r[1] for r in v):.0f}, none "
                     f"{st.median(r[2] for r in v):.0f}, the others' median {st.median(r[3] for r in v):.0f}"
                     + ("  [drying]" if arc in DRYING else ""))
    if rows:
        best = sum(r[1] < min(r[2], r[3]) for r in rows)
        lines.append(f"  over all {len(rows)}: median absolute error, the plan {st.median(r[1] for r in rows):.1f}, "
                     f"none {st.median(r[2] for r in rows):.1f}, the others' median {st.median(r[3] for r in rows):.1f};"
                     f" the plan the closest on {best}")
    text = "\n".join(lines)
    print(text)
    (results(DATASET) / "lags-planned.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    planned() if sys.argv[1:] == ["planned"] else main()
