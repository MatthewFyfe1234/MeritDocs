"""Whether selection already follows the record (2026-12-18), for TBP's stigmergy: do agents with a better past effect
win more work the next year, within the same step and client? Each project step's residual against the model's
forecast (simulation.outcomes residuals), dated by the project's first record. For each agent working at a step for a
client in a year: its effect, the median of its residuals at the step up to that year's end, every client's, from
PAST or more; and its growth, the log of its steps for that client at that step the next year plus one over this
year's plus one. Within each (client, step, year) cell of three or more agents, both less the cell's median; then:

   follows   the rank correlation of effect against growth over the agent-cells; negative where the quicker (lower
             effect) gain work. Against the effects shuffled among the agents of each cell (SHUFFLES times), the
             share of shuffles as far below zero (p)
   kept      the share of the quicker half of each cell working for the client at the step the next year, against
             the slower half's

None shown leaves room for the trace to change selection; a clear negative is the market already doing it, which
the trace would speed up. The clients (CLIENT): Washington's agencies, which must award public works to the lowest
responsible bidder (RCW 39.04.010), so selection there follows price by law. Taipei's districts and the permits were
dropped (2026-12-18): a district chooses no one, the owners do, and the permits record no client.

With uptake (2026-12-23), where no client chooses (UPTAKE: the hub's models, chosen by those who download them): does a
model whose owner has the better record get more of the uptake? The owner's record, the share of its earlier models
(PAST or more, by their first records) that came out badly (simulation.outcomes outcome: the bottom quarter of their
year's scores); the uptake, the log of one plus the model's count, a count to the day it was read, so held by its age,
within cells of the quarter it began and its size band (below, between and above the bounds), cells of three or more:

   follows   the rank correlation of record against uptake, both less the cell's median; negative where the owners
             with fewer bad models get more. Against the records shuffled within each cell (SHUFFLES times), the share
             as far below zero (p)
   halves    the median uptake less the cell's of the better half of each cell and of the worse, as a ratio

Pass mark, fixed before the first run: follows below zero with p 0.05 or under.

   py -m testing.agents.selection_follows <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/selection-follows.txt
   py -m testing.agents.selection_follows <dataset> uptake  its section "<dataset> uptake\""""

import bisect
import math
import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import at_step, described, first, load, outcome, residuals
from simulation.scoring import spearman

PAST, SHUFFLES = 5, 200
CLIENT = {"washington": ("agency", lambda M: (lambda m: m.get)(at_step(M, "bid")))}
# (the owner's step, the uptake's root descriptor, the size's, its bands' bounds)
UPTAKE = {"llm-training": ("upload", "downloads", "parameters", (3, 14))}


def cells(res, client, year, last):
    """{(client, step, year): {agent: (effect, steps this year, steps the next)}}, years before the last, which has no
       next but counts as the next of the one before."""
    work, past = {}, {}
    for p, s, who, e in res:
        c, y = client(p), year(p)
        if c is None or y is None:
            continue
        work.setdefault((c, s, who), {}).setdefault(y, 0)
        work[(c, s, who)][y] += 1
        past.setdefault((s, who), []).append((y, e))
    for v in past.values():
        v.sort()
    out = {}
    for (c, s, who), years in work.items():
        ys = [y for y, _ in past[(s, who)]]
        for y, n in years.items():
            if y >= last:
                continue
            k = bisect.bisect_right(ys, y)
            if k >= PAST:
                effect = st.median(e for _, e in past[(s, who)][:k])
                out.setdefault((c, s, y), {})[who] = (effect, n, years.get(y + 1, 0))
    return {k: v for k, v in out.items() if len(v) >= 3}


def centred(cs, rng=None):
    xs, ys = [], []
    for agents in cs.values():
        effect = [a[0] for a in agents.values()]
        if rng:
            rng.shuffle(effect)
        growth = [math.log((a[2] + 1) / (a[1] + 1)) for a in agents.values()]
        me, mg = st.median(effect), st.median(growth)
        xs += [x - me for x in effect]
        ys += [g - mg for g in growth]
    return xs, ys


def run(dataset, say):
    M = load(dataset)
    name, of = CLIENT[dataset]
    time = first(M)
    last = max(int(t[:4]) for t in time.values())
    year = lambda p: int(time[p][:4]) if p in time else None
    cs = cells([r for r in residuals(M, dataset) if r[2] is not None], of(M), year, last)
    if not cs:
        say(f"{dataset}: no {name} cell has three agents with a past")
        return
    xs, ys = centred(cs)
    rho = spearman(xs, ys)
    rng = random.Random(0)
    below = sum(spearman(*centred(cs, rng)) <= rho for _ in range(SHUFFLES))
    kept = {True: [], False: []}
    for agents in cs.values():
        mid = st.median(a[0] for a in agents.values())
        for effect, _, after in agents.values():
            if effect != mid:
                kept[effect < mid].append(after > 0)
    share = lambda v: sum(v) / len(v) if v else float("nan")
    say(f"{dataset}: {len(xs)} agent-years in {len(cs)} cells of {name}, step and year, three agents or more with "
        f"{PAST}+ past steps")
    say(f"  follows: effect against next year's growth {rho:+.3f}; shuffled effects as low in {below} of {SHUFFLES} "
        f"(p {(below + 1) / (SHUFFLES + 1):.3f})")
    say(f"  kept the next year: the quicker half of each cell {share(kept[True]):.0%} ({len(kept[True])}), the slower "
        f"{share(kept[False]):.0%} ({len(kept[False])})")


def uptake(dataset, say):
    M = load(dataset)
    step, count, size, (low, high) = UPTAKE[dataset]
    owner, time, bad = at_step(M, step), first(M), outcome(M, dataset)
    earlier, rows = {}, []
    for t, p in sorted((time[p], p) for p in owner if p in time):
        o = owner[p]
        n, s = described(M, p, count), described(M, p, size)
        past = earlier.get(o, [])
        if len(past) >= PAST and isinstance(n, (int, float)) and isinstance(s, (int, float)):
            band = "small" if s < low else "middle" if s < high else "large"
            quarter = f"{t[:4]} {(int(t[5:7]) - 1) // 3 + 1}"
            rows.append(((quarter, band), sum(past) / len(past), math.log1p(n)))
        if p in bad:
            earlier.setdefault(o, []).append(bad[p])
    by = {}
    for c, record, up in rows:
        by.setdefault(c, []).append((record, up))
    by = {c: v for c, v in by.items() if len(v) >= 3}
    if not by:
        say(f"{dataset} uptake: no cell has three models whose owners have {PAST}+ earlier scored models")
        return

    def centred_up(rng=None):
        xs, ys = [], []
        for v in by.values():
            record = [r for r, _ in v]
            if rng:
                rng.shuffle(record)
            mr, mu = st.median(record), st.median(u for _, u in v)
            xs += [r - mr for r in record]
            ys += [u - mu for _, u in v]
        return xs, ys
    xs, ys = centred_up()
    rho = spearman(xs, ys)
    rng = random.Random(0)
    below = sum(spearman(*centred_up(rng)) <= rho for _ in range(SHUFFLES))
    better = [y for x, y in zip(xs, ys) if x < 0]
    worse = [y for x, y in zip(xs, ys) if x > 0]
    say(f"{dataset} uptake: {len(xs)} models in {len(by)} cells of the quarter begun and size, owners with {PAST}+ "
        f"earlier scored models; {count} held by age and size")
    say(f"  follows: the owner's share of bad models against {count} {rho:+.3f}; shuffled records as low in {below} of "
        f"{SHUFFLES} (p {(below + 1) / (SHUFFLES + 1):.3f}); pass mark (below zero, p 0.05 or under): "
        f"{'passed' if rho < 0 and (below + 1) / (SHUFFLES + 1) <= 0.05 else 'not passed'}")
    if better and worse:
        say(f"  halves: the better record's models {math.exp(st.median(better)):.2f} times the cell's {count} "
            f"({len(better)}), the worse {math.exp(st.median(worse)):.2f} ({len(worse)})")


def main(which, how=None):
    table = UPTAKE if how == "uptake" else CLIENT
    if which not in ("all", *table) or how not in (None, "uptake"):
        sys.exit(f"selection_follows: {which} is not one of {', '.join(table)}, or {how} is not uptake")
    for dataset in table:
        if which in ("all", dataset):
            with across("selection-follows.txt", f"{dataset} uptake" if how else dataset,
                        [*CLIENT, *(f"{d} uptake" for d in UPTAKE)]):
                (uptake if how else run)(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:3])
