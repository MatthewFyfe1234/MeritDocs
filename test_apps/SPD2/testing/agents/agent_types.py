"""Two kinds of agent on one skillset (2026-12-30, data/nyc-trees/testing-ideas.md, Two kinds of agent on one
skillset): where agents of two kinds hold the same step, whether one kind's work runs otherwise than the other's
against the model's forecast, on like projects. The master's jobs are skillsets, held by whichever agent covers them;
comparability between the kinds is what lets one forecast serve both.

Each project step done by one agent alone (simulation.agent_view units), its kind by the agent's id (TYPES), against
the model's forecast of it, leave-one-out (simulation.agent_view readings, at r 0.5 and 0.8): its log ratio to the
forecast, and whether it ran over r 0.8 (nominal 0.20). For each step with MIN or more of each kind: the median ratio
and the share over by kind, and the difference, the second kind less the first, within like projects (the categorical
values the metric uses, simulation.evaluation like, less those that decide the kind, as NYC's funding does) with FEW
or more of each, weighted by the second kind's.

   py -m testing.agents.agent_types <dataset> [metric]     writes the dataset's section of
                                                           data/prospectingclaude/agent-types.txt (metric days by
                                                           default)"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from simulation import across, evaluation
from simulation.agent_view import readings, units
from simulation.scoring import beyond

# dataset: (metric by default, the kinds in order, the kind of an agent's id, the descriptors that decide the kind,
# left out of like projects so both kinds can share one)
TYPES = {"nyc-trees": ("days", ("city crew", "contract"),
                       lambda a: "city crew" if a[0] == "k" and a[1:].isdigit() else "contract",
                       {("order", "funding"), ("order", "contract"), ("order", "contract kind")})}
MIN = 30                                                 # records of each kind a step needs
FEW = 5                                                  # of each kind in a stratum of like projects


def main(dataset, metric=None):
    default, kinds, kind_of, deciding = TYPES[dataset]
    metric = metric or default
    M = business.load_model(dataset)
    found = units(M, metric)
    f = readings(M, metric, [(p, s) for p, s, *_ in found], (0.5, 0.8), f"{dataset} expected {metric}")
    described = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    uses = evaluation.case_mix(M, metric)
    uses = None if uses is None else set(uses) - deciding
    like = {}
    rows = defaultdict(list)                             # step -> [(kind, like, log ratio, over)]
    for p, s, a, _, y in found:
        if (p, s) not in f or f[(p, s)][0] <= 0:
            continue
        if p not in like:
            like[p] = evaluation.like(M["selections"][p], described, uses)
        m, high = f[(p, s)]
        rows[s].append((kind_of(a), like[p], math.log(y / m), beyond(y, high)))
    first, second = kinds
    with across("agent-types.txt", dataset, list(TYPES)):
        print(f"{dataset} {metric}: each step's work by kind of agent against the model's forecast (median actual / "
              f"forecast, over at r 0.8, nominal 0.20); {second} less {first} within like projects", flush=True)
        for s in sorted(rows):
            by = {k: [r for r in rows[s] if r[0] == k] for k in kinds}
            if any(len(v) < MIN for v in by.values()):
                print(f"  {s}: " + ", ".join(f"{k} {len(v)}" for k, v in by.items()) + f", under {MIN} of a kind",
                      flush=True)
                continue
            cells = [f"{k} ({len(v)}) {math.exp(st.median(r[2] for r in v)):.2f}, over "
                     f"{sum(r[3] for r in v) / len(v):.2f}" for k, v in by.items()]
            strata = defaultdict(lambda: ([], []))
            for k, key, lr, over in rows[s]:
                strata[key][k == second].append((lr, over))
            used = [(a, b) for a, b in strata.values() if len(a) >= FEW and len(b) >= FEW]
            w = sum(len(b) for _, b in used)
            if w:
                ratio = sum(len(b) * (st.median(x for x, _ in b) - st.median(x for x, _ in a)) for a, b in used) / w
                over = sum(len(b) * (st.mean(o for _, o in b) - st.mean(o for _, o in a)) for a, b in used) / w
                within = (f"; within like projects ({len(used)} strata, {w} {second}) {math.exp(ratio):.2f} times, "
                          f"over {over:+.2f}")
            else:
                within = f"; no stratum of like projects with {FEW}+ of each"
            print(f"  {s}: " + " | ".join(cells) + within, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
