"""The project's own record so far as a context the model matches on (added 2026-11-28), where testing.forecasting.own_record
scales the forecast after it: at each step, how the project's steps ended before it began ran against each step's
usual value (the median of its records ended by then, 2026-12-07; before, every project's, a look-ahead), banded:
"under" (their geometric mean ratio below 2/3), "on", "over" (above 3/2), and "start" where none had ended. Each step
forecast by the model from the past records sharing its band, a context with the model's fallback where fewer than 20
past projects share it (simulation.contexting.explore), against a placebo (the bands shuffled among each step's
projects).

Where testing.forecasting.own_record found the record carrying: the machine shop's first operations, the permits after three
stages. DSLIB IT, 14 projects, cannot leave the fallback; its earned-value comparison stands for it.

A placebo is one shuffle, so a gain over it may be the draw: seed=N runs one more shuffle alone (2026-12-07), its own
section, against the saved run with no context, several seeds side by side giving the spread of placebos.

   py -m testing.forecasting.own_record_context <dataset> <metric> [seed=N]     writes its section of
                                                                       data/prospectingclaude/own-record-context.txt"""

import math
import statistics as st
import sys
from collections import Counter, defaultdict

import business
import preparation
from simulation import across
from simulation.contexting import explore, first_records
from testing.forecasting.material_context import shuffled
from simulation.prospecting import evaluate

UNDER, OVER = 2 / 3, 3 / 2


def bands(M, metric):
    """{(project, step): band} for each step's first record of the metric. Each earlier step's usual value is the
       median of its records whose steps had ended before the step banded began, what was known then (2026-12-07;
       before, the median of every project's records, later ones included, a look-ahead)."""
    import bisect
    values = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            values[(r.project, r.step)] += r.value
    times = preparation.step_times(M)
    steps = defaultdict(list)
    for (p, s) in values:
        if (p, s) in times:
            steps[p].append(s)
    ended = sorted((times[k][1], k) for k in values if k in times)        # each step's value, by when it ended
    queries = sorted((times[k][0], k) for k in first_records(M, metric) if k in times)
    known, n, out = defaultdict(list), 0, {}            # each step's values ended so far, kept sorted
    for began, (p, s) in queries:
        while n < len(ended) and ended[n][0] < began:
            _, (q, d) = ended[n]
            bisect.insort(known[d], values[(q, d)])
            n += 1
        usual = lambda d: known[d][len(known[d]) // 2] if known[d] else None
        ratios = [(values[(p, d)] + 1e-9) / (usual(d) + 1e-9) for d in steps[p]
                  if d != s and times[(p, d)][1] <= began and usual(d) and usual(d) > 0]
        if not ratios:
            out[(p, s)] = "start"
            continue
        g = math.exp(st.mean(math.log(max(x, 1e-6)) for x in ratios))
        out[(p, s)] = "under" if g < UNDER else "over" if g > OVER else "on"
    return out


def main(dataset, metric, seed=None):
    M = business.load_model(dataset)
    own = bands(M, metric)
    print(f"{dataset} {metric}: bands {dict(Counter(own.values()))}")
    if seed is not None:                                 # one more placebo, against the saved run with no context
        explore(dataset, metric, "hours", None, f"evaluation-{metric}-plain.json", [],
                labels={f"own-record-placebo-seed{seed}": shuffled(own, seed=seed)})
        return
    evaluate(dataset, f"evaluation-{metric}-plain", metric, None, contexts=False)
    explore(dataset, metric, "hours", None, f"evaluation-{metric}-plain.json", [],
            labels={"own-record": own, "own-record-placebo": shuffled(own)})


if __name__ == "__main__":
    seed = next((int(a[5:]) for a in sys.argv[3:] if a.startswith("seed=")), None)
    key = f"{sys.argv[1]} {sys.argv[2]}" + ("" if seed is None else f" placebo seed {seed}")
    with across("own-record-context.txt", key, ["levy hours", "sf-buildings days"]):
        main(sys.argv[1], sys.argv[2], seed)
