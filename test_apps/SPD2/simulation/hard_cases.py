"""Whether the best agents' advantage grows with the case's difficulty: agents ranked by their effect on the metric in
the first random half of the projects (simulation.outcomes effects, MIN or more), the top and bottom quarter; in the
second half, their project steps split by the difficulty at arrival (OUTCOMES' "hard", the selection root's
descriptor, in bands), the median residual of the top quarter's less the bottom's, and the same on the outcome
(the mean outcome less its expected value). An advantage growing with difficulty is larger in the harder bands.

   py -m simulation.hard_cases <dataset>|all     writes the dataset's section of data/prospectingclaude/hard-cases.txt"""

import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, effects, expected_outcome, half, load, outcome, residuals, root

HARD = {"mimic-iv-hospital": ("comorbidities", (1, 3)),  # bands: under 1, 1 to 2, 3 or more
        "sf-buildings": ("stories", (2, 4)),
        "scales": ("defendants", (2, 4))}


def run(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    metric, _ = effects(res, out, exp, half)
    ranked = sorted((a for a in metric if metric[a][1] >= MIN), key=lambda a: metric[a][0])
    k = len(ranked) // 4
    top, bottom = set(ranked[:k]), set(ranked[-k:])
    name, cuts = HARD[dataset]
    band = lambda p: sum((root(M, p).get(name) or 0) >= c for c in cuts)
    rows = {}                                            # band -> group -> ([residuals], {projects})
    for p, s, who, e in res:
        if not half(p) and (who in top or who in bottom):
            r = rows.setdefault(band(p), {True: ([], set()), False: ([], set())})[who in top]
            r[0].append(e)
            if p in out:
                r[1].add(p)
    say(f"{dataset}: the quickest {k} and slowest {k} of {len(ranked)} agents (first half); second half by {name}")
    labels = [f"under {cuts[0]}"] + [f"{a} to {b - 1}" for a, b in zip(cuts, cuts[1:])] + [f"{cuts[-1]} or more"]
    for b in sorted(rows):
        t, w = rows[b][True], rows[b][False]
        if len(t[0]) < MIN or len(w[0]) < MIN:
            say(f"  {labels[b]}: too few")
            continue
        gap = st.median(t[0]) - st.median(w[0])
        mean = lambda ps: sum(out[p] - exp[p] for p in ps) / len(ps) if ps else 0.0
        say(f"  {labels[b]}: top less bottom, {OUTCOMES[dataset]['metric']} {gap:+.2f} in log ({len(t[0])} and "
            f"{len(w[0])} steps); outcome {mean(t[1]) - mean(w[1]):+.3f} ({len(t[1])} and {len(w[1])} projects)")


def main(which):
    if which not in ("all", *HARD):                      # those with a difficulty set (2026-12-16; before, a KeyError)
        sys.exit(f"hard_cases: no difficulty set for {which}; one of {', '.join(HARD)}")
    for dataset in HARD:
        if which in ("all", dataset):
            with across("hard-cases.txt", dataset, list(HARD)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
