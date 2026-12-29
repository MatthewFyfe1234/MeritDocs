"""Telemetry within a step: does reading a step's progress from the work itself sharpen the forecast of what remains?
   The tablet press's time series counts the good tablets made every 10 seconds, and each batch's size is known before
   it runs. At each checkpoint, the share of the batch's tablets made (CHECKPOINTS), the production hours still to
   come forecast two ways, on the dataset's folds:

   model       the production step's forecast from the batch's descriptors (business.analysis.forecasting.
               distribution), read given the hours already spent: its samples beyond them, less them
   telemetry   the press's own rate so far carried to the batch's size (hours spent x tablets still to make / tablets
               made), its spread the ratio of the remaining hours to that forecast at the same checkpoint in the past
               batches of the fold. A comparator, not the model: the model has no reading of progress within a step
               (a gap, IMPLEMENTATION.md), so this arm is built here and reported as such

   Scored on the hours that came: the typical error (median |actual - forecast| / forecast at r 0.5) and the share
   over the forecast at r 0.8 (nominal 0.20).

   The machine shop likewise, its progress the parts each report completes against the order's quantity, at each
   step with several reports: the worker's account of the output, not the tool's.

   mimic-iv-hospital's infusions run to an ordered volume likewise (see infusions).

   py -m testing.forecasting.telemetry pharma|levy|mimic-iv-hospital      writes data/<dataset>/prospectingclaude/telemetry.txt"""

import csv
import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import distribution
from importers.import_pharma import SERIES, TICK
from simulation import results
from simulation.progress import Memo, Progress, plan
from simulation.scoring import beyond, error, q

CHECKPOINTS = (0.25, 0.5, 0.75)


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


ORDERED = ("Continuous IV", "Continuous Med")             # inputevents' infusions run to an ordered volume


def infusions(say):
    """mimic-iv-hospital (2026-12-05): an infusion ordered as a volume (icu/inputevents, a link order's rows, its bag's
       total in mL), run to its end (finished running, 95% of the bag given), the cut's admissions only. Its progress
       the mL given against the bag, read at each checkpoint within the row that reaches it; the hours still to
       come forecast two ways, the infusions split in half by their start, the first half the past:
          without    the past infusions of the same item and bag: their hours beyond those spent, less them
          progress   the volume still to give at the current row's rate, its spread the ratio of the remaining hours
                     to that forecast at the same checkpoint in the past infusions of the item
          alike      progress, its spread from the past infusions alike in whether their rate had changed by the
                     checkpoint, what is known then (2026-12-05)
          order      what the order says before it starts: the bag over its first rate, less the hours spent, its
                     spread the ratio of the remaining hours to that in the past infusions of the item (2026-12-05)
       Each needs 20 past infusions. The end of an infusion whose rate never changes is its volume over its rate, so
       the progress forecast is exact there: the infusions with a rate change are scored apart. Scored as the tablets
       are. Not the model's step forecast: the trace records the ICU's drugs and fluids by stay, not by infusion."""
    import json
    from datetime import datetime
    from business import DATA
    from testing.sources.mimic_iv.roles_scope import table
    wanted = set(json.loads((DATA / "mimic-iv-hospital" / "selections.json").read_text(encoding="utf-8")))
    orders = {}
    say("reading icu/inputevents for the cut's admissions ...")
    for r in (r for r in table("icu/inputevents") if r["hadm_id"] in wanted):
        if r["ordercategorydescription"] in ORDERED and r["amountuom"].lower() == "ml" \
                and r["totalamountuom"].lower() == "ml":
            orders.setdefault(r["linkorderid"], []).append(r)
    at = lambda t: datetime.fromisoformat(t)
    runs = {}                                            # order: (item, bag, start, hours, changed, {p: (spent, by rate)})
    for o, rs in orders.items():
        rs.sort(key=lambda r: r["starttime"])
        try:
            bag = float(rs[0]["totalamount"])
            given = [float(r["amount"]) for r in rs]
        except ValueError:
            continue
        if bag <= 0 or rs[-1]["statusdescription"] != "FinishedRunning" or sum(given) < 0.95 * bag:
            continue
        start, end = at(rs[0]["starttime"]), at(rs[-1]["endtime"])
        total = (end - start).total_seconds() / 3600
        if total <= 0:
            continue
        found, cum, seen = {}, 0.0, set()
        for r, a in zip(rs, given):
            s, e = at(r["starttime"]), at(r["endtime"])
            span = (e - s).total_seconds() / 3600
            seen.add(r["rate"])                          # the rates so far, known at the checkpoint
            for p in CHECKPOINTS:
                if p not in found and a > 0 and span > 0 and cum + a >= p * bag:
                    t = (s - start).total_seconds() / 3600 + (p * bag - cum) / a * span
                    if t > 0:
                        found[p] = (t, (bag - p * bag) / (a / span), len(seen) > 1)
            cum += a
        changed = len({r["rate"] for r in rs}) > 1
        span0 = (at(rs[0]["endtime"]) - start).total_seconds() / 3600
        planned = bag / (given[0] / span0) if given[0] > 0 and span0 > 0 else None   # the order: bag over first rate
        if found and planned:
            runs[o] = (rs[0]["itemid"], round(bag), rs[0]["starttime"], total, changed, found, planned)
    order = sorted(runs, key=lambda o: runs[o][2])
    past, tested = order[:len(order) // 2], order[len(order) // 2:]
    say(f"{len(runs)} infusions run to their ordered volume, {len(past)} past and {len(tested)} tested")
    hours, ratio, by_change, by_order = {}, {}, {}, {}
    for o in past:
        item, bag, _, total, _, found, planned = runs[o]
        hours.setdefault((item, bag), []).append(total)
        for p, (spent, rate, so_far) in found.items():
            if rate > 0:
                ratio.setdefault((item, p), []).append((total - spent) / rate)
                by_change.setdefault((item, p, so_far), []).append((total - spent) / rate)
            if planned - spent > 0:
                by_order.setdefault((item, p), []).append((total - spent) / (planned - spent))
    rows = {(p, c): [] for p in CHECKPOINTS for c in (False, True)}
    bar = Progress("infusions", len(tested))
    for o in tested:
        bar.step()
        item, bag, _, total, changed, found, planned = runs[o]
        for p, (spent, rate, so_far) in found.items():
            past_hours, past_ratio = hours.get((item, bag), []), ratio.get((item, p), [])
            alike, ordered = by_change.get((item, p, so_far), []), by_order.get((item, p), [])
            if len(past_hours) < 20 or len(past_ratio) < 20 or len(alike) < 20 or len(ordered) < 20:
                continue
            rest = [x - spent for x in past_hours if x > spent] or [0.0]
            tele = [rate * x for x in past_ratio]
            cond = [rate * x for x in alike]
            plan = [max(0.0, planned - spent) * x for x in ordered]   # the order's end passed: nothing left, a miss
            rows[(p, changed)].append((total - spent, (q(rest, 0.5), q(rest, 0.8)), (q(tele, 0.5), q(tele, 0.8)),
                                       (q(cond, 0.5), q(cond, 0.8)), (q(plan, 0.5), q(plan, 0.8))))
    say("mimic-iv-hospital infusions, hours still to come at each share of the bag given: typical error (share over "
        "r 0.8, nominal 0.20)")
    for changed in (False, True):
        for p in CHECKPOINTS:
            rs = rows[(p, changed)]
            if len(rs) < 10:
                continue
            err = lambda k: st.median(error(y, f[0]) for y, *fs in rs for f in [fs[k]])
            over = lambda k: st.mean(beyond(y, f[1]) for y, *fs in rs for f in [fs[k]])
            closer = sum(abs(y - t[0]) < abs(y - m[0]) for y, m, t, *_ in rs)
            wins = sum(abs(y - c[0]) < abs(y - o[0]) for y, _, _, c, o in rs)
            losses = sum(abs(y - c[0]) > abs(y - o[0]) for y, _, _, c, o in rs)
            say(f"  {'rate changed' if changed else 'one rate'}, {p:.0%} given (n {len(rs)}): without {err(0):.0%} "
                f"({over(0):.2f}) | the order {err(3):.0%} ({over(3):.2f}) | progress {err(1):.0%} ({over(1):.2f}) | "
                f"progress, spread from infusions alike in a change so far {err(2):.0%} ({over(2):.2f}) | progress "
                f"closer than without in {closer} of {len(rs)}; than the order in {wins}, further in {losses}")


def main(dataset):
    lines = []
    say = lambda s: (print(s, flush=True), lines.append(s))
    if dataset == "mimic-iv-hospital":
        infusions(say)
    elif dataset == "pharma":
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
