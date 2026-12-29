"""The whole-project baseline with a floor on its class (added 2026-11-28). The baseline takes its spread from its
own fit's residuals on the past projects matching it, with no minimum: a class of a few projects, barely more than
the fit's terms, gives a spread near nothing. Here the baseline as it is against it with the two fixes
(evaluation.baseline least=20, widen): the categorical values dropped from the match where fewer than 20 past
projects match, and the residuals widened by sqrt(n / (n - p)). The model is not run: on the projects and folds the
dataset's evaluation uses, each project's baseline both ways; typical error, share over at r 0.8, the pinball score
on the log scale, and how often a class fell below 20.

   py -m testing.forecasting.baseline_floor <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/baseline-floor.txt"""

import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import percentile
from business.structure.derivation import derive
from simulation import across, evaluation
from simulation.progress import Progress, plan, records_by_project
from simulation.prospecting import pct, two
from simulation.scoring import beyond, error, pinball

LEAST = 20
RUNS = {"levy": "hours", "pharma": "hours", "hot": "work", "moodle": "turnaround", "bpic2012": "turnaround",
        "scales": "duration", "sf-buildings": "days", "msha": "days", "wahis": "days", "lade": "minutes",
        "dslib-construction": "cost", "taipei": "days",
        "cincinnati-fleet": "days", "llm-training": "minutes"}                         # 2026-12-23


def run(dataset):
    metric = RUNS[dataset]
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    own = records_by_project(M["trace"])
    done = {}
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) \
                and d.value and metric in d.value:
            done[i] = d.value[metric]
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    inputs = {i: evaluation.whole(M["selections"][i], M["uses"].get(metric)) for i in done}
    planned = plan(preparation.folds(M, given), lambda i: i in done, None, evaluation.CAP)
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    rows, small = [], 0
    for fold, chosen in planned:
        others = [(inputs[p], done[p]) for p in sorted(fold.closed) if p in done]
        for i in chosen:
            bar.step()
            small += evaluation.matches(inputs[i], others, kinds) < LEAST
            a = evaluation.baseline(inputs[i], others, kinds)
            b = evaluation.baseline(inputs[i], others, kinds, least=LEAST, widen=True)
            if a and b:
                rows.append((done[i], a, b))
    print(f"{dataset} {metric}: {len(rows)} projects both ways; a class under {LEAST} past projects for {small}")
    for k, name in ((1, "as it is"), (2, f"floor of {LEAST}, widened")):
        err = st.median(error(r[0], percentile(r[k], 0.5)) for r in rows)
        over = sum(beyond(r[0], percentile(r[k], 0.8)) for r in rows) / len(rows)
        pin = st.mean(s for r in rows for q in (0.5, 0.8, 0.9) for s in [pinball(r[0], percentile(r[k], q), q)]
                      if s is not None)
        print(f"  baseline {name}: {pct(err)}, over at r 0.8 {two(over)}, pinball {pin:.3f}", flush=True)


def main(which):
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("baseline-floor.txt", dataset, list(RUNS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
