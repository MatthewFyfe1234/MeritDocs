"""Whether trouble at a step shows in one record or only in several together (2026-12-20), for SNN's immune system, where
"a record well outside" the forecast is the foreign body: the watch of testing.forecasting.decline beside one that reads each
record alone.

The same records, dealt afresh within each step, and the same looks. At each look and step:

   several   the mean of the records since three looks ago against what is normal (testing.forecasting.decline Watch)
   one       the furthest single record since the last look, each record's log ratio as it is, its extremes not pulled in

Each reading is judged against its own usual over NULLS worlds with nothing wrong. Each step then has a limit of its own,
all at the same rank of their highest readings in LIMITS more such worlds, so that a watch raises a false alarm in 5% of
them over every step and the whole watch; the rate is checked on NULLS fresh ones. Then, over WORLDS worlds for
each step holding SHARE or more of the total, two kinds of trouble:

   a slow decline   the step's records rising steadily to DECLINES more (in log) by the last date, as there
   a sudden fault   from a date at random, FAULTS: so many of the step's records in a row longer by so much (in log)

How often each watch raises its first alarm at the right step (for a fault, within three looks of it), and for a decline
how far through the watch.

"clustered" (2026-12-22, after a review, as testing.forecasting.decline clustered): the records dealt with each agent's level
at a step and its quarterly spells kept (simulation.outcomes clustered), so the worlds with nothing wrong are as lumpy as
the records. Pass mark, fixed before its first run: several records still catch the 65% decline in 80% of worlds or
more at three quarters or more of the steps where the plain run caught it so.

   py -m testing.forecasting.one_or_several <dataset>|all [clustered]     writes the dataset's section of
                                                     data/prospectingclaude/one-or-several.txt"""

import bisect
import math
import random
import statistics as st
import sys

import preparation
from simulation import across
from simulation.agent_view import expected, units
from simulation.dated import centred
from testing.forecasting.decline import BEFORE, DECLINES, LEAST, LOOKS, NULLS, QUARTER, RATE, SHARE, WORLDS, Watch, first_over
from testing.agents.group_rating import DATASETS
from simulation.outcomes import PAPERWORK, clustered, load
from simulation.progress import Progress

FAULTS = ((1, math.log(5)), (1, math.log(20)), (10, math.log(2)), (10, math.log(5)), (50, math.log(2)))
WATCHES, LIMITS = ("several", "one"), 1000


def run(dataset, say, kept=False):
    metric, M = DATASETS[dataset], load(dataset)
    work = [u for u in units(M, metric, field=None) if u[1] not in PAPERWORK.get(dataset, ())]
    ends = preparation.step_times(M)
    fore = expected(M, metric, [(p, s) for p, s, *_ in work], f"{dataset} {metric}")
    raw = sorted(((p, s, None, str(ends[p, s][1]), math.log(v / fore[p, s])) for p, s, _, _, v in work
                  if fore.get((p, s), 0) > 0 and (p, s) in ends), key=lambda r: (r[3], r[:2]))
    place = {}                                           # step: its records, as places in raw
    for k, r in enumerate(raw):
        place.setdefault(r[1], []).append(k)
    pulled = [r[4] for r in centred(raw)]
    as_is = [0.0] * len(raw)
    for s, ks in place.items():
        mid = st.median(raw[k][4] for k in ks)
        for k in ks:
            as_is[k] = raw[k][4] - mid
    times = [r[3] for r in raw]
    start, rest = times[int(BEFORE * len(times))], times[int(BEFORE * len(times)):]
    looks = [rest[min(len(rest) - 1, (k + 1) * len(rest) // LOOKS)] for k in range(LOOKS)]
    watches, spans = {}, {}
    for s, ks in place.items():
        mine = [times[k] for k in ks]
        if len(ks) >= LEAST and (w := Watch(mine, start, looks)).on:
            edges = [w.n] + [max(w.n, bisect.bisect_right(mine, t)) for t in looks]
            watches[s], spans[s] = w, list(zip(edges, edges[1:]))
    size = {s: sum(fore[raw[k][:2]] for k in place[s]) for s in place}
    share = {s: size[s] / sum(size.values()) for s in place}
    tested = sorted((s for s in watches if share[s] >= SHARE), key=lambda s: -share[s])

    if kept:
        from datetime import datetime
        doer = {(p, s): who for p, s, who, *_ in units(M, metric)}     # the one agent of each project step
        groups = [doer.get(r[:2], r[:2]) for r in raw]
        spells = [datetime.fromisoformat(r[3][:10]).toordinal() // QUARTER for r in raw]
        steps_of = [r[1] for r in raw]

    def read(seed, at=None, more=None):
        """{watch: {step: its looks}}, each step's records dealt afresh, more(j) added to the j-th of the step at; kept,
           dealt with each agent's level and spells kept, the same dealing for both watches."""
        rng, out = random.Random(seed), {name: {} for name in WATCHES}
        if kept:
            several = clustered(steps_of, groups, pulled, random.Random(seed), spells)
            one = clustered(steps_of, groups, as_is, random.Random(seed), spells)
        for s, w in watches.items():
            order = place[s][:]
            if not kept:
                rng.shuffle(order)
            add = [more(j) for j in range(len(order))] if s == at else [0.0] * len(order)
            got = (several, one) if kept else (pulled, as_is)
            out["several"][s] = w.above([got[0][k] + x for k, x in zip(order, add)])
            alone = [got[1][k] + x for k, x in zip(order, add)]
            out["one"][s] = [max(alone[a:b]) if b > a else None for a, b in spans[s]]
        return out

    kinds = [("decline", d) for d in DECLINES] + [("fault", f) for f in FAULTS]
    bar = Progress(f"{dataset} worlds", 2 * NULLS + LIMITS + len(tested) * len(kinds) * WORLDS)
    seen = {}
    for n in range(NULLS):
        bar.step()
        for name, steps in read(f"usual {n}").items():
            for s, zs in steps.items():
                for k, z in enumerate(zs):
                    if z is not None:
                        seen.setdefault((name, s, k), []).append(z)
    usual = {at: (st.fmean(v), st.pstdev(v) or 1.0) for at, v in seen.items()}

    def judged(*how):
        return {name: {s: [None if z is None or (name, s, k) not in usual else
                           (z - usual[name, s, k][0]) / usual[name, s, k][1] for k, z in enumerate(zs)]
                       for s, zs in steps.items()} for name, steps in read(*how).items()}

    # each step's highest reading in each world, so its limit is its own: one step's extreme records hide no other's
    highest = {name: {s: [] for s in watches} for name in WATCHES}
    top = lambda zs: max((z for z in zs if z is not None), default=-math.inf)
    for n in range(LIMITS):
        bar.step()
        for name, steps in judged(f"null {n}").items():
            for s, zs in steps.items():
                highest[name][s].append(top(zs))
    limit = {}
    for name, by in highest.items():                     # every step at the same rank, the lowest keeping to RATE
        ranked = {s: sorted(v, reverse=True) for s, v in by.items()}
        for k in range(LIMITS):
            at = {s: v[k] for s, v in ranked.items()}
            if k and sum(any(by[s][n] > at[s] for s in by) for n in range(LIMITS)) > RATE * LIMITS:
                break
            limit[name] = at
    false = {name: 0 for name in WATCHES}
    for n in range(NULLS):
        bar.step()
        for name, steps in judged(f"fresh {n}").items():
            false[name] += any(top(zs) > limit[name][s] for s, zs in steps.items())
    say(f"{dataset} {metric}: {len(raw)} records, {len(watches)} steps watched, trouble planted at {len(tested)}; "
        "false alarms on fresh worlds with nothing wrong: "
        + ", ".join(f"{name} {false[name] / NULLS:.0%}" for name in WATCHES))
    position = {s: [k / len(raw) for k in place[s]] for s in tested}
    for kind, how in kinds:
        if kind == "decline":
            say(f"  a decline to {math.exp(how) - 1:.0%} longer by the last date")
        else:
            say(f"  a fault: {how[0]} record{'s' if how[0] > 1 else ''} in a row {math.exp(how[1]):.0f} times as long")
        for s in tested:
            caught = {name: [] for name in WATCHES}
            for w in range(WORLDS):
                bar.step()
                if kind == "decline":
                    more, since = (lambda j: how * max(0.0, (position[s][j] - BEFORE) / (1 - BEFORE))), 0
                else:
                    first, last = spans[s][0][0], spans[s][-1][1]
                    begin = random.Random(f"at {s} {w}").randrange(first, max(first + 1, last - how[0] + 1))
                    more = lambda j: how[1] if begin <= j < begin + how[0] else 0.0
                    since = next(k for k, (_, b) in enumerate(spans[s]) if begin < b)
                for name, steps in judged(f"{s} {w}", s, more).items():
                    # an alarm raised before the fault is a false one, whichever the step, and is not read here
                    firsts = {t: k + since for t, zs in steps.items()
                              if (k := first_over(zs[since:], limit[name][t])) is not None}
                    k = firsts.get(s)
                    right = k is not None and k == min(firsts.values()) and (kind == "decline" or k <= since + 3)
                    caught[name].append(k if right else None)
            cell = lambda v: f"{sum(x is not None for x in v) / len(v):.0%}" + (
                f", {(st.median(x for x in v if x is not None) + 1) / LOOKS:.0%} through"
                if kind == "decline" and any(x is not None for x in v) else "")
            say(f"    {s} ({share[s]:.0%} of the total, {len(place[s])} records): "
                + "; ".join(f"{name} {cell(caught[name])}" for name in WATCHES))


def main(which, *how):
    runs = [d for d in DATASETS if d != "mimic-iv-hospital"]          # its dates are shifted
    if which not in ("all", *runs):
        sys.exit(f"one_or_several: {which} is not one of {', '.join(runs)}")
    kept = "clustered" in how
    for dataset in runs:
        if which in ("all", dataset):
            with across("one-or-several.txt", f"{dataset} clustered" if kept else dataset, runs):
                run(dataset, lambda s="": print(s, flush=True), kept)


if __name__ == "__main__":
    main(*sys.argv[1:])
