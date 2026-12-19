"""Whether any agent is best at everything: each agent's effect on the metric against its effect on the outcome
(simulation.outcomes effects, every project), agents with MIN or more of both. The rank correlation across agents
(positive where those quicker than forecast also do better on the outcome), and how many of the quickest quarter are
also in the best quarter on the outcome, against the quarter expected were the two unrelated. A ranking that is
partly noise pulls the correlation towards zero, and one read on the same projects takes in what a hard project does to
both, so beside it (2026-12-18) the time effect read on one random half of the projects against the outcome effect on
the other, the mean of the two ways round, and the same corrected for each ranking's noise: over the square root of the
two rankings' agreements between the halves. On the agents with MIN // 2 or more in each half; each with a 95% interval
from BOOT resamplings of the agents. Not corrected where an agreement is zero or below. Before, the corrected figure
took the correlation on the same projects, so it enlarged the error the two share.

   py -m simulation.all_rounder <dataset>|all     writes the dataset's section of data/prospectingclaude/all-rounder.txt"""

import math
import random
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, effects, expected_outcome, half, load, outcome, residuals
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


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    metric, result = effects(res, out, exp)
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
    say(f"{dataset}: {len(agents)} agents with {MIN}+ steps and projects; rank correlation of the effect on "
        f"{OUTCOMES[dataset]['metric']} with that on the outcome {shown(rho)}; {len(quick & good)} of the quickest {k} "
        f"also in the best {k} on the outcome ({k * k / len(agents):.1f} were they unrelated); the quickest agent "
        f"ranks {place} of {len(agents)} on the outcome")
    (ta, oa), (tb, ob) = effects(res, out, exp, half), effects(res, out, exp, lambda p: not half(p))
    enough = lambda d, a: a in d and d[a][1] >= MIN // 2
    rows = [(ta[a][0], tb[a][0], oa[a][0], ob[a][0]) for a in agents if all(enough(d, a) for d in (ta, tb, oa, ob))]
    if len(rows) < 20:
        say(f"  on different projects: {len(rows)} agents with {MIN // 2}+ of both in each half, too few")
        return
    rho, value, rel = apart(rows)
    rng = random.Random(0)
    boot = [apart([rng.choice(rows) for _ in rows])[:2] for _ in range(BOOT)]

    def span(k):
        xs = sorted(b[k] for b in boot if b[k] is not None)
        return (f"95% interval {shown(xs[int(0.025 * len(xs))])} to {shown(xs[int(0.975 * len(xs)) - 1])} "
                f"({len(xs)} of {BOOT} resamplings readable)") if xs else "no interval"
    say(f"  time on one half of the projects, the outcome on the other ({len(rows)} agents with {MIN // 2}+ of both in "
        f"each): {shown(rho)}, {span(0)}; corrected for noise (agreement between halves, time {shown(rel[0])}, outcome "
        f"{shown(rel[1])}) {shown(value)}, {span(1)}")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("all-rounder.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
