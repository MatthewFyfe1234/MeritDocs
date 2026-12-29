"""Whether the network points to where improvement pays (2026-12-20), for SNN's improvement directed by the network.

   pays       each step's recorded times cut by CUT on every project, the rest as they were: the time taken off the
              projects' wholes along their own processes (the longest path), summed. Against it, over the steps: the
              step's own total time; its spread, the middle half of its residuals against the model's forecast; and its
              unexplained time, the sum of its misses. The rank correlation of each with what the cut pays, and the share
              of the best TOP steps' pay that the TOP it points to bring, each step cut alone. A second reading
              (2026-12-22, after a review: a cut on every record pays most where a step is long, so own time wins by
              construction): each record slower than its own forecast times the step's median miss brought down to that,
              what removing the slowness the case does not explain pays, against the same three (a raw median would
              count a step whose projects differ in size as room to improve). Both pays read on one half of the
              projects and the three pointers on the other (a later review: on the same records the slow arm and the
              unexplained time are nearly one quantity). Pass mark, fixed before its first run: spread or unexplained
              time, read on the other half, correlates with the slow arm's pay better than own time does in most sources.
              "diffusion" (2026-12-22, after a review: SNN proposes bringing agents to the best, not a uniform cut): a
              third pay, each agent with MIN or more records at a step brought to the best quarter's level there
              (testing.forecasting.room's diffusion), its records scaled by the best quarter's median residual over its own
              where it is slower, the agents' levels read on the other half of the projects. Pass mark, fixed before
              its first run: spread or unexplained time correlates with this pay better than own time does in most
              sources
   came      whether the steps with most spread in the first third of the dates quickened more by the last third: the
              change in the step's median residual, its starting level read on half the projects and its spread on the
              others, so that a step slow by chance is not counted as one that improved; the rank correlation over the
              steps with LEAST records in each, and its p against the spreads dealt afresh

   py -m testing.forecasting.improve_where <dataset>|all [diffusion]     writes the dataset's section (with the variant named)
                                                    of data/prospectingclaude/improve-where.txt"""

import random
import statistics as st
import sys

from business.analysis.accumulation import along
from business.implementation.ordering import ordering
from business.structure.derivation import derive
from simulation import across, evenly
from simulation.agent_view import expected, units
from simulation.dated import METRIC
from testing.forecasting.interactions import whole
from simulation.outcomes import PAPERWORK, half, load
from testing.forecasting.process_shape import RUNS as WHOLES
from simulation.progress import Progress
from simulation.scoring import q, shown, spearman

CUT, TOP, CAP, LEAST, DEALS, MIN = 0.2, 3, 3000, 40, 2000, 10
RUNS = {**{d: m for d, m in METRIC.items() if d not in ("mimic-iv-hospital", "levy")}, **WHOLES}


def best_quarter(M, metric, rows):
    """{step: {agent: the factor bringing it to the best quarter's level, 1 where no slower}}, the agents' median
       residuals read on the projects outside half, agents with MIN or more records, steps with four such or more."""
    import math
    doer = {(p, s): who for p, s, who, *_ in units(M, metric)}
    meds = {}
    for p, s, _, v, f in rows:
        if not half(p) and (p, s) in doer:
            meds.setdefault(s, {}).setdefault(doer[p, s], []).append(math.log(v / f))
    factor = {}
    for s, by in meds.items():
        ranked = {who: st.median(v) for who, v in by.items() if len(v) >= MIN}
        if len(ranked) >= 4:
            ordered = sorted(ranked.values())
            best = st.median(ordered[:max(1, len(ordered) // 4)])
            factor[s] = {who: min(1.0, math.exp(best - m)) for who, m in ranked.items()}
    return doer, factor


def run(dataset, say, diffusion=False):
    import math
    metric, M = RUNS[dataset], load(dataset)
    work = [u for u in units(M, metric, field=None) if u[1] not in PAPERWORK.get(dataset, ())]
    fore = expected(M, metric, [(p, s) for p, s, *_ in work], f"{dataset} {metric}")
    rows = [(p, s, t, v, fore[p, s]) for p, s, _, t, v in work if fore.get((p, s), 0) > 0]
    by = {}
    for r in rows:
        by.setdefault(r[1], []).append(r)
    miss = {s: [math.log(v / f) for *_, v, f in rs] for s, rs in by.items()}
    say(f"{dataset} {metric}: {len(rows)} records at {len(by)} steps")
    if dataset in WHOLES:
        ops, G = M["operators"][metric], M["G"]
        actual, steps_of = {}, {}
        for p, s, _, v, _ in rows:
            actual[p, s] = v
            steps_of.setdefault(p, []).append(s)
        ps = evenly(sorted(p for p, v in steps_of.items() if len(v) > 1), CAP)
        usual = {s: math.exp(st.median(v)) for s, v in miss.items()}     # the step's median miss, as a ratio
        pays, slow, total, astray, brought = {}, {}, {}, {}, {}
        doer, factor = best_quarter(M, metric, rows) if diffusion else ({}, {})
        bar = Progress(f"{dataset} projects", len(ps))
        for p in ps:
            bar.step()
            process = along(derive(M["selections"][p], M["mu"], G), G, ops)
            order = ordering(process)
            own = {s: actual.get((p, s), 0.0) for s in order}        # a step without a record takes none
            before = {s: [u for u, v in process.precedence if v == s and u in own] for s in order}
            was = whole(own, before, order)
            for s in order:
                if own[s] <= 0:
                    continue
                if half(p):                                  # the pay read on one half of the projects
                    pays[s] = pays.get(s, 0.0) + was - whole({**own, s: (1 - CUT) * own[s]}, before, order)
                    aim = fore[p, s] * usual[s]              # its own forecast, missed as the step usually is
                    slow[s] = slow.get(s, 0.0) + (was - whole({**own, s: aim}, before, order) if own[s] > aim else 0.0)
                    if diffusion:                            # its agent brought to the step's best quarter
                        k = factor.get(s, {}).get(doer.get((p, s)), 1.0)
                        brought[s] = brought.get(s, 0.0) + (was - whole({**own, s: k * own[s]}, before, order)
                                                            if k < 1.0 else 0.0)
                else:                                        # what points to it on the other
                    total[s] = total.get(s, 0.0) + own[s]
                    astray[s] = astray.get(s, 0.0) + abs(own[s] - fore[p, s])
        apart = {s: [math.log(v / f) for p, _, _, v, f in rs if not half(p)] for s, rs in by.items()}
        steps = sorted(s for s in pays if s in total and len(apart[s]) >= 4)
        if len(steps) > TOP + 1:
            spread = {s: q(apart[s], 0.75) - q(apart[s], 0.25) for s in steps}
            top = lambda x: sorted(steps, key=lambda s: -x[s])[:TOP]
            arms = ((f"every record cut by {CUT:.0%}", pays),
                    ("the slow brought to their forecast at the step's usual miss", slow))
            if diffusion:
                arms = (("each agent brought to the step's best quarter", brought),)
                say(f"  diffusion: {len(factor)} steps with four or more agents of {MIN}+ records")
            for what, gain in arms:
                most = sum(gain[s] for s in top(gain)) or 1.0
                say(f"  pays, {what}, {len(ps)} projects, {len(steps)} steps; the most: " + ", ".join(
                    f"{s} {gain[s] / (sum(gain.values()) or 1.0):.0%}" for s in top(gain)))
                for name, x in (("own time", total), ("spread", spread), ("unexplained time", astray)):
                    say(f"    by {name}: rank correlation "
                        f"{shown(spearman([x[s] for s in steps], [gain[s] for s in steps]))}, "
                        f"its top {TOP} bring {sum(gain[s] for s in top(x)) / most:.0%} of the best {TOP}'s")
        else:
            say(f"  pays: {len(steps)} steps, too few to rank")
    timed = sorted(t for _, _, t, *_ in rows if t)
    a, b = timed[len(timed) // 3], timed[2 * len(timed) // 3]
    flags, change = [], []
    for s, rs in sorted(by.items()):
        early = [(half(p), math.log(v / f)) for p, _, t, v, f in rs if t and t < a]
        late = [math.log(v / f) for _, _, t, v, f in rs if t and t >= b]
        one, two = [e for h, e in early if h], [e for h, e in early if not h]
        if min(len(one), len(two), len(late)) >= LEAST:
            for flag, level in ((one, two), (two, one)):
                flags.append(q(flag, 0.75) - q(flag, 0.25))
                change.append(st.median(late) - st.median(level))
    n = len(flags) // 2
    if n < 5:
        say(f"  came: {n} steps with the records, too few")
        return
    pairs = lambda v: [st.fmean(v[2 * k:2 * k + 2]) for k in range(n)]   # a step once, its two readings averaged
    flags, change = pairs(flags), pairs(change)
    real, rng, far = spearman(flags, change) or 0.0, random.Random(0), 0
    for _ in range(DEALS):
        far += (spearman(rng.sample(flags, n), change) or 0.0) <= real
    say(f"  came: {n} steps, the spread at first against the change since {real:+.2f} (below zero: the flagged quickened "
        f"more), p {(far + 1) / (DEALS + 1):.3f}; the steps' median change {st.median(change):+.2f} in log")


def main(which, *how):
    if which not in ("all", *RUNS):
        sys.exit(f"improve_where: {which} is not one of {', '.join(RUNS)}")
    diffusion = "diffusion" in how
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("improve-where.txt", f"{dataset} diffusion" if diffusion else dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True), diffusion)


if __name__ == "__main__":
    main(*sys.argv[1:])
