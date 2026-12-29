"""Knowledge lost planted (2026-12-22): a leaver's clients' later work made slower, in real records, and read back as
testing.agents.leavers reads it, to learn what its nulls (Washington, the courts) could have caught. Each dataset's
residuals against the model's forecast with their clients (leavers prepared), dealt afresh among each step's records so
no leaving does anything; the real agents, leavers and stayers as leavers finds them (agents). In each world LOSS (in
log) is added to the other agents' work at each leaver's most worked step on its clients' projects in the year after it
left, for QUICK of the leavers, the quickest by their own effect before leaving (the knowledge being theirs), or all.

Read as leavers reads it: the leavers' mean change against the stayers', its 95% interval over the agents resampled.
Over WORLDS worlds of each loss: the mean read and the share of worlds clear above zero.

Pass mark, fixed before the first run: with no loss, found in 5% of worlds or fewer; the loss found in 80% or more is the
smallest the real nulls rule out. "clustered" (2026-12-22, after a review: the reading compares a client's work after a
leaver left with the year before, so the clustering it faces is by client and by period): each client's level at a step
dealt once among the step's clients, its departure from it in each quarter shuffled among its own quarters there, and
what is left among the step's records (simulation.outcomes clustered), so a client keeps one level and its spells, which
no longer fall when the leaver left (a later review: dealt afresh each quarter, a client's level jumped between
quarters as no real client's does); the same pass mark.

"power" (2026-12-22, after a review: "not supported" should become "not testable below this size"): clustered worlds of
a 10% loss for all leavers, the reading's standard error from each world's 95% interval (its width over 3.92), and the
size a 10% loss needs to be found four times in five (2.8 standard errors), the error falling with the square root of
the leavers read: that many leavers, and that many years of records at the source's rate of leaving. Pass mark, fixed
before its first run: the source is testable for a 10% loss where the leavers needed are no more than it has.

   py -m testing.planted.leavers_planted <dataset>|all [clustered|power]     writes the dataset's section of
                                                                  data/prospectingclaude/leavers-planted.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from testing.agents.leavers import LEAVERS, YEAR, agents, gap, prepared, reading
from simulation.outcomes import clustered, load
from simulation.progress import Progress
from simulation.scoring import interval

WORLDS, QUARTER = 40, 91                                 # a quarter in days
LOSSES = (0.0, math.log(1.05), math.log(1.10), math.log(1.20))
WHO = ("all", "the quicker half")


def run(dataset, say, kept=False):
    M = load(dataset)
    rows, day, end = prepared(M, dataset)
    chosen = agents(rows, day, end)
    gone = [x for x in chosen if x[1]]
    own = {}                                             # each leaver's own effect at its step before it left
    for who, _, step, at, _ in gone:
        es = [e for p, s, w, e, _ in rows if w == who and s == step and day[p] <= at]
        own[who] = st.median(es) if es else 0.0
    mid = st.median(own.values()) if own else 0.0
    together = "; each client's records dealt together, its quarterly spells shuffled among its quarters" if kept else ""
    say(f"{dataset}: {len(gone)} agents leaving the record, {len(chosen) - len(gone)} staying; their clients' later work "
        f"made slower; {WORLDS} worlds each{together}")
    bar = Progress(f"{dataset} worlds", len(WHO) * len(LOSSES) * WORLDS)
    found = {}
    for which in WHO:
        hit = [x for x in gone if which == "all" or own[x[0]] <= mid]
        for loss in LOSSES:
            reads, clear = [], []
            for w in range(WORLDS):
                bar.step()
                rng = random.Random(f"{dataset} {which} {loss} {w}")
                if kept:
                    es = clustered([r[1] for r in rows], [r[4] for r in rows], [r[3] for r in rows], rng,
                                   [day[r[0]] // QUARTER for r in rows])
                    made = [(p, s, who, e, c) for (p, s, who, _, c), e in zip(rows, es)]
                else:
                    by = {}
                    for k, r in enumerate(rows):
                        by.setdefault(r[1], []).append(r[3])
                    for v in by.values():
                        rng.shuffle(v)
                    taken = {s: iter(v) for s, v in by.items()}
                    made = [(p, s, who, next(taken[s]), c) for p, s, who, _, c in rows]
                slower = {}                              # (step, client): [(from, to, the leaver)]
                for who, _, step, at, clients in hit:
                    for c in clients:
                        slower.setdefault((step, c), []).append((at, at + YEAR, who))
                made = [(p, s, who, e + (loss if any(a < day[p] <= b and who != g for a, b, g in slower.get((s, c), ()))
                                         else 0.0), c) for p, s, who, e, c in made]
                read, _ = reading(made, day, chosen)
                if min(map(len, read.values())) < 10:
                    continue
                cases = [(k, x) for k, v in read.items() for x in v]
                low, _ = interval(cases, gap, draws=200)
                reads.append(gap(cases))
                clear.append(low > 0)
            found[(which, loss)] = sum(clear) / len(clear) if clear else None
            say(f"  {which} of the leavers, {math.exp(loss) - 1:.0%} slower: read {st.fmean(reads):+.3f}; found in "
                f"{found[(which, loss)]:.0%} of {len(clear)} worlds" if clear else
                f"  {which}, {math.exp(loss) - 1:.0%}: too few read")
    ok = all((found.get((w, 0.0)) or 0) <= 0.05 for w in WHO)
    smallest = next((math.exp(x) - 1 for x in LOSSES[1:] if (found.get(("all", x)) or 0) >= 0.8), None)
    say(f"  pass mark (no loss found in 5% of worlds or fewer): {'passed' if ok else 'not passed'}; the smallest loss "
        f"found in 80%+, all leavers: {'none tried' if smallest is None else f'{smallest:.0%}'}")


def power(dataset, say, loss=math.log(1.10)):
    """The leavers and years a loss needs to be found four times in five (see "power" above)."""
    M = load(dataset)
    rows, day, end = prepared(M, dataset)
    chosen = agents(rows, day, end)
    gone = [x for x in chosen if x[1]]
    years = (end - min(day[p] for p, *_ in rows)) / 365.25
    say(f"{dataset}: {len(gone)} leavers, {len(chosen) - len(gone)} stayers over {years:.1f} years; a "
        f"{math.exp(loss) - 1:.0%} loss planted for all leavers, clustered worlds, {WORLDS} of them")
    bar, reads, errors = Progress(f"{dataset} worlds", WORLDS), [], []
    for w in range(WORLDS):
        bar.step()
        rng = random.Random(f"{dataset} power {w}")
        es = clustered([r[1] for r in rows], [r[4] for r in rows], [r[3] for r in rows], rng,
                       [day[r[0]] // QUARTER for r in rows])
        slower = {}
        for who, _, step, at, clients in gone:
            for c in clients:
                slower.setdefault((step, c), []).append((at, at + YEAR, who))
        made = [(p, s, who, e + (loss if any(a < day[p] <= b and who != g for a, b, g in slower.get((s, c), ()))
                                 else 0.0), c) for (p, s, who, _, c), e in zip(rows, es)]
        read, _ = reading(made, day, chosen)
        if min(map(len, read.values())) < 10:
            continue
        cases = [(k, x) for k, v in read.items() for x in v]
        low, high = interval(cases, gap, draws=200)
        reads.append(gap(cases))
        errors.append((high - low) / 3.92)
    if not reads:
        say("  too few read")
        return
    m, se = st.fmean(reads), st.median(errors)
    if m <= 0:
        say(f"  read {m:+.3f} against {loss:+.3f} planted: the reading does not see the loss at any size")
        return
    factor = (2.8 * se / m) ** 2
    say(f"  read {m:+.3f} (planted {loss:+.3f}), standard error {se:.3f}; found four times in five with "
        f"{factor * len(gone):.0f} leavers ({factor:.1f} times those here), about {factor * years:.0f} years of records "
        f"at this rate; testable here for a {math.exp(loss) - 1:.0%} loss: {'yes' if factor <= 1 else 'no'}")


def main(which, *how):
    if which not in ("all", *LEAVERS):
        sys.exit(f"leavers_planted: {which} is not one of {', '.join(LEAVERS)}")
    kept, sized = "clustered" in how, "power" in how
    for dataset in LEAVERS:
        if which in ("all", dataset):
            key = f"{dataset} power" if sized else f"{dataset} clustered" if kept else dataset
            with across("leavers-planted.txt", key, list(LEAVERS)):
                (power if sized else lambda d, say: run(d, say, kept))(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
