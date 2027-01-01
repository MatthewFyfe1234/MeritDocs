"""The specification changed (2026-12-30, data/sf-buildings/testing-ideas.md, The specification changed). A permit's
revised cost, where it differs from the estimate by more than LIMIT, states the work re-specified during it: a
contract re-issued. The importer reads the estimate alone (Estimated Cost, a descriptor of the permit), so the model
forecasts every permit from the work as first stated.

   longer    whether revised permits run longer than forecast: each step against the model's forecast of it
             (simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8), revised up, revised down and not
             revised; the median ratio of actual to forecast and the share over r 0.8 (nominal 0.20), step by step
   reissued  whether the re-issued contract forecasts them better: for the permits revised (up to LIMIT_PERMITS,
             evenly spaced), each step forecast from the permit as filed and again with its estimated cost set to the
             revised cost (business.step_forecast, every other permit's records, the same seed), both scored on the
             step's days: typical error at r 0.5, share over r 0.8, and which is closer, with a sign test. The
             revised cost is the last one recorded: an upper bound where it was set late in the work, a fair forecast
             of construction where set during plan review, as SF is said to do (not checked against the data)

   py -m testing.sources.sf_buildings.revised sf-buildings longer|reissued
                                        writes data/sf-buildings/prospectingclaude/revised-<test>.txt"""

import dataclasses
import math
import statistics as st
import sys

import business
from business.analysis.forecasting import percentile
from importers import import_sf_buildings as B
from simulation import results
from simulation.agent_view import readings
from simulation.progress import Progress
from simulation.scoring import beyond, error, sign_test

DATASET = "sf-buildings"
METRIC = "days"
LIMIT = 0.10                                             # a revision differing from the estimate by more than this
LIMIT_PERMITS = 500                                      # each re-issued forecast is worked afresh


def revised(M):
    """{permit: revised cost}, for the permits the importer kept with both costs above zero, from permits.csv."""
    import polars as pl
    print("reading the revised costs", file=sys.stderr, flush=True)
    p = pl.scan_csv(B.SOURCE / "permits.csv", infer_schema_length=0).select(
        ["Permit Number", "Revised Cost"]).filter(pl.col("Permit Number").is_in(list(M["selections"]))).collect()
    out = {}
    for i, v in p.rows():
        try:
            x = float(v)
        except (TypeError, ValueError):
            continue
        if x > 0:
            out[i] = x
    return out


def estimate(M, i):
    return next(x.values.get("estimated cost") for x in M["selections"][i].instances.values() if x.node == "permit")


def groups(M):
    """{permit: "up" | "down" | "not"}: the revised cost against the estimate, LIMIT either way."""
    out = {}
    for i, x in revised(M).items():
        e = estimate(M, i)
        if e and e > 0:
            out[i] = "up" if x > e * (1 + LIMIT) else "down" if x < e * (1 - LIMIT) else "not"
    return out


def steps(M):
    """{(permit, step): days}, each step's recorded days."""
    out = {}
    for r in M["trace"]:
        if r.metric == METRIC and isinstance(r.value, (int, float)):
            out[(r.project, r.step)] = out.get((r.project, r.step), 0) + r.value
    return out


def longer(M, say):
    g, value = groups(M), steps(M)
    keys = [k for k in value if k[0] in g]
    f = readings(M, METRIC, keys, (0.5, 0.8), f"{DATASET} expected {METRIC}")
    say(f"sf-buildings {METRIC}: each step against its forecast, by the revised cost against the estimate (more than "
        f"{LIMIT:.0%} either way); median actual / forecast, over at r 0.8 (nominal 0.20)")
    for s in B.ORDER:
        cells = []
        for label in ("up", "down", "not"):
            v = [(value[k], f[k]) for k in keys if k[1] == s and g[k[0]] == label and k in f and value[k] > 0
                 and f[k][0] > 0]
            if len(v) < 20:
                cells.append(f"{label} {len(v)}, too few")
                continue
            ratio = math.exp(st.median(math.log(y / m) for y, (m, _) in v))
            over = sum(beyond(y, h) for y, (_, h) in v) / len(v)
            cells.append(f"{label} {ratio:.2f}, {over:.2f} (n {len(v)})")
        say(f"  {s}: " + " | ".join(cells))


def reissued(M, say):
    g, value = groups(M), steps(M)
    changed = sorted(i for i, x in g.items() if x != "not")
    if len(changed) > LIMIT_PERMITS:
        changed = [changed[k * len(changed) // LIMIT_PERMITS] for k in range(LIMIT_PERMITS)]
    cost = revised(M)
    rows = []
    bar = Progress(f"{DATASET} re-issued", len(changed))
    for i in changed:
        bar.step()
        S = M["selections"][i]
        again = dataclasses.replace(S, instances={
            k: dataclasses.replace(x, values={**x.values, "estimated cost": cost[i]}) if x.node == "permit" else x
            for k, x in S.instances.items()})
        M2 = {**M, "selections": {**M["selections"], i: again}}
        past = [r for r in M["trace"] if r.project != i]  # every other permit's records, leave-one-out
        memo, memo2 = {}, {}                             # this permit's alone: its past, and its revised cost
        for s in B.ORDER:
            y = value.get((i, s))
            if not y:
                continue
            a = business.step_forecast(M, i, s, METRIC, trace=past, memo=memo)
            b = business.step_forecast(M2, i, s, METRIC, trace=past, memo=memo2)
            if a and b:
                rows.append((s, y, percentile(a, 0.5), percentile(a, 0.8), percentile(b, 0.5), percentile(b, 0.8)))
    say(f"sf-buildings {METRIC}: {len(changed)} revised permits, each step forecast as filed and re-issued at the "
        "revised cost; typical error at r 0.5 (over at r 0.8); re-issued closer / further, sign test")
    for s in ["all"] + B.ORDER:
        v = [r for r in rows if s in ("all", r[0])]
        if len(v) < 20:
            continue
        cell = lambda m, h: (f"{st.median(error(r[1], r[m]) for r in v):.0%} "
                             f"({sum(beyond(r[1], r[h]) for r in v) / len(v):.2f})")
        w = sum(abs(r[1] - r[4]) < abs(r[1] - r[2]) for r in v)
        l = sum(abs(r[1] - r[4]) > abs(r[1] - r[2]) for r in v)
        say(f"  {s} (n {len(v)}): as filed {cell(2, 3)} | re-issued {cell(4, 5)}; closer {w}, further {l}, "
            f"p {sign_test(w, l):.3g}")


TESTS = {"longer": longer, "reissued": reissued}


def main(test):
    M = business.load_model(DATASET)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    TESTS[test](M, say)
    (results(DATASET) / f"revised-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
