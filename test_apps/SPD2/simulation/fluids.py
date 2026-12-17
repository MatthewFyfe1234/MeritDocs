"""Two materials compared at a step, given the case (FLUIDS: MIMIC-IV's balanced crystalloids against saline, at the
critical care nurse's Give drugs, fluids and blood): the projects whose records at the step name only the one or only
the other. For each: the outcome less its expected value among like cases (simulation.outcomes), death alone and the
kidney injury the same way, and the median of the project's residuals against the model's forecast (every project
step), with the difference's 95% interval resampling the projects (simulation.scoring interval). The balanced
fluid's trial direction (SMART, 2018): fewer deaths and kidney events.

   kidney injury   the creatinine's peak during the stay 1.5 times its value at arrival or more, or 0.3 mg/dL above
                   it (KDIGO's creatinine criteria, without their time windows)

The materials given (given) and the agent giving them (giver) are the diffusion tests' too.

   py -m simulation.fluids <dataset>|all     writes the dataset's section of data/prospectingclaude/fluids.txt
   py -m simulation.fluids <dataset> "within=<categorical metric>"     the outcomes compared within each of its
                                                values (see within), its section "<dataset> within <metric>" """

import math
import statistics as st
import sys

from simulation import across
from simulation.outcomes import OUTCOMES, expected_outcome, load, outcome, residuals, root
from simulation.scoring import interval

FLUIDS = {"mimic-iv-hospital": {"step": "critical-care-nurse-critical-care-4", "one": {"lr", "d5lr"},
                                "other": {"nacl-0-9"}, "names": ("balanced", "saline"),
                                "death": ("destination", "Died"),
                                "kidney": ("creatinine", "creatinine peak")}}


def given(M, dataset):
    """{project: 1 for the one material alone, 0 for the other alone}, at the step."""
    f, got = FLUIDS[dataset], {}
    for r in M["trace"]:
        if r.step == f["step"] and r.materials:
            got.setdefault(r.project, set()).update(r.materials)
    return {p: int(bool(m & f["one"])) for p, m in got.items() if bool(m & f["one"]) != bool(m & f["other"])}


def giver(M, dataset):
    """{project: the agent named at the step}."""
    step = FLUIDS[dataset]["step"]
    return {r.project: next(iter(r.agents)) for r in M["trace"] if r.step == step and r.agents and len(r.agents) == 1}


def kidney(M, dataset):
    """{project: 1 where its creatinine shows a kidney injury, else 0}, the projects with both values."""
    at, peak = FLUIDS[dataset]["kidney"]
    out = {}
    for r in M["trace"]:
        if r.metric == peak and r.project in M["selections"]:
            was = root(M, r.project).get(at)
            if isinstance(was, (int, float)) and was > 0:
                out[r.project] = int(r.value >= 1.5 * was or r.value >= was + 0.3)
    return out


def run(dataset, say):
    M = load(dataset)
    f = FLUIDS[dataset]
    one, other = f["names"]
    group = {p: one if g else other for p, g in given(M, dataset).items()}
    out = outcome(M, dataset)
    died = {r.project: int(r.value == f["death"][1]) for r in M["trace"]
            if r.metric == f["death"][0] and r.project in M["selections"]}
    injured = kidney(M, dataset)
    res = {}
    for p, _, _, e in residuals(M, dataset, field=None):
        if p in group:
            res.setdefault(p, []).append(e)
    say(f"{dataset} {f['step']}: {sum(1 for g in group.values() if g == one)} projects given only {one}, "
        f"{sum(1 for g in group.values() if g == other)} only {other}")
    mean = lambda rs, g: (lambda v: sum(v) / len(v) if v else None)([x for k, x in rs if k == g])
    diff = lambda rs: None if mean(rs, one) is None or mean(rs, other) is None else mean(rs, one) - mean(rs, other)
    for name, y in (("died or readmitted", out), ("died", died), ("kidney injury", injured)):
        ey = expected_outcome(M, dataset, y)
        rows = [(group[p], y[p] - ey[p]) for p in group if p in y]
        ci = interval(rows, diff)
        say(f"  {name}, less expected among like cases ({len(rows)} projects): {one} {mean(rows, one):+.3f}, {other} "
            f"{mean(rows, other):+.3f}; difference {diff(rows):+.3f}" + (f" (95% {ci[0]:+.3f} to {ci[1]:+.3f})" if ci else ""))
    rows = [(group[p], st.median(v)) for p, v in res.items()]
    med = lambda rs, g: st.median(x for k, x in rs if k == g)
    ci = interval(rows, lambda rs: med(rs, one) - med(rs, other)
                  if any(k == one for k, _ in rs) and any(k == other for k, _ in rs) else None)
    say(f"  {OUTCOMES[dataset]['metric']} against forecast (median ratio over the project's steps): {one} "
        f"{math.exp(med(rows, one)):.2f}, {other} {math.exp(med(rows, other)):.2f}" +
        (f"; difference in log 95% {ci[0]:+.3f} to {ci[1]:+.3f}" if ci else ""))


def within(dataset, metric, say):
    """The same outcomes compared within each value of a categorical metric (an ICU's unit, say), where it has
       WITHIN or more projects of each material; and over those values, each one's difference weighted by its
       projects of the first material, with the 95% interval resampling the projects within each value."""
    import random
    from simulation.outcomes import categorical
    M = load(dataset)
    f = FLUIDS[dataset]
    one, other = f["names"]
    fluid, by = given(M, dataset), categorical(M, metric)
    out = outcome(M, dataset)
    died = {r.project: int(r.value == f["death"][1]) for r in M["trace"]
            if r.metric == f["death"][0] and r.project in M["selections"]}
    say(f"{dataset} {f['step']}: {one} against {other} within {metric}, values with {WITHIN}+ projects of each")
    for name, y in (("died or readmitted", out), ("died", died), ("kidney injury", kidney(M, dataset))):
        ey = expected_outcome(M, dataset, y)
        cells = {}
        for p, g in fluid.items():
            if p in y and p in by:
                cells.setdefault(by[p], ([], []))[0 if g else 1].append(y[p] - ey[p])
        kept = {u: v for u, v in cells.items() if len(v[0]) >= WITHIN and len(v[1]) >= WITHIN}
        if not kept:
            say(f"  {name}: no {metric} with {WITHIN}+ of each")
            continue
        mean = lambda v: sum(v) / len(v)
        pooled = lambda c: sum(len(a) * (mean(a) - mean(b)) for a, b in c.values()) / sum(len(a) for a, _ in c.values())
        rng, draws = random.Random(0), []
        for _ in range(1000):
            draws.append(pooled({u: ([rng.choice(a) for _ in a], [rng.choice(b) for _ in b]) for u, (a, b) in kept.items()}))
        draws.sort()
        say(f"  {name}: difference {pooled(kept):+.3f} (95% {draws[25]:+.3f} to {draws[974]:+.3f}); " +
            "; ".join(f"{u} {mean(a) - mean(b):+.3f} ({len(a)} and {len(b)})" for u, (a, b) in sorted(kept.items())))


WITHIN = 10


def main(which, by=None):
    for dataset in FLUIDS:
        if which in ("all", dataset):
            with across("fluids.txt", f"{dataset} within {by}" if by else dataset, list(FLUIDS)):
                if by:
                    within(dataset, by, lambda s="": print(s, flush=True))
                else:
                    run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    by = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("within=")), None)
    main(sys.argv[1], by)
