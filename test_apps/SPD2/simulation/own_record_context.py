"""The project's own record so far as a context the model matches on (added 2026-11-28), where simulation.own_record
scales the forecast after it: at each step, how the project's steps ended before it began ran against each step's
usual value (the median of its records, every project's), banded: "under" (their geometric mean ratio below 2/3),
"on", "over" (above 3/2), and "start" where none had ended. Each step forecast from the past records sharing its
band (simulation.contexting.explore, with the fallback where fewer than 20 past projects share it), against a placebo
(the bands shuffled among each step's projects). The step medians read every project's records, a little of the
future, the same for the placebo.

Where simulation.own_record found the record carrying: the machine shop's first operations, the permits after three
stages. DSLIB IT, 14 projects, cannot leave the fallback; its earned-value comparison stands for it.

   py -m simulation.own_record_context <dataset> <metric>     writes its section of
                                                              data/prospectingclaude/own-record-context.txt"""

import math
import statistics as st
import sys
from collections import Counter, defaultdict

import business
import preparation
from simulation import across
from simulation.contexting import explore, first_records
from simulation.material_context import shuffled
from simulation.prospecting import evaluate

UNDER, OVER = 2 / 3, 3 / 2


def bands(M, metric):
    """{(project, step): band} for each step's first record of the metric."""
    values = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            values[(r.project, r.step)] += r.value
    by_step = defaultdict(list)
    for (p, s), v in values.items():
        by_step[s].append(v)
    median = {s: st.median(vs) for s, vs in by_step.items()}
    times = preparation.step_times(M)
    steps = defaultdict(list)
    for (p, s) in values:
        if (p, s) in times:
            steps[p].append(s)
    out = {}
    for (p, s) in first_records(M, metric):
        if (p, s) not in times:
            continue
        began = times[(p, s)][0]
        ratios = [(values[(p, d)] + 1e-9) / (median[d] + 1e-9) for d in steps[p]
                  if d != s and times[(p, d)][1] <= began and median[d] > 0]
        if not ratios:
            out[(p, s)] = "start"
            continue
        g = math.exp(st.mean(math.log(max(x, 1e-6)) for x in ratios))
        out[(p, s)] = "under" if g < UNDER else "over" if g > OVER else "on"
    return out


def main(dataset, metric):
    M = business.load_model(dataset)
    own = bands(M, metric)
    print(f"{dataset} {metric}: bands {dict(Counter(own.values()))}")
    evaluate(dataset, f"evaluation-{metric}-plain", metric, None, contexts=False)
    explore(dataset, metric, "hours", None, f"evaluation-{metric}-plain.json", [],
            labels={"own-record": own, "own-record-placebo": shuffled(own)})


if __name__ == "__main__":
    with across("own-record-context.txt", f"{sys.argv[1]} {sys.argv[2]}", ["levy hours", "sf-buildings days"]):
        main(sys.argv[1], sys.argv[2])
