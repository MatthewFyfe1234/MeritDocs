"""Reading a deviation (2026-12-30, for SNN's controlling: "about a share 1 - r of well-forecast steps deviate by
design, so one step's deviation says little, and deviation is better read at the job or project level"; and a step
"judged against the sponge it received" deviates less than against the one planned). Each step of up to LIMIT
projects, evenly spaced, with a value, against the model's forecast (simulation.agent_view readings, leave-one-out, r
0.5 and 0.8), in the order its project began them (preparation.step_times):

   by design   the share of projects with one or more steps over r 0.8, against 1 - 0.8^k for k steps were each step
               apart (independent); a deviation somewhere in a project is the rule, not news
   one step    for each step and the next in its project: the next over r 0.8 when this one was, against when it was not;
               and the rest of the project over its forecast medians' sum, likewise
   received    each next step's forecast scaled by the step before's actual over its median to the power b, b the
               slope of the next's log ratio on the one before's, fitted on the other half of the projects (the step
               judged against what it received, not what was planned); the next steps over r 0.8 as forecast and as
               scaled (nominal 0.20 each), and the typical ratio error both ways

   py -m testing.forecasting.deviation_read <dataset> <metric> [limit]
                                   writes data/<dataset>/prospectingclaude/deviation-read-<metric>.txt (limit, default
                                   1500, the projects read)"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
import preparation
from simulation import results
from simulation.agent_view import readings
from simulation.outcomes import half
from simulation.scoring import beyond, ratio, sign_test


def main(dataset, metric, limit=1500):
    limit = int(limit)
    M = business.load_model(dataset)
    times = preparation.step_times(M)
    value = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and (r.project, r.step) in times:
            value[(r.project, r.step)] += r.value
    projects = sorted({i for i, _ in value})
    if len(projects) > limit:
        projects = [projects[k * len(projects) // limit] for k in range(limit)]
    keep = set(projects)
    keys = sorted(k for k, v in value.items() if k[0] in keep and v >= 0)
    # (2026-12-30, after review: steps of zero, kept in the forecasts' past, were left out here, so steps looked late
    # more often than they are) every step with a forecast kept, a zero within its r 0.8; the ratios read where the
    # actual and the median are above zero
    f = readings(M, metric, keys, (0.5, 0.8), f"{dataset} {metric} deviation read", zero=True)
    steps = defaultdict(list)                            # project: [(began, step, actual, median, r 0.8)]
    for i, s in keys:
        if (i, s) in f:
            steps[i].append((times[(i, s)][0], s, value[(i, s)], *f[(i, s)]))
    for v in steps.values():
        v.sort()
    every = [y > h for v in steps.values() for _, _, y, _, h in v]
    zeros = sum(y == 0 for v in steps.values() for _, _, y, _, _ in v)
    lines = [f"{dataset} {metric}: {len(every)} steps of {len(steps)} projects against their forecast (leave-one-out), "
             f"{zeros} of them zero; over at r 0.8 {st.mean(every):.2f}, nominal 0.20"]

    # by design: projects with a deviation somewhere, against independence
    by_k = defaultdict(list)
    for v in steps.values():
        if len(v) >= 2:
            by_k[min(len(v), 6)].append(any(y > h for _, _, y, _, h in v))
    cells = [f"{k}{'+' if k == 6 else ''} steps {st.mean(d):.0%} against {1 - 0.8 ** k:.0%} ({len(d)})"
             for k, d in sorted(by_k.items()) if len(d) >= 20]
    lines.append("  by design, projects with one or more steps over: " + "; ".join(cells))

    # one step: the next step and the rest of the project after a step over or within
    nxt, rest = {True: [], False: []}, {True: [], False: []}
    for v in steps.values():
        for k in range(len(v) - 1):
            over = v[k][2] > v[k][4]                     # a tie at r 0.8 read as within
            nxt[over].append(v[k + 1][2] > v[k + 1][4])
            later = v[k + 1:]
            rest[over].append(sum(y for _, _, y, _, _ in later) > sum(m for _, _, _, m, _ in later))
    if nxt[True] and nxt[False]:
        lines.append(f"  one step: the next over r 0.8 {st.mean(nxt[True]):.2f} after a step over ({len(nxt[True])}), "
                     f"{st.mean(nxt[False]):.2f} after one within ({len(nxt[False])}); the rest of the project over "
                     f"its medians' sum {st.mean(rest[True]):.2f} against {st.mean(rest[False]):.2f}")

    # received: the next step judged against what it received
    pairs = [(i, math.log(v[k][2] / v[k][3]), v[k + 1]) for i, v in steps.items() for k in range(len(v) - 1)
             if min(v[k][2], v[k][3], v[k + 1][2], v[k + 1][3]) > 0]
    def slope(rows):
        xs = [a for _, a, _ in rows]
        ys = [math.log(n[2] / n[3]) for _, _, n in rows]
        mx, my = st.mean(xs), st.mean(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx > 0 else 0.0
    b = {h: slope([p for p in pairs if half(p[0]) != h]) for h in (True, False) if
         len([p for p in pairs if half(p[0]) != h]) >= 30}
    if len(b) == 2:
        planned, received, better, worse = [], [], 0, 0
        for i, a, (_, _, y, m, h) in pairs:
            g = math.exp(b[half(i)] * a)
            planned.append((y, m, h))
            received.append((y, m * g, h * g))
            e1, e2 = abs(math.log(y / m)), abs(math.log(y / (m * g)))
            better, worse = better + (e2 < e1), worse + (e2 > e1)
        lines.append(
            f"  received ({len(pairs)} next steps, both above zero; b {b[True]:.2f} and {b[False]:.2f} by half): over r 0.8 as "
            f"planned {st.mean(beyond(y, h) for y, _, h in planned):.2f}, judged against what was received "
            f"{st.mean(beyond(y, h) for y, _, h in received):.2f}; typical error "
            f"{ratio([(y, m) for y, m, _ in planned]):.0%} against {ratio([(y, m) for y, m, _ in received]):.0%}, "
            f"closer on {better}, further on {worse}, p {sign_test(better, worse):.3g}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / f"deviation-read-{metric}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
