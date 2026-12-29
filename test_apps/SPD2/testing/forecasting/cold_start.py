"""The cold start: a step with no history of its own starts from a given forecast, and learns as records come. The
   DSLIB projects carry each step's planned work from the baseline schedule, known before the work, which stands as
   the given forecast (business.offer's given): the houses' planned cost for their cost, the IT projects' planned
   hours for their working hours (the planner's own estimate of the metric). Each project's steps forecast from the
   records of k other projects (k from KS, drawn at random, DRAWS times), with the plan given where there are none:

   plan       the planned work alone, the given forecast
   model      the step's forecast through the model from the k projects' records, the plan given where they have none
   mixed      the model refining the given forecast by the records (business.project refined), the trace at its
              share k / (k + M), the plan otherwise, for M in MIX and the dataset's own heuristic weight (its
              settings', where set): the given forecast drawn on where the records are few, as the paper has it

   Scored on the step's recorded value: the typical error (median |actual - forecast| / forecast at r 0.5) and the
   share over the forecast at r 0.8 (nominal 0.20; the plan, a single value, read at both).

   py -m testing.forecasting.cold_start [dataset]      dslib-construction (the default) or dslib-it; writes
                                              data/<dataset>/prospectingclaude/cold-start.txt"""

import random
import statistics as st
import sys

import business
from business.analysis.forecasting import distribution, percentile, recorded_value
from business.project import refined
from simulation import results
from simulation.plans import step_plans
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error

KS, DRAWS, MIX = (0, 1, 2, 3, 5, 10), 5, (2, 5)

def step_plan(s, i, S, mu, planned, T):
    """The step's planned value in project i (simulation.plans): not the root's, which holds the project's totals
       (DSLIB IT's project management, brought by the root, so none)."""
    return step_plans(S[i], T, mu, planned).get(s)


# dataset: (the metric forecast, the planned descriptor standing as its given forecast, on the node bringing the step)
RUNS = {"dslib-construction": ("cost", "planned cost"), "dslib-it": ("duration", "planned duration")}


def main(dataset="dslib-construction"):
    metric, planned = RUNS[dataset]
    M = business.load_model(dataset)
    S, mu, T = M["selections"], M["mu"], M["T"]
    own = records_by_project(M["trace"])
    projects = sorted(i for i in S if i in own)
    rng = random.Random(0)
    mixes = sorted({*MIX, *([M["heuristic"]] if M.get("heuristic") else [])})     # the dataset's own weight too
    kinds = ["plan", "model"] + [f"mixed, M {m}" for m in mixes]
    ks = [k for k in KS if k < len(projects)]
    rows = {k: {kind: [] for kind in kinds} for k in ks}
    bar = Progress(f"{dataset} cold start", len(projects))
    for i in projects:
        bar.step()
        others = [p for p in projects if p != i]
        steps = {r.step for r in own[i] if r.metric == metric}
        for k in ks:
            for _ in range(DRAWS if k else 1):
                chosen = set(rng.sample(others, k))
                past = [r for p in chosen for r in own[p]]
                for s in steps:
                    y = recorded_value(own[i], s, i, metric)
                    plan = step_plan(s, i, S, mu, planned, T)
                    if y is None or not plan:
                        continue
                    f = distribution(s, metric, i, past, S, mu, T, given=plan)
                    if f is None:
                        continue
                    rows[k]["plan"].append((y, plan, plan))
                    rows[k]["model"].append((y, percentile(f, 0.5), percentile(f, 0.8)))
                    for m in mixes:                      # the model's refining of a given forecast (2026-12-28;
                        mixed = refined(f, plan, k, m, f"cold|{i}|{s}|{k}")     # before, mix called here)
                        rows[k][f"mixed, M {m}"].append((y, percentile(mixed, 0.5), percentile(mixed, 0.8)))
    lines = [f"{dataset} {metric} at each step, from k other projects' records, the plan ({planned}) given where "
             "there are none: typical error (share over r 0.8, nominal 0.20)"]
    for k in ks:
        cells = []
        for kind in kinds:
            rs = rows[k][kind]                                   # a forecast of 0 or less kept, a miss
            if not rs:
                continue
            e = st.median(error(y, f) for y, f, _ in rs)
            o = st.mean(beyond(y, f8) for y, _, f8 in rs)
            cells.append(f"{kind} {e:.0%} ({o:.2f})")
        lines.append(f"  k {k:2} (n {len(rows[k]['plan'])}): " + " | ".join(cells))
    text = "\n".join(lines)
    print(text)
    (results(dataset) / "cold-start.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:2])
