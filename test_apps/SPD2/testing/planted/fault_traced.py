"""Whether a fault is traced to what caused it when two things share the work (2026-12-20), for SNN's worn palette knife, which
shows across everyone who uses it, and its damage that follows the location or the crew. The real records of who worked
with what, or where, with a fault planted in one:

   levy         the machine shop's agents and machines, the hours
   washington   the firms and the counties, the days
   taipei       the contractors at Build and the districts, the approval of the occupancy slow (simulation.outcomes)
   (2026-12-22) the courts' agents and the judge, HOT's mappers and validators and the project mapped, the mines'
   agents and the inspecting office, the hospital's caregivers and the unit (OTHER), each on its usual metric

The records' values are dealt afresh within each step (for Taipei, drawn at the base rate), so nothing is at fault but what
is planted: one agent, or one machine or place, with EACH records or more (the machine shop FEW) and more than one partner, its work longer by SIZES (in log; for Taipei, its rate of slow approvals raised by as many points). The
effects of both are then read together, each net of the other and shrunk by its records, and the one standing out most,
for its records, is named where it passes what one in twenty worlds with nothing planted shows.

   named        the share of WORLDS worlds where the right one is named, the wrong kind (the agents blamed for the
                machine, or the machine for the agent), or another of its kind; the rest raise nothing
   apart        the same read by the share of the culprit's work done with its commonest partner, under half or over
   alone        each kind read by itself, as records kept apart would be: the right one named, where either may be

"clustered" (2026-12-22, after a review: dealt one by one, the records carry no agent differences but the planted
one, so the fault stands out more than among real agents): each agent's mean at the step dealt among the step's agents
and what is left among its records, so the real spread between agents stays, belonging to no one in particular; the
one in twenty limit read the same way. Not for Taipei, whose values are drawn.

   py -m testing.planted.fault_traced <dataset>|all [clustered]     writes the dataset's section of
                                                               data/prospectingclaude/fault-traced.txt"""

import math
import sys
from collections import Counter

import numpy as np

from simulation import across
from simulation.agent_view import units
from simulation.dated import METRIC, centred, dated
from testing.diffusion.diffusion_units import UNIT
from simulation.outcomes import at_step, categorical, described, load, outcome
from simulation.progress import Progress

EACH, FEW, WORLDS, NULLS, ROUNDS = 20, 10, 400, 400, 60
SIZES = {"levy": (0.2, 0.4, 0.8), "washington": (0.2, 0.4, 0.8), "taipei": (0.1, 0.2, 0.4),
         "scales": (0.2, 0.4, 0.8), "hot": (0.2, 0.4, 0.8), "msha": (0.2, 0.4, 0.8),
         "mimic-iv-hospital": (0.2, 0.4, 0.8), "cincinnati-fleet": (0.2, 0.4, 0.8)}
NAMES = {"levy": ("agent", "machine"), "washington": ("firm", "county"), "taipei": ("contractor", "district"),
         "scales": ("agent", "judge"), "hot": ("mapper", "project"), "msha": ("agent", "inspecting office"),
         "mimic-iv-hospital": ("caregiver", "unit"), "cincinnati-fleet": ("shop", "department")}
# the other thing sharing the work, {project: it}, where it is not a tool (2026-12-22): Washington's county; the courts'
# judge, at the steps the judge does not do; HOT's mapping project; for the mines the inspecting office, at the
# operator's and others' steps; the hospital's unit
OTHER = {"washington": lambda M: {p: described(M, p, "county") for p in M["selections"]},
         "scales": lambda M: at_step(M, "close"),
         "hot": lambda M: {p: described(M, p, "project") for p in M["selections"]},
         "msha": lambda M: at_step(M, "inspect"),
         "mimic-iv-hospital": lambda M: categorical(M, UNIT["mimic-iv-hospital"]),
         # the department whose vehicle it is (2026-12-23)
         "cincinnati-fleet": lambda M: {p: described(M, p, "department") for p in M["selections"]}}


def records(dataset):
    """[(step, agent, the other, value)] in order of time; for Taipei the value 0 or 1."""
    if dataset == "taipei":
        M = load(dataset)
        out, who = outcome(M, dataset), at_step(M, "build")
        return [("build", who[p], d, float(out[p])) for p in sorted(out) if p in who and (d := described(M, p, "district"))]
    M, rows = dated(dataset)
    rows = centred(rows)
    if dataset == "levy":
        of = {(p, s): g for p, s, g, *_ in units(M, METRIC[dataset], field="tools")}
        return [(s, who, of[p, s], e) for p, s, who, _, e in rows if (p, s) in of]
    place = OTHER[dataset](M)
    return [(s, who, place[p], e) for p, s, who, _, e in rows if place.get(p) and place[p] != who]


def run(dataset, say, kept=False):
    rows, each = records(dataset), FEW if dataset == "levy" else EACH
    kept = kept and dataset != "taipei"                  # Taipei's values are drawn, not dealt
    names, n, ids = [sorted({r[k] for r in rows}) for k in (1, 2)], len(rows), []
    for k in (0, 1):
        at = {x: j for j, x in enumerate(names[k])}
        ids.append(np.array([at[r[k + 1]] for r in rows]))
    count = [np.bincount(i, minlength=len(v)) for i, v in zip(ids, names)]
    values = np.array([r[3] for r in rows])
    steps = {}
    for k, r in enumerate(rows):
        steps.setdefault(r[0], []).append(k)
    steps = [np.array(v) for v in steps.values()]
    mean = np.zeros(n)
    for v in steps:
        mean[v] = values[v].mean()
    noise = float((values - mean).std())
    ratio = (noise / (0.1 if dataset == "taipei" else 0.3)) ** 2     # the noise's variance over the effects'
    cells, own_mean = [], np.zeros(n)                    # kept: each step's agents' records and their means
    if kept:
        for v in steps:
            by = {}
            for k in v.tolist():
                by.setdefault(int(ids[0][k]), []).append(k)
            groups = [np.array(g) for g in by.values()]
            for g in groups:
                own_mean[g] = values[g].mean()
            cells.append((v, groups, np.array([values[g].mean() for g in groups])))

    def dealt(rng):
        if dataset == "taipei":
            return rng.random(n)                         # under its rate, the approval is slow
        y = np.empty(n)
        if kept:                                         # the agents' means dealt among them, what is left among all
            for v, groups, means in cells:
                y[v] = rng.permutation(values[v] - own_mean[v])
                for g, m in zip(groups, means[rng.permutation(len(groups))]):
                    y[g] += m
            return y - mean
        for v in steps:
            y[v] = values[rng.permutation(v)]
        return y - mean

    def finish(y, at, size):
        if dataset != "taipei":
            return y + size * at
        return (y < values.mean() + size * at).astype(float) - values.mean()

    def read(y, both=True):
        """The standing out of each agent and each other, for its records."""
        effects = [np.zeros(len(v)) for v in names]
        for _ in range(ROUNDS if both else 1):
            for k in (0, 1):
                left = y - effects[1 - k][ids[1 - k]] if both else y
                effects[k] = np.bincount(ids[k], weights=left, minlength=len(names[k])) / (count[k] + ratio)
        return [e * (c + ratio) / np.sqrt(np.maximum(c, 1)) / noise for e, c in zip(effects, count)]

    shared = []                                          # the share of each one's work with its commonest partner
    for k in (0, 1):
        partners = [Counter() for _ in names[k]]
        for i, j in zip(ids[k].tolist(), ids[1 - k].tolist()):
            partners[i][j] += 1
        shared.append([max(c.values()) / sum(c.values()) for c in partners])
    can = [[j for j in range(len(names[k])) if count[k][j] >= each and shared[k][j] < 1] for k in (0, 1)]
    say(f"{dataset}: {n} records, {len(names[0])} {NAMES[dataset][0]}s and {len(names[1])} {NAMES[dataset][1]}s; a fault "
        f"planted in one of {len(can[0])} and {len(can[1])} with {each} records or more"
        f"{'; each ' + NAMES[dataset][0] + ' dealt with its records together' if kept else ''}")
    if min(map(len, can)) < 3:
        say("  too few")
        return
    bar = Progress(f"{dataset} worlds", NULLS + 2 * len(SIZES[dataset]) * WORLDS)
    top = {True: [], False: []}
    for w in range(NULLS):
        bar.step()
        y = finish(dealt(np.random.default_rng([1, w])), 0.0, 0.0)
        for both in top:
            top[both].append(max(x.max() for x in read(y, both)))
    limit = {both: float(np.quantile(v, 0.95)) for both, v in top.items()}
    for kind in (1, 0):
        for size in SIZES[dataset]:
            got, close, alone = Counter(), {True: [], False: []}, 0
            for w in range(WORLDS):
                bar.step()
                rng = np.random.default_rng([2, w])
                bad = int(rng.choice(can[kind]))
                y = finish(dealt(rng), ids[kind] == bad, size)

                def named(both):
                    z = read(y, both)
                    k = int(z[1].max() > z[0].max())
                    return (k, int(z[k].argmax())) if z[k].max() > limit[both] else None
                told = named(True)
                got["nothing" if told is None else "right" if told == (kind, bad) else
                    "the wrong kind" if told[0] != kind else "another"] += 1
                close[shared[kind][bad] >= 0.5].append(told == (kind, bad))
                alone += named(False) == (kind, bad)
            rate = lambda v: f"{sum(v) / len(v):.0%} of {len(v)}" if v else "-"
            say(f"  one {NAMES[dataset][kind]} " + (f"{size:.0%} more often slow" if dataset == "taipei" else
                                                    f"{math.exp(size) - 1:.0%} longer")
                + f": named {got['right'] / WORLDS:.0%}, the wrong kind {got['the wrong kind'] / WORLDS:.0%}, another "
                f"{got['another'] / WORLDS:.0%}; with a commonest partner under half of its work {rate(close[False])}, over "
                f"{rate(close[True])}; read alone, named {alone / WORLDS:.0%}")


def main(which, *how):
    if which not in ("all", *SIZES):
        sys.exit(f"fault_traced: {which} is not one of {', '.join(SIZES)}")
    kept = "clustered" in how
    for dataset in SIZES:
        if which in ("all", dataset):
            with across("fault-traced.txt", f"{dataset} clustered" if kept else dataset, list(SIZES)):
                run(dataset, lambda s="": print(s, flush=True), kept)


if __name__ == "__main__":
    main(*sys.argv[1:])
