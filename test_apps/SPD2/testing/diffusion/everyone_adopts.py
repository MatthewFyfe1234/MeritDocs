"""Whether an innovation can still be credited against work done alongside once nearly everyone has adopted it
(2026-12-20), for TBP's innovation: the rule testing.planted.credit_planted found to hold where everyone's work is
quickening needs work without the variant to compare with.

The same step and rule as there ("alongside": the gain of the variant with the agent and the period held, its 95%
interval by agent), everyone's work quickening by TREND over the record. The variant is recorded once 40% of the records
are in. SHARES of all the agents working after that take it up, not the active ones alone, all declaring, each at a
date of its own: within the next SPREADS of the record, so nearly together, or staggered over half or all of what is
left. For each, over WORLDS worlds: the share of the work in the last quarter of the record still without the variant,
the mean gain read where GAIN is planted, how often it is credited, and how often one is where none is planted (about
2.5% expected).

   py -m testing.diffusion.everyone_adopts <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/everyone-adopts.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from testing.planted.credit_planted import DATASETS, PERIODS, busiest, grouped, holding, slope
from simulation.progress import Progress

WORLDS, GAIN, TREND = 200, -0.2, -0.2
SHARES, SPREADS = (0.5, 0.75, 0.9, 0.95, 1.0), (0.02, 0.3, 0.6)


def run(dataset, say):
    s, at, active, start = busiest(dataset)
    if len(active) < 10:
        say(f"{dataset}: {len(active)} agents across the dates at {s}, too few")
        return
    n = len(at)
    agents, periods = grouped([w for w, _ in at]), grouped([k * PERIODS // n for k in range(n)])
    held = holding(agents, periods, n)
    after = sorted({who for who, _ in at[start:]})
    plain = held([e + TREND * k / n for k, (_, e) in enumerate(at)])
    say(f"{dataset}, {s}: {n} records, {len(after)} agents working after the variant is recorded; everyone quickening "
        f"{TREND:+.2f}, {WORLDS} worlds of each kind")
    bar = Progress(f"{dataset} worlds", len(SHARES) * len(SPREADS) * WORLDS)
    for spread in SPREADS:
        say(f"  taken up over {spread:.0%} of the record")
        for share in SHARES:
            left, got, false, unread = [], [], [], 0
            for w in range(WORLDS):
                bar.step()
                rng = random.Random(f"{spread} {share} {w}")
                when = {a: start + rng.random() * spread * n for a in rng.sample(after, round(share * len(after)))}
                d = [float(who in when and k >= when[who]) for k, (who, _) in enumerate(at)]
                late = d[3 * n // 4:]
                left.append(1 - sum(late) / len(late))
                dd = held(d)                             # what is held is linear, so the planted gain adds its part
                b, err = slope([y + GAIN * v for y, v in zip(plain, dd)], dd, agents)
                if b is None:
                    unread += 1
                    continue
                got.append((b, err))
                false.append((b - GAIN, err))
            if not got:
                say(f"    {share:.0%} of agents: nothing to compare with")
                continue
            credited = lambda v: st.fmean(b + 1.96 * e < 0 for b, e in v)
            say(f"    {share:.0%} of agents: {st.fmean(left):.0%} of the late work without it; the gain read "
                f"{st.fmean(b for b, _ in got):+.2f}, standard error {st.median(e for _, e in got):.2f}, credited in "
                f"{credited(got):.0%}; with none planted, in {credited(false):.0%}"
                + (f"; {unread} worlds unread" if unread else ""))


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"everyone_adopts: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("everyone-adopts.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
