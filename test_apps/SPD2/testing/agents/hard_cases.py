"""Whether the best agents' advantage grows with the case's difficulty: agents ranked by the model on the first random
half of the projects (simulation.outcomes ratings, MIN or more project steps at a step, the mean of an agent's ratings
over its steps; 2026-12-28, before, its median residual shrunk by 10 records), the top and bottom quarter; in the
second half, their project steps split by the difficulty at arrival (HARD, the selection root's descriptor or a
node's, node.descriptor, in bands), the median residual of the top quarter's less the bottom's, and the same on the
outcome (the mean outcome less its expected value). An advantage growing with difficulty is larger in the harder bands.
"scaled" reads the gap against how much the steps vary in each band (see scaled; 2026-12-18), the agents ranked by the
model's ratings over every band, or within the band from its own projects. "own" and
"splits=<n>" (2026-12-22, the same review), not with scaled, as in testing.agents.effects_hold: the agents' own pull on the
forecast taken out in each half, and the gaps on n random halves with the median and range. Pass mark for both: the
gap's direction from the easiest band to the hardest stays as in the plain run.

   py -m testing.agents.hard_cases <dataset>|all [scaled] [own] [splits=<n>]     writes the dataset's section (with the
                                                          variant named) of data/prospectingclaude/hard-cases.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import (MEASURED, MIN, described, expected_outcome, half, load, options, outcome, over_steps,
                                 own_halves, ratings, residuals, salted, spread_of, variant)
from simulation.scoring import q

LEAST, BOOT = 20, 200

HARD = {"mimic-iv-hospital": ("comorbidities", (1, 3)),  # bands: under 1, 1 to 2, 3 or more
        "sf-buildings": ("stories", (2, 4)),
        "scales": ("defendants", (2, 4)),
        "nyc-trees": ("tree.diameter", (6, 18)),           # trunk diameter, inches: under 6, 6 to 17, 18 or more
        "taipei": ("basement.levels", (1, 3)),             # levels dug: none, 1 to 2, 3 or more (2026-12-18)
        # the contract's dollars, its size standing for difficulty; no outcome recorded (2026-12-18)
        "washington": ("contract amount", (100_000, 1_000_000)),
        # (2026-12-22) the mine's employees, the task's area, the issue's description as filed: their quartiles
        "msha": ("employees", (3, 17)), "hot": ("area", (0.02, 0.25)), "moodle": ("description words", (24, 96)),
        # (2026-12-23) the vehicle's meter reading, its quartiles as the like cases'; the model's size, billions of
        # parameters: under 3, 3 to 14, 14 to 70, 70 or more (2026-12-23, with the hub's models, mostly small; before
        # 70 and 175, MLPerf's alone)
        "cincinnati-fleet": ("meter", (15_000, 85_000)), "llm-training": ("model.parameters", (3, 14, 70)),
        # (2026-12-30) the amount asked for; the order's quantity of parts: their quartiles
        "bpic2012": ("amount", (5_500, 20_000)), "levy": ("quantity", (15, 110))}


def run(dataset, say, own=False, splits=1):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    name, cuts = HARD[dataset]
    band = lambda p: sum((described(M, p, name) or 0) >= c for c in cuts)
    labels = [f"under {cuts[0]}"] + [f"{a} to {b - 1}" for a, b in zip(cuts, cuts[1:])] + [f"{cuts[-1]} or more"]
    got = []
    for i in range(splits):
        if splits > 1:
            print(f"  split {i + 1} of {splits}", flush=True)
        got.append(bands(M, dataset, own_halves(res, salted(i)) if own else res, out, exp, band, labels, salted(i),
                         say if i == 0 else lambda s="": None, own))
    if splits > 1:
        say(f"  over {splits} random halves, top less bottom in log, median (range): " + "; ".join(
            f"{labels[b]} {g[0]:+.2f} ({g[1]:+.2f} to {g[2]:+.2f})" for b in range(len(labels))
            if (g := spread_of(x.get(b) for x in got))))


def bands(M, dataset, res, out, exp, band, labels, half, say, own):
    """{band: top less bottom on the metric}, ranked by the model on the first half half gives, read on the
       other."""
    rated = over_steps(ratings(M, dataset, res, half))
    ranked = sorted(rated, key=lambda a: (rated[a], a))
    k = len(ranked) // 4
    top, bottom = set(ranked[:k]), set(ranked[-k:])
    name = HARD[dataset][0]
    rows = {}                                            # band -> group -> ([residuals], {projects})
    for p, s, who, e in res:
        if not half(p) and (who in top or who in bottom):
            r = rows.setdefault(band(p), {True: ([], set()), False: ([], set())})[who in top]
            r[0].append(e)
            if p in out:
                r[1].add(p)
    say(f"{dataset}{', own pull taken out' if own else ''}: the quickest {k} and slowest {k} of {len(ranked)} agents "
        f"(first half); second half by {name}")
    gaps = {}
    for b in sorted(rows):
        t, w = rows[b][True], rows[b][False]
        if len(t[0]) < MIN or len(w[0]) < MIN:
            say(f"  {labels[b]}: too few")
            continue
        gap = gaps[b] = st.median(t[0]) - st.median(w[0])
        mean = lambda ps: sum(out[p] - exp[p] for p in ps) / len(ps) if ps else 0.0
        say(f"  {labels[b]}: top less bottom, {MEASURED[dataset]['metric']} {gap:+.2f} in log ({len(t[0])} and "
            f"{len(w[0])} steps)" + (f"; outcome {mean(t[1]) - mean(w[1]):+.3f} ({len(t[1])} and {len(w[1])} projects)"
                                     if out else ""))
    return gaps


def spread(xs):
    return q(xs, 0.75) - q(xs, 0.25)


def scaled(dataset, say):
    """Whether the advantage changes with difficulty beyond the steps varying more in one band than another: the gap
       as run gives it, and each residual less its step's median in the band over its step's spread there (the
       interquartile range, steps with LEAST or more), so a gap is in usual spreads. The agents ranked within the
       band itself too, so every band compares its own quickest and slowest. Between the easiest band and the hardest,
       the gap's difference, with its 95% interval over the agents resampled."""
    M = load(dataset)
    name, cuts = HARD[dataset]
    band = lambda p: sum((described(M, p, name) or 0) >= c for c in cuts)
    cells = {}
    for p, s, who, e in residuals(M, dataset):
        cells.setdefault((s, band(p)), []).append((p, who, e))
    rows, spreads = [], {}                               # (agent, band, first half, residual, residual in spreads)
    for (s, b), xs in sorted(cells.items()):
        es = [e for *_, e in xs]
        if len(es) >= LEAST and spread(es) > 0:
            mid, wide = st.median(es), spread(es)
            spreads.setdefault(b, []).extend([wide] * len(es))
            rows += [(who, b, half(p), e - mid, (e - mid) / wide) for p, who, e in xs]
    by = {}
    for x in rows:
        by.setdefault(x[0], []).append(x)
    labels = [f"under {cuts[0]}"] + [f"{a} to {b - 1}" for a, b in zip(cuts, cuts[1:])] + [f"{cuts[-1]} or more"]

    def gaps(who, k, own):
        """{band: top less bottom}, the residual in column k, the agents (a list, repeats counted) ranked by the
           model's ratings within the band where own, else over every band."""
        out = {}
        for b in spreads:
            by_model = rated[b if own else False]
            ranked = sorted((by_model[a], a) for a in who if a in by_model)
            n = len(ranked) // 4
            t, w = ([x[k] for _, a in part for x in by[a] if not x[2] and x[1] == b]
                    for part in (ranked[:n], ranked[len(ranked) - n:]))
            if n >= 3 and min(len(t), len(w)) >= MIN:
                out[b] = st.median(t) - st.median(w)
        return out
    say(f"{dataset}: the quickest quarter less the slowest, by {name}; ranked on the first half, read on the second")
    say("  the steps' usual spread (interquartile range, log): " +
        ", ".join(f"{labels[b]} {st.mean(v):.2f}" for b, v in sorted(spreads.items())))
    agents, rng = sorted(by), random.Random(0)
    res = residuals(M, dataset)
    rated = {False: over_steps(ratings(M, dataset, res, half))}
    for b in spreads:
        rated[b] = over_steps(ratings(M, dataset, res, lambda p, b=b: half(p) and band(p) == b,
                                      label=f"{dataset} ratings, {labels[b]}"))
    for own in (False, True):
        for k, what in ((3, "in log"), (4, "in usual spreads")):
            real = gaps(agents, k, own)
            text = ", ".join(f"{labels[b]} {g:+.2f}" for b, g in sorted(real.items())) or "too few"
            if len(real) >= 2:
                lo, hi = min(real), max(real)
                boot = [gaps([rng.choice(agents) for _ in agents], k, own) for _ in range(BOOT)]
                boot = sorted(g[hi] - g[lo] for g in boot if lo in g and hi in g)
                if len(boot) >= BOOT // 2:
                    text += (f"; the last less the first {real[hi] - real[lo]:+.2f} (95% {boot[int(0.025 * len(boot))]:+.2f} "
                             f"to {boot[int(0.975 * len(boot)) - 1]:+.2f})")
            say(f"  ranked {'within the band' if own else 'over every band'}, {what}: {text}")


def main(which, *how):
    if which not in ("all", *HARD):                      # those with a difficulty set (2026-12-16; before, a KeyError)
        sys.exit(f"hard_cases: no difficulty set for {which}; one of {', '.join(HARD)}")
    own, splits = options(how)
    tag = " scaled" if "scaled" in how else f" {variant(own, splits)}" if variant(own, splits) else ""
    for dataset in HARD:
        if which in ("all", dataset):
            with across("hard-cases.txt", dataset + tag, list(HARD)):
                if "scaled" in how:
                    scaled(dataset, lambda s="": print(s, flush=True))
                else:
                    run(dataset, lambda s="": print(s, flush=True), own, splits)


if __name__ == "__main__":
    main(*sys.argv[1:])
