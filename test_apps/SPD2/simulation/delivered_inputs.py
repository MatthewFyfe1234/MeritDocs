"""Outputs delivered during progress: do the outputs already delivered to a step fed by several paths, showing which
   inputs it still waits on, sharpen the forecast of when it is ready? For each converging step of a finished project
   (two or more steps supplying it in the project's process), its inputs in the order they actually arrived, on the
   dataset's folds:

   at start    when it is ready forecast from the start: in each run, the latest of its inputs' accumulated finishes
               (business.analysis.accumulation.accumulate, sampled)
   delivered   after the first j inputs are delivered, j from 1 to all but one: those inputs at their recorded
               finishes, each one still awaited at its forecast finish, or now if the forecast has passed

   Scored on when it was ready, as recorded (business.delivered): the typical error (median |actual - forecast| /
   forecast at r 0.5) and the share later than the forecast at r 0.8 (nominal 0.20).

   py -m simulation.delivered_inputs <dataset>|all     writes the dataset's section of
                                                       data/prospectingclaude/delivered-inputs.txt"""

import statistics as st
import sys

import business
import preparation
from business.analysis.accumulation import accumulate, add_job_orders, product_values
from business.analysis.forecasting import percentile, product_value
from business.structure.derivation import derive
from simulation import across
from simulation.progress import Memo, Progress, plan, records_by_project
from simulation.scoring import beyond, error

DATASETS = {"dslib-construction": "duration", "dslib-it": "duration", "scales": "duration", "mimic-iv": "duration"}


def run(dataset, metric, say):
    M = business.load_model(dataset)
    S, mu, G = M["selections"], M["mu"], M["G"]
    ops = M["operators"][metric]
    own = records_by_project(M["trace"])
    done = {}
    for i in S:
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.value and metric in d.value and metric in d.accumulated:
            done[i] = d
    planned = plan(preparation.folds(M, preparation.settings(dataset)), lambda i: i in done)
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    rows = {}                                            # j delivered: [(actual, start (r 0.5, r 0.8), now (r 0.5, r 0.8))]
    memo = Memo()
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        past = {**M, "trace": fold.past}
        for i in chosen:
            bar.step()
            o = business.offer(past, S, i, 0.5, memo=shared)
            steps = {s: v.get(metric) for s, v in o.step_samples.items()}
            if not steps or not all(steps.values()):
                continue
            process = derive(S[i], mu, G)
            ordered = add_job_orders(process, G)
            products = product_values(process, G, metric, ops, lambda e: product_value(e, metric, i, S, mu))
            X, _ = accumulate(ordered, steps, products, ops)
            finished = done[i].accumulated[metric]
            for v in process.steps:
                inputs = [u for u, w in ordered.precedence if w == v]
                if len(inputs) < 2 or v not in done[i].arrived[metric] or not all(u in finished for u in inputs):
                    continue
                actual = done[i].arrived[metric][v]
                inputs.sort(key=lambda u: finished[u])
                runs = len(X[inputs[0]])
                start = [max(X[u][k] for u in inputs) for k in range(runs)]
                for j in range(1, len(inputs)):
                    now, arrived = finished[inputs[j - 1]], max(finished[u] for u in inputs[:j])
                    update = [max(arrived, *(max(X[u][k], now) for u in inputs[j:])) for k in range(runs)]
                    elapsed = [max(x, now) for x in start]      # the time passed known, not which inputs came
                    rows.setdefault(j, []).append((actual, (percentile(start, 0.5), percentile(start, 0.8)),
                                                   (percentile(update, 0.5), percentile(update, 0.8)),
                                                   (percentile(elapsed, 0.5), percentile(elapsed, 0.8))))
    say(f"{dataset} {metric}: when a step fed by several paths is ready, after j of its inputs delivered: typical "
        f"error (share later than r 0.8, nominal 0.20)")
    for j, rs in sorted(rows.items()):
        if len(rs) < 5:                                  # a forecast of 0 or less kept, a miss
            continue
        err = lambda k: st.median(error(y, f[k][0]) for y, *f in rs)
        late = lambda k: st.mean(beyond(y, f[k][1]) for y, *f in rs)
        closer = sum(abs(y - b[0]) < abs(y - e[0]) for y, a, b, e in rs)
        further = sum(abs(y - b[0]) > abs(y - e[0]) for y, a, b, e in rs)
        say(f"  {j} finished (n {len(rs)}): at start {err(0):.0%} ({late(0):.2f}) | time elapsed {err(2):.0%} "
            f"({late(2):.2f}) | which inputs finished {err(1):.0%} ({late(1):.2f}); against time elapsed, closer in "
            f"{closer}, further in {further}, the same in {len(rs) - closer - further}")


def main(which):
    for dataset, metric in DATASETS.items():
        if which in ("all", dataset):
            with across("delivered-inputs.txt", dataset, list(DATASETS)):
                run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
