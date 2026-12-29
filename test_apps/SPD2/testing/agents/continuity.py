"""The continuity lever: whether a project seen by fewer agents goes better. Each project's steps done by one agent
alone (simulation.outcomes residuals); its continuity, the distinct agents over those steps. Compared within projects
with the same number of such steps (2, 3, 4), so a longer project's more agents are not read as discontinuity: the
mean residual (the metric against its forecast) and the outcome less its expected value, by distinct agents.

   py -m testing.agents.continuity <dataset>|all     writes the dataset's section of data/prospectingclaude/continuity.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, expected_outcome, load, outcome, residuals


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    by = {}                                              # project -> [(agent, residual)]
    for p, _, who, e in residuals(M, dataset):
        by.setdefault(p, []).append((who, e))
    say(f"{dataset}: projects by their steps done by one agent, and the distinct agents over them")
    for n in (2, 3, 4):
        cells = []
        for k in range(1, n + 1):
            ps = [p for p, v in by.items() if len(v) == n and len({w for w, _ in v}) == k]
            if len(ps) < MIN:
                continue
            e = st.median(st.mean(x for _, x in by[p]) for p in ps)
            known = [p for p in ps if p in out]
            o = sum(out[p] - exp[p] for p in known) / len(known) if known else float("nan")
            cells.append(f"{k} agents: {math.exp(e):.2f} of forecast, outcome {o:+.3f} ({len(ps)})")
        say(f"  {n} steps: " + "; ".join(cells))


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("continuity.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
