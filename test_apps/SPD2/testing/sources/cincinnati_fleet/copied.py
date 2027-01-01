"""Labour booked at the estimate (2026-12-30, data/cincinnati-fleet/testing-ideas.md, From EVIDENCE.md: Copied records
left out). Where an order's labour hours equal its estimated hours, the booking may copy the estimate rather than read
the work. Whether those orders run differently from the model's forecast, and whether the forecast of the other orders
sharpens with them left out of what the model learns from.

Each order alone of its kind in its visit, at its kind's work step, with labour hours and estimated hours: copied
where the two agree within TOLERANCE. First, copied against the rest, each against the forecast from every record
(simulation.agent_view readings, leave-one-out): the share over r 0.8 (nominal 0.20) and the median absolute log ratio
of actual to median. Second, up to LIMIT of the rest, chosen at random (SEED), forecast again from a trace with the
copied labour records left out: the median absolute log ratio both ways, paired, with a sign test, and the share over
r 0.8 both ways.

   py -m testing.sources.cincinnati_fleet.copied cincinnati-fleet
                         writes data/cincinnati-fleet/prospectingclaude/copied.txt"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_cincinnati_fleet as C
from importers.common import number
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond, sign_test

DATASET = "cincinnati-fleet"
METRIC = "labour hours"
TOLERANCE = 0.01
LIMIT = 3000
SEED = 1


def estimates(M):
    """{(visit, work step): estimated hours} for the orders alone of their kind in a visit, with work dated."""
    print("reading the work orders", file=sys.stderr, flush=True)
    _, visits, _ = C.read()
    out = {}
    for v, rows in visits.items():
        if v not in M["selections"]:
            continue
        kinds = defaultdict(list)
        for r, steps in rows:
            kinds[C.kind(r)].append((r, steps))
        for k, mine in kinds.items():
            if len(mine) == 1 and "work" in mine[0][1] and (e := number(mine[0][0]["qty_est_hours"])) and e > 0:
                out[(v, C.step(k, "work"))] = e
    return out


def scored(f, value, keys):
    """(over r 0.8, absolute log ratio to the median) for each key with a forecast."""
    return {k: (beyond(value[k], f[k][1]), abs(math.log(value[k] / f[k][0]))) for k in keys if k in f}


def main():
    M = business.load_model(DATASET)
    est = estimates(M)
    value = {(r.project, r.step): r.value for r in M["trace"]
             if r.metric == METRIC and (r.project, r.step) in est and isinstance(r.value, (int, float)) and r.value > 0}
    copied = {k for k, y in value.items() if abs(y - est[k]) <= TOLERANCE * est[k]}
    rest = sorted(set(value) - copied)
    lines = [f"cincinnati-fleet {METRIC}: {len(copied)} of {len(value)} orders booked at the estimate (within "
             f"{TOLERANCE:.0%})"]
    f = readings(M, METRIC, sorted(value), (0.5, 0.8), f"{DATASET} {METRIC} copied")
    for name, keys in (("copied", copied), ("the rest", rest)):
        s = scored(f, value, keys)
        if s:
            lines.append(f"  {name} ({len(s)}): over at r 0.8 {st.mean(o for o, _ in s.values()):.3f}, median absolute "
                         f"log ratio to the forecast {st.median(e for _, e in s.values()):.3f}")
    picked = random.Random(SEED).sample(rest, min(LIMIT, len(rest)))
    left = {**M, "trace": [r for r in M["trace"] if not (r.metric == METRIC and (r.project, r.step) in copied)]}
    g = readings(left, METRIC, picked, (0.5, 0.8), f"{DATASET} {METRIC} copied left out")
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
    (results(DATASET) / "copied.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
