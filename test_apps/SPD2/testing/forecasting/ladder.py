"""The ladder of gains: the paper's hypothesis that a forecast built from steps gains with the step-level information
   the data record. On one dataset, each rung adding one kind of information to the last, all on the same projects:

   whole      the whole project from past projects' totals, nothing else (the baseline, no descriptors)
   steps      the project's steps, each from its own past records, accumulated: structure alone
   + desc     the steps scaled and separated by their descriptors
   + context  each step forecast in a context read from its time once ready (the weekday, hour or month that bears on
              the dataset), with the fallback where fewer than 20 past projects share the value
   + agent    who did each step, their own records mixed with everyone's at their share h / (h + 20)
              (simulation.hooks.pooled); and again only where the agent has five or more records at the step, the
              executor tests showing own records helping experienced agents and hurting newcomers

   and, beside them, the whole project with the descriptors, the baseline the paper compares against. Leave-one-out
   (simulation.window), so the test window does not enter: an upper bound on a long history, alike for every rung;
   the projects GROUP joins left out together (2026-12-23, MLPerf's submissions).

   Each rung against the one it adds to, with a 95% interval on the difference, the projects resampled
   (2026-12-08).

   py -m testing.forecasting.ladder <dataset>|all     writes the dataset's section of data/prospectingclaude/ladder.txt"""

import sys

import business
import preparation
from simulation import across, evaluation
from simulation.coupled import generic
from simulation.descriptors import Nothing
from simulation.hooks import forecasting, pooled
from simulation.prospecting import fallback, model, pct, two
from simulation.window import others

# dataset: (metric, the context read from the step's time, the agent's labels)
RUNS = {"moodle": ("turnaround", "weekday", generic("agent")), "msha": ("days", "month", generic("agent")),
        "lade": ("minutes", "hour", generic("agent")), "sf-buildings": ("days", "month", generic("agent")),
        "bpic2012": ("turnaround", "hour", generic("agent")),
        "cincinnati-fleet": ("days", "weekday", generic("agent")),                    # 2026-12-23
        "llm-training": ("minutes", "month", generic("agent"))}
N = 500


def run(dataset):
    metric, context, agents = RUNS[dataset]
    M = business.load_model(dataset)
    kept = preparation.projects(M, preparation.settings(dataset))
    ids = [kept[k * len(kept) // N] for k in range(min(N, len(kept)))]
    steps = sorted({r.step for r in M["trace"]})
    labels = agents(M, metric)
    every = lambda M: {**M["uses"], metric: evaluation.case_mix(M, metric)}   # as simulation.coupled
    go = lambda contexts: evaluation.evaluation(dataset, metric=metric, contexts=contexts, cap=None)
    runs = {}
    with others(ids, dataset):                           # a submission's runs left out together (simulation.window)
        with model(uses=Nothing()):
            bare = go(False)
        with model(uses=every):
            described = go(False)
            with fallback(), model(contexts={s: context for s in steps}):
                contexted = go(True)
                with forecasting(pooled(labels, metric)):
                    agented = go(True)
                with forecasting(pooled(labels, metric, least=5)):
                    experienced = go(True)
    side = lambda e, kind: {p["project"]: (p["actual"], p[kind]) for p in e["projects"]}
    runs = {"whole": side(bare, "baseline"), "steps": side(bare, "model"), "+ desc": side(described, "model"),
            f"+ {context}": side(contexted, "model"), "+ agent": side(agented, "model"),
            "+ agent, 5+ records at the step": side(experienced, "model"),
            "whole, with the descriptors": side(described, "baseline")}
    shared = set.intersection(*({i for i, (_, f) in r.items() if f.get(0.5) is not None} for r in runs.values()))
    print(f"{dataset} {metric}, leave-one-out: {len(ids)} projects, {len(shared)} forecast by every rung; typical "
          f"error (share over at r 0.8)")
    none = {r: None for r in evaluation.RS}
    for name, r in runs.items():
        s = evaluation.scores([{"actual": r[i][0], "model": r[i][1], "baseline": none} for i in sorted(shared)],
                              evaluation.RS)
        print(f"  {name}: {pct(s['typical']['model'])} ({two(s['summary'][0.8]['model'])})")
    # each rung against the one it adds to, and the steps with the descriptors against the whole with them: the
    # difference in typical error with its 95% interval, the projects resampled (2026-12-08), so a lead of a few
    # points from one sample is read with its chance
    from simulation.scoring import error, interval, median
    names = list(runs)
    against = [(names[k], names[k - 1]) for k in range(1, 5)] + [(names[5], names[3]),
                                                                  ("+ desc", "whole, with the descriptors")]
    for a, b in against:
        cases = [(runs[a][i][0], runs[a][i][1][0.5], runs[b][i][1][0.5]) for i in sorted(shared)]
        diff = lambda cs: median([error(y, f) for y, f, _ in cs]) - median([error(y, g) for y, _, g in cs])
        lo, hi = interval(cases, diff)
        print(f"  {a} less {b}: {diff(cases):+.1%}, 95% interval {lo:+.1%} to {hi:+.1%}")


def main(which):
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("ladder.txt", dataset, list(RUNS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
