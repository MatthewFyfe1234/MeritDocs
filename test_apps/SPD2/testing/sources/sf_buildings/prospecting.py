"""The building permits: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting sf-...)."""

import json
import statistics as st

import business
from business.implementation.contexts import CONTEXTS
from simulation import evaluation, results
from testing.forecasting import placebo
from simulation.prospecting import coarser, common, evaluate, fallback, model, pct, two
from simulation.scoring import beyond, error

STEPS = ["review", "foundation", "frame", "close", "final"]
SAVED = {"none": "evaluation-days-nocontext.json", "month": "evaluation-days.json",
         "placebo": "evaluation-days-placebo.json"}


def context():
    """The saved runs with the month, without it and with a placebo, on the permits every run forecast."""
    common("sf-buildings", SAVED)


def placebos():
    """The month against four placebos (testing.forecasting.placebo, salts 0 to 3), on the permits every run forecast."""
    from simulation.prospecting import common
    common("sf-buildings", {**SAVED, **{f"placebo{s}": f"evaluation-days-placebo{s}.json" for s in (1, 2, 3)}})


def coarse():
    """The season in place of the month, and both with the fallback."""
    coarser("sf-buildings", "days", STEPS, "month", "season", "evaluation-days", 300, SAVED)


def contexts():
    """Load, time elapsed and US holidays as contexts, and the last 90 days (simulation.contexting)."""
    from simulation.contexting import explore
    explore("sf-buildings", "days", "days", 300, "evaluation-days-nocontext.json", ["load", "elapsed", "holiday-us"],
            days=90)


def recency():
    """Whether the last 90 days as the past sharpen the forecast by being recent (2026-12-16): against three placebos,
       as many past permits drawn at random from the whole past, and beside the steps running at each fold's start
       counted at least as long as they had run (simulation.running_bound). The stages ended lately hold more of the
       long ones, so the window may only be making up for the stages still running, which the bound does outright.
       On the permits every run forecast; then, permit by permit, the last 90 days against each of the others."""
    from simulation.contexting import delivered_once, recent
    from simulation.running_bound import bounded
    from simulation.scoring import sign_test
    runs = {"none": "evaluation-days-nocontext", "last 90 days": "evaluation-days-recency-90"}
    with delivered_once():
        with recent("sf-buildings", 90):
            evaluate("sf-buildings", runs["last 90 days"], "days", 300, contexts=False)
        for seed in (1, 2, 3):
            runs[f"placebo {seed}"] = f"evaluation-days-recency-placebo{seed}"
            with recent("sf-buildings", 90, placebo=seed):
                evaluate("sf-buildings", runs[f"placebo {seed}"], "days", 300, contexts=False)
        runs["running stages counted"] = "evaluation-days-recency-bounded"
        with bounded("sf-buildings"):
            evaluate("sf-buildings", runs["running stages counted"], "days", 300, contexts=False)
    common("sf-buildings", {k: f"{f}.json" for k, f in runs.items()})
    read = lambda f: {p["project"]: p for p in json.loads((results("sf-buildings") / f"{f}.json").read_text(
        encoding="utf-8"))["projects"] if p["model"]["0.5"] is not None}
    loaded = {k: read(f) for k, f in runs.items()}
    shared = set.intersection(*(set(v) for v in loaded.values()))
    off = lambda k, i: abs(loaded[k][i]["actual"] - loaded[k][i]["model"]["0.5"])
    print(f"\nthe last 90 days, permit by permit on the {len(shared)}: closer, further, sign test p")
    for k in runs:
        if k != "last 90 days":
            closer = sum(off("last 90 days", i) < off(k, i) for i in shared)
            further = sum(off("last 90 days", i) > off(k, i) for i in shared)
            print(f"  against {k}: {closer}, {further}, p {sign_test(closer, further):.2g}")


def reference():
    """The whole-project baseline matched on the permit type alone, on the permit's own descriptors (known at
       filing), on the nodes selected (the stages, read back from the inspections), and on both; the baseline column
       is the test."""
    permit = {("permit", d) for d in ("permit type", "owner builder", "estimated cost", "stories", "units")}
    runs = {"type": lambda M: {"days": {("permit", "permit type")}},
            "filing": lambda M: {"days": permit},
            "nodes": lambda M: {"days": set(M["T"].nodes)},
            "nodes and descriptors": lambda M: {"days": set(M["T"].nodes) | permit}}
    for name, uses in runs.items():
        with model(uses=uses):
            evaluate("sf-buildings", f"evaluation-days-reference-{name.replace(' ', '-')}", "days", 300, contexts=False)


def steps():
    """The month as context, scored step by step on the permits every run forecast at that step: without context,
       with the month, a placebo month of twelve random values, and the month with the fallback. The steps' figures
       first reported were each scored on their own forecasts, a context leaving some permits without one."""
    captured = {}
    by_step = evaluation.by_step

    def run(label, on=True, **change):
        tested = []
        evaluation.by_step = lambda t, rs: (tested.append(t), by_step(t, rs))[1]
        try:
            with model(**change):
                evaluation.evaluation("sf-buildings", per_fold=300, metric="days", contexts=on)
        finally:
            evaluation.by_step = by_step
        captured[label] = tested[-1]
        print(f"  {label}: {len(tested[-1])} step forecasts", flush=True)

    run("none", on=False)
    run("month")
    CONTEXTS["placebo-month"] = placebo.shuffled("month", business.load_model("sf-buildings")["trace"])
    run("placebo", contexts=lambda M: {s: "placebo-month" for s in M["contexts"]})
    with fallback():
        run("month, fallback")
    (results("sf-buildings") / "steps-month.json").write_text(json.dumps(captured, default=str), encoding="utf-8")
    print("\nEach step on the permits every run forecast there: typical error, over at r 0.8")
    for s in sorted({t["step"] for t in captured["none"]}):
        got = {k: {t["project"]: t for t in ts if t["step"] == s and t["model"][0.5]} for k, ts in captured.items()}
        shared = set.intersection(*(set(v) for v in got.values()))
        if len(shared) < 20:
            continue
        cells = []
        for k, v in got.items():
            ts = [v[i] for i in shared]
            err = st.median(error(t["actual"], t["model"][0.5]) for t in ts)       # 0 or less a miss
            over = sum(beyond(t["actual"], t["model"][0.8]) for t in ts) / len(ts)
            cells.append(f"{k} {pct(err)} ({two(over)})")
        print(f"  {s} (n {len(shared)}): " + " | ".join(cells))
