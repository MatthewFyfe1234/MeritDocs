"""The model on the same information as the baseline (added 2026-11-28). Forward in time the model learns from every
step that had ended, those of projects still running included, while the whole-project baseline learns only from
projects already finished, the quicker ones. Each dataset's forward evaluation run twice, the model's past as it is
and cut to the finished projects' records (simulation.hooks.finished_only), scored on the projects every run
forecast: how much of the model's lead and calibration is the step structure, and how much the partial records.

   py -m testing.forecasting.finished_only <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/finished-only.txt"""

import sys

from simulation import across, evaluation
from simulation.hooks import finished_only
from simulation.prospecting import pct, two

RUNS = {"moodle": "turnaround", "bpic2012": "turnaround", "scales": "duration", "sf-buildings": "days",
        "msha": "days", "wahis": "days", "hot": "work", "lade": "minutes", "pharma": "hours",
        "taipei": "days", "washington": "days", "nyc-parks": "days",
        "cincinnati-fleet": "days", "llm-training": "minutes"}                         # 2026-12-23


def run(dataset):
    metric = RUNS[dataset]
    arms = {}
    e = evaluation.evaluation(dataset, metric=metric, contexts=False)
    arms["every ended step"] = {p["project"]: p for p in e["projects"]}
    print(f"  every ended step done, {len(e['projects'])} tested", flush=True)
    with finished_only():
        e = evaluation.evaluation(dataset, metric=metric, contexts=False)
    arms["finished projects only"] = {p["project"]: p for p in e["projects"]}
    print(f"  finished projects only done", flush=True)
    given = {name: {i for i, p in a.items() if p["model"][0.5] is not None} for name, a in arms.items()}
    shared = sorted(set.intersection(*given.values()) & {i for i, p in arms["every ended step"].items()
                                                          if p["baseline"][0.5] is not None})
    print(f"{dataset} {metric}, forward: the model forecast {', '.join(f'{len(v)} ({k})' for k, v in given.items())};"
          f" on the {len(shared)} every arm and the baseline forecast, typical error (share over at r 0.8):")
    for name, a in arms.items():
        s = evaluation.scores([a[i] for i in shared], evaluation.RS)
        print(f"  model, {name}: {pct(s['typical']['model'])} ({two(s['summary'][0.8]['model'])})")
    s = evaluation.scores([arms["every ended step"][i] for i in shared], evaluation.RS)
    print(f"  baseline (finished projects only, as always): {pct(s['typical']['baseline'])} "
          f"({two(s['summary'][0.8]['baseline'])})")


def main(which):
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("finished-only.txt", dataset, list(RUNS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
