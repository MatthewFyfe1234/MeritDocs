"""Training as it runs (2026-12-29, data/llm/llm-training/SNN.md 70 and 71, after a review): the speedrun's runs
(nanogpt-curves), each a Train repeated block by block, each block's checkpoint carrying its validation loss. A run's
final loss forecast part way through, from the loss of its checkpoint at a share of its training time (the last
checkpoint by then, the time summed over its blocks), through the model's own forecast at the step depending on it
(business.analysis.forecasting, depends), with the run's descriptors as the dataset reads them. Forward in time:
each record's runs forecast from the runs of the records dated before it, so no seed of its own record is in its
past.

   forecast   (SNN.md 70) at a quarter, half and three quarters of the training time: the median |actual - forecast|
              of the final loss, in thousandths, of the descriptors alone, of the forecast reading the loss so far,
              and of the shift (the loss so far plus the past runs' median fall from there to the end), each less the
              forecast reading the loss with its 95% interval over the runs; and the forecast's 80% band, r 0.1 to
              0.9, by share, the control forecast tightening as the blocks complete.
   stop       (SNN.md 71) at half the training time, a run stopped where the forecast gives under STOP_P of reaching
              the target loss (TARGET), its samples' share at or below it: the runs stopped, those of them that
              reached the target (stopped wrongly), the runs missing it caught, and the training time saved, the
              stopped runs' time after the checkpoint, as a share of all.

   mlperf     (SNN.md 73, after 70 and 71: the speedrun's length is fixed in advance, MLPerf's is not) llm-training's
              MLPerf runs, each stopping at its benchmark's target: the rounds (evaluations to the target) forecast at
              the 2nd, 3rd and 4th evaluation from the quality measured there, on the runs still short of it, against
              the descriptors alone and the benchmark's past median. Pass mark, fixed before its run: at the 2nd and
              3rd, reading the quality below the descriptors alone, its interval below zero.

   py -m testing.forecasting.curves forecast|stop|mlperf     writes the section "<mode>" of
                                    data/prospectingclaude/curves.txt"""

import statistics as st
import sys
from collections import defaultdict

import business
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.analysis.trace import Record
from simulation import across
from simulation.progress import Progress
from simulation.scoring import interval, median

DATASET = "nanogpt-curves"
SHARES = (0.25, 0.5, 0.75)
TARGET, STOP_P, STOP_AT = 3.28, 0.10, 0.5
SAMPLES = 2000
LEAST = 20                                               # past runs, the fewest a record is forecast from


def runs(M):
    """{run: (record, its day, [(cumulative minutes, loss)] in order, total minutes)}."""
    blocks = defaultdict(list)
    for r in M["trace"]:
        blocks[(r.project, r.time)].append(r)
    by_run = defaultdict(list)
    for (p, t), rs in blocks.items():
        minutes = next((r.value for r in rs if r.metric == "minutes"), 0.0)
        loss = next((r.value for r in rs if r.metric == "loss"), None)
        by_run[p].append((t, minutes, loss))
    out = {}
    for p, bs in by_run.items():
        bs.sort(key=lambda b: str(b[0]))
        total, done, curve = sum(b[1] for b in bs), 0.0, []
        for _, minutes, loss in bs:
            done += minutes
            curve.append((done, loss))
        root = next(x for x in M["selections"][p].instances.values() if x.node == "model")
        out[p] = (root.values["record"], str(bs[0][0])[:10], curve, total)
    return out


def at_share(curve, total, share):
    """The loss of the last checkpoint by share of the training time, None where none is."""
    by = [loss for done, loss in curve if done <= share * total and loss is not None]
    return by[-1] if by else None


def forward(M, cases, name, target, base, rival, label):
    """{project: (actual, descriptors alone, reading the value so far, the rival, samples)}, each day's cases, {p:
       (day, the value so far, the actual)}, forecast from those of the days before it: target at the step, from the
       descriptors base alone and depending on name at its value; rival(past, project, case), a plain rule beside."""
    days = sorted({c[0] for c in cases.values()})
    out, bar = {}, Progress(label, len(cases))
    for d in days:
        past = [(p, c) for p, c in cases.items() if c[0] < d]
        if len(past) < LEAST:
            continue
        trace = []
        for p, (day, so_far, y) in past:
            trace.append(Record(p, "train", day, None, None, None, name, so_far))
            trace.append(Record(p, "train", day, None, None, None, target, y))
        memo = {}
        for p, case in cases.items():
            day, so_far, y = case
            if day != d:
                continue
            bar.step()
            alone = distribution("train", target, p, trace, M["selections"], M["mu"], M["T"], uses=base,
                                 samples=SAMPLES, memo=memo)
            reading = distribution("train", target, p, trace, M["selections"], M["mu"], M["T"],
                                   uses=base | {(DEPENDS, name)}, depends=(name,), at=(so_far,), samples=SAMPLES,
                                   memo=memo)
            if alone and reading:
                out[p] = (y, percentile(alone, 0.5), percentile(reading, 0.5), rival(past, p, case), reading)
    return out


def forecasts(M, R, share):
    """{run: (actual, descriptors alone, reading the loss so far, shift, samples)} forward in time."""
    cases = {p: (day, at_share(curve, total, share), curve[-1][1]) for p, (_, day, curve, total) in R.items()}
    cases = {p: c for p, c in cases.items() if c[1] is not None and c[2] is not None}
    shift = lambda past, p, case: case[1] + median([y - so_far for _, (_, so_far, y) in past])
    return forward(M, cases, f"loss at {share:.2f}", "final loss", set(M["uses"].get("loss") or ()), shift,
                   f"{share:.2f}")


def forecast(M, R):
    print(f"{DATASET}: {len(R)} runs; the final loss forecast part way through, forward by record; median |actual - "
          f"forecast| in thousandths, each less the forecast reading the loss so far (95% over the runs)")
    for share in SHARES:
        got = forecasts(M, R, share)
        if len(got) < LEAST:
            print(f"  at {share:.2f}: {len(got)} runs forecast, too few")
            continue
        ids = sorted(got)
        err = lambda k, ps: 1000 * median([abs(got[p][0] - got[p][k]) for p in ps])
        print(f"  at {share:.2f} of the training time ({len(ids)} runs): reading the loss so far {err(2, ids):.2f}")
        for k, label in ((1, "descriptors alone"), (3, "shift")):
            lo, hi = interval(ids, lambda ps: err(k, ps) - err(2, ps))
            print(f"    {label} {err(k, ids):.2f}, less the reading {err(k, ids) - err(2, ids):+.2f} ({lo:+.2f} to "
                  f"{hi:+.2f})")
        band = median([1000 * (percentile(got[p][4], 0.9) - percentile(got[p][4], 0.1)) for p in ids])
        over = sum(got[p][0] > percentile(got[p][4], 0.8) for p in ids) / len(ids)
        print(f"    its band r 0.1 to 0.9, median width {band:.2f}; over at r 0.8 {over:.2f} (nominal 0.20)")


def stop(M, R):
    got = forecasts(M, R, STOP_AT)
    print(f"{DATASET}: {len(got)} runs forecast at {STOP_AT:.2f} of the training time; a run stopped where under "
          f"{STOP_P:.2f} of the forecast reaches {TARGET}")
    if len(got) < LEAST:
        print("  too few")
        return
    made = {p: got[p][0] <= TARGET for p in got}
    chance = {p: sum(v <= TARGET for v in got[p][4]) / len(got[p][4]) for p in got}
    stopped = [p for p in got if chance[p] < STOP_P]
    wrong = sum(made[p] for p in stopped)
    misses = [p for p in got if not made[p]]
    caught = sum(not made[p] for p in stopped)
    total = sum(R[p][3] for p in got)
    saved = sum(R[p][3] * (1 - STOP_AT) for p in stopped)
    print(f"  {len(misses)} of {len(got)} runs missed the target; stopped {len(stopped)}: {caught} of the misses "
          f"caught, {wrong} that would have reached it stopped wrongly ({wrong / max(1, len(got) - len(misses)):.2f} "
          f"of those reaching it)")
    print(f"  training time saved {saved / total:.3f} of all; the time the misses spent after the checkpoint "
          f"{sum(R[p][3] * (1 - STOP_AT) for p in misses) / total:.3f}")
    print(f"  pass mark (SNN.md 71) half the misses or more caught, a twentieth or fewer of those reaching it stopped: "
          f"{'passed' if caught >= len(misses) / 2 and wrong <= (len(got) - len(misses)) / 20 else 'not passed'}")


EVALS = (2, 3, 4)                                        # MLPerf: the evaluations read, SNN.md 73


def mlperf():
    """(SNN.md 73) MLPerf's LLM runs in llm-training, each stopping when it reaches its benchmark's target: the rounds
       (evaluations to the target) forecast at its k-th evaluation from the quality measured there, on the runs still
       short of the target then, against the descriptors alone and the past runs' median rounds of the same benchmark
       still running at k."""
    from importers.import_llm_training import read
    M = business.load_model("llm-training")
    runs_, _ = read()
    curve, bench = {}, {}
    for project, _, _, _, b, _, first, ev, _ in runs_:
        if project not in M["selections"]:
            continue
        curve[project] = (str(first["run_start"]["time_ms"]), [e.get("value") for e in ev if e["key"] == "eval_accuracy"])
        bench[project] = b
    days = {p: business_day(c[0]) for p, c in curve.items()}
    base = set(M["uses"].get("rounds") or ())
    print(f"llm-training: {len(curve)} MLPerf runs with their evaluations; the rounds forecast at the k-th evaluation, "
          f"forward by day; median |actual - forecast| in rounds, each less reading the quality (95% over the runs)")
    for k in EVALS:
        cases = {p: (days[p], float(vs[k - 1]), len(vs)) for p, (_, vs) in curve.items()
                 if len(vs) > k and isinstance(vs[k - 1], (int, float))}
        same = lambda past, p, case: median([y for q, (_, _, y) in past if bench[q] == bench[p]])
        got = forward(M, cases, f"quality at evaluation {k}", "rounds", base, same, f"evaluation {k}")
        if len(got) < LEAST:
            print(f"  at evaluation {k}: {len(got)} runs forecast, too few")
            continue
        ids = sorted(got)
        err = lambda j, ps: median([abs(got[p][0] - got[p][j]) for p in ps])
        print(f"  at evaluation {k} ({len(ids)} runs still short of the target; median rounds "
              f"{median([got[p][0] for p in ids])}): reading the quality {err(2, ids):.2f}")
        for j, label in ((1, "descriptors alone"), (3, "the benchmark's past median")):
            lo, hi = interval(ids, lambda ps: err(j, ps) - err(2, ps))
            print(f"    {label} {err(j, ids):.2f}, less the reading {err(j, ids) - err(2, ids):+.2f} ({lo:+.2f} to "
                  f"{hi:+.2f})")
        over = sum(got[p][0] > percentile(got[p][4], 0.8) for p in ids) / len(ids)
        print(f"    over at r 0.8 {over:.2f} (nominal 0.20)")


def business_day(ms):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(int(ms) / 1000, timezone.utc).strftime("%Y-%m-%d")


def main(mode):
    if mode == "mlperf":
        with across("curves.txt", mode, ["llm-training"]):
            mlperf()
        return
    with across("curves.txt", mode, [DATASET]):
        M = business.load_model(DATASET)
        R = runs(M)
        {"forecast": forecast, "stop": stop}[mode](M, R)


if __name__ == "__main__":
    main(sys.argv[1])
