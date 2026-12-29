"""Product lags: a product carrying time of its own between steps, the next step unable to start until it has passed
(a screed drying before the flooring). The houses (DSLIB construction) record each activity's start and its working
hours, so the gap on each arc of the process, from the source step's end to the target's first start, can be read:
the source's end its records' starts plus their working days (8 hours a day, weekends off).

For each arc the houses take: the gap's median and spread in calendar days, and the share of the house's calendar
span it takes. Each gap forecast leave-one-out, the other houses' median gap on the arc, against none (the model
today, which accumulates the steps' own time only): the error in days. For the drying arcs, whether the gap follows
the season (the month the source step ended): with 16 houses, a reading, not a test.

   py -m testing.forecasting.lags      writes data/dslib-construction/prospectingclaude/lags.txt"""

import math
import statistics as st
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


if __name__ == "__main__":
    main()
