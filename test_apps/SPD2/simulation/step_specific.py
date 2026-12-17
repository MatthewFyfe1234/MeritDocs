"""Whether an agent's strength is general or of a step: agents with MIN or more project steps at each of two steps
(their two most worked), each one's median residual at either (simulation.outcomes residuals). The rank correlation
across agents of the one with the other, beside the same agents' correlation within their most worked step between
random halves of its projects, the most a general strength could show.

   py -m simulation.step_specific <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/step-specific.txt"""

import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, half, load, residuals
from simulation.scoring import shown, spearman


def run(dataset, say):
    M = load(dataset)
    at = {}                                              # agent -> step -> [(residual, first half)]
    for p, s, who, e in residuals(M, dataset):
        at.setdefault(who, {}).setdefault(s, []).append((e, half(p)))
    pairs, within = [], []
    for who, steps in at.items():
        worked = sorted((s for s in steps if len(steps[s]) >= MIN), key=lambda s: -len(steps[s]))
        if len(worked) < 2:
            continue
        one, two = sorted(worked[:2])
        pairs.append((st.median(e for e, _ in steps[one]), st.median(e for e, _ in steps[two])))
        main = steps[worked[0]]
        a, b = [e for e, h in main if h], [e for e, h in main if not h]
        if len(a) >= MIN // 2 and len(b) >= MIN // 2:
            within.append((st.median(a), st.median(b)))
    if len(pairs) < 10:
        say(f"{dataset}: {len(pairs)} agents with {MIN}+ at two steps, too few")
        return
    say(f"{dataset}: {len(pairs)} agents with {MIN}+ project steps at two steps; rank correlation of their effect at "
        f"one step with the other {shown(spearman(*zip(*pairs)))}; within their main step between halves "
        f"{shown(spearman(*zip(*within)) if len(within) >= 10 else None)} ({len(within)} agents)")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("step-specific.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
