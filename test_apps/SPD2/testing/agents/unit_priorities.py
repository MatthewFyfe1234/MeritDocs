"""Each unit's revealed priorities: the agents a unit (testing.diffusion.diffusion_units UNIT) uses at its step, read through
their effects on the metric and on the outcome over all their work (simulation.outcomes effects, agents with MIN or
more of both). Each unit's mean effect of the agents on its projects, both ways; whether units differ more than chance,
the spread of the units' means against the units shuffled among the projects (SHUFFLES times), the share of shuffles
spread as widely (p).

   py -m testing.agents.unit_priorities <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/unit-priorities.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from testing.diffusion.diffusion_units import UNIT
from simulation.fluids import giver
from simulation.outcomes import MIN, OUTCOMES, categorical, effects, expected_outcome, load, outcome, residuals

SHUFFLES = 200


def means(rows):
    by = {}
    for u, d, o in rows:
        by.setdefault(u, []).append((d, o))
    return {u: (st.mean(d for d, _ in v), st.mean(o for _, o in v), len(v)) for u, v in by.items() if len(v) >= MIN}


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    metric, result = effects(residuals(M, dataset), out, expected_outcome(M, dataset, out))
    unit, who = categorical(M, UNIT[dataset]), giver(M, dataset)
    rows = [(unit[p], metric[a][0], result[a][0]) for p, a in who.items() if p in unit and a in metric and a in result
            and metric[a][1] >= MIN and result[a][1] >= MIN]
    real = means(rows)
    if len(real) < 3:
        say(f"{dataset}: {len(real)} units with {MIN}+ projects by ranked agents, too few")
        return
    say(f"{dataset}: {len(rows)} projects by agents with {MIN}+ of both; each {UNIT[dataset]}'s agents, mean effect on "
        f"{OUTCOMES[dataset]['metric']} (as times the forecast) and on the outcome")
    for u, (d, o, n) in sorted(real.items(), key=lambda kv: kv[1][0]):
        say(f"  {u}: {math.exp(d):.2f}, outcome {o:+.3f} ({n})")
    spread = lambda m, k: st.pstdev(v[k] for v in m.values())
    rng, beat = random.Random(0), [0, 0]
    us = [u for u, _, _ in rows]
    for _ in range(SHUFFLES):
        rng.shuffle(us)
        m = means([(u, d, o) for u, (_, d, o) in zip(us, rows)])
        for k in (0, 1):
            beat[k] += spread(m, k) >= spread(real, k)
    say(f"  units differ beyond chance: {OUTCOMES[dataset]['metric']} in {beat[0]} of {SHUFFLES} shuffles as wide "
        f"(p {(beat[0] + 1) / (SHUFFLES + 1):.3f}); outcome {beat[1]} (p {(beat[1] + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in UNIT:
        if which in ("all", dataset):
            with across("unit-priorities.txt", dataset, list(UNIT)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
