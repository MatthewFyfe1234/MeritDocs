"""How quickly records correct a wrong heuristic (2026-12-20), for SNN's forecasts that start by hand and are adjusted from
the records: a step's first estimate set at FACTORS of its true typical time, and its forecast read as records come.

The steps and their n records are simulation.few_records'. The true typical time is the median of every past record at
the step; the estimate given is that times 0.5, 1 or 2. Three ways of taking in the records:

   replaced    the estimate until there is a forecast from records, then that alone
   refined     the model's: the fit refining the estimate, its samples drawn on at n / (n + k), k of KS, the estimate
               otherwise (business.implementation.fitting.refining; 2026-12-28, before, "blended", the two mixed in log by hand)
   adjusted    the estimate scaled by the records' median miss from it, at the same share

Each one's typical ratio error on later projects after n records, beside "records", the forecast from the records alone
where there is one; and how many records it takes for a wrong estimate to come within CLOSE points of a right one, the
first n from which it stays so.

   py -m testing.forecasting.wrong_start <dataset>|all     writes the dataset's section of
                                                  data/prospectingclaude/wrong-start.txt"""

import math
import statistics as st
import sys

from business.analysis.forecasting import distribution, percentile
from business.implementation.fitting.refining import refined
from simulation import across
from simulation.few_records import NS, RUNS, draws
from simulation.progress import Progress
from simulation.scoring import interval, ratio

FACTORS, KS, CLOSE = (0.5, 1.0, 2.0), (5, 20), 0.03


def run(dataset, say):
    metric, got = RUNS[dataset], {}                      # (way, factor, n): [(actual, forecast)]
    pairs = {}                                           # (factor, n): a list a draw: [(actual, adjusted, replaced)]
    for view, s, n, later, trace, known, tests, every in draws(dataset, lambda k: Progress(f"{dataset} draws", k)):
        if not later:
            continue
        M, memo, true = view.M, {}, st.median(every)
        typical = st.median(math.log(v) for v in known)
        for x in FACTORS:
            pairs.setdefault((x, n), []).append([])
        for p, actual in tests:
            fit = distribution(s, metric, p, trace, M["selections"], M["mu"], M["T"], uses=M["uses"].get(metric),
                               samples=1001, memo=memo)
            f = percentile(fit, 0.5) if fit else None
            f = f if f and f > 0 else None
            add = lambda way, x, value: got.setdefault((way, x, n), []).append((actual, value))
            if f:
                add("records", None, f)
            for x in FACTORS:
                start = math.log(true * x)
                add("replaced", x, f or math.exp(start))
                for k in KS:
                    w = n / (n + k)
                    add(f"refined, k {k}", x,
                        percentile(refined(fit, true * x, n, k, f"{p}|{s}"), 0.5) if f else math.exp(start))
                    add(f"adjusted, k {k}", x, math.exp(start + w * (typical - start)))
                w = n / (n + KS[0])
                pairs[x, n][-1].append((actual, math.exp(start + w * (typical - start)), f or math.exp(start)))
                got.setdefault(("estimate", x, 0), []).append((actual, math.exp(start)))
    if not got:
        say(f"{dataset}: no step with enough records")
        return
    off = {at: ratio(v) for at, v in got.items()}
    say(f"{dataset} {metric}: the typical error on later projects of the estimate alone, "
        + ", ".join(f"{off['estimate', x, 0]:.0%} set at {x:g} times" for x in FACTORS))
    say(f"  records alone: " + ", ".join(f"{off['records', None, n]:.0%} from {n}" for n in NS
                                         if ("records", None, n) in off))
    for way in ("replaced", *(f"{w}, k {k}" for w in ("refined", "adjusted") for k in KS)):
        say(f"  {way}")
        for x in FACTORS:
            line = [off[way, x, n] for n in NS]
            cell = f"    set at {x:g} times: " + ", ".join(f"{v:.0%} from {n}" for n, v in zip(NS, line))
            if x != 1:
                close = [abs(v - off[way, 1.0, n]) <= CLOSE for n, v in zip(NS, line)]
                k = next((k for k in range(len(NS)) if all(close[k:])), None)
                cell += f"; as good as a right start from {NS[k]} records" if k is not None else \
                    f"; not as good as a right start by {NS[-1]}"
            say(cell)
    say(f"  adjusted, k {KS[0]}, less replaced, in points, 95% intervals over the draws")
    for x in FACTORS:
        cells = []
        for n in NS:
            less = lambda cs: 100 * (ratio([(a, f) for c in cs for a, f, _ in c])
                                     - ratio([(a, g) for c in cs for a, _, g in c]))
            low, high = interval(pairs[x, n], less, draws=400)
            cells.append(f"{less(pairs[x, n]):+.0f} ({low:+.0f} to {high:+.0f}) from {n}")
        say(f"    set at {x:g} times: " + ", ".join(cells))


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"wrong_start: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("wrong-start.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
