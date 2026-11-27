"""Do forecasts of when a step is ready hold at converging steps? A step that waits on two or more others in a
project's derived process is ready when the last of them is done. Its readiness, from the project's start, is
forecast two ways and set against when it was ready by the project's records:

   model     each step's duration drawn from its forecast samples (business.offer's step samples), each step done
             at the latest of its predecessors plus its duration, path by path, sample by sample: the converging
             step ready at the latest of its predecessors, the maximum taken over samples, as accumulation does
   medians   each step at its median, done at the latest of its predecessors plus it: the critical path of medians,
             which ignores that the latest of several uncertain paths is later than the latest of their medians

Scored by the share of converging steps ready later than the forecast at r (for the medians, the one forecast),
against 1 - r, and the typical error at r 0.5. The metric is a duration accumulated by the time operators.

When a step "was ready" is rebuilt from its predecessors' recorded durations along the process, not read from the
records' times, so waiting between steps does not count, and the forecasts are scored against the process's own
timing of the records: reading it from the records would be sound only where a system timed the work as it
happened, not where the actuals were typed in afterwards (DSLIB).

   py -m simulation.converging <dataset> <metric> [projects]   writes data/<dataset>/converging-<metric>.txt"""

import random
import statistics as st
import sys

import business
from simulation import results
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, error
import preparation
from business.analysis.forecasting import percentile
from business.structure.derivation import derive

SAMPLES = 1000
RS = (0.5, 0.8, 0.9)


def finish_times(order, preds, duration):
    """Each step's finish, its predecessors' latest plus its duration, steps in an order respecting preds."""
    done = {}
    for s in order:
        done[s] = max((done[u] for u in preds[s]), default=0.0) + duration(s)
    return done


def topological(steps, preds):
    out, seen = [], set()
    def visit(s):
        if s in seen:
            return
        seen.add(s)
        for u in preds[s]:
            visit(u)
        out.append(s)
    for s in sorted(steps):
        visit(s)
    return out


def main(dataset_id, metric, limit=None):
    M = business.load_model(dataset_id)
    given = preparation.settings(dataset_id)
    rng = random.Random(0)
    tested = []
    for fold in preparation.folds(M, given):
        tested += [(fold, i) for i in fold.tested]
    if limit and len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    rows = []                                            # (predecessors, actual ready, model samples, medians)
    own_records, memo = records_by_project(M["trace"]), Memo()
    bar = Progress(f"{dataset_id} {metric}", len(tested))
    for n, (fold, i) in enumerate(tested):
        bar.step()
        d = business.delivered({**M, "trace": own_records.get(i, [])}, i)
        process = derive(M["selections"][i], M["mu"], M["G"])
        if not d.recorded or len(d.recorded) != len(process.steps) or not all(metric in v for v in d.recorded.values()):
            continue
        preds = {s: sorted(u for u, v in process.precedence if v == s) for s in process.steps}
        converging = [s for s in process.steps if len(preds[s]) >= 2]
        if not converging:
            continue
        offered = business.offer({**M, "trace": fold.past}, M["selections"], i, 0.5, memo=memo.of(fold.past))
        own = {s: offered.step_samples.get(s, {}).get(metric) for s in process.steps}
        if any(not o for o in own.values()):
            continue
        order = topological(process.steps, preds)
        actual = finish_times(order, preds, lambda s: d.recorded[s][metric])
        medians = finish_times(order, preds, lambda s: percentile(own[s], 0.5))
        draws = [finish_times(order, preds, lambda s: rng.choice(own[s])) for _ in range(SAMPLES)]
        for v in converging:
            ready = lambda done: max(done[u] for u in preds[v])
            rows.append((len(preds[v]), ready(actual), [ready(x) for x in draws], ready(medians)))
    lines = [f"{dataset_id} {metric}: {len(rows)} converging steps (two or more predecessors), when each was ready",
             "against its forecast; share later than the forecast at r 0.5 / 0.8 / 0.9 (nominal 0.50 / 0.20 / 0.10)",
             "and typical error at r 0.5; the medians give one forecast, scored at each r alike"]
    for label, part in [("all", rows)] + [(f"{k} predecessors", [r for r in rows if r[0] == k])
                                          for k in sorted({r[0] for r in rows})]:
        if len(part) < 20:
            continue
        model_over = [sum(beyond(a, percentile(f, r)) for _, a, f, _ in part) / len(part) for r in RS]
        model_err = st.median(error(a, percentile(f, 0.5)) for _, a, f, _ in part)    # 0 or less a miss
        med_over = sum(beyond(a, m) for _, a, _, m in part) / len(part)
        med_err = st.median(error(a, m) for _, a, _, m in part)
        lines.append(f"  {label} (n {len(part)}): model over {' / '.join(f'{o:.2f}' for o in model_over)}, error "
                     f"{model_err:.0%} | medians over {med_over:.2f}, error {med_err:.0%}")
    text = "\n".join(lines)
    print(text)
    (results(dataset_id) / f"converging-{metric}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
