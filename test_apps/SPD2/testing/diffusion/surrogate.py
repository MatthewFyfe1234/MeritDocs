"""An intermediate measure for a late outcome (the surrogate chain): whether the creatinine during the stay carries the
signal of readmission. Among the projects with readmission recorded (SURROGATE: the late outcome's metric and its bad
value), each less its expected rate among like cases (simulation.outcomes expected_outcome): by kidney injury
(simulation.fluids kidney), and by band of the last creatinine against the one at arrival; then the chain, the
balanced fluid's difference in kidney injury beside its difference in readmission.

   For a numerical late outcome (EARLY, 2026-12-23: llm-training's MLPerf runs), the early measure against the late
   outcomes within like cases, each submission's runs (see early).

   py -m testing.diffusion.surrogate <dataset>|all     writes the dataset's section of data/prospectingclaude/surrogate.txt"""

import math
import sys

from simulation import across
from simulation.fluids import FLUIDS, given, kidney
from simulation.outcomes import described, expected_outcome, load, root
from simulation.scoring import interval, spearman

SURROGATE = {"mimic-iv-hospital": ("readmitted", "Yes", "creatinine last", "creatinine")}
BANDS = ((0, 0.8, "fell by a fifth or more"), (0.8, 1.2, "within a fifth"), (1.2, 99, "rose by a fifth or more"))


def run(dataset, say):
    M = load(dataset)
    late, bad, last, arrival = SURROGATE[dataset]
    y = {r.project: int(r.value == bad) for r in M["trace"] if r.metric == late and r.project in M["selections"]}
    ey = expected_outcome(M, dataset, y)
    excess = lambda ps: sum(y[p] - ey[p] for p in ps) / len(ps) if ps else float("nan")
    injured = kidney(M, dataset)
    ps = [p for p in y if p in injured]
    say(f"{dataset}: {len(y)} projects with {late} recorded, {sum(y.values()) / len(y):.1%} {bad}")
    say(f"  {late} less expected, kidney injury: yes {excess([p for p in ps if injured[p]]):+.3f} "
        f"({sum(injured[p] for p in ps)}), no {excess([p for p in ps if not injured[p]]):+.3f} "
        f"({sum(not injured[p] for p in ps)})")
    ratio = {}
    for r in M["trace"]:
        if r.metric == last and r.project in y:
            was = root(M, r.project).get(arrival)
            if isinstance(was, (int, float)) and was > 0:
                ratio[r.project] = r.value / was
    cells = []
    for lo, hi, name in BANDS:
        g = [p for p, x in ratio.items() if lo <= x < hi]
        cells.append(f"{name} {excess(g):+.3f} ({len(g)})")
    say(f"  {late} less expected, last creatinine against arrival: " + "; ".join(cells))
    if dataset in FLUIDS:
        fluid = given(M, dataset)
        ek = expected_outcome(M, dataset, injured)
        diff = lambda d, e: (lambda a, b: sum(a) / len(a) - sum(b) / len(b) if a and b else float("nan"))(
            [d[p] - e[p] for p in fluid if p in d and fluid[p]], [d[p] - e[p] for p in fluid if p in d and not fluid[p]])
        one, other = FLUIDS[dataset]["names"]
        say(f"  the chain, {one} less {other}: kidney injury {diff(injured, ek):+.3f}, {late} {diff(y, ey):+.3f}")


# an early measure of a numerical late outcome (2026-12-23, a review): (the early metric, its step, the late ones, each
# with its step). llm-training: MLPerf's first evaluation's loss, against the evaluations to the target and the
# training's minutes
EARLY = {"llm-training": ("first evaluation", "evaluate", [("rounds", "train"), ("minutes", "train")])}
LEAST = 3                                                # the runs a submission needs to be read within


def early(dataset, say):
    """Within each submission (llm-training's runs of one configuration, differing by their seed: like cases exactly),
       each run's early measure and late outcomes less the submission's mean, the late in log; the rank correlation of
       the early with each late, pooled, its 95% interval over submissions; and the same across the benchmarks' runs,
       each benchmark's own ranks."""
    M = load(dataset)
    first, at, lates = EARLY[dataset]
    value = {}
    for r in M["trace"]:
        if isinstance(r.value, (int, float)):
            value[(r.project, r.step, r.metric)] = value.get((r.project, r.step, r.metric), 0) + r.value
    runs = sorted(p for p in M["selections"] if (p, at, first) in value)
    by = {}
    for p in runs:
        by.setdefault(p.split("--")[0], []).append(p)
    say(f"{dataset}: {len(runs)} runs with {first} recorded, {len(by)} submissions; pass mark, set before the run: the "
        f"early measure carries the late outcome where the within-submission rank correlation is positive and its "
        f"interval above zero")
    for late, step in lates:
        def pairs(subs):
            out = []
            for s in subs:
                ps = [p for p in s if (p, step, late) in value and value[(p, step, late)] > 0]
                if len(ps) < LEAST:
                    continue
                e = [value[(p, at, first)] for p in ps]
                y = [math.log(value[(p, step, late)]) for p in ps]
                me, my = sum(e) / len(e), sum(y) / len(y)
                out += [(a - me, b - my) for a, b in zip(e, y)]
            return out
        subs = list(by.values())
        rho = lambda ss: (lambda ps: spearman([a for a, _ in ps], [b for _, b in ps]) if len(ps) > 2 else None)(pairs(ss))
        got = rho(subs)
        span = interval(subs, rho, draws=500)
        n = len(pairs(subs))
        say(f"  {late}: within submissions, rank correlation " + ("-" if got is None else f"{got:+.2f}")
            + (f" ({span[0]:+.2f} to {span[1]:+.2f})" if span else "")
            + f", {n} runs of {sum(len([p for p in s if (p, step, late) in value]) >= LEAST for s in subs)} submissions")
        bench = {}
        for p in runs:
            if (p, step, late) in value and value[(p, step, late)] > 0:
                bench.setdefault((described(M, p, "model.corpus"), described(M, p, "model.parameters")), []).append(p)
        cells = []
        for b, ps in sorted(bench.items(), key=lambda t: -len(t[1])):
            r = spearman([value[(p, at, first)] for p in ps], [value[(p, step, late)] for p in ps])
            cells.append(f"{b[1]:g}B {r:+.2f} ({len(ps)})" if r is not None else f"{b[1]:g}B - ({len(ps)})")
        say(f"    across each benchmark's runs: " + "; ".join(cells))


def main(which):
    for dataset in SURROGATE:
        if which in ("all", dataset):
            with across("surrogate.txt", dataset, list(SURROGATE) + list(EARLY)):
                run(dataset, lambda s="": print(s, flush=True))
    for dataset in EARLY:
        if which in ("all", dataset):
            with across("surrogate.txt", dataset, list(SURROGATE) + list(EARLY)):
                early(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
