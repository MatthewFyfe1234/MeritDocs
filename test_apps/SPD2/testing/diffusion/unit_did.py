"""Before and after in the adopting unit (a difference-in-differences): the unit whose share of the practice jumped
(ADOPTED: the unit, and the first band after the jump; testing.diffusion.diffusion_units), its projects' outcomes, each less
its expected value among like cases (simulation.outcomes), before and after, against the other units' over the same
bands; with the 95% interval resampling the projects within each of the four cells. The question is whether the shift
changed outcomes, not whether one patient's fluid did.

   py -m testing.diffusion.unit_did <dataset>|all     writes the dataset's section of data/prospectingclaude/unit-did.txt"""

import random
import sys

from simulation import across
from testing.diffusion.diffusion_units import UNIT
from simulation.fluids import FLUIDS, given, kidney
from simulation.outcomes import band, categorical, expected_outcome, load, outcome

ADOPTED = {"mimic-iv-hospital": ("Cardiac Vascular Intensive Care Unit (CVICU)", "2014 - 2016")}


def did(cells):
    m = {k: sum(v) / len(v) for k, v in cells.items()}
    return (m[(True, True)] - m[(True, False)]) - (m[(False, True)] - m[(False, False)])


def run(dataset, say):
    M = load(dataset)
    adopter, cut = ADOPTED[dataset]
    unit = categorical(M, UNIT[dataset])
    of = {p: b for p in unit if (b := band(M, dataset, p))}
    fluid = given(M, dataset)
    f = FLUIDS[dataset]
    share = lambda t, a: (lambda v: sum(v) / len(v) if v else float("nan"))(
        [fluid[p] for p in of if p in fluid and (unit[p] == adopter) == t and (of[p] >= cut) == a])
    say(f"{dataset}: {adopter} against the other units, before and from {cut}; {f['names'][0]} share "
        f"{share(True, False):.0%} to {share(True, True):.0%} there, {share(False, False):.0%} to "
        f"{share(False, True):.0%} elsewhere")
    died = {r.project: int(r.value == f["death"][1]) for r in M["trace"]
            if r.metric == f["death"][0] and r.project in M["selections"]}
    rng = random.Random(0)
    for name, y in (("died or readmitted", outcome(M, dataset)), ("died", died), ("kidney injury", kidney(M, dataset))):
        ey = expected_outcome(M, dataset, y)
        cells = {}
        for p, b in of.items():
            if p in y:
                cells.setdefault((unit[p] == adopter, b >= cut), []).append(y[p] - ey[p])
        if len(cells) < 4 or min(len(v) for v in cells.values()) < 10:
            say(f"  {name}: too few in a cell")
            continue
        draws = sorted(did({k: [rng.choice(v) for _ in v] for k, v in cells.items()}) for _ in range(1000))
        n = {k: len(v) for k, v in cells.items()}
        say(f"  {name}: difference-in-differences {did(cells):+.3f} (95% {draws[25]:+.3f} to {draws[974]:+.3f}); "
            f"projects {n[(True, False)]} and {n[(True, True)]} there, {n[(False, False)]} and {n[(False, True)]} elsewhere")


def main(which):
    for dataset in ADOPTED:
        if which in ("all", dataset):
            with across("unit-did.txt", dataset, list(ADOPTED)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
