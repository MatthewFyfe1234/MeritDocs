"""Energy where it is spent (2026-12-23, a review, data/llm-training/SNN.md 18): the runs whose power was measured, each
step's power (power kW, the mean over the step's measured part, as the importer splits the timed readings) and energy
(energy kWh, the steps measured whole) against its minutes. The share of runs where Train's power is above each other
step's; the median power at each step, by agent; the share of the energy and of the minutes at each step. Pass mark,
fixed before its first run (SNN.md 18): Train above Initialise in 90% or more of the runs reading both, above Evaluate
in 75% or more.

   py -m testing.forecasting.step_energy <dataset>     writes the dataset's section of data/prospectingclaude/step-energy.txt"""

import sys

import business
from simulation import across
from simulation.scoring import median

SOURCES = {"llm-training": {"power": "power kW", "energy": "energy kWh", "minutes": "minutes", "main": "train",
                            "others": {"initialise": 0.9, "evaluate": 0.75}}}


def run(M, c, say):
    got = {}                                               # project: {metric: {step: value}}
    for r in M["trace"]:
        if r.metric in (c["power"], c["energy"], c["minutes"]) and isinstance(r.value, (int, float)):
            got.setdefault(r.project, {}).setdefault(r.metric, {})[r.step] = r.value
    runs = {i: v for i, v in got.items() if c["power"] in v}
    agent = {r.project: min(r.agents) for r in M["trace"] if r.project in runs and r.agents}
    steps = sorted({s for v in runs.values() for s in v[c["power"]]})
    say(f"{len(runs)} runs with power measured, {len(set(agent.values()))} agents; median power, kW: "
        + ", ".join(f"{s} {median([v[c['power']][s] for v in runs.values() if s in v[c['power']]]):.1f}"
                    for s in steps))
    passed = []
    for s, mark in c["others"].items():
        both = [v[c["power"]] for v in runs.values() if s in v[c["power"]] and c["main"] in v[c["power"]]]
        above = sum(p[c["main"]] > p[s] for p in both)
        share = above / len(both) if both else None
        passed.append(share is not None and share >= mark)
        say(f"  {c['main']} above {s}: {above} of {len(both)} runs"
            + ("" if share is None else f", {share:.0%}; pass mark {mark:.0%}"))
    for a in sorted(set(agent.values())):
        mine = [v[c["power"]] for i, v in runs.items() if agent.get(i) == a]
        say(f"  {a} ({len(mine)} runs): " + ", ".join(
            f"{s} {median([p[s] for p in mine if s in p]):.1f}" for s in steps if any(s in p for p in mine)))
    whole = [v for v in runs.values() if c["energy"] in v and c["minutes"] in v]
    for s in steps:
        e = [v[c["energy"]].get(s, 0) / sum(v[c["energy"]].values()) for v in whole if v[c["energy"]]]
        m = [v[c["minutes"]].get(s, 0) / sum(v[c["minutes"]].get(k, 0) for k in v[c["energy"]])
             for v in whole if v[c["energy"]]]
        if any(e):
            say(f"  {s}: a median {median(e):.1%} of the energy measured whole, {median(m):.1%} of those steps' "
                f"minutes")
    say(f"pass mark both: {'passed' if all(passed) else 'not passed'}")


def main(dataset):
    if dataset not in SOURCES:
        sys.exit(f"step_energy: one of {', '.join(SOURCES)}")
    M = business.load_model(dataset)
    with across("step-energy.txt", dataset, list(SOURCES)):
        run(M, SOURCES[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
