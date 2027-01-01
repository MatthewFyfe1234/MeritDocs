"""Steps whose records are mostly zero (2026-12-30, a review: washington's Bid, Start and Power score a typical error
of exactly 100% for the model and the plain median alike, as an actual of zero is 100% off whatever the forecast;
etp's revise "inf%"). MODELLING.md takes mostly zero values for an artefact. For each step, its projects' values of
the metric (each project's records at the step summed): how many, the share exactly zero, the share at or below the
LOW quantile's value of the nonzero ones, and the nonzero ones' median.

   py -m testing.checks.zero_steps <dataset> <metric>     writes data/<dataset>/prospectingclaude/zero-steps-<metric>.txt"""

import statistics as st
import sys
from collections import defaultdict

import business
from simulation import results

LOW = 0.05


def main(dataset, metric):
    M = business.load_model(dataset)
    value = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            value[(r.project, r.step)] += r.value
    by = defaultdict(list)
    for (_, s), v in value.items():
        by[s].append(v)
    lines = [f"{dataset} {metric}: each step's projects, the share exactly zero, and the nonzero values' median "
             f"(and their {LOW:.0%} quantile)"]
    for s in sorted(by, key=lambda s: -sum(v == 0 for v in by[s]) / len(by[s])):
        v = by[s]
        nonzero = sorted(x for x in v if x != 0)
        low = nonzero[int(LOW * len(nonzero))] if nonzero else None
        lines.append(f"  {s} (n {len(v)}): zero {sum(x == 0 for x in v) / len(v):.0%}; nonzero median "
                     f"{st.median(nonzero) if nonzero else '-'}, {LOW:.0%} quantile {low if low is not None else '-'}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / f"zero-steps-{metric}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
