"""Telemetry within a step: does reading a step's progress from the work itself sharpen the forecast of what remains?
   The tablet press's time series counts the good tablets made every 10 seconds, and each batch's size is known before
   it runs. At each checkpoint, the share of the batch's tablets made (CHECKPOINTS), the production hours still to
   come forecast two ways, on the dataset's folds:

   model       the production step's forecast from the batch's descriptors (business.analysis.forecasting.
               distribution), read given the hours already spent: its samples beyond them, less them
   telemetry   the press's own rate so far carried to the batch's size (hours spent x tablets still to make / tablets
               made), its spread the ratio of the remaining hours to that forecast at the same checkpoint in the past
               batches of the fold

   Scored on the hours that came: the typical error (median |actual - forecast| / forecast at r 0.5) and the share
   over the forecast at r 0.8 (nominal 0.20).

   The machine shop likewise, its progress the parts each report completes against the order's quantity, at each
   step with several reports: the worker's account of the output, not the tool's.

   py -m simulation.telemetry pharma|levy      writes data/<dataset>/prospectingclaude/telemetry.txt"""

import csv
import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import distribution
from importers.import_pharma import SERIES, TICK
from simulation import results
from simulation.progress import Memo, Progress, plan
from simulation.scoring import beyond, error

CHECKPOINTS = (0.25, 0.5, 0.75)


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def progress(sizes):
    """Each batch's production readings: {batch: (hours to each checkpoint, production hours in all)}, the checkpoint
       the first reading at which the tablets made reach that share of the batch's size (produced counts thousands)."""
    made = {}
    for path in sorted(SERIES.glob("*.csv"), key=lambda p: int(p.stem)):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                made.setdefault(r["batch"], []).append(float(r["produced"] or 0))
    out = {}
    for b, counts in made.items():
        if b not in sizes:
            continue
        start = next((k for k, c in enumerate(counts) if c > 0), None)
        if start is None:
            continue
        counts = counts[start:]
        target = sizes[b] / 1000
        at = {}
        for p in CHECKPOINTS:
            k = next((k for k, c in enumerate(counts) if c >= p * target), None)
            if k is not None and k > 0:
                at[p] = (k * TICK, counts[k] / target)
        out[b] = (at, len(counts) * TICK)
    return out


def levy_progress():
    """Each order's steps with parts reported done: {order: {step: ({checkpoint: (hours spent, share done)}, hours
       in all)}}, from the reports' completed quantities, which add up to the order's quantity over a step's reports,
       a checkpoint the first report at which they reach that share."""
    from importers.import_levy import SOURCE, STEP_OF, at
    from importers.common import hours
    reports = {}
    with open(SOURCE, encoding="latin-1") as f:
        for r in csv.DictReader(f):
            name = r["Activity"].split(" - ")[0].strip()
            step = STEP_OF.get(name) or STEP_OF.get(r["Activity"].split(" - ")[0])
            if step is None:
                continue
            reports.setdefault((r["Case ID"], step), []).append(
                (at(r["Start Timestamp"]), hours(at(r["Start Timestamp"]), at(r["Complete Timestamp"]), 3),
                 float(r["Qty Completed"] or 0), float(r["Work Order  Qty"] or 0)))
    out = {}
    for (i, s), rs in reports.items():
        rs.sort()
        target, total = rs[0][3], sum(h for _, h, _, _ in rs)
        if len(rs) < 2 or target <= 0 or total <= 0:
            continue
        spent = done = 0
        found = {}
        for _, h, n, _ in rs[:-1]:                       # the last report ends the step
            spent, done = spent + h, done + n
            for p in CHECKPOINTS:
                if p not in found and done >= p * target and spent > 0:
                    found[p] = (spent, min(done / target, 0.99))
        if found:
            out.setdefault(i, {})[s] = (found, total)
    return out


def run(dataset, metric, runs, say):
    """runs: {project: {step: ({checkpoint: (spent, share)}, total)}}."""
    M = business.load_model(dataset)
    S, mu, T = M["selections"], M["mu"], M["T"]
    planned = plan(preparation.folds(M, preparation.settings(dataset)), lambda i: i in runs)
    bar = Progress(f"{dataset} telemetry", sum(len(c) for _, c in planned))
    rows = {p: [] for p in CHECKPOINTS}                   # (actual, model (r 0.5, r 0.8), telemetry (r 0.5, r 0.8))
    memo = Memo()
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        past = ({r.project for r in fold.past} & set(runs)) - set(chosen)   # the tested never in their own ratios
        ratio = {}                                        # (step, checkpoint): [remaining / rate]
        for b in past:
            for s, (at, total) in runs[b].items():
                for p, (spent, share) in at.items():
                    rate = spent * (1 - share) / share
                    if rate > 0:
                        ratio.setdefault((s, p), []).append((total - spent) / rate)
        for i in chosen:
            bar.step()
            for s, (at, total) in runs[i].items():
                f = distribution(s, metric, i, fold.past, S, mu, T, uses=M["uses"].get(metric), memo=shared)
                if f is None:
                    continue
                for p, (spent, share) in at.items():
                    # the model's samples beyond the hours spent; every checkpoint kept, the model's worst misses
                    # among them: where none of its samples runs this long, it says the step should be over, nothing
                    # to come, a forecast of 0 (scored a miss)
                    rest = [x - spent for x in f if x > spent] or [0.0]
                    past_ratio = [x for x in ratio.get((s, p), []) if x is not None]
                    if len(past_ratio) < 20:
                        continue
                    rate = spent * (1 - share) / share
                    tele = [rate * x for x in past_ratio]
                    rows[p].append((total - spent, (q(rest, 0.5), q(rest, 0.8)), (q(tele, 0.5), q(tele, 0.8))))
    say(f"{dataset} {metric} still to come at a step, at each share of its output done: typical error (share over r 0.8, "
        f"nominal 0.20)")
    for p in CHECKPOINTS:
        rs = rows[p]                                     # a forecast of 0 or less kept, a miss
        if len(rs) < 10:
            continue
        err = lambda k: st.median(error(y, f[0]) for y, *fs in rs for f in [fs[k]])
        over = lambda k: st.mean(beyond(y, f[1]) for y, *fs in rs for f in [fs[k]])
        closer = sum(abs(y - t[0]) < abs(y - m[0]) for y, m, t in rs)
        say(f"  {p:.0%} done (n {len(rs)}): model {err(0):.0%} ({over(0):.2f}) | progress {err(1):.0%} ({over(1):.2f})"
            f" | progress closer in {closer} of {len(rs)}")


def main(dataset):
    lines = []
    say = lambda s: (print(s, flush=True), lines.append(s))
    if dataset == "pharma":
        M = business.load_model("pharma")
        S = M["selections"]
        sizes = {i: next(x for x in S[i].instances.values() if x.node == "batch").values["tablets"] for i in S}
        runs = {i: {"production": v} for i, v in progress(sizes).items() if v[0]}
        run("pharma", "hours", runs, say)
    else:
        run("levy", "hours", levy_progress(), say)
    (results(dataset) / "telemetry.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pharma")
