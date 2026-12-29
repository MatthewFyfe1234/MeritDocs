"""How often a forecast of time falls below zero (2026-11-29): a fitted step's samples are its centre plus resampled
residuals, so a short step with a wide spread can go under zero, which no time can be. For each dataset, its elapsed
metric (dataset.json's records), PER projects evenly spaced through its folds, each forecast from its fold's past
(business.offer, contexts off): the share of step samples below zero, of steps whose median is below zero, and of
projects whose accumulated value has samples below zero, with the steps most affected. Sizes the problem before any
clamp at zero is decided (NOTES).

   py -m testing.checks.negative_samples <dataset>|all     writes the dataset's section of
                                                       data/prospectingclaude/negative-samples.txt"""

import sys
from collections import defaultdict

import business
import preparation
from simulation import across
from simulation.progress import Memo, Progress, plan

PER = 200


def elapsed(dataset):
    return (business.dataset_info(dataset).get("records") or {}).get("elapsed")


def run(dataset):
    metric = elapsed(dataset)
    M = business.load_model(dataset)
    if metric not in M["G"].metrics:
        print(f"{dataset}: no elapsed metric")
        return
    chosen = plan(preparation.folds(M, preparation.settings(dataset)), lambda i: True, None, PER)
    bar, memo = Progress(f"{dataset} {metric}", sum(len(c) for _, c in chosen)), Memo()
    samples = below = 0
    steps, low_medians, totals, low_totals = 0, 0, 0, 0
    by_step = defaultdict(lambda: [0, 0])                # step: [samples below zero, samples]
    for fold, ids in chosen:
        for i in ids:
            bar.step()
            o = business.offer({**M, "trace": fold.past}, M["selections"], i, 0.5, memo=memo.of(fold.past))
            for s, ms in o.step_samples.items():
                x = ms.get(metric)
                if not x:
                    continue
                k = sum(v < 0 for v in x)
                samples, below = samples + len(x), below + k
                by_step[s][0] += k
                by_step[s][1] += len(x)
                steps += 1
                low_medians += sorted(x)[len(x) // 2] < 0
            run_ = o.samples.get(metric)
            if run_:
                totals += 1
                low_totals += any(v < 0 for v in run_)
    print(f"{dataset} {metric}: {sum(len(c) for _, c in chosen)} projects, {steps} step forecasts")
    if not samples:
        print("  no forecasts")
        return
    print(f"  step samples below zero {below / samples:.1%}; steps whose median is below zero {low_medians} of "
          f"{steps}; projects with any total below zero {low_totals} of {totals}")
    worst = sorted(((k / n, s) for s, (k, n) in by_step.items() if n), reverse=True)[:3]
    print("  most affected: " + ", ".join(f"{s} {share:.1%}" for share, s in worst if share > 0) or "  none")


def main(which):
    datasets = sorted(name for name, p in business.folders().items()      # in a group too (data/llm)
                      if (p / "trace.json").is_file() and name != "generic" and elapsed(name))
    for dataset in datasets:
        if which in ("all", dataset):
            with across("negative-samples.txt", dataset, datasets):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
