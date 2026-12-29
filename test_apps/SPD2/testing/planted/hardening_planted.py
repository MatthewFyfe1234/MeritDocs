"""Practice hardening planted (2026-12-22): a slowing with an agent's size or age, put into real records, and read back
as testing.agents.firm_size reads it, as its real results cannot yet be read either way. Each dataset's residuals against
the model's forecast (simulation.outcomes), dealt afresh among each step's records so neither size nor age does
anything, then one kind of world at a time:

   nothing    no effect: every slope clear of zero is false, 5% expected
   size       the work SLOW longer (in log) for each doubling of the agent's projects in the year before
   age        the same for each doubling of its years in the record plus one

Read as firm_size reads them, the step's level in the year and difficulty band held (testing.agents.hard_cases HARD): the
size across agents, the age across agents, and the age with the size held. Over WORLDS worlds of each: the mean slope
read, in % for a doubling, and the share of worlds clear of zero (its 95% interval over the agents).

Pass mark, fixed before the first run: with nothing planted, each slope clear in 10% of worlds or fewer; the planted one
clear in 80% or more, read within half of its size; the size planted read as age once the size is held in 10% or
fewer. "clustered" (2026-12-22, after a review): each agent's records dealt together, and its departure from its own
level in each year shuffled among its own years at the step (simulation.outcomes clustered), so the intervals face the
agents' differences and their quick and slow spells, which no longer fall when the agent was large or old; the same
pass mark.

"power" (2026-12-22, after a review: "not supported" should become "not testable below this size"): clustered worlds of
a 10% slowing for each doubling, of size and of age in turn, each read's standard error from its 95% interval (its
width over 3.92), and the size the slowing needs to be found four times in five (2.8 standard errors), the error
falling with the square root of the agents: that many agents, and the years of records that would hold them at the
source's rate. Pass mark, fixed before its first run: the source is testable for a 10% slowing where the agents needed
are no more than it has.

   py -m testing.planted.hardening_planted <dataset>|all [clustered|power]     writes the dataset's section of
                                                                    data/prospectingclaude/hardening-planted.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from testing.agents.firm_size import SIZE, measured
from testing.agents.hard_cases import HARD
from testing.agents.learning import slope
from simulation.outcomes import clustered, described, first, load, residuals
from simulation.progress import Progress

WORLDS, SLOW = 40, math.log(1.05)
KINDS = ("nothing", "size", "age")
READS = ("size", "age", "age, size held")


def dealt(res, rng, kept=False, time=None):
    """The residuals dealt afresh among each step's records; kept, with each agent's records and its spells by the
       year moving together (simulation.outcomes clustered)."""
    if kept:
        return clustered([s for _, s, _, _ in res], [who for _, _, who, _ in res], [e for *_, e in res], rng,
                         [time[p][:4] for p, *_ in res])
    by = {}
    for k, (_, s, _, e) in enumerate(res):
        by.setdefault(s, []).append(e)
    for v in by.values():
        rng.shuffle(v)
    taken = {s: iter(v) for s, v in by.items()}
    return [next(taken[s]) for _, s, _, _ in res]


def reads(res, ms, ys, group):
    """{read: (slope, low, high)} as firm_size reads them."""
    out = {}
    rows = [(who, (s, group(p)), m[0], y) for (p, s, who, _), m, y in zip(res, ms, ys) if m[2]]
    who, cell, x, y = zip(*rows)
    out["size"] = slope(x, y, who, cell)
    rows = [(who, (s, group(p)), m[1], y, round(m[0])) for (p, s, who, _), m, y in zip(res, ms, ys) if m[1] is not None]
    if len({r[0] for r in rows}) >= 10:
        who, cell, x, y, held = zip(*rows)
        out["age"] = slope(x, y, who, cell)
        out["age, size held"] = slope(x, y, who, cell, held)
    return out


def run(dataset, say, kept=False):
    M = load(dataset)
    time = first(M)
    name, cuts = HARD[dataset]
    group = lambda p: (time[p][:4], sum((described(M, p, name) or 0) >= c for c in cuts))
    res = [x for x in residuals(M, dataset) if x[0] in time]
    ms, start = measured(res, time)
    together = "; each agent's records dealt together, its yearly spells shuffled among its years" if kept else ""
    say(f"{dataset}: {len(res)} steps, {len({x[2] for x in res})} agents; the year and the {name} band held; "
        f"{math.exp(SLOW) - 1:.0%} longer for each doubling planted; {WORLDS} worlds each{together}")
    bar, told = Progress(f"{dataset} worlds", len(KINDS) * WORLDS), {}
    for kind in KINDS:
        got = {r: [] for r in READS}
        for w in range(WORLDS):
            bar.step()
            rng = random.Random(f"{dataset} {kind} {w}")
            ys = dealt(res, rng, kept, time)
            if kind == "size":
                ys = [y + SLOW * m[0] for y, m in zip(ys, ms)]
            elif kind == "age":
                ys = [y + SLOW * (m[1] or 0.0) for y, m in zip(ys, ms)]
            for r, v in reads(res, ms, ys, group).items():
                got[r].append(v)
        told[kind] = got
        say(f"  {kind} planted: " + "; ".join(
            f"{r} {100 * (math.exp(st.fmean(b for b, _, _ in v)) - 1):+.1f}%, clear in "
            f"{sum(lo > 0 or hi < 0 for _, lo, hi in v) / len(v):.0%}" if v else f"{r} -" for r, v in got.items()))
    clear = lambda v: sum(lo > 0 or hi < 0 for _, lo, hi in v) / len(v) if v else None
    found = lambda v: (clear(v) or 0) >= 0.8 and abs(st.fmean(b for b, _, _ in v) - SLOW) <= SLOW / 2
    ok = (all((clear(v) or 0) <= 0.10 for v in told["nothing"].values())
          and found(told["size"]["size"]) and (not told["age"]["age"] or found(told["age"]["age"]))
          and (clear(told["size"]["age, size held"]) or 0) <= 0.10)
    say(f"  pass mark (nothing read in 10% or fewer; the planted found in 80%+, within half its size; size not read as "
        f"age once held, 10% or fewer): {'passed' if ok else 'not passed'}")


def power(dataset, say, slow=math.log(1.10)):
    """The agents and years a slowing needs to be found four times in five (see "power" above)."""
    M = load(dataset)
    time = first(M)
    name, cuts = HARD[dataset]
    group = lambda p: (time[p][:4], sum((described(M, p, name) or 0) >= c for c in cuts))
    res = [x for x in residuals(M, dataset) if x[0] in time]
    ms, _ = measured(res, time)
    agents = len({x[2] for x in res})
    years = len({time[p][:4] for p, *_ in res})
    say(f"{dataset}: {len(res)} steps, {agents} agents over {years} years; {math.exp(slow) - 1:.0%} longer for each "
        f"doubling planted, clustered worlds, {WORLDS} of them")
    bar = Progress(f"{dataset} worlds", 2 * WORLDS)
    for kind in ("size", "age"):
        got = []
        for w in range(WORLDS):
            bar.step()
            ys = dealt(res, random.Random(f"{dataset} power {kind} {w}"), True, time)
            ys = [y + slow * (m[0] if kind == "size" else (m[1] or 0.0)) for y, m in zip(ys, ms)]
            v = reads(res, ms, ys, group).get(kind)
            if v:
                got.append(v)
        if not got:
            say(f"  {kind}: too few read")
            continue
        m, se = st.fmean(b for b, _, _ in got), st.median((hi - lo) / 3.92 for _, lo, hi in got)
        if m <= 0:
            say(f"  {kind}: read {m:+.3f} against {slow:+.3f} planted, not seen at any size")
            continue
        factor = (2.8 * se / m) ** 2
        say(f"  {kind}: read {m:+.3f} (planted {slow:+.3f}), standard error {se:.3f}; found four times in five with "
            f"{factor * agents:.0f} agents ({factor:.1f} times those here), about {factor * years:.0f} years of records "
            f"at this rate; testable here: {'yes' if factor <= 1 else 'no'}")


def main(which, *how):
    if which not in ("all", *SIZE):
        sys.exit(f"hardening_planted: {which} is not one of {', '.join(SIZE)}")
    kept, sized = "clustered" in how, "power" in how
    for dataset in SIZE:
        if which in ("all", dataset):
            key = f"{dataset} power" if sized else f"{dataset} clustered" if kept else dataset
            with across("hardening-planted.txt", key, list(SIZE)):
                (power if sized else lambda d, say: run(d, say, kept))(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
