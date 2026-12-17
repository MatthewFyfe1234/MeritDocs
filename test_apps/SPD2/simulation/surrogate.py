"""An intermediate measure for a late outcome (the surrogate chain): whether the creatinine during the stay carries the
signal of readmission. Among the projects with readmission recorded (SURROGATE: the late outcome's metric and its bad
value), each less its expected rate among like cases (simulation.outcomes expected_outcome): by kidney injury
(simulation.fluids kidney), and by band of the last creatinine against the one at arrival; then the chain, the
balanced fluid's difference in kidney injury beside its difference in readmission.

   py -m simulation.surrogate <dataset>|all     writes the dataset's section of data/prospectingclaude/surrogate.txt"""

import sys

from simulation import across
from simulation.fluids import FLUIDS, given, kidney
from simulation.outcomes import expected_outcome, load, root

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


def main(which):
    for dataset in SURROGATE:
        if which in ("all", dataset):
            with across("surrogate.txt", dataset, list(SURROGATE)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
