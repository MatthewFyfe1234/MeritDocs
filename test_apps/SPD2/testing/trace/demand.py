"""Whether the projects awarded forecast which trades will be needed (2026-12-20), for SNN's demand in aggregate: Washington's
public works, every project in the importer's extract, the one source with many projects drawing on the same trades. No
shortage is recorded, so this is the work to come and not whether anyone was short.

At the start of each quarter from FIRST to LAST, for each trade (the model's components) with EACH or more jobs a quarter
on average, the jobs that will start in the quarter, a job being one trade's work on one project:

   the awards     each project awarded and without the trade so far, at the chance that such a one starts it within
                  a quarter: by its age since the award, the contract's amount in thirds, and whether an intent naming the
                  trade had been filed, learnt from the quarters already over, mixed with the trade's at that age and
                  intent at h / (h + k); with the jobs started on projects not yet awarded taken as last year's same
                  quarter's
   last quarter   as many as started in it
   last year      as many as in the same quarter a year before
   both           last year's, times this year's last quarter over the same one a year before

The average miss in log, each less last year's with its 95% interval over the quarters resampled; and for which trades
demand grows most: the rank correlation over the trades of the growth forecast with the growth that came, against the same
quarter a year before, the mean over the quarters (last year's way forecasts none). The two are each taken over half of
last year's projects, dealt apart SPLITS ways, as over the same count its noise would raise the correlation by itself.

   py -m testing.trace.demand washington     writes data/prospectingclaude/demand.txt"""

import hashlib
import math
import statistics as st
import sys
from datetime import date, timedelta

from business.implementation.contexts import CONTEXT_K
from importers.import_washington import component, read
from simulation import across
from simulation.progress import Progress
from simulation.scoring import interval, shown, spearman

FIRST, LAST, EACH, OLDEST, SPLITS = (2021, 1), (2024, 4), 30, 12, 20
WAYS = ("the awards", "last quarter", "last year", "both")


def opening(q):
    """The first day of quarter (year, 1 to 4)."""
    return date(q[0], 3 * q[1] - 2, 1)


def after(q, k):
    n = q[0] * 4 + q[1] - 1 + k
    return n // 4, n % 4 + 1


def run(say):
    jobs, planned, projects = {}, {}, {}                 # (project, trade): its first day; first intent; project: (award, amount)
    for p, o in read()["projects"].items():
        if not o["award"]:
            continue
        prime = o["intents"].get(o["prime intent"])
        projects[p] = (date.fromisoformat(o["award"]), (prime or {}).get("amount"))
        for i in o["intents"].values():
            if i["received"]:
                for x in i["planned"]:
                    at, day = (p, component(x["trade"])), date.fromisoformat(i["received"])
                    planned[at] = min(planned.get(at, day), day)
        for a in o["affidavits"]:
            if a["start"] and a["end"]:
                for t in a["trades"]:
                    at, day = (p, component(t)), date.fromisoformat(a["start"])
                    if day >= projects[p][0]:
                        jobs[at] = min(jobs.get(at, day), day)
    amounts = sorted(x for _, x in projects.values() if x)
    cuts = (amounts[len(amounts) // 3], amounts[2 * len(amounts) // 3])
    third = {p: None if not x else sum(x > c for c in cuts) for p, (_, x) in projects.items()}
    first = after(FIRST, -5)
    quarters = [after(first, k) for k in range((LAST[0] - first[0]) * 4 + LAST[1] - first[1] + 1)]
    days = {q: (opening(q), opening(after(q, 1))) for q in quarters}
    started, trades = {}, {}
    which = lambda day: (day.year, (day.month - 1) // 3 + 1)
    for (p, c), day in jobs.items():
        q = which(day)
        started[c, q] = started.get((c, q), 0) + 1
        trades[c] = trades.get(c, 0) + (FIRST <= q <= LAST)
    trades = sorted(c for c, n in trades.items() if n >= EACH * 16)
    fresh = {}                                           # (trade, quarter): jobs on projects awarded within the quarter
    for (p, c), day in jobs.items():
        if which(projects[p][0]) == which(day):
            fresh[c, which(day)] = fresh.get((c, which(day)), 0) + 1
    halves = {}                                          # (trade, quarter, split, side): (jobs, those fresh)
    for (p, c), day in jobs.items():
        sides = int.from_bytes(hashlib.blake2b(p.encode(), digest_size=8).digest(), "big")      # a bit a split
        for k in range(SPLITS):
            at = (c, which(day), k, sides >> k & 1)
            n, m = halves.get(at, (0, 0))
            halves[at] = (n + 1, m + (which(projects[p][0]) == which(day)))
    by_award = sorted((a, p) for p, (a, _) in projects.items())

    def waiting(q):
        """Each project awarded before the quarter and each trade it has not started, as (trade, class, project)."""
        a = days[q][0]
        for award, p in by_award:
            if award >= a:
                break
            age = (a - award) // timedelta(days=91)
            if age > OLDEST:
                continue
            for c in trades:
                day = jobs.get((p, c))
                if day is None or day >= a:
                    named = planned.get((p, c))
                    yield c, (c, age, named is not None and named < a), third[p], day is not None and day < days[q][1]

    seen, wide, got, bar = {}, {}, {}, Progress("washington quarters", len(quarters))
    for q in quarters:
        bar.step()
        here = list(waiting(q))
        if q >= FIRST:
            hope = {c: float(fresh.get((c, after(q, -4)), 0)) for c in trades}
            for c, at, size, _ in here:
                n, k = seen.get((at, size), (0, 0))
                m, j = wide.get(at, (0, 0))
                base = j / m if m else 0.0
                w = n / (n + CONTEXT_K)
                hope[c] += w * (k / n if n else 0.0) + (1 - w) * base
            for c in trades:
                a, last, year, then = (started.get((c, after(q, -k)), 0) for k in (0, 1, 4, 5))
                if min(a, last, year, then) > 0 and hope[c] > 0:
                    got.setdefault(q, {})[c] = (a, {"the awards": hope[c], "last quarter": last, "last year": year,
                                                    "both": year * last / then})
        for c, at, size, came in here:                   # the quarter over, learnt from for the next
            n, k = seen.get((at, size), (0, 0))
            seen[at, size] = (n + 1, k + came)
            n, k = wide.get(at, (0, 0))
            wide[at] = (n + 1, k + came)
    cases = list(got.values())
    say(f"washington: {len(projects)} projects, {len(trades)} trades, {len(cases)} quarters from {FIRST[0]} to {LAST[0]}; "
        f"{sum(fresh.get((c, q), 0) for q in got for c in trades) / sum(started.get((c, q), 0) for q in got for c in trades):.0%} "
        f"of the jobs on projects awarded within the quarter")
    miss = lambda way, cs: st.fmean(abs(math.log(a / f[way])) for c in cs for a, f in c.values())
    lean = lambda way, cs: st.fmean(math.log(a / f[way]) for c in cs for a, f in c.values())

    grown = {}                                           # (way, quarter): the rank correlation, over the splits

    def of_quarter(way, q, c):
        if (way, q) not in grown:
            rs = []
            for k in range(SPLITS):
                for side in (0, 1):
                    xs, ys = [], []
                    for t, (a, f) in c.items():
                        (n, m), (other, _) = (halves.get((t, after(q, -4), k, x), (0, 0)) for x in (side, 1 - side))
                        told = f["the awards"] - fresh.get((t, after(q, -4)), 0) + 2 * m if way == "the awards" else f[way]
                        base = f["last year"] if way == "both" else 2 * max(n, 0.5)      # both: its growth has no last year
                        xs.append(math.log(max(told, 0.5) / base))
                        ys.append(math.log(a / (2 * max(other, 0.5))))
                    rs.append(spearman(xs, ys))
            rs = [r for r in rs if r is not None]
            grown[way, q] = st.fmean(rs) if rs else None
        return grown[way, q]

    quarter_of = {id(c): q for q, c in got.items()}

    def growth(way, cs):
        found = [x for c in cs if (x := of_quarter(way, quarter_of[id(c)], c)) is not None]
        return st.fmean(found) if found else None
    for way in WAYS:
        line = f"  {way}: an average miss of {math.exp(miss(way, cases)) - 1:.0%}, leaning {lean(way, cases):+.2f}"
        if way != "last year":
            less = lambda cs: miss(way, cs) - miss("last year", cs)
            (a, b), r = interval(cases, less), interval(cases, lambda cs: growth(way, cs))
            line += (f"; less last year's {less(cases):+.3f} in log ({a:+.3f} to {b:+.3f}); which trades grow, rank "
                     f"correlation {shown(growth(way, cases))} ({r[0]:+.2f} to {r[1]:+.2f})")
        say(line)
    for c in trades:
        mine = [{c: x[c]} for x in cases if c in x]
        say(f"    {c} ({st.fmean(x[c][0] for x in mine):.0f} a quarter): " + ", ".join(
            f"{way} {math.exp(miss(way, mine)) - 1:.0%}" for way in WAYS))


def main(which):
    if which not in ("all", "washington"):
        sys.exit(f"demand: {which} is not washington, the one source with many projects drawing on the same trades")
    with across("demand.txt", "washington", ["washington"]):
        run(lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
