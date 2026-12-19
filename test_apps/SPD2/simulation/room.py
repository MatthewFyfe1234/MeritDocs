"""Where the room is, and of what kind (2026-12-18): each step's time split into what the case explains and what is left,
and what is left read three ways, each with its own remedy. Every project step one agent did alone, its value against
the model's forecast of it, leave-one-out (simulation.agent_view expected), so the case mix, what the descriptors carry,
is out first; the residual r = log(value / forecast).

   case mix      the share of the step's log values' variance the forecast carries: no room, the work differs
   between       the residual's variance between agents with MIN or more steps (their medians), its share beyond
                 SHUFFLES shuffles of the agents among the step's records, and whether the agents' order holds between
                 random halves of the projects: persistent differences are room for diffusion, the rest copying the best
   within        the spread of each agent's own residuals about its median: the same agent on like work varying,
                 room for optimisation (standardising, scheduling, a descriptor missing)
   level         what is left at the best: the time the best quarter of agents would still take on all the step's
                 work, room only a new method opens, innovation

   Room, in the metric's units, read on the ranked agents' time only; the time of agents with fewer than MIN steps is
   shown apart, unranked, not counted as any kind (2026-12-18; before, it fell to innovation). The best quarter is
   chosen on one random half of the projects and the room measured on the other, each agent at its second-half median,
   so chance does not make the best look better (2026-12-18), then scaled to the ranked time. Taken in turn, so the
   three add up, in both orders, as the split depends on the order (2026-12-18):
   diffusion     each agent brought to the best quarter's median effect, where the agents' order holds
                 (a rank correlation between halves of PERSIST or more) and the between share beats the shuffles
   optimisation  each record brought down to its agent's own median, where above it
   innovation    the ranked time left once both are taken: what neither moves, not room shown to exist
   The case mix can read below zero where the forecast's error is wider than the step's own spread: the forecast
   does not separate the cases there.

   py -m simulation.room <dataset>|all     writes the dataset's section of data/prospectingclaude/room.txt"""

import math
import random
import statistics as st
import sys
import zlib

import business
from simulation import across, each
from simulation.agent_view import expected, units
from simulation.descriptors import RUNS
from simulation.outcomes import PAPERWORK
from simulation.scoring import spearman

MIN, SHUFFLES, PERSIST = 10, 100, 0.3


def between_share(groups):
    """The share of the residuals' variance between the groups' means, [[residual]]."""
    xs = [x for g in groups for x in g]
    if len(xs) < 2:
        return 0.0
    mean = sum(xs) / len(xs)
    total = sum((x - mean) ** 2 for x in xs)
    if total == 0:
        return 0.0
    return sum(len(g) * (sum(g) / len(g) - mean) ** 2 for g in groups) / total


def half(p):
    return zlib.crc32(p.encode()) % 2 == 0


def run(dataset, metric, say):
    M = business.load_model(dataset)
    recs = [u for u in units(M, metric) if u[1] not in PAPERWORK.get(dataset, ())]
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], f"{dataset} expected")
    by = {}
    for p, s, who, _, v in recs:
        f = exp.get((p, s))
        if f and f > 0:
            by.setdefault(s, []).append((p, who, v, f, math.log(v / f)))
    say(f"{dataset} {metric}: each step's time split; room in {metric}, summed over its records (shares of all the "
        f"steps' time); agents with {MIN}+ steps")
    rows, everything = [], sum(v for xs in by.values() for _, _, v, _, _ in xs)
    rng = random.Random(0)
    for s, xs in by.items():
        logs = [math.log(v) for _, _, v, _, _ in xs]
        r = [e for *_, e in xs]
        case = 1 - st.pvariance(r) / st.pvariance(logs) if len(xs) > 2 and st.pvariance(logs) > 0 else None
        agents = {}
        for p, who, v, f, e in xs:
            agents.setdefault(who, []).append((p, v, f, e))
        kept = {a: v for a, v in agents.items() if len(v) >= MIN}
        time = sum(v for _, _, v, _, _ in xs)
        ranked = sum(v for vs in kept.values() for _, v, _, _ in vs)
        if len(kept) < 4:
            rows.append((s, len(xs), time, case, None, None, None, ranked, None, None, None))
            continue
        groups = [[e for *_, e in v] for v in kept.values()]
        share = between_share(groups)
        pool, sizes = [e for g in groups for e in g], [len(g) for g in groups]
        beat = 0
        for _ in range(SHUFFLES):
            rng.shuffle(pool)
            cut, k = [], 0
            for n in sizes:
                cut.append(pool[k:k + n])
                k += n
            beat += between_share(cut) >= share
        a_half = {a: [e for p, _, _, e in v if half(p)] for a, v in kept.items()}
        b_half = {a: [e for p, _, _, e in v if not half(p)] for a, v in kept.items()}
        both = [a for a in kept if len(a_half[a]) >= 3 and len(b_half[a]) >= 3]
        persist = spearman([st.median(a_half[a]) for a in both], [st.median(b_half[a]) for a in both]) \
            if len(both) >= 4 else None
        real = (persist or 0) >= PERSIST and beat <= SHUFFLES // 20
        within = st.median([abs(e - st.median([x for *_, x in vs])) for vs in kept.values() for *_, e in vs])
        orders = None
        if len(both) >= 4:
            chosen = sorted(both, key=lambda a: st.median(a_half[a]))[:max(1, len(both) // 4)]
            effect = {a: st.median(b_half[a]) for a in both}           # measured on the second half
            best = st.median(effect[a] for a in chosen)
            second = [(a, v, e) for a in both for p, v, _, e in kept[a] if not half(p)]
            measured = sum(v for _, v, _ in second)
            down = lambda a, e: math.exp(min(0.0, effect[a] - e))      # to the agent's own median, where above it
            up = lambda a: math.exp(best - effect[a]) if real and effect[a] > best else 1.0   # to the best's level
            # diffusion first: each record to the best's level, then, at that level, to its agent's median
            d1 = sum(v * (1 - up(a)) for a, v, _ in second)
            o1 = sum(v * up(a) * (1 - down(a, e)) for a, v, e in second)
            # optimisation first: each record to its agent's median, then, from there, to the best's level
            o2 = sum(v * (1 - down(a, e)) for a, v, e in second)
            d2 = sum(v * down(a, e) * (1 - up(a)) for a, v, e in second)
            scale = ranked / measured if measured else 0.0
            orders = [(d * scale, o * scale) for d, o in ((d1, o1), (d2, o2))]
        rows.append((s, len(xs), time, case, share, beat, persist, ranked, orders, within, len(both)))
    rows.sort(key=lambda x: -x[2])
    pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    split = lambda d, o, of: (f"diffusion {pct(d / of)}, optimisation {pct(o / of)}, innovation (left at the best) "
                              f"{pct(1 - (d + o) / of)}")
    for s, n, time, case, share, beat, persist, ranked, orders, within, halves in rows:
        say(f"  {s} ({n} steps, {pct(time / everything)} of the time): case mix {pct(case)}; ranked agents' time "
            f"{pct(ranked / time)} of the step's, unranked (agents under {MIN} steps) {pct(1 - ranked / time)}")
        if share is None:
            say(f"      too few agents with {MIN}+ steps")
            continue
        say(f"      between agents {pct(share)} of what is left (shuffles as high {beat} of {SHUFFLES}), their order "
            f"between halves {'-' if persist is None else f'{persist:+.2f}'}; within an agent, a median {within:.2f} "
            f"in log from its own median")
        if not orders or not ranked:
            say(f"      room: {halves} agents with 3+ in each half, too few")
            continue
        (d1, o1), (d2, o2) = orders
        say(f"      room in the ranked time, diffusion first: {split(d1, o1, ranked)}; optimisation first: "
            f"{split(d2, o2, ranked)}")
    ranked = sum(x[7] for x in rows if x[8])
    if ranked:
        tot = lambda i, k: sum(x[8][i][k] for x in rows if x[8])
        say(f"  all steps: ranked agents' time with room read {pct(ranked / everything)} of all; in it, diffusion "
            f"first: {split(tot(0, 0), tot(0, 1), ranked)}; optimisation first: {split(tot(1, 0), tot(1, 1), ranked)}")


def main(which, *how):
    """how: "min=<n>", agents ranked from n steps rather than MIN, where many work few projects (2026-12-18, Taipei's
       contractors), written as its own section "<dataset> min <n>"."""
    global MIN
    names = [d for d, *_ in RUNS]
    if which not in ("all", *names):
        sys.exit(f"room: {which} is not in simulation.descriptors.RUNS; one of {', '.join(names)}")
    least = next((int(h.split("=", 1)[1]) for h in how if h.startswith("min=")), None)
    MIN = least or MIN

    def act(item):
        dataset, metric, _ = item
        with across("room.txt", f"{dataset} min {least}" if least else dataset, names):
            run(dataset, metric, lambda s="": print(s, flush=True))
    each([r for r in RUNS if which in ("all", r[0])], act)


if __name__ == "__main__":
    main(*sys.argv[1:])
