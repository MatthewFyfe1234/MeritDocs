"""Records copying the plan, left out (2026-12-30, a review: in cincinnati-fleet, orders booked at the estimate left
out of what the model learns from, the rest were forecast nearer more often, 1,501 against 1,335, and calibrated, 0.21
over at r 0.8 against 0.30; testing.sources.cincinnati_fleet.copied). The same wherever the records copy the plan:
nyc-parks' phases (19% exactly the projection, 31% at construction) and dslib-construction's activities (77% their
planned duration). Washington's affidavits ending on the project's completion day are read so in
testing.sources.washington.prospecting completion_dates.

Each project step with a plan and a recorded value (testing.forecasting.plan_steps plan_values, its RUNS): copied where
the record is within SAME of the plan. First, copied against the rest, each against the forecast from every record
(simulation.agent_view readings, leave-one-out): the share over r 0.8 (nominal 0.20) and the median absolute log ratio
of actual to median. Second, up to LIMIT of the rest, chosen at random (SEED), forecast again from a trace with the
copied steps' records of the metric left out: the median absolute log ratio both ways, a sign test, and the share
over r 0.8 both ways.

   py -m testing.forecasting.copied_left_out <dataset>     writes data/<dataset>/prospectingclaude/copied-left-out.txt"""

import math
import random
import statistics as st
import sys

import business
from simulation import results
from simulation.agent_view import readings, units
from simulation.scoring import beyond, sign_test
from testing.forecasting.plan_steps import RUNS as PLANNED, plan_values

RUNS = {**PLANNED, "dslib-construction": ("duration", "planned duration")}
SAME = 0.01
LIMIT = 3000
SEED = 1


def scored(f, value, keys):
    """(over r 0.8, absolute log ratio to the median) for each key with a forecast."""
    return {k: (beyond(value[k], f[k][1]), abs(math.log(value[k] / f[k][0]))) for k in keys
            if k in f and f[k][0] > 0}


def main(dataset):
    metric, planned = RUNS[dataset]
    M = business.load_model(dataset)
    value = {(i, s): v for i, s, _, _, v in units(M, metric, field=None) if isinstance(v, (int, float)) and v > 0}
    plans = plan_values(M, planned, value)
    copied = {k for k, p in plans.items() if abs(value[k] - p) <= SAME * p}
    rest = sorted(set(plans) - copied)
    lines = [f"{dataset} {metric}: {len(copied)} of {len(plans)} steps with a plan recorded at it (within {SAME:.0%})"]
    f = readings(M, metric, sorted(plans), (0.5, 0.8), f"{dataset} {metric} copied")
    for name, keys in (("copied", copied), ("the rest", rest)):
        s = scored(f, value, keys)
        if s:
            lines.append(f"  {name} ({len(s)}): over at r 0.8 {st.mean(o for o, _ in s.values()):.3f}, median absolute "
                         f"log ratio to the forecast {st.median(e for _, e in s.values()):.3f}")
    picked = random.Random(SEED).sample(rest, min(LIMIT, len(rest)))
    left = {**M, "trace": [r for r in M["trace"] if not (r.metric == metric and (r.project, r.step) in copied)]}
    g = readings(left, metric, picked, (0.5, 0.8), f"{dataset} {metric} copied left out")
    a, b = scored(f, value, picked), scored(g, value, picked)
    both = [k for k in picked if k in a and k in b]
    if both:
        up = sum(b[k][1] > a[k][1] for k in both)
        down = sum(b[k][1] < a[k][1] for k in both)
        lines.append(f"  the rest, {len(both)} at random, forecast with the copied left out against with them: median "
                     f"absolute log ratio {st.median(b[k][1] for k in both):.3f} against "
                     f"{st.median(a[k][1] for k in both):.3f}; nearer in {down}, further in {up}, p "
                     f"{sign_test(up, down):.3g}; over at r 0.8 {st.mean(b[k][0] for k in both):.3f} against "
                     f"{st.mean(a[k][0] for k in both):.3f}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "copied-left-out.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
