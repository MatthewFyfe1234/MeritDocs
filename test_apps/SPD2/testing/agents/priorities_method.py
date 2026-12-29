"""Whether priorities direct a choice of methods, and the choice delivers them (2026-12-20), as testing.agents.priorities_choice
asks of agents, for SNN's choice between process variants (masonry against CLT). The sources recording alternatives for
like work, each pair read on two aims, lower better on both:

   taipei              the structure of a new building: reinforced concrete, steel, or steel reinforced concrete; the
                       time to build, and the time to the occupancy's approval. Not the cost: the permit's is a
                       standard rate by structure and height, not what was spent
   mimic-iv-hospital   the first transfusion restrictive or liberal (testing.diffusion.transfusion), and the fluid balanced or
                       saline (simulation.fluids); the time against the forecast, and the outcome (died or readmitted)

Like cases only: a cell of the projects alike (Taipei's main use, storeys, floor area and years; the hospital's
simulation.outcomes like and the years, HELD's factors being held in its expected outcome but not in its time), kept
where either method has EACH projects or more.

   share kept   the projects in such cells, so for how many there was a choice to make
   difference   the first method less the second within cells, the cells weighted by what each can tell, and its 95%
                interval over the projects resampled within cell and method
   delivered    over SPLITS random halves: in one half each cell's better method by the one aim, its difference shrunk
                towards the pair's overall one by PULL projects; in the other, the chosen method less the other on
                either aim. p, how often as much is delivered with the methods dealt afresh within the cells
   apart        the share of the projects whose cell's choice differs by the aim

Methods were chosen for reasons the cells only partly hold (a taller building, a sicker patient), so a difference is not
the method's effect.

   py -m testing.agents.priorities_method <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/priorities-method.txt"""

import bisect
import math
import statistics as st
import sys
from itertools import combinations

import numpy as np

from simulation import across
from simulation.fluids import given
from simulation.outcomes import band, expected_outcome, like, load, outcome, residuals
from simulation.progress import Progress
from testing.diffusion.transfusion import restrictive

EACH, SPLITS, PULL, BOOT, DEALS = 6, 40, 20, 1000, 200
STRUCTURES = ("Reinforced concrete", "Steel", "Steel reinforced concrete")
STOREYS, AREAS, YEARS = (6, 9, 13, 17), (1_000, 3_000, 10_000), (2006, 2011, 2016)


def taipei(M):
    """[(pair's name, methods, {project: which}, {project: cell}, [(aim, {project: value}, in log)])]."""
    days = {}
    for r in M["trace"]:
        if r.metric == "days" and r.value > 0:
            days.setdefault(r.step, {})[r.project] = math.log(r.value)
    structure, cell = {}, {}
    for p, sel in M["selections"].items():
        root = sel.instances[sel.roots[0]].values
        storeys = next((x.values.get("levels") for x in sel.instances.values() if x.node == "storeys"), None)
        area = sum(x.values.get("floor area") or 0 for x in sel.instances.values()
                   if x.node in ("basement", "storeys", "roof"))
        if root.get("kind") == "New build" and root.get("structure") in STRUCTURES and storeys and area:
            structure[p] = root["structure"]
            cell[p] = (root.get("main use"), bisect.bisect_right(STOREYS, storeys), bisect.bisect_right(AREAS, area),
                       bisect.bisect_right(YEARS, int(band(M, "taipei", p) or 0)))
    aims = [("time to build", days["build"], True), ("time to the approval", days["approve"], True)]
    return [(f"{a} or {b}", (a, b), {p: int(s == b) for p, s in structure.items() if s in (a, b)}, cell, aims)
            for a, b in combinations(STRUCTURES, 2)]


def hospital(M):
    d = "mimic-iv-hospital"
    out = outcome(M, d)
    exp = expected_outcome(M, d, out)
    by = {}
    for p, _, _, e in residuals(M, d, field=None):
        by.setdefault(p, []).append(e)
    aims = [("time", {p: st.mean(v) for p, v in by.items()}, True),
            ("died or readmitted", {p: out[p] - exp[p] for p in out}, False)]
    cell = {p: (like(M, d, p), band(M, d, p)) for p in out}
    return [("restrictive or liberal transfusion", ("restrictive", "liberal"),
             {p: 1 - x for p, x in restrictive(M, d).items()}, cell, aims),
            ("balanced fluid or saline", ("balanced", "saline"), {p: 1 - x for p, x in given(M, d).items()}, cell, aims)]


PAIRS = {"taipei": taipei, "mimic-iv-hospital": hospital}


def gaps(g, cell, ys, cells):
    """(each cell's first method less its second on each aim, the weight of each), by cell."""
    n = [np.bincount(cell, weights=g == m, minlength=cells) for m in (0, 1)]
    ok = (n[0] > 0) & (n[1] > 0)
    weight = np.where(ok, n[0] * n[1] / np.maximum(n[0] + n[1], 1), 0.0)
    diff = []
    for y in ys:
        mean = [np.bincount(cell, weights=y * (g == m), minlength=cells) / np.maximum(n[m], 1) for m in (0, 1)]
        diff.append(np.where(ok, mean[0] - mean[1], 0.0))
    return np.array(diff), weight


def overall(diff, weight):
    return (diff * weight).sum(axis=1) / max(weight.sum(), 1e-12)


def choose(diff, weight):
    """Each cell's choice by each aim, -1 for the first method, +1 for the second, its difference shrunk towards the
       pair's overall one."""
    pull = weight / (weight + PULL / 4)                  # PULL projects, evenly split, weigh a quarter as much
    return np.where(pull * diff + (1 - pull) * overall(diff, weight)[:, None] <= 0, -1, 1)


def delivered(g, cell, ys, cells, halves):
    """(aims chosen by, aims read): the chosen method less the other in the other half, the mean over the halves."""
    size = np.bincount(cell, minlength=cells).astype(float)
    got, apart = np.zeros((len(ys), len(ys))), 0.0
    for h in halves:
        for one in (h, ~h):
            pick = choose(*gaps(g[one], cell[one], ys[:, one], cells))
            diff, weight = gaps(g[~one], cell[~one], ys[:, ~one], cells)
            got += np.array([overall(-p * diff, weight) for p in pick])
            apart += (size * (pick[0] != pick[1])).sum() / size.sum()
    return got / (2 * len(halves)), apart / (2 * len(halves))


def run(dataset, say):
    pairs = PAIRS[dataset](load(dataset))
    say(f"{dataset}: methods compared among like cases, lower is better on both aims")
    bar = Progress(f"{dataset} pairs", len(pairs) * (BOOT + DEALS))
    for name, methods, which, cell, aims in pairs:
        ps = sorted(p for p in which if p in cell and all(p in y for _, y, _ in aims))
        by = {}
        for p in ps:
            by.setdefault(cell[p], [0, 0])[which[p]] += 1
        kept = [p for p in ps if min(by[cell[p]]) >= EACH]
        tally = lambda v: " and ".join(f"{sum(which[p] == m for p in v)} {methods[m]}" for m in (0, 1))
        say(f"  {name}: {tally(ps)}; {len(kept) / max(len(ps), 1):.0%} in cells with a choice: {tally(kept)}, "
            f"{len({cell[p] for p in kept})} cells")
        if len(kept) < 60:
            say("    too few to read")
            for _ in range(BOOT + DEALS):
                bar.step()
            continue
        index = {c: k for k, c in enumerate(sorted({cell[p] for p in kept}, key=str))}
        cs, g = np.array([index[cell[p]] for p in kept]), np.array([which[p] for p in kept])
        ys = np.array([[y[p] for p in kept] for _, y, _ in aims])
        rng = np.random.default_rng(0)
        real, drawn = overall(*gaps(g, cs, ys, len(index))), []
        groups = [np.flatnonzero((cs == c) & (g == m)) for c in range(len(index)) for m in (0, 1)]
        for _ in range(BOOT):
            bar.step()
            k = np.concatenate([rng.choice(v, len(v)) for v in groups])
            drawn.append(overall(*gaps(g[k], cs[k], ys[:, k], len(index))))
        low, high = np.quantile(np.array(drawn), (0.025, 0.975), axis=0)
        tell = lambda m, x: f"{math.exp(x) - 1:+.1%}" if aims[m][2] else f"{100 * x:+.1f} points"
        say(f"    {methods[0]} less {methods[1]}: " + "; ".join(
            f"{aims[m][0]} {tell(m, real[m])} ({tell(m, low[m])} to {tell(m, high[m])})" for m in (0, 1)))
        halves = [rng.random(len(g)) < 0.5 for _ in range(SPLITS)]
        got, apart = delivered(g, cs, ys, len(index), halves)
        far, inside = np.zeros_like(got), [np.flatnonzero(cs == c) for c in range(len(index))]
        for _ in range(DEALS):
            bar.step()
            dealt = g.copy()
            for v in inside:
                dealt[v] = g[rng.permutation(v)]
            far += delivered(dealt, cs, ys, len(index), halves[:10])[0] <= got
        for a in (0, 1):
            say(f"    chosen by {aims[a][0]}: delivered " + "; ".join(
                f"{aims[m][0]} {tell(m, got[a, m])} (p {(far[a, m] + 1) / (DEALS + 1):.3f})" for m in (0, 1)))
        say(f"    apart: the two aims choose differently for {apart:.0%} of the projects")


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"priorities_method: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("priorities-method.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
