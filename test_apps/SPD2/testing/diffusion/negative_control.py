"""Negative controls for a material compared (simulation.fluids): measures the material cannot have affected, because
they were taken before it (CONTROLS, the selection's numerical descriptors known at arrival). Between the projects
given only the one and only the other, each measure's difference, less what like cases (case type and age band,
simulation.outcomes like) explain, as a standardised difference (the difference over the measure's standard
deviation), with its 95% interval resampling the projects. Differences beyond about 0.1 mean the comparison is
measuring who gets which material, not what it does.

   py -m testing.diffusion.negative_control <dataset>|all     writes the dataset's section of
                                                       data/prospectingclaude/negative-control.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.fluids import FLUIDS, given
from simulation.outcomes import MIN, like, load, root

CONTROLS = {"mimic-iv-hospital": ("creatinine", "lactate", "haemoglobin", "bicarbonate", "potassium", "glucose",
                                  "platelets", "comorbidities", "prior admissions", "weight")}


def run(dataset, say):
    M = load(dataset)
    fluid = given(M, dataset)
    one, other = FLUIDS[dataset]["names"]
    say(f"{dataset}: {one} against {other}, measures taken before the fluid; standardised difference, less like cases")
    rng = random.Random(0)
    for name in CONTROLS[dataset]:
        values = {p: x for p in M["selections"] if isinstance(x := root(M, p).get(name), (int, float))}
        groups = {}
        for p, x in values.items():
            groups.setdefault(like(M, dataset, p), []).append(x)
        mean = {g: sum(v) / len(v) for g, v in groups.items() if len(v) >= MIN}
        sd = st.pstdev(values.values())
        rows = [(fluid[p], values[p] - mean[g]) for p in fluid if p in values and (g := like(M, dataset, p)) in mean]
        diff = lambda rs: (lambda a, b: (sum(a) / len(a) - sum(b) / len(b)) / sd if a and b and sd else None)(
            [x for g, x in rs if g], [x for g, x in rs if not g])
        d = diff(rows)
        if d is None:
            say(f"  {name}: no comparison")
            continue
        draws = sorted(v for v in (diff([rng.choice(rows) for _ in rows]) for _ in range(500)) if v is not None)
        say(f"  {name}: {d:+.2f} (95% {draws[int(0.025 * len(draws))]:+.2f} to {draws[int(0.975 * len(draws)) - 1]:+.2f}; "
            f"{len(rows)} projects)")


def main(which):
    for dataset in CONTROLS:
        if which in ("all", dataset):
            with across("negative-control.txt", dataset, list(CONTROLS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
