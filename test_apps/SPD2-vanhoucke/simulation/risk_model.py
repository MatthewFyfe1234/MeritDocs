"""An agent's risk measured around the model's own forecast, so the descriptors of their work are taken out, and what
it changes. Each project step forecast as in the evaluation (simulation.claims.collect: each project from the past its
fold allows) and recorded with one agent gives a log ratio of the record to the forecast's median; halves by the
step's date (random halves of the projects where the dates are shifted, MIMIC-IV).

   persistence   agents with at least MIN such steps in each half: the rank correlation between halves of their
                 spread (interquartile range of their log ratios), against that of their level (their median)
   mixed         the second half forecast at the agent's own level and spread, each mixed with everyone's in the
                 proportion h / (h + K) for an agent with h first-half records, against everyone's alone and the
                 agent's own alone: the share over r 0.8, for the steadiest and most erratic thirds
   commitment    at each step, agents of a like level (within LIKE of each other's median): how far apart their r 0.8
                 values sit (the most erratic over the steadiest, first half), and whether the second half bears it out
   floor         a floor on performance, the agent's r 0.8 forecast at the step (first half), admitting the half of
                 agents below the step's median of it, against a floor on the level alone admitting as many: the
                 realised r 0.8 of the admitted agents' second-half work, against the excluded

   py -m simulation.risk_model <dataset>|all     writes the dataset's section of data/prospectingclaude/risk-model.txt"""

import math
import statistics as st
import sys
import zlib

from business.analysis.forecasting import percentile
from simulation import across
from simulation.claims import collect
from simulation.descriptors import RUNS
from simulation.risk import relative
from simulation.scoring import beyond, shown
from simulation.trust import spearman

MIN, K, LIKE = 10, 20, 0.15
AGENTS = ("levy", "lade", "hot", "msha", "sf-buildings", "bpic2012", "moodle", "scales", "wahis", "mimic-iv")


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def iqr(xs):
    return q(xs, 0.75) - q(xs, 0.25)


def run(dataset, metric, per_fold, say):
    M, rows = collect(dataset, metric, per_fold, cap=None, medians=True)   # every record, as following agents needs;
                                                                           # each step's median the only part read
    who = {}
    for r in M["trace"]:
        if r.metric == metric and r.agents and len(r.agents) == 1:
            who.setdefault((r.project, r.step), (next(iter(r.agents)), r.time))
    points = []                                          # (agent, step, time or project, log ratio)
    for row in rows:
        for s, y in row["recorded"].items():
            m = percentile(row["steps"][s], 0.5)
            if (row["project"], s) in who and y > 0 and m > 0:
                a, t = who[(row["project"], s)]
                points.append((a, s, t, row["project"], math.log(y / m)))
    if dataset == "mimic-iv":
        first = lambda p: zlib.crc32(p[3].encode()) % 2 == 0
    else:
        times = sorted(p[2] for p in points if p[2])
        cut = times[len(times) // 2] if times else None
        first = lambda p: p[2] is not None and p[2] < cut
    by = {}
    for p in points:
        by.setdefault((p[1], p[0]), ([], []))[0 if first(p) else 1].append(p[4])
    pooled = {}
    for (s, _), (a, _) in by.items():
        pooled.setdefault(s, []).extend(a)
    both = {k: v for k, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
    say(f"{dataset} {metric}: {len(points)} project steps with one agent, around the model's forecast; {len(both)} "
        f"agents at a step with {MIN}+ in each half")
    if len(both) < 10:
        say("  too few")
        return
    r0, r1 = relative(both, 0), relative(both, 1)
    say(f"  persistence: rank correlation between halves, spread against the step's typical "
        f"{shown(spearman([r0[k] for k in both], [r1[k] for k in both]))}, "
        f"level {shown(spearman([st.median(v[0]) for v in both.values()], [st.median(v[1]) for v in both.values()]))}")
    # mixed
    fitted = {k: v for k, v in by.items() if len(v[0]) >= MIN and v[1]}
    rel = relative({k: (v[0], v[0]) for k, v in fitted.items()}, 0)
    ranked = sorted(fitted, key=lambda k: rel[k])
    third = max(1, len(ranked) // 3)
    cells = []
    for name, keys in (("steadiest third", ranked[:third]), ("most erratic third", ranked[-third:])):
        over = {"everyone's": [], "own": [], "mixed": []}
        for k in keys:
            a, b = fitted[k]
            h = len(a)
            w = h / (h + K)
            c_own = st.median(a)
            pq = q(pooled[k[0]], 0.8) - st.median(pooled[k[0]])
            oq = q(a, 0.8) - c_own
            limits = {"everyone's": st.median(pooled[k[0]]) + pq, "own": c_own + oq,
                      "mixed": w * c_own + (1 - w) * st.median(pooled[k[0]]) + w * oq + (1 - w) * pq}
            for kind, lim in limits.items():
                over[kind] += [beyond(x, lim) for x in b]
        cells.append(f"{name}: " + ", ".join(f"{k} {st.mean(v):.2f}" for k, v in over.items()))
    say("  mixed, over r 0.8 (nominal 0.20): " + " | ".join(cells))
    # commitment
    gaps, borne = [], []
    steps = {}
    for (s, a), v in both.items():
        steps.setdefault(s, []).append(v)
    for s, vs in steps.items():
        vs = sorted(vs, key=lambda v: st.median(v[0]))
        seen = set()                                     # each pair once: agents of one like group share theirs
        for i in range(len(vs)):
            like = [v for v in vs if abs(st.median(v[0]) - st.median(vs[i][0])) <= LIKE]
            if len(like) >= 2:
                steady = min(like, key=lambda v: q(v[0], 0.8))
                erratic = max(like, key=lambda v: q(v[0], 0.8))
                if steady is not erratic and (id(steady), id(erratic)) not in seen:
                    seen.add((id(steady), id(erratic)))
                    gaps.append(q(erratic[0], 0.8) - q(steady[0], 0.8))
                    borne.append(q(erratic[1], 0.8) - q(steady[1], 0.8))
    if gaps:
        say(f"  commitment: agents of a like level ({len(gaps)} comparisons): the most erratic's r 0.8 "
            f"{math.exp(st.median(gaps)):.2f} times the steadiest's in the first half, "
            f"{math.exp(st.median(borne)):.2f} times in the second; borne out in {st.mean(g > 0 for g in borne):.0%}")
    # floor
    real, level_real = {"admitted": [], "excluded": []}, {"admitted": [], "excluded": []}
    for s, vs in steps.items():
        if len(vs) < 4:
            continue
        p80 = [q(v[0], 0.8) for v in vs]
        lev = [st.median(v[0]) for v in vs]
        cut, lcut = st.median(p80), st.median(lev)
        for v, p, l in zip(vs, p80, lev):
            real["admitted" if p <= cut else "excluded"].append(q(v[1], 0.8))
            level_real["admitted" if l <= lcut else "excluded"].append(q(v[1], 0.8))
    if real["admitted"] and real["excluded"]:
        f = lambda d: f"admitted {math.exp(st.median(d['admitted'])):.2f}, excluded {math.exp(st.median(d['excluded'])):.2f}"
        say(f"  floor, the realised r 0.8 of the second half against the forecast (median over agents): on the r 0.8 "
            f"forecast {f(real)}; on the level alone {f(level_real)}")


def main(which):
    for dataset, metric, per_fold in RUNS:
        if dataset not in AGENTS or which not in ("all", dataset):
            continue
        with across("risk-model.txt", dataset, list(AGENTS)):
            try:
                run(dataset, metric, per_fold, lambda s="": print(s, flush=True))
            except Exception as e:
                print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
