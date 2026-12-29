"""Forecasts specific to each material (added 2026-11-28): with the tablets' lots now materials, each batch drawing
one lot of each of four (active ingredient, lactose, microcrystalline cellulose, starch), does the lot a batch drew
on sharpen its forecast? Each lot as the step's context (simulation.contexting.explore, with the fallback where
fewer than 20 past batches share it), against a placebo (the lots shuffled among each step's batches) and the month
(consecutive batches share a lot within a campaign, so a lot is also a time: it carries something of its own only
where it beats the month too).

   py -m testing.forecasting.material_context pharma <metric>     writes data/pharma/prospectingclaude/evaluation-<metric>-*.json,
                                                         and the comparison as its section of
                                                         data/prospectingclaude/material-context.txt"""

import random
import sys
from collections import defaultdict

import business
from simulation import across
from simulation.contexting import explore, first_records, labels
from simulation.prospecting import evaluate

KINDS = ("api", "lactose", "smcc", "starch")


def lot_labels(M, metric):
    """{lot kind: {(project, step): lot}} from each step's first record's materials ("api:2")."""
    out = defaultdict(dict)
    for k, r in first_records(M, metric).items():
        for m in r.materials or ():
            kind = m.split(":", 1)[0]
            if kind in KINDS:
                out[kind][k] = m
    return out


def shuffled(values, seed=0):
    """The values permuted among each step's projects."""
    rng, by_step = random.Random(seed), defaultdict(list)
    for (p, s), v in values.items():
        by_step[s].append((p, v))
    out = {}
    for s, pv in by_step.items():
        vs = [v for _, v in pv]
        rng.shuffle(vs)
        out.update({(p, s): v for (p, _), v in zip(pv, vs)})
    return out


def main(dataset, metric):
    M = business.load_model(dataset)
    lots = lot_labels(M, metric)
    built = {}
    for kind in KINDS:
        built[f"{kind}-lot"] = lots[kind]
        built[f"{kind}-lot-placebo"] = shuffled(lots[kind])
    built["month"] = labels(M, metric, "month")
    evaluate(dataset, f"evaluation-{metric}-plain", metric, None, contexts=False)   # on the build as it is now
    explore(dataset, metric, "hours", None, f"evaluation-{metric}-plain.json", [], labels=built)


if __name__ == "__main__":
    with across("material-context.txt", f"{sys.argv[1]} {sys.argv[2]}", ["pharma hours", "pharma waste"]):
        main(sys.argv[1], sys.argv[2])
