"""Whether an agent gets quicker with experience (2026-12-18): each project step's residual (simulation.outcomes) against
how many the agent had begun at the step before it, fitted together with the agent's own level at the step and the
step's level in the year and difficulty band (testing.agents.hard_cases HARD), so neither the better agents doing more, nor
the era, nor a change in the size of an agent's projects reads as learning. All three at once: taken out one after the
other, the agents joining in later years shift a year's level and leave a trend where there is none. The slope is on
the count's log, so it is given as the change in the metric for each doubling of experience, with its 95% interval over
the agents resampled (BOOT times); the residuals clipped at their CLIP quantiles, as a few run to hundreds of times the
forecast. "new" keeps the agents not seen at the step in the record's first NEW years, whose count starts near their
own first rather than the record's.

   py -m testing.agents.learning <dataset>|all [new]     writes the dataset's section (with the variant named) of
                                                     data/prospectingclaude/learning.txt"""

import math
import random
import sys

import numpy as np

from simulation import across
from simulation.agent_view import SHIFTED
from testing.agents.hard_cases import HARD
from simulation.outcomes import MEASURED, MIN, described, first, load, residuals
from simulation.scoring import q

ROUNDS, BOOT, NEW, CLIP = 50, 1000, 2, 0.01


def coded(keys):
    """The keys as whole numbers from 0, an array; one already coded as it is."""
    if isinstance(keys, np.ndarray):
        return keys
    at = {}
    return np.array([at.setdefault(k, len(at)) for k in keys])


def apart(values, *groupings):
    """The values less the levels of every grouping, fitted together by turns, an array."""
    left, sides = np.array(values, dtype=float), []
    for keys in map(coded, groupings):
        sides.append((keys, np.maximum(np.bincount(keys), 1)))
    for _ in range(ROUNDS):
        for keys, n in sides:
            left = left - (np.bincount(keys, weights=left) / n)[keys]
    return left


def clipped(values):
    low, high = (q(values, x) for x in (CLIP, 1 - CLIP))
    return [min(high, max(low, v)) for v in values]


def slope(x, y, who, *groupings):
    """The slope of y on x, both less the levels of the groupings (apart), with its 95% interval over the agents (who)
       resampled: (slope, low, high)."""
    sums = {}                                            # agent: (xy, xx), all its steps together
    for w, a, b in zip(who, apart(x, *groupings).tolist(), apart(clipped(y), *groupings).tolist()):
        xy, xx = sums.get(w, (0.0, 0.0))
        sums[w] = (xy + a * b, xx + a * a)
    over = lambda ws: (lambda xx: sum(sums[w][0] for w in ws) / xx if xx else 0.0)(sum(sums[w][1] for w in ws))
    rng, agents = random.Random(0), sorted(sums)
    boot = sorted(over([rng.choice(agents) for _ in agents]) for _ in range(BOOT))
    return over(agents), boot[int(0.025 * BOOT)], boot[int(0.975 * BOOT) - 1]


def run(dataset, say, new=False):
    M = load(dataset)
    time = first(M)
    name, cuts = HARD[dataset]
    group = lambda p: (time[p][:4], sum((described(M, p, name) or 0) >= c for c in cuts))
    runs = {}                                            # (agent, step): [(project, residual)] in order
    for p, s, who, e in sorted((x for x in residuals(M, dataset) if x[0] in time), key=lambda x: (time[x[0]], x[0])):
        runs.setdefault((who, s), []).append((p, e))
    if new:
        count = {}
        for p in time:
            count[time[p][:4]] = count.get(time[p][:4], 0) + 1
        # the record's first year, a few stray projects dated before it aside
        start = min(int(y) for y, n in count.items() if n >= max(count.values()) / 10)
        runs = {k: v for k, v in runs.items() if int(time[v[0][0]][:4]) >= start + NEW}
    runs = {k: v for k, v in runs.items() if len(v) >= MIN}
    title = f"{dataset}{', agents new to the step' if new else ''}"
    if len(runs) < 10:
        say(f"{title}: {len(runs)} agents at a step with {MIN}+, too few")
        return
    rows = [(who, (who, s), (s, group(p)), math.log2(k + 1), e)
            for (who, s), v in runs.items() for k, (p, e) in enumerate(v)]
    who, own, cell, x, y = zip(*rows)
    real, low, high = slope(x, y, who, own, cell)
    change = lambda b: f"{math.exp(b) - 1:+.1%}"
    say(f"{title}: {len(rows)} steps, {len(set(who))} agents with {MIN}+ at a step, {len(runs)} agents at a step; within "
        f"the agent, the year and the {name} band, {MEASURED[dataset]['metric']} {change(real)} for each doubling "
        f"of the agent's count at the step (95% {change(low)} to {change(high)})")


def main(which, *how):
    names = [d for d in MEASURED if d in HARD and d not in SHIFTED]
    if which not in ("all", *names):
        sys.exit(f"learning: {which} is not one of {', '.join(names)}")
    new = "new" in how
    for dataset in names:
        if which in ("all", dataset):
            with across("learning.txt", f"{dataset} new" if new else dataset, names):
                run(dataset, lambda s="": print(s, flush=True), new)


if __name__ == "__main__":
    main(*sys.argv[1:])
