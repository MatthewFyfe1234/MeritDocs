"""A variant judged over the same period against before and after (2026-12-30, for SNN's regression immunity: "a
change can be trialled as a variant beside the work it would replace and kept only if it beats that work over the same
period, so a gain brought by conditions is not credited to the change"). Every categorical value of the project's
root descriptors that first appears at a step after the records begin is a variant introduced then (MLPerf's new
framework releases and chips, a new method, kind or contractor class): from its first start t0 to its last, the
variant's projects at the step against the others begun in the same period, and against every project begun before
t0, the plain step value in logs (the trial compares outcomes, not the forecast):

   same period    the variant's mean log value less the others' begun in its period
   before/after   the variant's mean log value less that of all begun before t0, the comparison a change read on
                  arrival makes

The gap between the two is what the period's conditions would have credited to (or charged against) the variant.
Variants with LEAST or more projects and LEAST or more others in their period and before, t0 after the step's first
tenth of starts. Each listed (up to SHOWN, the most projects first), then the median absolute gap, the share whose sign
the two readings disagree on, and the share where before/after credits 10% or more beyond the same period.

   py -m testing.forecasting.variant_trial <dataset> <metric>     writes the section "<dataset> <metric>" of
                                                                  data/prospectingclaude/variant-trial.txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
import preparation
from simulation import across
from simulation.outcomes import root

LEAST, SHOWN = 20, 25


def run(dataset, metric, say):
    M = business.load_model(dataset)
    times = preparation.step_times(M)
    value = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and (r.project, r.step) in times:
            value[(r.project, r.step)] += r.value
    at = defaultdict(list)                               # step: [(start, project, log value)]
    for (i, s), v in value.items():
        if v > 0 and i in M["selections"]:
            at[s].append((times[(i, s)][0], i, math.log(v)))
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    rootnode = M["T"].root
    rows = []                                            # (step, descriptor, value, n, same period, before/after)
    for s, found in at.items():
        found.sort()
        if len(found) < 4 * LEAST:
            continue
        early = found[len(found) // 10][0]
        variants = defaultdict(list)
        for t, i, y in found:
            for d, v in root(M, i).items():
                if kinds.get((rootnode, d)) == "categorical" and v is not None:
                    variants[(d, str(v))].append((t, i, y))
        for (d, v), mine in variants.items():
            t0, t1 = mine[0][0], mine[-1][0]
            if t0 <= early or len(mine) < LEAST:
                continue
            ids = {i for _, i, _ in mine}
            during = [y for t, i, y in found if t0 <= t <= t1 and i not in ids]
            before = [y for t, i, y in found if t < t0]
            if len(during) < LEAST or len(before) < LEAST:
                continue
            m = st.mean(y for _, _, y in mine)
            rows.append((s, d, v, len(mine), m - st.mean(during), m - st.mean(before)))
    say(f"{dataset} {metric}: {len(rows)} variants appearing after a step's first tenth, {LEAST}+ projects, against "
        f"{LEAST}+ others in their period and before; the variant over the others, in times (same period | before/after)")
    if not rows:
        return
    for s, d, v, n, same, ba in sorted(rows, key=lambda r: -r[3])[:SHOWN]:
        say(f"  {s}, {d} = {v[:40]} ({n}): {math.exp(same):.2f} | {math.exp(ba):.2f}")
    gaps = [ba - same for *_, same, ba in rows]
    disagree = sum((same > 0) != (ba > 0) for *_, same, ba in rows)
    credit = sum(ba - same <= math.log(0.9) for *_, same, ba in rows)
    say(f"  over all {len(rows)}: the period's conditions move the reading by a median {math.exp(st.median(map(abs, gaps))):.2f} "
        f"times; the two readings disagree in sign on {disagree} ({disagree / len(rows):.0%}); before/after credits the "
        f"variant 10% or more beyond the same period on {credit} ({credit / len(rows):.0%})")


def main(dataset, metric):
    with across("variant-trial.txt", f"{dataset} {metric}", ()):
        run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:3])
