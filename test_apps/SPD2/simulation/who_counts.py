"""How much of a step's time comes from the people working on the project with it (2026-12-20), for SNN's "outcomes largely
depend on their interactions", which simulation.interactions found does not hold between steps. At each handover
(simulation.handovers) where different agents do the two steps, the later step's residual against the model's forecast
(simulation.dated, centred) is learnt on a random half of the projects and forecast on the other, adding in turn

   the agent        its own level, shrunk by K records
   the giver        the earlier step's agent, fitted together with the agent
   the pair         the two together beyond their separate levels, shrunk by K
   the project      how the project's other steps ran against their forecasts, its slope learnt: the project's own
                    difficulty or conditions, beyond anyone at this step; only the steps with an agent recorded, as
                    simulation.dated gives them

Each is the share of the later step's variance it adds forecasting the other half (below zero where it adds noise),
the mean over SPLITS splits with their range.

   py -m simulation.who_counts <dataset>|all     writes the dataset's section of data/prospectingclaude/who-counts.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from simulation.progress import Progress

K, SPLITS, LEAST, ROUNDS = 5, 20, 500, 10
PARTS = ("the agent", "the giver", "the pair", "the project")


def shrunk(groups):
    return {k: sum(v) / (len(v) + K) for k, v in groups.items()}


def learn(rows, other):
    """The fits from rows [(project, giver, agent, residual)]: (the agent alone, the agent and giver together, the
       pair, the project's slope)."""
    alone = shrunk(group(rows, lambda r: r[2], lambda r: r[3]))
    agent, giver = {}, {}
    for _ in range(ROUNDS):                              # back and forth until the two settle
        agent = shrunk(group(rows, lambda r: r[2], lambda r: r[3] - giver.get(r[1], 0.0)))
        giver = shrunk(group(rows, lambda r: r[1], lambda r: r[3] - agent.get(r[2], 0.0)))
    left = lambda r: r[3] - agent.get(r[2], 0.0) - giver.get(r[1], 0.0)
    pair = shrunk(group(rows, lambda r: (r[1], r[2]), left))
    xs = [(other[r[0]], left(r) - pair.get((r[1], r[2]), 0.0)) for r in rows if r[0] in other]
    mx = st.fmean(x for x, _ in xs) if xs else 0.0
    sxx = sum((x - mx) ** 2 for x, _ in xs)
    slope = sum((x - mx) * y for x, y in xs) / sxx if sxx else 0.0
    return alone, agent, giver, pair, slope


def group(rows, key, value):
    out = {}
    for r in rows:
        out.setdefault(key(r), []).append(value(r))
    return out


def shares(train, test, other):
    alone, agent, giver, pair, slope = learn(train, other)
    mean = st.fmean(r[3] for r in train)
    ladder = [lambda r: alone.get(r[2], 0.0),
              lambda r: agent.get(r[2], 0.0) + giver.get(r[1], 0.0),
              lambda r: agent.get(r[2], 0.0) + giver.get(r[1], 0.0) + pair.get((r[1], r[2]), 0.0),
              lambda r: agent.get(r[2], 0.0) + giver.get(r[1], 0.0) + pair.get((r[1], r[2]), 0.0)
              + slope * other.get(r[0], 0.0)]
    total = sum((r[3] - mean) ** 2 for r in test)
    err = [total] + [sum((r[3] - mean - f(r)) ** 2 for r in test) for f in ladder]
    return [(err[k] - err[k + 1]) / total for k in range(len(ladder))]


def run(dataset, say):
    metric, _ = PAIRS[dataset]
    M, rows = dated(dataset, metric)
    rows = centred(rows)
    say(f"{dataset}, {metric}: the share of the later step's variance each adds, forecasting the other half of the projects")
    by = {}
    for p, s, _, _, e in rows:
        by.setdefault(p, []).append((s, e))
    every = handed(dataset, rows, M)
    handovers = {k: v for k, v in every.items() if len(v) >= LEAST}
    for (u, v), later in every.items():
        if (u, v) not in handovers:
            say(f"  {u} to {v}: {len(later)} handed on, too few")
    bar = Progress(f"{dataset} splits", SPLITS * len(handovers))
    for (u, v), later in handovers.items():
        other = {}
        for p, steps in by.items():
            es = [e for s, e in steps if s not in (u, v)]
            if es:
                other[p] = st.fmean(es)
        rs = [(p, g, a, e) for _, p, g, a, e in later]
        projects = sorted({r[0] for r in rs})
        got = []
        for k in range(SPLITS):
            bar.step()
            half = set(random.Random(k).sample(projects, len(projects) // 2))
            train, test = [r for r in rs if r[0] in half], [r for r in rs if r[0] not in half]
            got.append(shares(train, test, other))
        cells = []
        for j, name in enumerate(PARTS):
            v_ = sorted(g[j] for g in got)
            cells.append(f"{name} {100 * st.fmean(v_):+.1f}% ({100 * v_[0]:+.1f} to {100 * v_[-1]:+.1f})")
        agents, givers = len({r[2] for r in rs}), len({r[1] for r in rs})
        pairs = sum(len(x) >= 2 for x in group(rs, lambda r: (r[1], r[2]), lambda r: 1).values())
        say(f"  {u} to {v}: {len(rs)} handed on, {agents} agents, {givers} givers, {pairs} pairs with two or more; "
            f"{sum(r[0] in other for r in rs) / len(rs):.0%} with other steps")
        say("    " + "; ".join(cells))


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"who_counts: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("who-counts.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
