"""Practices spreading between organisations, read from which steps a project runs: for each step of MEASURES (WAHIS:
the control measures a country's veterinary service applies to an outbreak), its share of the projects by year
(simulation.outcomes band), and by agent (the organisation named at the project's last step, AT) and year, cells of
MIN or more; whether an agent's change by the next year follows the gap between the other agents' share and its own
(simulation.diffusion_units follows), against the agents shuffled among each year's projects (SHUFFLES times), the
share of shuffles as high (p). Regression to the mean raises the real and the shuffled alike.

   py -m simulation.measure_diffusion <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/measure-diffusion.txt"""

import random
import sys

from simulation import across
from simulation.diffusion_units import follows, table
from simulation.outcomes import band, load
from simulation.scoring import shown

MEASURES = {"wahis": ("vaccinate", "zone", "wildlife", "screen", "quarantine", "trace", "survey_out", "movement")}
AT = {"wahis": "resolve"}
SHUFFLES = 200


def run(dataset, say):
    M = load(dataset)
    ran, who = {}, {}
    for r in M["trace"]:
        ran.setdefault(r.project, set()).add(r.step)
        if r.step == AT[dataset] and r.agents and len(r.agents) == 1:
            who[r.project] = next(iter(r.agents))
    year = {p: b for p in ran if (b := band(M, dataset, p))}
    years = sorted(set(year.values()))
    say(f"{dataset}: {len(year)} projects, {', '.join(years)}; each measure's share by year, then by agent")
    rng = random.Random(0)
    for m in MEASURES[dataset]:
        by = [sum(m in ran[p] for p in year if year[p] == y) / max(1, sum(1 for p in year if year[p] == y)) for y in years]
        say(f"  {m}: " + " | ".join(f"{x:.0%}" for x in by))
        rows = [(who[p], year[p], int(m in ran[p])) for p in year if p in who]
        share = table(rows, years)
        real, n = follows(share, years)
        if real is None:
            say(f"    follows: {n} agent-years, too few")
            continue
        beat = 0
        for _ in range(SHUFFLES):
            mixed = []
            for y in years:
                here = [r for r in rows if r[1] == y]
                agents = [a for a, _, _ in here]
                rng.shuffle(agents)
                mixed += [(a, y, x) for a, (_, _, x) in zip(agents, here)]
            rho, _ = follows(table(mixed, years), years)
            beat += rho is not None and rho >= real
        top = sorted(share, key=lambda a: -sum(1 for r in rows if r[0] == a))[:5]
        say(f"    follows the others' lead: rank correlation {shown(real)} over {n} agent-years; shuffled as high in {beat} "
            f"of {SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f}); " +
            "; ".join(f"{a} " + " ".join(f"{share[a][y]:.0%}" if y in share[a] else "-" for y in years) for a in top))


def main(which):
    for dataset in MEASURES:
        if which in ("all", dataset):
            with across("measure-diffusion.txt", dataset, list(MEASURES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
