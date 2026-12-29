"""How much of a step's time comes from the people working on the project with it (2026-12-20), for SNN's "outcomes largely
depend on their interactions", which testing.forecasting.interactions found does not hold between steps. At each handover
(simulation.handovers) where different agents do the two steps, the later step is forecast by the model from a random
half of the projects on the other, adding in turn, each a context weighted as the offer weighs them (business
step_forecast; 2026-12-28, before, levels fitted on the residuals and shrunk by 5 records)

   the agent        its own context, its records against everyone's at h / (h + k)
   the giver        the earlier step's agent, a further context
   the pair         the two together, a further context again
   the project      how the project's other steps ran against their forecasts, its slope learnt: the project's own
                    difficulty or conditions, beyond anyone at this step; only the steps with an agent recorded, as
                    simulation.dated gives them

Each is the share of the later step's variance about the model's own forecast it adds forecasting the other half (below
zero where it adds noise), the mean over SPLITS splits with their range.

   py -m testing.handovers.who_counts <dataset>|all     writes the dataset's section of data/prospectingclaude/who-counts.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import units
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from simulation.progress import Progress

SPLITS, LEAST = 5, 500                  # 5 splits (2026-12-28; before, 20): each split refits the model on its half
PARTS = ("the agent", "the giver", "the pair", "the project")


def misses(M, metric, u, v, rows, past, value):
    """{project: [log(actual / forecast)] for each rung}, each row's later step forecast by the model from past
       (business.step_forecast): everyone's, then in the agent's context, then the giver as a further context, then
       the pair, each weighted in turn at h / (h + k) as the offer weighs contexts. rows [(project, giver, agent,
       residual)]; value {(project, step): y_m(s, i)}."""
    from business import step_forecast
    from business.analysis.forecasting import percentile
    giver_of = {p: g for p, g, _, _ in rows}
    memo, out = {}, {}
    for p, g, a, _ in rows:
        y = value.get((p, v))
        gave = (f"giver {u} {g}", lambda rec, g=g: giver_of.get(rec.project) == g)
        pair = (f"pair {u} {g} {a}", lambda rec, g=g, a=a: giver_of.get(rec.project) == g and bool(
            rec.agents and a in rec.agents))
        found = [step_forecast(M, p, v, metric, past, memo=memo, **kw)
                 for kw in ({}, {"agent": a}, {"agent": a, "further": [gave]}, {"agent": a, "further": [gave, pair]})]
        if y and all(found):
            medians = [percentile(f, 0.5) for f in found]
            if all(x > 0 for x in medians):
                out[p] = [math.log(y / x) for x in medians]
    return out


def shares(M, metric, u, v, train, test, other, value):
    """Each rung's share of the later step's variance about the model's own forecast, on the test half: the
       agent's context, the giver, the pair (see misses), and the project, the slope of what is left on how the
       project's other steps ran, learnt on the train half."""
    keep = {r[0] for r in train}
    past = [rec for rec in M["trace"] if rec.project in keep]
    miss = misses(M, metric, u, v, train + test, past, value)
    xs = [(other[p], miss[p][3]) for p, *_ in train if p in other and p in miss]
    mx = st.fmean(x for x, _ in xs) if xs else 0.0
    sxx = sum((x - mx) ** 2 for x, _ in xs)
    slope = sum((x - mx) * y for x, y in xs) / sxx if sxx else 0.0
    rungs = [[miss[p][k] for p, *_ in test if p in miss] for k in range(4)]
    rungs.append([miss[p][3] - slope * other.get(p, 0.0) for p, *_ in test if p in miss])
    err = [sum(e * e for e in rung) for rung in rungs]
    return [(err[k] - err[k + 1]) / err[0] if err[0] else 0.0 for k in range(len(PARTS))]


def group(rows, key, value):
    out = {}
    for r in rows:
        out.setdefault(key(r), []).append(value(r))
    return out


def run(dataset, say):
    metric, _ = PAIRS[dataset]
    M, rows = dated(dataset, metric)
    rows = centred(rows)
    say(f"{dataset}, {metric}: the share of the later step's variance each adds, forecasting the other half of the projects")
    by = {}
    for p, s, _, _, e in rows:
        by.setdefault(p, []).append((s, e))
    every = handed(dataset, rows, M)
    value = {(p, s): y for p, s, _, _, y in units(M, metric)}
    handovers = {k: v for k, v in every.items() if len(v) >= LEAST}
    for (u, v), later in every.items():
        if (u, v) not in handovers:
            say(f"  {u} to {v}: {len(later)} handed on, too few")
    bar = Progress(f"{dataset} splits", SPLITS * len(handovers))
    for (u, v), later in handovers.items():
        other = {}
        for p, steps in by.items():
            es = [e for s, e in steps if s not in (u, v)]
            if es:
                other[p] = st.fmean(es)
        rs = [(p, g, a, e) for _, p, g, a, e in later]
        projects = sorted({r[0] for r in rs})
        got = []
        for k in range(SPLITS):
            bar.step()
            half = set(random.Random(k).sample(projects, len(projects) // 2))
            train, test = [r for r in rs if r[0] in half], [r for r in rs if r[0] not in half]
            got.append(shares(M, metric, u, v, train, test, other, value))
        cells = []
        for j, name in enumerate(PARTS):
            v_ = sorted(g[j] for g in got)
            cells.append(f"{name} {100 * st.fmean(v_):+.1f}% ({100 * v_[0]:+.1f} to {100 * v_[-1]:+.1f})")
        agents, givers = len({r[2] for r in rs}), len({r[1] for r in rs})
        pairs = sum(len(x) >= 2 for x in group(rs, lambda r: (r[1], r[2]), lambda r: 1).values())
        say(f"  {u} to {v}: {len(rs)} handed on, {agents} agents, {givers} givers, {pairs} pairs with two or more; "
            f"{sum(r[0] in other for r in rs) / len(rs):.0%} with other steps")
        say("    " + "; ".join(cells))


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"who_counts: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("who-counts.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
