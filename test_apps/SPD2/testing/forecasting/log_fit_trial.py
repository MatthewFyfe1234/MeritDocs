"""A trial of the fit on the logarithms (simulation.fit_trials, LOG_FIT): each dataset evaluated as the
descriptor runs are (simulation.evaluation, contexts off, at most CAP projects), the fit as it is and on the logs, on
the projects both forecast: the whole project's typical error and share over at r 0.5, 0.8 and 0.9, and each step's
typical error.

   py -m testing.forecasting.log_fit_trial <dataset>      writes data/<dataset>/prospectingclaude/log-fit-trial.txt"""

import statistics as st
import sys

from simulation import evaluation, fit_trials, results
from simulation.descriptors import RUNS
from simulation.progress import CAP                  # the evaluation's own, as the other trials (2026-12-01; before, 300)
from simulation.scoring import beyond, error


def main(dataset):
    from testing.forecasting.fit_variants import RUNS as TRIALS         # a dataset the descriptor runs leave out (the blueprints)
    metric, per_fold = next(((m, p) for d, m, p in RUNS if d == dataset), TRIALS.get(dataset, (None, None)))
    runs = {}
    for label, on in (("as it is", False), ("on the logs", True)):
        with fit_trials.trial(LOG_FIT=on):
            runs[label] = evaluation.evaluation(dataset, metric=metric, per_fold=per_fold, contexts=False, cap=CAP)
    got = {k: {p["project"]: p for p in e["projects"] if p["model"].get(0.5)} for k, e in runs.items()}
    common = set.intersection(*(set(v) for v in got.values()))
    lines = [f"{dataset} {metric}, the fit as it is and on the logarithms, on the {len(common)} projects both forecast"]
    for k, v in got.items():
        ps = [v[i] for i in common]
        err = st.median(error(p["actual"], p["model"][0.5]) for p in ps)         # 0 or less a miss
        over = [st.mean(beyond(p["actual"], p["model"][r]) for p in ps) for r in (0.5, 0.8, 0.9)]
        lines.append(f"  {k}: typical error {err:.0%}, over at r 0.5 / 0.8 / 0.9 "
                     + " / ".join(f"{o:.2f}" for o in over))
    steps = sorted(set(runs["as it is"]["steps"]) & set(runs["on the logs"]["steps"]))
    cells = []
    for s in steps:
        a, b = (runs[k]["steps"][s].get("typical", {}).get("model") for k in got)
        if a is not None and b is not None:
            cells.append(f"{s} {a:.0%} / {b:.0%}")
    lines.append("  steps, as it is / on the logs: " + ", ".join(cells))
    text = "\n".join(lines)
    print(text)
    (results(dataset) / "log-fit-trial.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
