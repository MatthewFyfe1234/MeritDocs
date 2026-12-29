"""Forecasting during progress, leave-one-out: simulation.unfolding with each project forecast from every other
   project's records, not only the past ended before its fold. Forward in time a short window leaves the long
   projects out of the past and both forecasts run long (simulation.window); this asks whether the steps' lead during
   progress, and the courts' loss of it, hold once the past holds the long projects too. The future is included, so
   it is an upper bound on what a long history gives, the same for every arm.

   py -m testing.forecasting.unfolding_others <dataset>|all     writes data/<dataset>/prospectingclaude/
                                                       unfolding-<metric>-paired-others.txt"""

import sys

import business
import preparation
from simulation import unfolding
from simulation.window import others

# (dataset, metric, projects tested), the datasets tested forward in time whose forecasts during progress changed
RUNS = [("sf-buildings", "days", 500), ("scales", "duration", 500), ("wahis", "days", 500),
        ("bpic2012", "turnaround", 500), ("msha", "days", 500), ("taipei", "days", 500),
        ("cincinnati-fleet", "days", 500), ("llm-training", "minutes", 500)]          # 2026-12-23


def main(which):
    for dataset, metric, limit in RUNS:
        if which not in ("all", dataset):
            continue
        M = business.load_model(dataset)
        kept = preparation.projects(M, preparation.settings(dataset))
        n = min(len(kept), 2 * limit)                    # evenly spaced, twice the limit, as some are not kept
        with others([kept[k * len(kept) // n] for k in range(n)]):
            rows = unfolding.unfolding(dataset, metric, limit)
        unfolding.report(dataset, metric, rows, paired=True, tag="-others")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
