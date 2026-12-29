"""Two contexts mixed (the checklist's "Cross-dimensional forecasts"): a step's forecast drawing on each context its
   records share, each weighted by what its records tell. Each context a group whose own records are mixed with
   everyone's at the group's share h / (h + k), h the group's other projects at the step (simulation.hooks.pooled),
   so a thin group leans on everyone and never leaves a project without a forecast. Four runs, the descriptors on,
   the dataset's own contexts off: neither, the first context pooled, the second, both nested (each mixing within the
   other's forecast). Whether the second adds once the first is known.

   The pairs are who did the work and when it was ready, and the machine shop's worker and machine, the agent and the
   tool, which the trace should keep apart (the checklist's "Attribution"): if each adds beside the other, neither
   stands in for the other.

   Scored on the same projects, as pooling leaves none without a forecast: the whole project's typical error and share
   over at r 0.8, and each step's against its plain median.

   py -m testing.forecasting.two_contexts <dataset>|all     writes the dataset's section of data/prospectingclaude/two-contexts.txt"""

import sys

import business
from simulation import across
from simulation.coupled import generic, levy
from simulation.evaluation import case_mix
from simulation.hooks import forecasting, pooled
from simulation.prospecting import common, evaluate, model, pct, two

# dataset: (metric, projects a fold, (name, builder), (name, builder)), each builder(M, metric) -> {(project, step): value}
PAIRS = {"moodle": ("turnaround", 200, ("agent", generic("agent")), ("weekday", generic("weekday"))),
         "bpic2012": ("turnaround", 300, ("staff", generic("agent")), ("hour", generic("hour"))),
         "lade": ("minutes", 500, ("courier", generic("agent")), ("hour", generic("hour"))),
         "msha": ("hours", 300, ("office", generic("agent")), ("month", generic("month"))),
         "sf-buildings": ("days", 300, ("contractor", generic("agent")), ("month", generic("month"))),
         "levy": ("hours", None, ("worker", levy("worker")), ("machine", levy("machine"))),
         # 2026-12-23
         "cincinnati-fleet": ("days", 300, ("shop", generic("agent")), ("weekday", generic("weekday"))),
         "llm-training": ("minutes", None, ("organisation", generic("agent")), ("month", generic("month")))}


def run(dataset):
    metric, per_fold, (a, build_a), (b, build_b) = PAIRS[dataset]
    M = business.load_model(dataset)
    groups = {a: build_a(M, metric), b: build_b(M, metric)}
    # the dataset's own uses, every descriptor where it gives none, the root's where it reads nothing (as
    # simulation.coupled)
    uses = lambda M: {**M["uses"], metric: case_mix(M, metric)}
    name = lambda tag: f"two-{metric}-{tag}"
    runs = {}
    with model(uses=uses):
        runs["neither"] = evaluate(dataset, name("neither"), metric, per_fold, contexts=False)
        for g in (a, b):
            with forecasting(pooled(groups[g], metric)):
                runs[g] = evaluate(dataset, name(g), metric, per_fold, contexts=False)
        with forecasting(pooled(groups[a], metric)), forecasting(pooled(groups[b], metric, seed=1)):
            runs["both"] = evaluate(dataset, name("both"), metric, per_fold, contexts=False)
    common(dataset, {k: f"{name(k)}.json" for k in runs})
    print(f"\n{dataset} {metric}, each step: typical error (share over at r 0.8), the plain median's beside")
    for s, v in runs["neither"]["steps"].items():
        cells = []
        for k, e in runs.items():
            w = e["steps"].get(s)
            if w:
                cells.append(f"{k} {pct(w['typical'].get('model'))} ({two(w['summary'][0.8]['model'])})")
        print(f"  {s} (n {v['n']}, plain {pct(v['typical'].get('baseline'))}): " + " | ".join(cells))


def main(which):
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("two-contexts.txt", dataset, list(PAIRS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
