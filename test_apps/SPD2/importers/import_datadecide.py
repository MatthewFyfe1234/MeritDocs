"""Imports Ai2's DataDecide (2026-12-23): language models pretrained on 25 data recipes at 14 sizes, 4M to 1B
parameters, each over 3 seeds, scored on ten benchmarks, from the evaluations' per-benchmark file downloaded to
data/llm-training/source/datadecide/macro_avg.parquet (data/datadecide/RATIONALE.md). Writes the model's JSON files to
data/datadecide/.

A project is one model, a recipe at a size ("<recipe>-<size>"); its seeds are runs of each step
(business.analysis.trace run). Its training is repeated steps (2026-12-29; before, each checkpoint a project of its
own): Pretrain to 10%, 25% and 50% (SHARES), each delivering a checkpoint, the partly trained model, to the next, and
Pretrain to the end, delivering the trained model to Evaluate. At each, the tokens trained on to there (compute, fixed
by the size, left out, 2026-12-23, after a review), and the ten benchmarks' scores (OLMES's primary metric), metrics of
the model the step makes, with no agent; each score drawing on the checkpoint's, P(s). Its material the recipe's
corpus, embodied in the model, with no product arc from outside. Evaluate records nothing. The specification is the
model, by its size and its data (MODELLING.md: how it is made, descriptors of the root): the recipe, its source corpus,
what was removed, the quality filter and the share it kept, the share of DCLM-Baseline in a mix, all read from the
recipe's name; its parameters. No agent: the records name no one but Ai2, the developer of all.

Usage:
    py -m importers.import_datadecide        (re)import data/datadecide/ from its source
"""

import json
import re
from collections import Counter

import polars as pl

from business import DATA
from importers.common import build, declare_uses, instance, record, slug

DATASET_ID = "datadecide"
SOURCE = DATA / "llm" / "llm-training" / "source" / "datadecide" / "macro_avg.parquet"
AVERAGE = "olmes_10_macro_avg"                            # the source's mean of the ten, left out (MODELLING.md)
SIZES = ["4M", "6M", "8M", "10M", "14M", "16M", "20M", "60M", "90M", "150M", "300M", "530M", "750M", "1B"]
NUM, CAT = "numerical", "categorical"
# what a score reads (2026-12-23, after a review): the recipe's parts, not its name, so a recipe is forecast from those
# sharing its corpus or its filter, and the size
USES = ["model.source", "model.removed", "model.filter", "model.kept share", "model.dclm share", "model.parameters"]
# the checkpoints kept besides each run's last (2026-12-23, after a review, for SNN.md 4): the one nearest each share of
# the run's tokens, where within NEAR of the share; each its own step (2026-12-29)
SHARES, NEAR = (0.1, 0.25, 0.5), 0.2
STEP_AT = {**{s: f"pretrain-{round(100 * s)}" for s in SHARES}, 1.0: "pretrain"}
CHECKPOINT = "The checkpoint"


def parameters(size):
    return float(size[:-1]) * (1e9 if size.endswith("B") else 1e6)


def recipe(name):
    """The recipe's parts, read from its name: source, removed, filter, kept share, DCLM-Baseline share."""
    out = {"recipe": name}
    mix = re.match(r"DCLM-Baseline (\d+)% / Dolma (\d+)%", name)
    if mix:
        return {**out, "source": "DCLM-Baseline and Dolma1.7", "dclm share": int(mix.group(1)) / 100}
    source, _, inner = name.partition(" (")
    out["source"] = source
    inner = inner.rstrip(")")
    if inner.startswith("no "):
        out["removed"] = inner[3:]
    elif inner.startswith("QC"):
        out["filter"] = next(f for key, f in FILTERS if key in inner)
        out["kept share"] = int(re.search(r"(\d+)%", inner).group(1)) / 100
    return out


# The quality filters, as the source's README describes the recipes (the first key in the name wins)
FILTERS = [("FW2", "DCLM classifier, then FineWeb-Edu 2+"), ("FW3", "DCLM classifier, then FineWeb-Edu 3+"),
           ("QC FW", "FineWeb-Edu classifier"), ("Orig", "original classifier"), ("Tulu", "Tulu classifier"),
           ("QC", "reproduced classifier")]


def derive():
    d = pl.read_parquet(SOURCE)
    d = d.with_columns(pl.col("metrics").str.json_path_match("$.primary_metric").cast(pl.Float64).alias("score"))
    d = d.filter(pl.col("task") != AVERAGE)
    benchmarks = sorted(d["task"].unique().to_list())
    selections, trace, materials, kept, missed = {}, [], {}, Counter(), Counter()
    for (size, name, seed), g in sorted(d.group_by(["params", "data", "seed"]),
                                        key=lambda kv: (SIZES.index(kv[0][0]), kv[0][1], kv[0][2])):
        steps = g.group_by("step").agg(pl.col("tokens").max()).sort("step")
        final = steps.row(-1, named=True)
        points = [(1.0, final["step"])]
        for share in SHARES:                             # the checkpoint nearest each share of the run's tokens
            near = min(steps.iter_rows(named=True), key=lambda r: abs(r["tokens"] / final["tokens"] - share))
            if abs(near["tokens"] / final["tokens"] - share) <= share * NEAR:
                points.append((share, near["step"]))
            else:
                missed[share] += 1
        material = f"data-{slug(name)}"
        materials[material] = name
        i = f"{slug(name)}-{size.lower()}"
        if i not in selections:
            values = {k: v for k, v in recipe(name).items() if v is not None}
            selections[i] = instance(i, "model", {**values, "parameters": parameters(size)})
        for share, step in points:
            at = g.filter(pl.col("step") == step)
            trace.append(record(i, STEP_AT[share], None, "tokens", int(at["tokens"].max()), materials=[material],
                                run=seed))
            for row in at.iter_rows(named=True):
                if row["score"] is not None:
                    trace.append(record(i, STEP_AT[share], None, row["task"], row["score"], run=seed))
                    kept[row["task"]] += 1
    print(f"{len(selections)} models; {len({(r['project'], r['run']) for r in trace})} runs; records by step "
          f"{dict(Counter(r['step'] for r in trace))}; no checkpoint near the share, by share {dict(missed)}")
    made = [STEP_AT[s] for s in sorted(STEP_AT)]
    root = {"id": "model", "name": "Model", "steps": made + ["evaluate"],
            "descriptors": [{"name": n, "kind": k} for n, k in (
                ("recipe", CAT), ("source", CAT), ("removed", CAT), ("filter", CAT), ("kept share", NUM),
                ("dclm share", NUM), ("parameters", NUM))], "children": []}
    basis = "DataDecide: the evaluations' per-benchmark results, at each run's checkpoints"
    arc = lambda product, src, tgt: {"product": product, "src": src, "tgt": tgt, "basis": "reasoned", "source": basis}
    build(DATASET_ID,
          {"jobs": [{"id": "training", "name": "Training"}, {"id": "evaluation", "name": "Evaluation"}],
           "steps": [{"id": s, "name": f"Pretrain to {round(100 * k)}%" if k < 1 else "Pretrain to the end",
                      "job": "training"} for k, s in sorted(STEP_AT.items())]
                    + [{"id": "evaluate", "name": "Evaluate", "job": "evaluation"}],
           # each checkpoint, and the trained model, carries the ten scores (2026-12-29)
           "arcs": [{**arc(CHECKPOINT, a, b), "carries": benchmarks} for a, b in zip(made, made[1:])]
                   + [{**arc("The pretrained model", "pretrain", "evaluate"), "carries": benchmarks},
                      arc("The model, scored", "evaluate", None)],
           "metrics": [{"name": m, "kind": NUM, "steps": made} for m in ["tokens"] + benchmarks]},
          root, selections, trace, lambda a: a,
          materials=[{"id": m, "name": v} for m, v in sorted(materials.items())])
    for b in benchmarks:                                 # each score drawing on the checkpoint's, P(s)
        declare_uses(DATASET_ID, b, USES + [{"product": CHECKPOINT, "metric": b}])
    declare_uses(DATASET_ID, "tokens", ["model.parameters"])


if __name__ == "__main__":
    derive()
