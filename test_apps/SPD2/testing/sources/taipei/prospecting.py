"""Taipei buildings: exploratory tests for SNN, run through simulation.prospecting (py -m simulation.prospecting
taipei-...). Each one question, on the importer's records (data/taipei/RATIONALE.md) or, where the specification does
not hold it, the source permits."""

import re
import statistics as st
from collections import Counter, defaultdict

from simulation.outcomes import load, residuals, root, within
from simulation.prospecting import pct
from simulation.scoring import shown, spearman
from testing.sources.taipei import district

DATASET = "taipei"
MONTH = 365.25 / 12
LEAST = 20                                               # buildings a group needs to be shown
SHUFFLES = 200


def _days(M):
    """{project: {step: days}}."""
    out = defaultdict(dict)
    for r in M["trace"]:
        if r.metric == "days":
            out[r.project][r.step] = r.value
    return out


def _build(M, years=False):
    """[(project, contractor, start, residual)] at Build, against the model's forecast (simulation.outcomes); with
       years, each less the median of its year's (simulation.outcomes within, the year of the first record)."""
    start = {r.project: str(r.time) for r in M["trace"] if r.step == "build" and r.time}
    res = residuals(M, DATASET)
    if years:
        res = within(M, DATASET, res, "band")
    return [(p, who, start.get(p, ""), e) for p, s, who, e in res if s == "build"]


def deadlines():
    """Whether the Act's limits are followed, and whether work bunches at them. Start work: the share started within
       the 6 months allowed, and within the 9 once extended, and the buildings starting in the month before 6 months
       against the month after. Build: its days against the months the permit allows, the share over, over by more
       than the one-year extension, and the buildings finishing in the last tenth before the limit against the first
       tenth after; by five-year band. And the counts month by month and tenth by tenth about each limit (2026-12-18),
       as they fall with time anyway: bunching is a fall at the limit steeper than those either side. SNN: a
       rule read from the trace, and a deadline shaping the work."""
    M = load(DATASET)
    days = _days(M)
    start = [d["start"] for d in days.values() if "start" in d]
    before = sum(6 * MONTH - MONTH < x <= 6 * MONTH for x in start)
    after = sum(6 * MONTH < x <= 7 * MONTH for x in start)
    share = lambda months: pct(sum(x <= months * MONTH for x in start) / len(start))
    print(f"{DATASET}: Start work, {len(start)} buildings; within 6 months {share(6)}, within 9 {share(9)}; in the "
          f"month before 6 months {before}, the month after {after}")

    def falls(counts):
        """Each count over the one before, so a fall at the limit reads against the falls either side of it."""
        return ", ".join(f"{b} ({b / a:.2f})" if a else f"{b}" for a, b in zip([0] + counts, counts))
    print(f"  started in each month from the 3rd to the 12th, and that over the month before's (a limit falls after the "
          f"6th and the 9th): {falls([sum((k - 1) * MONTH < x <= k * MONTH for x in start) for k in range(3, 13)])}")
    bands = defaultdict(list)
    for p, d in days.items():
        allowed = root(M, p).get("months allowed")
        if allowed and "build" in d:
            bands[p.split("-")[0]].append(d["build"] / (allowed * MONTH))
    every = [x for v in bands.values() for x in v]
    print(f"  Build against the months allowed, {len(every)} buildings: median {st.median(every):.2f} of them; over "
          f"{pct(sum(x > 1 for x in every) / len(every))}; in the last tenth before the limit "
          f"{sum(0.9 < x <= 1 for x in every)}, the first tenth after {sum(1 < x <= 1.1 for x in every)}")
    print(f"  finished in each tenth of the months allowed from the 6th to the 15th, and that over the tenth before's "
          f"(the limit falls after the 10th): "
          f"{falls([sum((k - 1) / 10 < x <= k / 10 for x in every) for k in range(6, 16)])}")
    by = defaultdict(list)
    for year, xs in bands.items():
        by[(int(year) + 1911) // 5 * 5].extend(xs)
    for y in sorted(by):
        xs = by[y]
        if len(xs) >= LEAST:
            print(f"  {y} to {y + 4}: {len(xs)} buildings, median {st.median(xs):.2f}, over "
                  f"{pct(sum(x > 1 for x in xs) / len(xs))}, last tenth before {sum(0.9 < x <= 1 for x in xs)}, "
                  f"first after {sum(1 < x <= 1.1 for x in xs)}")


def allowance():
    """Whether the months allowed say anything the building does not. Taipei's rule gives 4 months a basement level and 3
       a storey (Building Management Ordinance, Art 12): the share of new buildings it gives exactly, by five years;
       the months a level and a storey the buildings took, by least squares; the share of the allowance taken by
       basement depth and by height, which would be level if the rule fitted the work; and the forecasts with the
       months allowed read and without."""
    from simulation.prospecting import evaluate, model
    M = load(DATASET)
    days = _days(M)
    rows = []
    for p, S in M["selections"].items():
        v = root(M, p)
        levels = {x.node: x.values.get("levels") or 0 for x in S.instances.values() if x.node in ("basement", "storeys")}
        if v.get("kind") == "New build" and v.get("months allowed") and levels.get("storeys") and "build" in days[p]:
            rows.append((int(p.split("-")[0]) + 1911, levels.get("basement", 0), levels["storeys"],
                         v["months allowed"], days[p]["build"] / MONTH))
    exact = lambda xs: pct(sum(a == 4 * b + 3 * u for _, b, u, a, _ in xs) / len(xs))
    print(f"{DATASET}: {len(rows)} new buildings; the rule gives the months allowed exactly on {exact(rows)}")
    by = defaultdict(list)
    for r in rows:
        by[r[0] // 5 * 5].append(r)
    print("  by permit year: " + ", ".join(f"{y} to {y + 4} {exact(xs)} of {len(xs)}" for y, xs in sorted(by.items())
                                           if len(xs) >= LEAST))
    import numpy as np
    fit, *_ = np.linalg.lstsq(np.array([[1, b, u] for _, b, u, _, _ in rows], float),
                              np.array([m for *_, m in rows], float), rcond=None)
    print(f"  the months taken, least squares: {fit[0]:.1f}, and {fit[1]:.1f} a basement level, {fit[2]:.1f} a storey "
          f"(the rule: 0, 4, 3)")
    for name, group in (("basement levels", lambda r: min(int(r[1]), 5)),
                        ("storeys", lambda r: next(h for h in (3, 5, 7, 10, 14, 99) if r[2] <= h))):
        cells = defaultdict(list)
        for r in rows:
            cells[group(r)].append(r[4] / r[3])
        print(f"  share of the allowance taken, by {name}: " + "; ".join(
            f"{'5 or more' if name != 'storeys' and g == 5 else 'over 14' if g == 99 else f'to {g}' if name == 'storeys' else g}"
            f" ({len(xs)}) median {st.median(xs):.2f}, over {pct(sum(x > 1 for x in xs) / len(xs))}"
            for g, xs in sorted(cells.items()) if len(xs) >= LEAST))
    evaluate(DATASET, "evaluation-days-with-allowance", "days", 300)
    with model(uses={**M["uses"], "days": set(M["uses"]["days"]) - {("building", "months allowed")}}):
        evaluate(DATASET, "evaluation-days-without-allowance", "days", 300)


def batch():
    """Whether building several at once saves time: Build's days, its days a building and its residual against the
       forecast (which reads the count of buildings) by the buildings a permit covers, within the main use, homes.
       SNN: the batch size as an optimisation point (the trees' block pruning)."""
    M = load(DATASET)
    days = _days(M)
    res = {p: e for p, _, _, e in _build(M)}
    groups = defaultdict(list)
    for p, d in days.items():
        v = root(M, p)
        n = v.get("buildings") or 1
        if "build" in d and v.get("main use") == "Homes" and v.get("kind") == "New build":
            groups["1" if n == 1 else "2" if n == 2 else "3 to 5" if n <= 5 else "6 or more"].append(
                (d["build"], d["build"] / n, res.get(p)))
    print(f"{DATASET}: new homes, Build by the buildings the permit covers: median days, days a building, residual "
          f"against the forecast (log)")
    for g in ("1", "2", "3 to 5", "6 or more"):
        xs = groups[g]
        if len(xs) >= LEAST:
            rs = [r for *_, r in xs if r is not None]
            print(f"  {g}: {len(xs)} permits, {st.median(x for x, _, _ in xs):.0f} days, "
                  f"{st.median(y for _, y, _ in xs):.0f} a building, residual {st.median(rs):+.2f}")


def learning():
    """Whether a contractor gets quicker with experience: each Build's residual against the forecast by the
       contractor's buildings started before it, across contractors, and within each contractor with 10 or more the
       rank correlation of residual with order (the median), so the firms that build more are not read as learning.
       Then the same with the years held, each residual less its year's median (2026-12-18), as Build lengthened for
       every firm over the years. SNN: learning through the firm (the trees found none through a contract)."""
    M = load(DATASET)
    for years in (False, True):
        rows = sorted(_build(M, years), key=lambda x: x[2])
        seen, bands, own = Counter(), defaultdict(list), defaultdict(list)
        for p, who, _, e in rows:
            k = seen[who]
            bands["first" if k == 0 else "2nd to 5th" if k < 5 else "6th to 20th" if k < 20 else "21st on"].append(e)
            own[who].append(e)
            seen[who] += 1
        print(f"{DATASET}: Build's residual against the forecast (log){', the years held' if years else ''}, by the "
              f"contractor's buildings before it, {len(rows)} buildings")
        for b in ("first", "2nd to 5th", "6th to 20th", "21st on"):
            if len(bands[b]) >= LEAST:
                print(f"  {b}: {len(bands[b])}, median {st.median(bands[b]):+.2f}")
        trends = [spearman(list(range(len(v))), v) for v in own.values() if len(v) >= 10]
        trends = [t for t in trends if t is not None]
        print(f"  within a contractor ({len(trends)} with 10 or more): residual against order, median rank "
              f"correlation {shown(st.median(trends))}, {pct(sum(t < 0 for t in trends) / len(trends))} getting "
              f"quicker")


INCENTIVES = {"urban renewal": r"都市更新", "unsafe old building": r"危老|危險及老舊", "green label": r"綠建築標章",
              "smart building": r"智慧建築", "floor area bonus": r"容積獎勵"}


def incentives():
    """Whether a scheme spreads through the firms who work together: each incentive the permit's notes name (the
       owner's and designer's choice, not a rule every building meets) by five-year band; then, permit by permit in
       time, a designer not yet using it is exposed where a contractor it worked with before has used it; the share
       of such designers' permits using it, exposed against not, within each year and the designer's size (permits
       before), pooled (each weighted by its permits), against the contractors shuffled among each year's permits
       (2026-12-18). SNN: diffusion through contact, the hospital's test with firms."""
    _incentives()


def incentives_placebo():
    """The timing placebo for incentives (2026-12-22, after a review: firms that work together may share a market, so
       the lift may be the market's, not contact's). Among the designers not exposed through a contractor they have
       worked with, exposed instead where a contractor they will work with later, but have not yet, has used the
       scheme: contact cannot have passed it on, a shared market could. The same strata, pooling and shuffles, with
       and without the district. Pass mark, fixed before its first run: for each scheme where the real exposure gave
       p 0.05 or under, the placebo's lift is under half the real one or its p above 0.05; contact is then told
       apart from a shared market for that scheme."""
    _incentives(placebo=True)


def _incentives(placebo=False):
    from importers.import_taipei import BUILDING, field, permit, records
    M = load(DATASET)
    who = {}
    for r in M["trace"]:
        if r.agents and len(r.agents) == 1 and r.step in ("apply", "build"):
            who.setdefault(r.project, {})[r.step] = next(iter(r.agents))
    named = {}
    for r in records(BUILDING):
        p = permit(field(r, "執照號碼"))
        if p in who:
            notes = " ".join(re.findall(r"<備註說明>(.*?)</備註說明>", r, re.S))
            named[p] = {k for k, x in INCENTIVES.items() if re.search(x, notes)}
    order = sorted(named, key=lambda p: (int(p.split("-")[0]), int(p.split("-")[1])))
    print(f"{DATASET}: {len(order)} buildings with their designer and contractor; the incentives the permit names")
    band = lambda p: (int(p.split("-")[0]) + 1911) // 5 * 5
    count = Counter(band(p) for p in order)
    for k in INCENTIVES:
        share = Counter(band(p) for p in order if k in named[p])
        print(f"  {k}: " + ", ".join(f"{y} {pct(share[y] / count[y])}" for y in sorted(count)))
    place = district()

    def gap(k, builder, where=False):
        """The pooled gap in uptake, exposed less not, within (year, the designer's permits before: 1 to 2, 3 to 9,
           10 or more, so a larger designer's wider exposure is held; with where, the district too, so a market
           firms share is held), and the strata read."""
        used, partners, done = set(), defaultdict(set), Counter()
        cells = defaultdict(lambda: [[0, 0], [0, 0]])
        later = defaultdict(list)                        # placebo: each designer's contractors in order, to come
        if placebo:
            for p in order:
                d = who[p].get("apply")
                if d and builder[p]:
                    later[d].append(builder[p])
        for p in order:
            d, c = who[p].get("apply"), builder[p]
            if placebo and d and c:
                later[d].pop(0)                          # this permit's contractor no longer to come
            if d and d not in used:
                size = "1 to 2" if done[d] < 3 else "3 to 9" if done[d] < 10 else "10 or more"
                exposed = int(any(x in used for x in partners[d]))
                if placebo:                              # unexposed by contact; exposed by those to come alone
                    exposed = None if exposed else int(any(x in used and x not in partners[d] for x in later[d]))
                key = (p.split("-")[0], size, place(p) if where else None)
                if exposed is not None:
                    cells[key][exposed][0] += 1
                    cells[key][exposed][1] += k in named[p]
            if k in named[p]:
                used.update(x for x in (d, c) if x)
            if d:
                done[d] += 1
                if c:
                    partners[d].add(c)
        rates = [(n0 + n1, a1 / n1 - a0 / n0) for (n0, a0), (n1, a1) in cells.values() if n0 >= 10 and n1 >= 10]
        return (sum(w * g for w, g in rates) / sum(w for w, _ in rates) if rates else None), len(rates)

    import random
    rng = random.Random(0)
    real = {p: who[p].get("build") for p in order}
    years = defaultdict(list)
    for p in order:
        years[p.split("-")[0]].append(p)
    print(f"  designers not yet using a scheme, exposed (a contractor they worked with before had used it) against "
          f"not, within the year and the designer's size; against contractors shuffled among the year's permits "
          f"({SHUFFLES} times), the share as high (p)" if not placebo else
          f"  placebo: designers not yet using a scheme and not exposed through a contractor they worked with, exposed "
          f"where a contractor they will work with later (not yet) had used it, against not; within the year and the "
          f"designer's size; against contractors shuffled among the year's permits ({SHUFFLES} times), the share as "
          f"high (p)")
    for where in (False, True):
        print(f"  within the year and the designer's size{', and the district' if where else ''}:")
        for k in INCENTIVES:
            g, n = gap(k, real, where)
            if g is None:
                print(f"    {k}: too few strata with 10 or more designers both exposed and not")
                continue
            beat = 0
            for _ in range(SHUFFLES):
                builder = {}
                for ps in years.values():
                    cs = [real[p] for p in ps]
                    rng.shuffle(cs)
                    builder.update(zip(ps, cs))
                s, _ = gap(k, builder, where)
                beat += s is not None and s >= g
            print(f"    {k}: {g * 100:+.1f} points in uptake ({n} strata), shuffles as high {beat} of {SHUFFLES} "
                  f"(p {(beat + 1) / (SHUFFLES + 1):.3f})")
