"""Outcomes at the level of the team: where an outcome per agent is noise (testing.agents.effects_hold), whether pooled by
the job whose steps a project ran (its records at the job's steps), or by its unit (testing.diffusion.diffusion_units UNIT),
it holds. Each group's outcome effect, the mean over its projects of the outcome less its expected value among like
cases (simulation.outcomes), in each random half of the projects, groups with MIN or more in each half; the rank
correlation between halves, against the groups shuffled among the projects (SHUFFLES times), the share of shuffles
correlating as high (p).

   py -m testing.agents.team_outcomes <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/team-outcomes.txt"""

import random
import sys

from simulation import across
from testing.diffusion.diffusion_units import UNIT
from simulation.outcomes import MIN, OUTCOMES, categorical, expected_outcome, half, load, outcome
from simulation.scoring import shown, spearman

SHUFFLES = 200


def held(pairs, excess):
    """pairs [(group, project)]: the rank correlation between halves of the groups' outcome effects, and how many."""
    by = {}
    for g, p in pairs:
        by.setdefault(g, ([], []))[0 if half(p) else 1].append(excess[p])
    both = [(sum(a) / len(a), sum(b) / len(b)) for a, b in by.values() if len(a) >= MIN and len(b) >= MIN]
    return (spearman(*zip(*both)) if len(both) >= 5 else None), len(both)


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    excess = {p: out[p] - exp[p] for p in out}
    jobs = {(M["G"].steps[r.step].job, r.project) for r in M["trace"] if r.project in excess and r.step in M["G"].steps}
    levels = {"job": sorted(jobs)}
    if dataset in UNIT:
        levels["unit"] = sorted((u, p) for p, u in categorical(M, UNIT[dataset]).items() if p in excess)
    rng = random.Random(0)
    for name, pairs in levels.items():
        real, n = held(pairs, excess)
        if real is None:
            say(f"{dataset} by {name}: {n} with {MIN}+ projects in each half, too few")
            continue
        groups, beat = [g for g, _ in pairs], 0
        for _ in range(SHUFFLES):
            rng.shuffle(groups)
            rho, _ = held(list(zip(groups, [p for _, p in pairs])), excess)
            beat += rho is not None and rho >= real
        say(f"{dataset} by {name}: {n} groups with {MIN}+ projects in each half; outcome effect's rank correlation "
            f"between halves {shown(real)}; shuffled groups as high in {beat} of {SHUFFLES} "
            f"(p {(beat + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("team-outcomes.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
