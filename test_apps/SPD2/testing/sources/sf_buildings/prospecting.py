"""The building permits: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting sf-...)."""

import json
import statistics as st
import sys
from collections import defaultdict

import business
from business.implementation.contexts import CONTEXTS
from simulation import evaluation, results
from testing.forecasting import placebo
from simulation.prospecting import coarser, common, evaluate, fallback, model, pct, two
from simulation.scoring import beyond, error

STEPS = ["review", "foundation", "frame", "close", "final"]
LEAST = 30                                               # permits a group needs to be shown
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


def first_inspector(M):
    """{(permit, stage): inspector}: who made each stage's first inspection, pass or fail, from the importer's
       extract (importers.import_sf_buildings), known once the inspection is booked."""
    from importers import import_sf_buildings as B
    out, kept = {}, set(M["selections"])
    for p, found in B.extract()["inspections"].items():
        if p not in kept:
            continue
        for when, what, _, who in sorted(i for i in found if i[0]):
            s = B.STAGE_OF.get(what)
            if s is not None and who and (p, s) not in out:
                out[(p, s)] = who
    return out


def inspector():
    """The failed inspection as quality, the inspector held (2026-12-30, data/sf-buildings/testing-ideas.md, The failed
       inspection as quality). The failed inspections before a stage passed are a metric of their own (failed), never
       forecast yet; inspectors fail from 1.4% to 29.2% of what they see, so the inspector, the control's agent, is
       read as a context on it: the stage's first inspector, with the fallback, against the run without, on the
       permits both forecast. The run without is made here, so nothing else need run first."""
    from simulation.contexting import explore
    M = business.load_model("sf-buildings")
    evaluate("sf-buildings", "evaluation-failed-inspector-none", "failed", 300, contexts=False)
    explore("sf-buildings", "failed", "inspections", 300, "evaluation-failed-inspector-none.json", [],
            labels={"inspector": first_inspector(M)})


RATE_LEAST, RATE_BANDS = 20, (0.05, 0.10, 0.20)          # inspections before; the fail rate's band edges


def inspector_rates(M):
    """{(permit, stage): band}: the stage's first inspector's fail rate over the inspections they made before it (all
       permits, by date), banded at RATE_BANDS; "?" (everyone's records) with under RATE_LEAST before."""
    from importers import import_sf_buildings as B
    first = first_inspector(M)
    seen = []                                            # (date, inspector, failed) over every permit
    began = {}                                           # (permit, stage): the first inspection's date
    for p, found in B.extract()["inspections"].items():
        for when, what, result, who in found:
            if when and who:
                seen.append((when[:10], who, result == "FAILED"))
                s = B.STAGE_OF.get(what)
                if (p, s) in first:
                    began[(p, s)] = min(began.get((p, s), when[:10]), when[:10])
    seen.sort()
    asked = sorted((d, k) for k, d in began.items())
    tally, out, j = {}, {}, 0
    for d, k in asked:                                   # each stage's inspector's record before its first date
        while j < len(seen) and seen[j][0] < d:
            _, who, failed = seen[j]
            t = tally.setdefault(who, [0, 0])
            t[0], t[1] = t[0] + failed, t[1] + 1
            j += 1
        failed, n = tally.get(first[k], (0, 0))
        out[k] = "?" if n < RATE_LEAST else f"rate band {sum(failed / n >= e for e in RATE_BANDS)}"
    return out


def inspector_rate():
    """The inspector as one number (2026-12-30, a review: the inspector named hurt, +0.026 pinball, as inspectors are
       many with few records each): the stage's first inspector's fail rate before it, banded (inspector_rates), as
       a context with the fallback, against the run without that inspector() makes (read it first)."""
    from simulation.contexting import explore
    M = business.load_model("sf-buildings")
    explore("sf-buildings", "failed", "inspections", 300, "evaluation-failed-inspector-none.json", [],
            labels={"inspector-rate": inspector_rates(M)})


def failed_before():
    """A control event as context (2026-12-30, data/sf-buildings/testing-ideas.md, From EVIDENCE.md: A control event
       as context). EVIDENCE.md finds a project's own record tells next to nothing of its later steps, read as its
       running ratio to the forecast; a discrete event may. Each stage labelled by the permit's failed inspections
       dated before the stage began (preparation.step_times), at any stage: none, one, two or more; known when it
       begins. Days, with the fallback (simulation.contexting explore), against a run without context made
       alongside: also a stage's days given the inspections failed so far, a metric depending on another set
       during execution."""
    from simulation.contexting import explore
    M = business.load_model("sf-buildings")
    label = failed_labels(M)
    evaluate("sf-buildings", "evaluation-days-failed-before-none", "days", 300, contexts=False)
    explore("sf-buildings", "days", "days", 300, "evaluation-days-failed-before-none.json", [],
            labels={"failed-before": label})


def failed_labels(M, metric=None):
    """{(permit, stage): its failed inspections before it began, none, one, two or more}; also a builder for
       testing.forecasting.mixed_contexts (2026-12-30)."""
    import preparation
    from importers import import_sf_buildings as B
    times = preparation.step_times(M)
    fails = {p: sorted(when for when, _, result, _ in found if when and result == "FAILED")
             for p, found in B.extract()["inspections"].items() if p in M["selections"]}
    label = {}
    for (p, s), (a, _) in times.items():
        if p in fails:
            n = sum(1 for when in fails[p] if when < a.date().isoformat())
            label[(p, s)] = "none failed before" if n == 0 else "one failed before" if n == 1 else "two or more before"
    print("sf-buildings: " + ", ".join(f"{k} {sum(v == k for v in label.values())}"
                                       for k in ("none failed before", "one failed before", "two or more before")),
          flush=True)
    return label


def trace_overrun():
    """Tracing an outcome (2026-12-30, data/sf-buildings/testing-ideas.md, From EVIDENCE.md): which stage's failed
       inspections account for the final overrun? Each permit with every stage timed, its total days against the
       model's forecast of the total (simulation.agent_view expected_totals, leave-one-out, the stages' samples
       summed), the log ratio its overrun; its failed inspections placed in the stage whose span holds their date
       (preparation.step_times). By stage: the median overrun of permits with one or more failures there against
       none; then the overrun regressed on every stage's failures together (least squares, numpy), each stage's
       coefficient the overrun a failure there adds with the others held."""
    import math
    import numpy as np
    import preparation
    from importers import import_sf_buildings as B
    from simulation.agent_view import expected_totals
    M = business.load_model("sf-buildings")
    times = preparation.step_times(M)
    total = defaultdict(float)
    for r in M["trace"]:
        if r.metric == "days" and r.step in STEPS and isinstance(r.value, (int, float)):
            total[r.project] += r.value
    whole = [p for p in total if all((p, s) in times for s in STEPS) and total[p] > 0]
    f = expected_totals(M, "days", whole, STEPS, "sf-buildings total days")
    fails = B.extract()["inspections"]
    rows = []                                            # (overrun, [failures by stage])
    for p in whole:
        if not f.get(p):
            continue
        n = [0] * len(STEPS)
        for when, _, result, _ in fails.get(p, ()):
            if result == "FAILED" and when:
                k = next((j for j, s in enumerate(STEPS)
                          if times[(p, s)][0].date().isoformat() <= when[:10] <= times[(p, s)][1].date().isoformat()),
                         None)
                if k is not None:
                    n[k] += 1
        rows.append((math.log(total[p] / f[p]), n))
    print(f"sf-buildings: {len(rows)} permits with every stage and a forecast total; overrun (actual over forecast) "
          f"with failures in the stage | without", flush=True)
    for k, s in enumerate(STEPS):
        a = [o for o, n in rows if n[k]]
        b = [o for o, n in rows if not n[k]]
        if len(a) >= LEAST:
            print(f"  {s}: {math.exp(st.median(a)):.2f} ({len(a)}) | {math.exp(st.median(b)):.2f} ({len(b)})",
                  flush=True)
    X = np.array([[1.0] + n for _, n in rows])
    y = np.array([o for o, _ in rows])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    print("  together, each failure's added overrun (times): " + ", ".join(
        f"{s} {math.exp(c):.2f}" for s, c in zip(STEPS, coef[1:])), flush=True)


def repeat_applicant():
    """The applicant's record of permits as context (2026-12-30, data/sf-buildings/testing-ideas.md, From EVIDENCE.md:
       repeat owners). The source names no owner; the applicant (contacts.csv, Is Applicant Y) is whoever files for
       the owner, often a firm that files many. Each applicant by its firm's name, else its person's; its permits filed
       before this one's filing (permits.csv Filed Date, over every permit): first, 1 to 9 before, 10 or more. Every
       stage labelled, known at filing. Days, with the fallback (simulation.contexting explore), against a run
       without context made alongside."""
    import bisect
    import polars as pl
    from importers import import_sf_buildings as B
    from simulation.contexting import explore
    M = business.load_model("sf-buildings")
    print("reading contacts.csv and permits.csv", file=sys.stderr, flush=True)
    firm = pl.col("Firm Name").fill_null("").str.strip_chars().str.to_lowercase()
    person = pl.concat_str([pl.col("First Name").fill_null(""), pl.col("Last Name").fill_null("")],
                           separator=" ").str.strip_chars().str.to_lowercase()
    c = pl.scan_csv(B.SOURCE / "contacts.csv", infer_schema_length=0).filter(pl.col("Is Applicant") == "Y").select(
        pl.col("Permit Number"), pl.when(firm != "").then(firm).otherwise(person).alias("who")).filter(
        pl.col("who") != "").collect()
    filed = dict(pl.scan_csv(B.SOURCE / "permits.csv", infer_schema_length=0).select(
        pl.col("Permit Number"), pl.col("Filed Date").str.slice(0, 10).str.to_date("%Y/%m/%d", strict=False))
        .drop_nulls().collect().rows())
    whose = defaultdict(set)                             # permit: applicants
    dates = defaultdict(list)                            # applicant: [filed]
    for p, who in c.rows():
        if p in filed and who not in whose[p]:
            whose[p].add(who)
            dates[who].append(filed[p])
    for d in dates.values():
        d.sort()
    label = {}
    for p in M["selections"]:
        if p in filed and whose.get(p):
            n = max(bisect.bisect_left(dates[w], filed[p]) for w in whose[p])
            g = "first" if n == 0 else "1 to 9 before" if n < 10 else "10 or more before"
            for s in STEPS:
                label[(p, s)] = g
    print("sf-buildings: permits by applicant record: " + ", ".join(
        f"{k} {sum(v == k for (_, s), v in label.items() if s == STEPS[0])}"
        for k in ("first", "1 to 9 before", "10 or more before")), flush=True)
    evaluate("sf-buildings", "evaluation-days-repeat-applicant-none", "days", 300, contexts=False)
    explore("sf-buildings", "days", "days", 300, "evaluation-days-repeat-applicant-none.json", [],
            labels={"repeat-applicant": label})


def priority():
    """A term bought (2026-12-30, data/sf-buildings/testing-ideas.md, A term bought): priority review, premium (a fee
       for faster review), the state's ADU period or unit legalisation, as a context on plan review, with the fallback,
       against the saved run without context. Whether the term bought or granted shows in review's days beyond what
       the model forecasts from the permit."""
    import polars as pl
    from importers import import_sf_buildings as B
    from simulation.contexting import explore
    M = business.load_model("sf-buildings")
    p = pl.scan_csv(B.SOURCE / "permits.csv", infer_schema_length=0).select(
        ["Permit Number", "primary_priority"]).filter(pl.col("Permit Number").is_in(list(M["selections"]))).collect()
    explore("sf-buildings", "days", "days", 300, "evaluation-days-nocontext.json", [],
            labels={"priority": {(i, "review"): v or "none" for i, v in p.rows()}})


def team():
    """Several jobs per project (2026-12-30, data/sf-buildings/testing-ideas.md, Several jobs per project): the
       permit's architect and its expediter, the review step's agents beside the contractor who holds construction,
       each as a context on plan review (named by licence, else firm; "none" where the permit names none), with the
       fallback, against the saved run without context. SNN.md found contractors differ at review, which the city
       does: whether the drawings' author, or the agent who walks them through, explains it."""
    from importers import import_sf_buildings as B
    from simulation.contexting import explore
    M = business.load_model("sf-buildings")
    kept, roles = set(M["selections"]), {"architect": "architect", "expediter": "pmt consultant/expediter"}
    named = {k: {} for k in roles}
    for r in B.read("contacts", lambda r: r["Permit Number"] in kept and r["Role"].lower() in roles.values()):
        k = next(k for k, v in roles.items() if v == r["Role"].lower())
        named[k].setdefault(r["Permit Number"], (r["License1"] or r["Firm Name"] or "").strip() or None)
    explore("sf-buildings", "days", "days", 300, "evaluation-days-nocontext.json", [],
            labels={k: {(i, "review"): v.get(i) or "none" for i in kept} for k, v in named.items()})
