"""Practices spreading between organisations, read from which steps a project runs: for each step of MEASURES (WAHIS:
the control measures a country's veterinary service applies to an outbreak), its share of the projects by year
(simulation.outcomes band), and by agent (the organisation named at the project's last step, AT) and year, cells of
MIN or more; whether an agent's change by the next year follows the gap between the other agents' share and its own
(testing.diffusion.diffusion_units follows), against the agents shuffled among each year's projects (SHUFFLES times), the
share of shuffles as high (p). Regression to the mean raises the real and the shuffled alike.

   py -m testing.diffusion.measure_diffusion <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/measure-diffusion.txt"""

import random
import sys

from business.structure.derivation import derive
from simulation import across
from testing.diffusion.diffusion_units import follows, table
from simulation.outcomes import band, load
from simulation.scoring import shown

MEASURES = {"wahis": ("vaccinate", "zone", "wildlife", "screen", "quarantine", "trace", "survey_out", "movement"),
            # LLM production (2026-12-23): the hub's methods, as the steps a model's method necessitates, by uploader
            "llm-training": ("merging", "fine-tuning", "continuing")}
AT = {"wahis": "resolve", "llm-training": "upload"}
# read from the steps the need necessitates, as half the hub's method steps are unrecorded (RATIONALE.md)
NECESSITATED = {"llm-training"}
# the projects that could run a measure (2026-12-23): the hub's models, MLPerf's runs never merging or fine-tuning
AMONG = {"llm-training": "leaderboard"}
# the share running none of them, read beside them (2026-12-23): the hub's models trained from scratch
SCRATCH = {"llm-training": "from scratch"}
SHUFFLES = 200
FEW = 30                                                 # agent-years below which whether agents follow is not read


def run(dataset, say):
    M = load(dataset)
    ran, who = {}, {}
    for r in M["trace"]:
        ran.setdefault(r.project, set()).add(r.step)
    if dataset in NECESSITATED:                          # the steps its need necessitates, recorded or not
        ran = {p: set(derive(M["selections"][p], M["mu"], M["G"]).steps) for p in ran}
    if dataset in AMONG:                                 # only the projects that could run a measure
        ran = {p: s for p, s in ran.items() if AMONG[dataset] in s}
    for r in M["trace"]:
        if r.step == AT[dataset] and r.agents and len(r.agents) == 1:
            who[r.project] = next(iter(r.agents))
    year = {p: b for p in ran if (b := band(M, dataset, p))}
    years = sorted(set(year.values()))
    say(f"{dataset}: {len(year)} projects, {', '.join(years)}; each measure's share by year, then by agent")
    rng = random.Random(0)
    if dataset in SCRATCH:                               # none of the measures run: the hub's models from scratch
        ran = {p: s | ({SCRATCH[dataset]} if not s & set(MEASURES[dataset]) else set()) for p, s in ran.items()}
    for m in (*MEASURES[dataset], *([SCRATCH[dataset]] if dataset in SCRATCH else [])):
        by = [sum(m in ran[p] for p in year if year[p] == y) / max(1, sum(1 for p in year if year[p] == y)) for y in years]
        say(f"  {m}: " + " | ".join(f"{x:.0%}" for x in by))
        rows = [(who[p], year[p], int(m in ran[p])) for p in year if p in who]
        share = table(rows, years)
        real, n = follows(share, years)
        if real is None or n < FEW:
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
