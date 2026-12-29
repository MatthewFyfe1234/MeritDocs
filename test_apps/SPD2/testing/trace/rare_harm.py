"""Whether a shared trace forecasts harm too rare for one party's records (2026-12-20), for SNN's accidents. Each project's
outcome, good or bad (simulation.outcomes), on the later half of the dates (random halves where they are shifted), its
chance forecast from the earlier half's by like cases (the kind of case and a band of its size):

   own         from the party's own past projects alone (testing.trace.commons PARTY), the like cases' rate mixed with the
               party's whole rate at h / (h + k)
   everyone    the same from every party's
   mixed       the party's own forecast and everyone's at h / (h + k), h its past projects

The bad outcomes are then thinned, each kept with the chance KEPT, which makes them rarer and leaves the rest as it is, the
mean over DRAWS draws. The score is the log loss, less own's, in hundredths, with its 95% interval over the parties: below
zero where the shared records forecast better.

   needed      to see the harm doubled in a fifth of the work, the projects it takes (a one-sided 5% test, four times in
               five), the share of the parties with as many in the whole record, and how many times over everyone has them

   py -m testing.trace.rare_harm <dataset>|all     writes the dataset's section of data/prospectingclaude/rare-harm.txt"""

import math
import random
import statistics as st
import sys
from collections import Counter

from business.implementation.contexts import CONTEXT_K
from simulation import across
from simulation.agent_view import SHIFTED
from testing.trace.commons import PARTY
from simulation.outcomes import early, half, like, load, outcome
from simulation.progress import Progress
from simulation.scoring import interval

KEPT, DRAWS, FLOOR = (1.0, 0.3, 0.1, 0.03), 20, 1e-4
RUNS = ("sf-buildings", "scales", "taipei", "mimic-iv-hospital", "nyc-trees", "msha",   # msha 2026-12-22
        "cincinnati-fleet", "llm-training")                                             # 2026-12-23


def rates(rows):
    """A function giving the rate of like cases: rows [(like, bad)]."""
    n, total, bad = len(rows), {}, {}
    for k, y in rows:
        total[k] = total.get(k, 0) + 1
        bad[k] = bad.get(k, 0) + y
    whole = (sum(bad.values()) + 0.5) / (n + 1)          # never none, as a rate of 0 cannot be scored
    return lambda k: (bad.get(k, 0) + CONTEXT_K * whole) / (total.get(k, 0) + CONTEXT_K)


def needed(p):
    """The projects needed to see a rate p doubled in a fifth of them."""
    a, b = min(2 * p, 0.99), p
    return math.ceil((1.645 + 0.842) ** 2 * (a * (1 - a) / 0.2 + b * (1 - b) / 0.8) / (a - b) ** 2)


def run(dataset, say):
    M = load(dataset)
    name, of = PARTY[dataset]
    party, out = of(M), outcome(M, dataset)
    first = half if dataset in SHIFTED else early(M)
    ps = sorted(p for p in out if p in party)
    key = {p: like(M, dataset, p) for p in ps}
    past, later = [p for p in ps if first(p)], [p for p in ps if not first(p)]
    had = Counter(party[p] for p in past)
    later = [p for p in later if had[party[p]]]
    sizes = Counter(party[p] for p in ps)
    say(f"{dataset}: {len(past)} past projects, {len(later)} later ones of {len({party[p] for p in later})} {name}s with a "
        f"past, a median of {st.median(had[party[p]] for p in later):.0f} past projects")
    loss = lambda y, f: -math.log(max(FLOOR, f if y else 1 - f))
    bar = Progress(f"{dataset} draws", len(KEPT) * DRAWS)
    for kept in KEPT:
        total, rate = {}, []
        for d in range(1 if kept == 1 else DRAWS):
            bar.step()
            rng = random.Random(f"{kept} {d}")
            y = {p: int(out[p] and rng.random() < kept) for p in ps}
            rate.append(st.fmean(y.values()))
            every, mine = rates([(key[p], y[p]) for p in past]), {}
            for p in past:
                mine.setdefault(party[p], []).append((key[p], y[p]))
            own = {g: rates(v) for g, v in mine.items()}
            for p in later:
                g = party[p]
                a, b, w = own[g](key[p]), every(key[p]), had[g] / (had[g] + CONTEXT_K)
                base = loss(y[p], a)
                x = total.setdefault(g, [0, 0.0, 0.0])
                x[0] += 1
                x[1] += loss(y[p], b) - base
                x[2] += loss(y[p], w * a + (1 - w) * b) - base
        cases, p = list(total.values()), st.fmean(rate)
        mean = lambda m: lambda cs: 100 * sum(c[m] for c in cs) / sum(c[0] for c in cs)
        cell = lambda m: (lambda s: f"{mean(m)(cases):+.2f} ({s[0]:+.2f} to {s[1]:+.2f})")(interval(cases, mean(m), draws=500))
        n = needed(p)
        say(f"  bad in {p:.1%}: less own, everyone {cell(1)}, mixed {cell(2)}; needed {n:,} projects, held by "
            f"{st.fmean(v >= n for v in sizes.values()):.0%} of {name}s, by everyone {len(ps) / n:.1f} times over")


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"rare_harm: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("rare-harm.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
