"""Whether attribution holds as the group grows (2026-12-19), for TBP's claim that aggregate measures hide contribution:
each agent rated by the steps it did, and by how its whole projects turned out, as the agents per project rise.

On each project an agent worked, the log of actual over forecast, the metric summed over its own steps (step), over
every step of the project (project), and over every step but its own (the others'). Projects banded by their distinct
agents (BANDS). In a band, an agent with DRAWN or more early projects is rated by the median over DRAWN of them drawn
alike for every way, so no way has more records, and the rating set against two targets on its later projects, DRAWN or
more of any size: the median of its own steps, and the median of the projects whole, which is what a rating by projects
would be used for. The rank correlation over the agents, the mean over DRAWS draws of the projects, and the step
rating's less the project's, 95% interval over the agents. Early and later by date, random halves where the dates are
shifted.

Part of any gap is arithmetic: the more on a project, the less it says of any one. "planted" shows how much: the same
projects and agents, the residuals dealt afresh within each step and each agent given an amount of its own (SPREAD in
log), the mean over WORLDS worlds.

   py -m testing.agents.group_rating <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/group-rating.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import SHIFTED, expected, units
from simulation.outcomes import PAPERWORK, early, half, load
from simulation.progress import Progress
from simulation.scoring import interval, shown, spearman

DRAWN, DRAWS, WORLDS, SPREAD = 5, 40, 20, 0.3
BANDS = ((1, 1), (2, 2), (3, 3), (4, 5), (6, None))
WAYS = ("step", "project", "the others'")
TARGETS = ("its own later steps", "its later projects whole")
# labour hours in Washington, where the steps run side by side, so days do not add up to the project's
DATASETS = {"washington": "labour hours", "moodle": "work", "scales": "duration", "mimic-iv-hospital": "duration",
            "bpic2012": "work", "sf-buildings": "days",
            "taipei": "days", "nyc-trees": "days", "msha": "days", "hot": "work",     # 2026-12-22
            "cincinnati-fleet": "downtime hours", "llm-training": "minutes"}           # 2026-12-23


def read(work, value):
    """{(agent, project): (its own steps', the project's, the others')}, the logs of actual over forecast; work
       {project: [(step, agent or None, forecast)]}, value {(project, step): the actual}."""
    out = {}
    for p, steps in work.items():
        whole = (sum(value[(p, s)] for s, _, _ in steps), sum(f for _, _, f in steps))
        for who in {a for _, a, _ in steps if a}:
            mine = [(value[(p, s)], f) for s, a, f in steps if a == who]
            own = (sum(v for v, _ in mine), sum(f for _, f in mine))
            rest = (whole[0] - own[0], whole[1] - own[1])
            out[(who, p)] = (math.log(own[0] / own[1]), math.log(whole[0] / whole[1]),
                             math.log(rest[0] / rest[1]) if len(mine) < len(steps) and min(rest) > 1e-9 else None)
    return out


def ratings(got, size, first):
    """{band: [([a draw's (step rating, project rating, the others' or None)], (its later value on each target))]}, one
       an agent."""
    before, later = {}, {}
    for (who, p), v in sorted(got.items()):
        if first(p):
            band = next(b for b in BANDS if size[p] >= b[0] and (b[1] is None or size[p] <= b[1]))
            before.setdefault((band, who), []).append(v)
        else:
            later.setdefault(who, []).append(v[:2])
    out = {}
    for (band, who), vs in before.items():
        if len(vs) >= DRAWN and len(later.get(who, ())) >= DRAWN:
            rng, drawn = random.Random(f"{band} {who}"), []
            for _ in range(DRAWS):
                some = rng.sample(vs, DRAWN)
                rest = [v[2] for v in some if v[2] is not None]
                drawn.append((st.median(v[0] for v in some), st.median(v[1] for v in some),
                              st.median(rest) if rest else None))
            out.setdefault(band, []).append((drawn, tuple(map(st.median, zip(*later[who])))))
    return out


def rank(rows, way, target):
    """The rank correlation of the ratings with the target, the mean over the draws."""
    found = []
    for d in range(DRAWS):
        kept = [(drawn[d][way], y[target]) for drawn, y in rows if drawn[d][way] is not None]
        if len(kept) >= 10 and (r := spearman(*zip(*kept))) is not None:
            found.append(r)
    return st.mean(found) if found else None


def run(dataset, say):
    metric, M = DATASETS[dataset], load(dataset)
    paper = PAPERWORK.get(dataset, ())
    every = [u for u in units(M, metric, field=None) if u[1] not in paper]
    alone = {(p, s): who for p, s, who, _, _ in units(M, metric)}
    exp = expected(M, metric, [(p, s) for p, s, *_ in every], f"{dataset} {metric}")
    people = {}
    for r in M["trace"]:
        if r.metric == metric and r.step not in paper:
            people.setdefault(r.project, set()).update(r.agents or ())
    steps, short = {}, set()
    value = {}
    for p, s, _, _, v in every:
        if exp.get((p, s), 0) <= 0:
            short.add(p)                                 # a step without a forecast: the whole cannot be read
        else:
            value[(p, s)] = v
            steps.setdefault(p, []).append((s, alone.get((p, s)), exp[(p, s)]))
    work = {p: ss for p, ss in steps.items() if p not in short and people.get(p)}
    size = {p: len(people[p]) for p in work}
    first = half if dataset in SHIFTED else early(M)
    real = ratings(read(work, value), size, first)
    # the arithmetic: no agent's effect but one planted, on the same projects
    logs = {}
    for p, ss in work.items():
        for s, _, f in ss:
            logs.setdefault(s, []).append(math.log(value[(p, s)] / f))
    told, bar = {}, Progress(f"{dataset} worlds", WORLDS)
    for n in range(WORLDS):
        bar.step()
        rng, amount, dealt = random.Random(n), {}, {}
        for s, v in logs.items():
            v = v[:]
            rng.shuffle(v)
            dealt[s] = iter(v)
        made = {}
        for p, ss in work.items():
            for s, who, f in ss:
                a = amount.setdefault(who, rng.gauss(0, SPREAD)) if who else 0.0
                made[(p, s)] = f * math.exp(next(dealt[s]) + a)
        for band, rows in ratings(read(work, made), size, first).items():
            for at in ((way, target) for way in range(3) for target in range(2)):
                if (r := rank(rows, *at)) is not None:
                    told.setdefault((band, *at), []).append(r)
    say(f"{dataset} {metric}: {len(work)} projects whole, {len({w for ss in work.values() for _, w, _ in ss if w})} "
        f"agents; each rated on {DRAWN} early projects, rank correlation with each target (planted alike in brackets)")
    for band in BANDS:
        rows = real.get(band, [])
        label = f"{band[0]}" if band[0] == band[1] else f"{band[0]} to {band[1]}" if band[1] else f"{band[0]}+"
        n = sum(1 for p in size if size[p] >= band[0] and (band[1] is None or size[p] <= band[1]))
        if len(rows) < 10:
            say(f"  {label} agents a project ({n} projects): {len(rows)} agents rated, too few")
            continue
        say(f"  {label} agents a project ({n} projects, {len(rows)} agents rated)")
        for t, target in enumerate(TARGETS):
            cells = [f"{way} {shown(rank(rows, k, t))} "
                     f"({shown(st.mean(told[(band, k, t)]) if (band, k, t) in told else None)})"
                     for k, way in enumerate(WAYS)]
            gap = lambda rs: None if None in (a := (rank(rs, 0, t), rank(rs, 1, t))) else a[0] - a[1]
            span = interval(rows, gap, draws=500)
            say(f"    {target}: " + ", ".join(cells)
                + f"; step less project {gap(rows):+.2f} ({span[0]:+.2f} to {span[1]:+.2f})")


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"group_rating: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("group-rating.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
