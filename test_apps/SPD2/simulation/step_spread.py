"""Whether each step has a spread of its own, once the model's forecast is accounted for. Each project's value at the
step, y_m(s, i), its log ratio to the model's forecast of it, leave-one-out, the descriptors read as the dataset says
the metric uses (simulation.agent_view expected; 2026-12-07, before, the test's own least squares fit within groups of
like categorical values): its residual. A step's spread is the interquartile range of its residuals (steps with STEP
or more).

   differ        the variance across steps of the log of their spreads, against the same with the residuals dealt
                 to the steps at random, sizes kept (PERMS times): how often chance spreads them as widely
   persist       the rank correlation across steps of their spread in the first and second half of the dates (random
                 halves where the dates are shifted, MIMIC-IV)

   py -m simulation.step_spread <dataset>|all     writes the dataset's section of data/prospectingclaude/step-spread.txt"""

import math
import random
import statistics as st
import sys
import zlib

import business
from simulation import across
from simulation.agent_view import SHIFTED, expected
from simulation.descriptors import RUNS
from simulation.risk import iqr
from simulation.trust import spearman

MIN, STEP, PERMS = 10, 30, 200


def run(dataset, metric, say):
    M = business.load_model(dataset)
    value, first = {}, {}                                # y_m(s, i) and its first record's time, by (project, step)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.project in M["selections"]:
            k = (r.project, r.step)
            value[k] = value.get(k, 0.0) + r.value
            if r.time:
                first[k] = min(first.get(k, str(r.time)), str(r.time))
    done = {k: (v, first.get(k)) for k, v in value.items() if v > 0}
    exp = expected(M, metric, sorted(done), f"{dataset} expected")
    resid = {}                                           # step -> [(residual, first half)]
    for (p, s), (v, t) in sorted(done.items()):
        if (p, s) in exp:
            half = zlib.crc32(p.encode()) % 2 == 0 if dataset in SHIFTED else t
            resid.setdefault(s, []).append((math.log(v / exp[(p, s)]), half))
    if dataset not in SHIFTED:
        times = sorted(t for v in resid.values() for _, t in v if t)
        cut = times[len(times) // 2] if times else None
        resid = {s: [(e, t is not None and t < cut) for e, t in v] for s, v in resid.items()}
    steps = {s: v for s, v in resid.items() if len(v) >= STEP}
    if len(steps) < 3:
        say(f"{dataset} {metric}: {len(steps)} steps with {STEP}+ projects forecast, too few")
        return
    spread = {s: iqr([e for e, _ in v]) for s, v in steps.items()}
    logs = [math.log(x) for x in spread.values() if x > 0]
    stat = st.pvariance(logs)
    pool = [e for v in steps.values() for e, _ in v]
    rng = random.Random(0)
    wider = 0
    for _ in range(PERMS):
        rng.shuffle(pool)
        k, ls = 0, []
        for v in steps.values():
            x = iqr(pool[k:k + len(v)])
            k += len(v)
            if x > 0:
                ls.append(math.log(x))
        wider += st.pvariance(ls) >= stat
    both = {s: v for s, v in steps.items() if sum(h for _, h in v) >= STEP // 2 and sum(not h for _, h in v) >= STEP // 2}
    persist = spearman([iqr([e for e, h in v if h]) for v in both.values()],
                       [iqr([e for e, h in v if not h]) for v in both.values()]) if len(both) >= 4 else None
    ranked = sorted(spread.items(), key=lambda kv: kv[1])
    say(f"{dataset} {metric}: {len(steps)} steps; spread around the model's forecast (interquartile range as a ratio) from "
        f"{math.exp(ranked[0][1]):.2f} ({ranked[0][0]}) to {math.exp(ranked[-1][1]):.2f} ({ranked[-1][0]}), median "
        f"{math.exp(st.median(spread.values())):.2f}")
    say(f"  differ: chance spreads the steps as widely in {wider} of {PERMS} deals (p {(wider + 1) / (PERMS + 1):.3f}); "
        f"persist: rank correlation between halves " + (f"{persist:+.2f} over {len(both)} steps" if persist is not None
                                                        else "too few steps in both halves"))


def main(which):
    names = [d for d, *_ in RUNS]
    for dataset, metric, _ in RUNS:
        if which not in ("all", dataset):
            continue
        with across("step-spread.txt", dataset, names):
            try:
                run(dataset, metric, lambda s="": print(s, flush=True))
            except Exception as e:
                print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
