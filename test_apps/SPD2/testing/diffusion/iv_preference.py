"""The agent's preference as the allocator (an instrumental variable): for each project given only the one material or
only the other (simulation.fluids given), the share of the one on its agent's other projects (agents with OTHER or
more), so the choice follows who was on duty rather than the case. Within each unit (testing.diffusion.diffusion_units
UNIT), the preference, the material and each outcome (less its expected value among like cases) taken from their
unit's mean; the first stage, how far the preference moves the material (its correlation, and F); and the Wald
estimate, the outcome's covariance with the preference over the material's, with its 95% interval resampling the
projects. A weak first stage (F under 10) makes the estimate unreliable.

The estimate holds only if the preference touches the outcome through the material alone, which no record can prove.
What the records can show (2026-12-22, after a review) is whether the preference follows the case: its within-unit
slope on each measure taken before the material (testing.diffusion.negative_control CONTROLS), less like cases, in standard
deviations from an agent giving none of the one to an agent giving only it. Pass mark, fixed before its first run:
every slope within 0.1 of zero, or the estimate is read as following the case.

   py -m testing.diffusion.iv_preference <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/iv-preference.txt"""

import random
import statistics as st
import sys

from simulation import across
from testing.diffusion.diffusion_units import UNIT
from simulation.fluids import FLUIDS, given, giver, kidney
from testing.diffusion.negative_control import CONTROLS
from simulation.outcomes import categorical, expected_outcome, like, load, outcome, root

OTHER = 5


def centred(rows):
    """rows [(unit, z, x, y)] with z, x and y less their unit's mean."""
    by = {}
    for u, *v in rows:
        by.setdefault(u, []).append(v)
    mean = {u: [sum(c) / len(c) for c in zip(*v)] for u, v in by.items()}
    return [(z - mean[u][0], x - mean[u][1], y - mean[u][2]) for u, z, x, y in rows]


def wald(rows):
    c = centred(rows)
    czx = sum(z * x for z, x, _ in c)
    return None if abs(czx) < 1e-12 else sum(z * y for z, _, y in c) / czx


def run(dataset, say):
    M = load(dataset)
    fluid, who, unit = given(M, dataset), giver(M, dataset), categorical(M, UNIT[dataset])
    of = {}
    for p, a in who.items():
        if p in fluid:
            of.setdefault(a, []).append(p)
    pref = {p: (sum(fluid[q] for q in ps) - fluid[p]) / (len(ps) - 1) for ps in of.values() if len(ps) > OTHER
            for p in ps}
    f = FLUIDS[dataset]
    died = {r.project: int(r.value == f["death"][1]) for r in M["trace"]
            if r.metric == f["death"][0] and r.project in M["selections"]}
    base = [(unit.get(p, "none"), pref[p], fluid[p]) for p in pref]
    c = centred([(u, z, x, 0.0) for u, z, x in base])
    n = len(c)
    sz, sx = sum(z * z for z, _, _ in c), sum(x * x for _, x, _ in c)
    r = sum(z * x for z, x, _ in c) / (sz * sx) ** 0.5 if sz and sx else 0.0
    F = r * r * (n - 2) / (1 - r * r) if r * r < 1 else float("inf")
    say(f"{dataset}: {n} projects whose agent has {OTHER}+ others ({len({who[p] for p in pref})} agents); first stage "
        f"within units, correlation of preference with {f['names'][0]} {r:+.2f}, F {F:.1f}")
    rng = random.Random(0)
    for name, y in (("died or readmitted", outcome(M, dataset)), ("died", died), ("kidney injury", kidney(M, dataset))):
        ey = expected_outcome(M, dataset, y)
        rows = [(unit.get(p, "none"), pref[p], fluid[p], y[p] - ey[p]) for p in pref if p in y]
        est = wald(rows)
        draws = sorted(v for v in (wald([rng.choice(rows) for _ in rows]) for _ in range(1000)) if v is not None)
        ci = f" (95% {draws[int(0.025 * len(draws))]:+.3f} to {draws[int(0.975 * len(draws)) - 1]:+.3f})" \
            if len(draws) > 100 else ""
        say(f"  {name}: {f['names'][0]} less {f['names'][1]}, {est:+.3f}{ci} ({len(rows)} projects)" if est is not None
            else f"  {name}: no estimate")
    say(f"  the preference against measures taken before the fluid (testing.diffusion.negative_control CONTROLS), within "
        f"units, less like cases; in standard deviations from a caregiver giving none of {f['names'][0]} to one giving "
        f"only it:")
    for name in CONTROLS.get(dataset, ()):
        values = {p: x for p in pref if isinstance(x := root(M, p).get(name), (int, float))}
        if len(values) < 100:
            say(f"    {name}: too few")
            continue
        groups = {}
        for p, x in values.items():
            groups.setdefault(like(M, dataset, p), []).append(x)
        mean = {g: sum(v) / len(v) for g, v in groups.items()}
        sd = st.pstdev(values.values()) or 1.0
        rows = [(unit.get(p, "none"), pref[p], 0.0, (x - mean[like(M, dataset, p)]) / sd) for p, x in values.items()]
        est = slope(rows)
        draws = sorted(v for v in (slope([rng.choice(rows) for _ in rows]) for _ in range(500)) if v is not None)
        say(f"    {name}: {est:+.2f} (95% {draws[int(0.025 * len(draws))]:+.2f} to "
            f"{draws[int(0.975 * len(draws)) - 1]:+.2f}; {len(rows)} projects)" if est is not None and draws
            else f"    {name}: no estimate")


def slope(rows):
    """The within-unit slope of y on the preference, rows [(unit, z, x, y)]."""
    c = centred(rows)
    zz = sum(z * z for z, _, _ in c)
    return None if zz < 1e-12 else sum(z * y for z, _, y in c) / zz


def main(which):
    for dataset in FLUIDS:
        if which in ("all", dataset):
            with across("iv-preference.txt", dataset, list(FLUIDS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
