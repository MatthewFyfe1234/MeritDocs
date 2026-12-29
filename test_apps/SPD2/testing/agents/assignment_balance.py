"""Whether agents are assigned at random: the premise that differences between agents are theirs, not their cases'.
The agent named at a step (ASSIGNED: the courts' district judge, at Close, assigned at filing by the court's random
draw), agents with MIN or more projects; for each descriptor of the selection's root known at the start, how far the
agents' projects differ in it (numerical: the variance of the agents' means; categorical: the spread of the agents'
shares of each value, summed), against the agents shuffled among the projects (SHUFFLES times), the share of shuffles
differing as much (p). Random assignment gives p spread evenly; small p's in several descriptors mean the agents'
cases differ.

   py -m testing.agents.assignment_balance <dataset>|all     writes the dataset's section of
                                                         data/prospectingclaude/assignment-balance.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, load, root

ASSIGNED = {"scales": "close"}
SHUFFLES = 200


def spread(rows, kind):
    by = {}
    for a, x in rows:
        by.setdefault(a, []).append(x)
    groups = [v for v in by.values() if len(v) >= MIN]
    if kind == "numerical":
        return st.pvariance([st.mean(v) for v in groups])
    values = {x for v in groups for x in v}
    return sum(st.pvariance([v.count(x) / len(v) for v in groups]) for x in values)


def run(dataset, say):
    M = load(dataset)
    step = ASSIGNED[dataset]
    who = {r.project: next(iter(r.agents)) for r in M["trace"] if r.step == step and r.agents and len(r.agents) == 1}
    count = {}
    for a in who.values():
        count[a] = count.get(a, 0) + 1
    who = {p: a for p, a in who.items() if count[a] >= MIN}
    kinds = {d.name: d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    say(f"{dataset}: {len(who)} projects, {len(set(who.values()))} agents with {MIN}+ at {step}; how far their projects "
        f"differ at the start, against the agents shuffled")
    rng = random.Random(0)
    for name in sorted({n for p in who for n in root(M, p)}):
        rows = [(a, v) for p, a in who.items() if (v := root(M, p).get(name)) is not None]
        kind = kinds.get(name, "categorical")
        if kind == "numerical":
            rows = [(a, float(v)) for a, v in rows]
        real = spread(rows, kind)
        agents, values, beat = [a for a, _ in rows], [v for _, v in rows], 0
        for _ in range(SHUFFLES):
            rng.shuffle(agents)
            beat += spread(list(zip(agents, values)), kind) >= real
        say(f"  {name} ({kind}): shuffled agents differ as much in {beat} of {SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in ASSIGNED:
        if which in ("all", dataset):
            with across("assignment-balance.txt", dataset, list(ASSIGNED)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
