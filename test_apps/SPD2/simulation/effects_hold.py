"""Whether agents' strengths hold: each agent's effect on the metric and on the outcome (simulation.outcomes effects)
in two random halves of the projects, agents with MIN or more in each half; the rank correlation between halves,
against the same with the agents' labels shuffled among the project steps at each step (SHUFFLES times), the share of
shuffles correlating as well (p).

   py -m simulation.effects_hold <dataset>|all     writes the dataset's section of data/prospectingclaude/effects-hold.txt"""

import random
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, effects, expected_outcome, half, load, outcome, residuals
from simulation.scoring import shown, spearman

SHUFFLES = 100


def held(res, out, exp):
    """The rank correlation between halves of the effect on the metric and on the outcome, with the agents counted."""
    a = effects(res, out, exp, half)
    b = effects(res, out, exp, lambda p: not half(p))
    got = []
    for k in (0, 1):
        both = [w for w in a[k] if a[k][w][1] >= MIN and w in b[k] and b[k][w][1] >= MIN]
        got.append((spearman([a[k][w][0] for w in both], [b[k][w][0] for w in both]) if len(both) >= 10 else None,
                    len(both)))
    return got


def shuffled(res, rng):
    at = {}
    for i, (_, s, who, _) in enumerate(res):
        at.setdefault(s, []).append(who)
    for v in at.values():
        rng.shuffle(v)
    taken = {s: iter(v) for s, v in at.items()}
    return [(p, s, next(taken[s]), e) for p, s, _, e in res]


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    real = held(res, out, exp)
    rng, beat = random.Random(0), [0, 0]
    for n in range(SHUFFLES):
        if n % 20 == 0:
            print(f"  shuffles {n} of {SHUFFLES}", flush=True)
        for k, (rho, _) in enumerate(held(shuffled(res, rng), out, exp)):
            beat[k] += rho is not None and real[k][0] is not None and rho >= real[k][0]
    metric = OUTCOMES[dataset]["metric"]
    for k, name in enumerate((metric, "outcome")):
        rho, n = real[k]
        say(f"{dataset} {name}: {n} agents with {MIN}+ in each half; rank correlation between halves {shown(rho)}, "
            f"shuffled labels as high in {beat[k]} of {SHUFFLES} (p {(beat[k] + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("effects-hold.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
