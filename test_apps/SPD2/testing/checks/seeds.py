"""The Monte Carlo spread (added 2026-11-28): every run draws its samples with seed 0, so the figures carry the luck of
one draw. Each dataset's evaluation run with seeds 0, 1 and 2 (simulation.hooks.seeded), the same projects and folds:
the typical error and share over at r 0.8 of model and baseline, and the model less the baseline, by seed and their
range. A difference smaller than that range is the draw's, not the forecast's. (The sample of projects is a second
source of chance, up to 5 points, reproduction runs: EVIDENCE, calibration.)

   py -m testing.checks.seeds <dataset>|all     writes the dataset's section of data/prospectingclaude/seeds.txt"""

import sys

from simulation import across, evaluation
from simulation.hooks import seeded

SEEDS = (0, 1, 2)
RUNS = {"levy": "hours", "moodle": "turnaround", "msha": "days", "scales": "duration"}
# the headline runs' projects a fold (simulation.descriptors.RUNS), so the seeds are tried on the headline's own
# projects (2026-12-05; before, no limit a fold, so other projects)
PER_FOLD = {"levy": None, "moodle": 200, "msha": 300, "scales": 300}


def run(dataset):
    metric = RUNS[dataset]
    rows = []
    for n in SEEDS:
        with seeded(n):
            e = evaluation.evaluation(dataset, metric=metric, contexts=False, per_fold=PER_FOLD[dataset])
        t, o = e["typical"], e["summary"][0.8]
        rows.append((n, t["model"], t["baseline"], o["model"], o["baseline"]))
        print(f"  seed {n} done", flush=True)
    print(f"{dataset} {metric}: typical error (share over at r 0.8), model | baseline | model less baseline")
    for n, m, b, om, ob in rows:
        print(f"  seed {n}: {100 * m:.1f}% ({om:.2f}) | {100 * b:.1f}% ({ob:.2f}) | {100 * (m - b):+.1f} points")
    span = lambda k: max(r[k] for r in rows) - min(r[k] for r in rows)
    gaps = [r[1] - r[2] for r in rows]
    print(f"  range over seeds: model {100 * span(1):.1f} points, baseline {100 * span(2):.1f}, the difference "
          f"{100 * (max(gaps) - min(gaps)):.1f}; over at r 0.8 model {span(3):.2f}, baseline {span(4):.2f}", flush=True)


def main(which):
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("seeds.txt", dataset, list(RUNS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
