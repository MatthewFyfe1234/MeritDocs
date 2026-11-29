"""Whether each step has a spread of its own, once descriptors are accounted for. Each record's log value, within its
step and the project's categorical descriptor values (groups of MIN or more records), less a least squares fit on the
project's numerical descriptors (log 1 + x), the descriptors those the dataset says the metric uses, or less the group's median where too few to fit: its residual, scaled by
sqrt(n / (n - p)) for the fit's p parameters on the group's n records, as a small group's fit shrinks it. A step's
spread is the interquartile range of its residuals (steps with STEP or more).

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
from business.analysis.forecasting import least_squares
from simulation import across
from simulation.evaluation import case_mix
from simulation.descriptors import RUNS
from simulation.risk import iqr
from simulation.trust import spearman

MIN, STEP, PERMS = 10, 30, 200


def run(dataset, metric, say):
    M = business.load_model(dataset)
    T = M["T"]
    uses = case_mix(M, metric)                           # net of what the forecast reads (dataset.json)
    info = {}
    for p, S in M["selections"].items():
        cat, num = [], {}
        for i in S.instances.values():
            for d in T.nodes[i.node].descriptors:
                v = i.values.get(d.name)
                if v is None or (uses is not None and (i.node, d.name) not in uses):
                    continue
                if d.kind == "categorical":
                    cat.append((i.node, d.name, str(v)))
                else:
                    try:
                        num[(i.node, d.name)] = num.get((i.node, d.name), 0.0) + float(v)
                    except (TypeError, ValueError):
                        pass
        info[p] = (tuple(sorted(cat)), num)
    recs = [r for r in M["trace"] if r.metric == metric and isinstance(r.value, (int, float)) and r.value > 0
            and r.project in info]
    groups = {}
    for r in recs:
        groups.setdefault((r.step, info[r.project][0]), []).append(r)
    resid = {}                                           # step -> [(residual, first half)]
    for (s, _), rs in groups.items():
        if len(rs) < MIN:
            continue
        y = [math.log(r.value) for r in rs]
        names = sorted({k for r in rs for k in info[r.project][1]})
        X = [[1.0] + [math.log1p(max(0.0, info[r.project][1].get(k, 0.0))) for k in names] for r in rs]
        b = least_squares(X, y) if names and len(rs) > len(names) + 5 else None
        if b is not None:
            e = [v - sum(c * x for c, x in zip(b, row)) for v, row in zip(y, X)]
            p = len(b)
        else:
            m = st.median(y)
            e = [v - m for v in y]
            p = 1
        # a fit on a small group shrinks its residuals by its parameters (n - p of n degrees of freedom left); scaled
        # back, so a step fitted on small groups does not read as steadier, which dealing the residuals at random
        # would not reproduce
        e = [x * math.sqrt(len(rs) / (len(rs) - p)) for x in e]
        if dataset == "mimic-iv":
            half = [zlib.crc32(r.project.encode()) % 2 == 0 for r in rs]
        else:
            half = [r.time for r in rs]
        resid.setdefault(s, []).extend(zip(e, half))
    if dataset != "mimic-iv":
        times = sorted(t for v in resid.values() for _, t in v if t)
        cut = times[len(times) // 2] if times else None
        resid = {s: [(e, t is not None and t < cut) for e, t in v] for s, v in resid.items()}
    steps = {s: v for s, v in resid.items() if len(v) >= STEP}
    if len(steps) < 3:
        say(f"{dataset} {metric}: {len(steps)} steps with {STEP}+ records in groups of {MIN}+, too few")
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
    say(f"{dataset} {metric}: {len(steps)} steps; spread net of descriptors (interquartile range as a ratio) from "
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
