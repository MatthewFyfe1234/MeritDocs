"""Emergent trends: how practice and results move across the year bands (simulation.outcomes band), the projects of
each band: the balanced fluid's share (simulation.fluids given), the metric against the model's forecast (the median
residual over every project step; the model reads no band, so a drift shows here), the hour of the decision that
releases the stay (simulation.discharge_hour LEVER), and the bad outcomes' rates. Each with its rank correlation
with the band over the projects.

   py -m simulation.trends <dataset>|all     writes the dataset's section of data/prospectingclaude/trends.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.agent_view import expected, units
from simulation.discharge_hour import LEVER
from simulation.fluids import FLUIDS, given
from simulation.outcomes import OUTCOMES, YEAR, band, load, residuals
from simulation.scoring import shown, spearman

# datasets banded by year without an outcome recorded (so not in OUTCOMES): the metric against forecast only
# (2026-12-17)
BANDED = {"taipei": {"metric": "days", "bad": [], "band": YEAR}}
TRENDS = {**{d: o for d, o in OUTCOMES.items() if o.get("band")}, **BANDED}


def years(M):
    """{project: the year of its first record}."""
    first = {}
    for r in M["trace"]:
        if r.time:
            first[r.project] = min(first.get(r.project, str(r.time)), str(r.time))
    return {p: t[:4] for p, t in first.items()}


def run(dataset, say):
    M = load(dataset)
    if dataset in BANDED:
        of_year = years(M)
        band_of = lambda p: of_year.get(p)
    else:
        band_of = lambda p: band(M, dataset, p)
    bands = sorted({b for p in M["selections"] if (b := band_of(p))})
    index = {b: k for k, b in enumerate(bands)}
    of = {p: index[b] for p in M["selections"] if (b := band_of(p))}
    series = {}                                          # name: {project: value}
    if dataset in FLUIDS:
        series[f"{FLUIDS[dataset]['names'][0]} share"] = {p: float(g) for p, g in given(M, dataset).items()}
    res = {}
    if dataset in BANDED:                                # as outcomes.residuals, steps forecast at zero left out
        metric = BANDED[dataset]["metric"]
        recs = units(M, metric, field=None)
        exp = expected(M, metric, [(p, s) for p, s, *_ in recs], f"{dataset} expected")
        found = [(p, math.log(v / exp[(p, s)])) for p, s, _, _, v in recs if exp.get((p, s), 0) > 0]
    else:
        found = [(p, e) for p, _, _, e in residuals(M, dataset, field=None)]
    for p, e in found:
        res.setdefault(p, []).append(e)
    series[f"{TRENDS[dataset]['metric']} against forecast"] = {p: st.median(v) for p, v in res.items()}
    if dataset in LEVER:
        decision = LEVER[dataset][1]
        series["decision hour"] = {r.project: int(str(r.time)[11:13]) + int(str(r.time)[14:16]) / 60
                                   for r in M["trace"] if r.metric == decision and r.time}
    for metric, value in TRENDS[dataset]["bad"]:
        name = f"{metric}, bad outcome" if callable(value) else f"{metric} {value}"
        series[name] = {r.project: float(value(r.value) if callable(value) else r.value == value) for r in M["trace"]
                        if r.metric == metric and r.project in M["selections"]}
    say(f"{dataset}: by {TRENDS[dataset]['band']}, " + ", ".join(f"{b} ({sum(1 for v in of.values() if v == index[b])})"
                                                                   for b in bands))
    for name, v in series.items():
        ps = [p for p in v if p in of]
        cells = []
        for b in bands:
            xs = [v[p] for p in ps if of[p] == index[b]]
            if not xs:
                cells.append("-")
            elif name.endswith("against forecast"):
                cells.append(f"{math.exp(st.median(xs)):.2f}")
            elif name == "decision hour":
                cells.append(f"{st.median(xs):.1f}")
            else:
                cells.append(f"{sum(xs) / len(xs):.1%}")
        rho = spearman([of[p] for p in ps], [v[p] for p in ps])
        say(f"  {name}: " + " | ".join(cells) + f"; rank correlation with the band {shown(rho)} ({len(ps)})")


def main(which):
    banded = list(TRENDS)                                # those with bands (2026-12-16; before, a KeyError)
    if which not in ("all", *banded):
        sys.exit(f"trends: no bands set for {which}; one of {', '.join(banded)}")
    for dataset in banded:
        if which in ("all", dataset):
            with across("trends.txt", dataset, banded):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
