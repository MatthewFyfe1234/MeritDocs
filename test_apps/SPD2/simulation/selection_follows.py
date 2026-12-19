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

   py -m simulation.selection_follows <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/selection-follows.txt"""

import bisect
import math
import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import at_step, first, load, residuals
from simulation.scoring import spearman

PAST, SHUFFLES = 5, 200
CLIENT = {"washington": ("agency", lambda M: (lambda m: m.get)(at_step(M, "bid")))}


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


def main(which):
    if which not in ("all", *CLIENT):
        sys.exit(f"selection_follows: {which} is not one of {', '.join(CLIENT)}")
    for dataset in CLIENT:
        if which in ("all", dataset):
            with across("selection-follows.txt", dataset, list(CLIENT)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
