"""Do forecasts of when a step is ready hold at converging steps? A step that waits on two or more others in a
project's derived process is ready when the last of them is done. Its readiness, from the project's start, is
forecast two ways and set against when it was ready by the project's records:

   model     each step's forecast samples (business.offer's step samples) accumulated by the model along G_T-hat^J,
             a job's steps in turn (business.analysis.accumulation: along, accumulate, arriving), run by run: the
             converging step ready when the values arriving at it are merged
   medians   the same accumulation with each step at its median: the critical path of medians, which ignores that
             the latest of several uncertain paths is later than the latest of their medians

Scored by the share of converging steps ready later than the forecast at r (for the medians, the one forecast),
against 1 - r, and the typical error at r 0.5. The metric is a duration accumulated by the time operators.

When a step "was ready" is the model's Delivery (business.delivered, arrived): the recorded durations accumulated
the same way, not read from the records' times, so waiting between steps does not count, and the forecasts are
scored against the process's own timing of the records: reading it from the records would be sound only where a
system timed the work as it happened, not where the actuals were typed in afterwards (DSLIB).

With whole (2026-12-30, methods compared): the project's own value in place of the converging steps, every project
with each step recorded, whether or not any step converges. The model's X_m(star) against the critical path of the
steps' medians as a rival method of the forecast, the one a planner without the records' spread would give.

   py -m testing.forecasting.converging <dataset> <metric> [projects] [whole]
                                       writes data/<dataset>/prospectingclaude/converging-<metric>[-whole].txt"""

import statistics as st
import sys

import business
from simulation import results
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, error
import preparation
from business.analysis.accumulation import accumulate, along, arriving, product_values
from business.analysis.forecasting import percentile, product_value
from business.structure.derivation import derive
from business.structure.process import OUTSIDE

RS = (0.5, 0.8, 0.9)


def readiness(steps, path, own, products, ops):
    """When each of steps can start, for each run of own, {step: [value]}: the model's accumulation along
       path, G_T-hat^J (business.analysis.accumulation), the values arriving at the step merged."""
    X, _ = accumulate(path, own, products, ops)
    runs = len(next(iter(own.values())))
    here = [{OUTSIDE: ops.extend_identity, **{u: X[u][k] for u in X}} for k in range(runs)]
    return {v: [arriving(v, path, h, products, ops) for h in here] for v in steps}


def main(dataset_id, metric, limit=None, whole=False):
    M = business.load_model(dataset_id)
    given = preparation.settings(dataset_id)
    ops, G = M["operators"].get(metric), M["G"]
    if ops is None:
        sys.exit(f"{dataset_id} {metric}: not accumulated along paths (dataset.json operators)")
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
        process = derive(M["selections"][i], M["mu"], G)
        if not d.recorded or len(d.recorded) != len(process.steps) or not all(metric in v for v in d.recorded.values()):
            continue
        preds = {s: sorted(u for u, v in process.precedence if v == s) for s in process.steps}
        converging = [s for s in process.steps if len(preds[s]) >= 2]
        if not converging and not whole:
            continue
        offered = business.offer({**M, "trace": fold.past}, M["selections"], i, 0.5, memo=memo.of(fold.past))
        own = {s: offered.step_samples.get(s, {}).get(metric) for s in process.steps}
        if any(not o for o in own.values()):
            continue
        path = along(process, G, ops)
        products = product_values(process, G, metric, ops,
                                  lambda e: product_value(e, metric, i, M["selections"], M["mu"]))
        if whole:                                        # the project's value, X_m(star), each way
            actual = d.value.get(metric)
            if actual is not None:
                _, model = accumulate(path, own, products, ops)
                _, medians = accumulate(path, {s: [percentile(own[s], 0.5)] for s in process.steps}, products, ops)
                rows.append((len(process.steps), actual, model, medians[0]))
            continue
        forecast = readiness(converging, path, own, products, ops)
        medians = readiness(converging, path, {s: [percentile(own[s], 0.5)] for s in process.steps}, products, ops)
        for v in converging:
            actual = d.arrived.get(metric, {}).get(v)
            if actual is not None:
                rows.append((len(preds[v]), actual, forecast[v], medians[v][0]))
    what, by = ("projects, the whole project's value", "steps") if whole else \
        ("converging steps (two or more predecessors), when each was ready", "predecessors")
    lines = [f"{dataset_id} {metric}: {len(rows)} {what}",
             "against its forecast; share later than the forecast at r 0.5 / 0.8 / 0.9 (nominal 0.50 / 0.20 / 0.10)",
             "and typical error at r 0.5; the medians give one forecast, scored at each r alike"]
    for label, part in [("all", rows)] + [(f"{k} {by}", [r for r in rows if r[0] == k])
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
    (results(dataset_id) / f"converging-{metric}{'-whole' if whole else ''}.txt").write_text(text + "\n",
                                                                                          encoding="utf-8")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "whole"]
    main(args[0], args[1], int(args[2]) if len(args) > 2 else None, whole="whole" in sys.argv[1:])
