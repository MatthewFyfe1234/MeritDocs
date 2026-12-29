"""Whether any agent is best at everything: each agent's effect on the metric against its effect on the outcome
(simulation.outcomes effects, every project), agents with MIN or more of both. The rank correlation across agents
(positive where those quicker than forecast also do better on the outcome), and how many of the quickest quarter are
also in the best quarter on the outcome, against the quarter expected were the two unrelated. A ranking that is
partly noise pulls the correlation towards zero, and one read on the same projects takes in what a hard project does to
both, so beside it (2026-12-18) the time effect read on one random half of the projects against the outcome effect on
the other, the mean of the two ways round, and the same corrected for each ranking's noise: over the square root of the
two rankings' agreements between the halves. On the agents with MIN // 2 or more in each half; each with a 95% interval
from BOOT resamplings of the agents. Not corrected where an agreement is zero or below. Before, the corrected figure
took the correlation on the same projects, so it enlarged the error the two share. "own" and "splits=<n>" (2026-12-22,
after a review) as in testing.agents.effects_hold: the agents' own pull on the forecast taken out (in each half apart for
the halves), and the halves' reading on n random halves with the median and range. Pass mark for both: the reading on
different halves keeps its sign and stays within its interval.

least=<n> (2026-12-23) a floor below MIN, for sources with few agents of MIN, named in the section.

   py -m testing.agents.all_rounder <dataset>|all [own] [splits=<n>] [least=<n>]     writes the dataset's section (with
                                                                     the variant named) of data/prospectingclaude/all-rounder.txt"""

import math
import random
import sys

from simulation import across
from simulation.outcomes import (MIN, OUTCOMES, effects, expected_outcome, load, options, outcome, own_halves,
                                 own_out, residuals, salted, spread_of, variant)
from simulation.scoring import shown, spearman

BOOT = 1000


def apart(rows):
    """rows: [(time first half, time second, outcome first, outcome second)] an agent each: the rank correlation of
       time in one half with outcome in the other, the mean of the two ways round; the same over the square root of
       the two agreements between halves, None where either is not above zero; and the agreements."""
    t1, t2, o1, o2 = zip(*rows)
    ways = [spearman(t1, o2), spearman(t2, o1)]
    rel = [spearman(t1, t2), spearman(o1, o2)]
    if None in ways:
        return None, None, rel
    rho = sum(ways) / 2
    return rho, rho / math.sqrt(rel[0] * rel[1]) if all(r is not None and r > 0 for r in rel) else None, rel


def run(dataset, say, own=False, splits=1):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    every = own_out(res) if own else res
    metric, result = effects(every, out, exp)
    agents = [a for a in metric if metric[a][1] >= MIN and a in result and result[a][1] >= MIN]
    if len(agents) < 20:
        say(f"{dataset}: {len(agents)} agents with {MIN}+ of both, too few")
        return
    rho = spearman([metric[a][0] for a in agents], [result[a][0] for a in agents])
    k = len(agents) // 4
    quick = set(sorted(agents, key=lambda a: metric[a][0])[:k])
    good = set(sorted(agents, key=lambda a: result[a][0])[:k])
    first = min(agents, key=lambda a: metric[a][0])
    place = sorted(agents, key=lambda a: result[a][0]).index(first) + 1
    say(f"{dataset}{', own pull taken out' if own else ''}: {len(agents)} agents with {MIN}+ steps and projects; rank "
        f"correlation of the effect on "
        f"{OUTCOMES[dataset]['metric']} with that on the outcome {shown(rho)}; {len(quick & good)} of the quickest {k} "
        f"also in the best {k} on the outcome ({k * k / len(agents):.1f} were they unrelated); the quickest agent "
        f"ranks {place} of {len(agents)} on the outcome")
    got = []
    for k in range(splits):
        if splits > 1:
            print(f"  split {k + 1} of {splits}", flush=True)
        split = salted(k)
        got.append(halves(own_halves(res, split) if own else res, out, exp, agents, split,
                          say if k == 0 else lambda s="": None, BOOT if k == 0 else 0))
    if splits > 1:
        r, v = spread_of(g and g[0] for g in got), spread_of(g and g[1] for g in got)
        say(f"  over {splits} random halves: time on one, the outcome on the other, median "
            + (f"{shown(r[0])} ({shown(r[1])} to {shown(r[2])})" if r else "-") + "; corrected, median "
            + (f"{shown(v[0])} ({shown(v[1])} to {shown(v[2])})" if v else "-"))


def halves(res, out, exp, agents, half, say, draws):
    """(the correlation on different halves, corrected for noise), half giving the halves; said with intervals over
       draws resamplings where draws."""
    (ta, oa), (tb, ob) = effects(res, out, exp, half), effects(res, out, exp, lambda p: not half(p))
    enough = lambda d, a: a in d and d[a][1] >= MIN // 2
    rows = [(ta[a][0], tb[a][0], oa[a][0], ob[a][0]) for a in agents if all(enough(d, a) for d in (ta, tb, oa, ob))]
    if len(rows) < 20:
        say(f"  on different projects: {len(rows)} agents with {MIN // 2}+ of both in each half, too few")
        return None
    rho, value, rel = apart(rows)
    if not draws:
        return rho, value
    rng = random.Random(0)
    boot = [apart([rng.choice(rows) for _ in rows])[:2] for _ in range(draws)]

    def span(k):
        xs = sorted(b[k] for b in boot if b[k] is not None)
        return (f"95% interval {shown(xs[int(0.025 * len(xs))])} to {shown(xs[int(0.975 * len(xs)) - 1])} "
                f"({len(xs)} of {draws} resamplings readable)") if xs else "no interval"
    say(f"  time on one half of the projects, the outcome on the other ({len(rows)} agents with {MIN // 2}+ of both in "
        f"each): {shown(rho)}, {span(0)}; corrected for noise (agreement between halves, time {shown(rel[0])}, outcome "
        f"{shown(rel[1])}) {shown(value)}, {span(1)}")
    return rho, value


def main(which, *how):
    global MIN
    own, splits = options(how)
    floor = next((int(h.split("=", 1)[1]) for h in how if h.startswith("least=")), None)
    MIN = floor or MIN                                   # least=<n>, a lower floor, named in the section (2026-12-23)
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            key = f"{dataset} {variant(own, splits)}".strip() + (f" least {floor}" if floor else "")
            with across("all-rounder.txt", key, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True), own, splits)


if __name__ == "__main__":
    main(*sys.argv[1:])
