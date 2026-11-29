"""Levy's machine shop: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting levy-...)."""

import csv
import statistics as st
from dataclasses import replace
from datetime import datetime

from simulation import evaluation, executors, results
from simulation.prospecting import evaluate, model, transfers
from simulation.scoring import beyond, error, sign_test

STEPS = ["machining", "machining-qc", "laser", "flat-grinding", "heat", "lapping", "round-grinding", "fix",
         "final-qc", "packing"]


def rejected():
    """Rejected parts as the metric."""
    evaluate("levy", "evaluation-rejected", "rejected")


def executors_():
    """The worker's own records against pooled (simulation.executors)."""
    executors.report("levy", "hours", executors.executors("levy", "hours", STEPS, 150))


def machines():
    """The same with the machine as the agent."""
    with model(trace=lambda M: [replace(r, agents=set(r.tools)) if r.tools else replace(r, agents=None)
                                for r in M["trace"]]):
        executors.report("levy", "hours", executors.executors("levy", "hours", STEPS, 150))


def setup():
    """Per order and step, the setup (S) and production (D) reports' hours, each fitted on the order's quantity:
       a setup that does not grow with quantity is a fixed cost the model's intercept takes."""
    from importers import import_levy as L
    hours = {}
    with open(L.SOURCE, encoding="latin-1") as f:
        for r in csv.DictReader(f):
            activity = r["Activity"].split(" - ")[0].strip() if " - " in r["Activity"] else r["Activity"].strip()
            step = L.STEP_OF.get(activity) or L.STEP_OF.get(r["Activity"].split(" - ")[0])
            a, b = L.at(r["Start Timestamp"]), L.at(r["Complete Timestamp"])
            if step is None or b < a:
                continue
            h = (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600
            key = (r["Case ID"], step, int(r["Work Order  Qty"]))
            kind = r["Report Type"].strip() or "?"
            hours.setdefault(key, {}).setdefault(kind, 0)
            hours[key][kind] += h
    print("Report hours by type, all steps:", {k: round(sum(v.get(k, 0) for v in hours.values()))
                                               for k in sorted({k for v in hours.values() for k in v})})
    print("Per step: orders with setup; setup and production hours, median; each fitted on quantity (slope per "
          "100 parts, R2)")
    for s in STEPS:
        rows = [(q, v) for (o, step, q), v in hours.items() if step == s]
        line = f"  {s} ({len(rows)} orders, {sum('S' in v for _, v in rows)} with setup):"
        for kind in ("S", "D"):
            pts = [(q, v[kind]) for q, v in rows if kind in v]
            if len(pts) < 5:
                line += f" {kind} too few;"
                continue
            xs, ys = [q for q, _ in pts], [y for _, y in pts]
            mx, my = st.mean(xs), st.mean(ys)
            sxx = sum((x - mx) ** 2 for x in xs)
            b = sum((x - mx) * (y - my) for x, y in pts) / sxx if sxx else 0
            ss = sum((y - my) ** 2 for y in ys)
            r2 = 1 - sum((y - my - b * (x - mx)) ** 2 for x, y in pts) / ss if ss else 0
            line += f" {kind} median {st.median(ys):.1f} h, {100 * b:.2f} h per 100, R2 {r2:.2f};"
        print(line)


def shift_of(time):
    h = datetime.fromisoformat(time).hour
    return "morning" if 6 <= h < 14 else "afternoon" if 14 <= h < 22 else "night"


def merged():
    """A worker's overlapping reports on the same order and step merged, their hours the time covered rather than the
       sum: a report nested in another, or repeated, counts its time twice (about 220 such overlaps in the source);
       overlaps across orders are kept, a machine or station holding two orders, or a worker minding two machines,
       each order's time real. Then the evaluation on the merged hours, against the reports as they are."""
    from datetime import timedelta as td
    import business
    from simulation.prospecting import common
    M = business.load_model("levy")
    groups, kept = {}, []
    for r in M["trace"]:
        if r.metric == "hours" and r.agents and r.time:
            groups.setdefault((r.project, r.step, min(r.agents)), []).append(r)
        else:
            kept.append(r)
    before = after = 0.0
    for (p, s, w), rs in groups.items():
        spans = sorted((datetime.fromisoformat(r.time[:19]), datetime.fromisoformat(r.time[:19]) + td(hours=r.value))
                       for r in rs)
        covered, end = 0.0, None
        for a, b in spans:
            if end is None or a >= end:
                covered += (b - a).total_seconds() / 3600
                end = b
            elif b > end:
                covered += (b - end).total_seconds() / 3600
                end = b
        before += sum(r.value for r in rs)
        after += covered
        first = min(rs, key=lambda r: r.time)
        kept.append(replace(first, value=round(covered, 3)))
    print(f"hours as reported {before:.0f}, merged within an order, step and worker {after:.0f} "
          f"({100 * (before - after) / before:.1f}% double-counted)")
    with model(trace=kept):
        evaluate("levy", "evaluation-hours-merged", "hours")
    common("levy", {"as reported": "evaluation-hours-none.json", "merged": "evaluation-hours-merged.json"})


def pooling():
    """Whether the gain of forecasting during progress is the decomposition: each step still to do forecast from the orders on the same
       route only (a categorical descriptor, the order's operations, separating the points, so no order on another
       route informs a step), against the model as it is, each step pooled over every order that ran it. Both during the
       order's progress (simulation.unfolding): typical error, share over at r 0.8, and the orders where each is closer."""
    import copy
    import statistics as st
    import business
    from business.analysis.forecasting import percentile
    from business.structure.specification import Descriptor
    from simulation import unfolding
    M = business.load_model("levy")
    T = copy.deepcopy(M["T"])
    T.nodes["order"].descriptors.append(Descriptor("route", "categorical"))
    selections = copy.deepcopy(M["selections"])
    routes = {}
    for i, sel in selections.items():
        steps = sorted(x.node for x in sel.instances.values() if x.node != "order")
        for x in sel.instances.values():
            if x.node == "order":
                x.values["route"] = routes.setdefault(i, "+".join(steps))
    print(f"{len(set(routes.values()))} routes; orders on a route shared with 4 or more others: "
          f"{sum(list(routes.values()).count(r) >= 5 for r in routes.values())} of {len(routes)}")
    pooled = unfolding.unfolding("levy", "hours")
    with model(T=T, selections=selections):
        same = unfolding.unfolding("levy", "hours")
    at = lambda rows: {(k, i): (a, f["model"]) for k, a, f, i, *_ in rows if f.get("model")}
    P, R = at(pooled), at(same)
    print("\nOperations done: pooled across routes | same route only, typical error (over at r 0.8) | closer, pooled / same")
    for k in sorted({k for k, _ in P}):
        keys = [key for key in P if key[0] == k and key in R]
        if len(keys) < 10:
            continue
        cell = lambda S: (st.median(error(S[x][0], percentile(S[x][1], 0.5)) for x in keys),   # 0 or less a miss
                          sum(beyond(S[x][0], percentile(S[x][1], 0.8)) for x in keys) / len(keys))
        (ep, op), (er, orr) = cell(P), cell(R)
        wins = sum(abs(P[x][0] - percentile(P[x][1], 0.5)) < abs(R[x][0] - percentile(R[x][1], 0.5)) for x in keys)
        losses = sum(abs(P[x][0] - percentile(P[x][1], 0.5)) > abs(R[x][0] - percentile(R[x][1], 0.5)) for x in keys)
        print(f"  {k} (n {len(keys)}): {ep:.0%} ({op:.2f}) | {er:.0%} ({orr:.2f}) | {wins} / {losses}, "
              f"sign test p {sign_test(wins, losses):.3g}")
    print(f"  orders the same-route model could not forecast at all: {len({i for _, i in P} - {i for _, i in R})}")


def context_labels(M):
    """The worker and the machine at each step (its first report's), the shift and the weekday it began in."""
    from simulation.contexting import first_records, labels
    return {"worker": labels(M, "hours", "agent"), "machine": labels(M, "hours", "tool"),
            "shift": {k: shift_of(r.time) for k, r in first_records(M, "hours").items()},
            "weekday": labels(M, "hours", "weekday")}


def contexts_whole():
    """Each context of a step against the baseline without context, for the whole order, on the scored orders, each
       with the fallback to everyone's records where fewer than 20 past orders share the value
       (simulation.contexting)."""
    from simulation.contexting import explore
    import business
    labels = context_labels(business.load_model("levy"))
    evaluate("levy", "evaluation-hours-none", "hours", None, contexts=False)
    explore("levy", "hours", "hours", None, "evaluation-hours-none.json", [], labels=labels)


def forward():
    """Forward in time beside leave-one-out: the orders begun in each month forecast from the records dated before it
       (folds of one month), February from January and March from both, against the leave-one-out run, to show how
       generous leave-one-out is with one quarter of data."""
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    for label, given in (("leave-one-out", None), ("forward by month", {"folds": {"kind": "time", "months": 1}})):
        e = evaluation.evaluation("levy", metric="hours", given=given)
        o = e["summary"].get(0.8, {})
        say(f"{label}: {sum(p['model'].get(0.5) is not None for p in e['projects'])} of {len(e['projects'])} "
            f"forecast, model {e['typical'].get('model'):.0%} (over at r 0.8 {o.get('model', 0):.2f}), baseline "
            f"{e['typical'].get('baseline') or 0:.0%} ({o.get('baseline') or 0:.2f})")
        for f in e["folds"]:
            say(f"  {f['name']}: {f['n']} orders, model {f['typical'].get('model') or 0:.0%}, baseline "
                f"{f['typical'].get('baseline') or 0:.0%}")
    (results("levy") / "levy-forward.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def transfer():
    """Parts with few orders, forecast from the other parts."""
    transfers("levy", "part.type", "hours", ["Ballnut", "Cable Head", "Spur Gear"], (2, 5, 10), 10)


def teams():
    """Workers on a step (simulation.teams)."""
    from simulation.teams import main
    main("levy", "hours", "hours", size=("order", "quantity"))


def contexts():
    """Load, the worker's day and time elapsed as contexts (simulation.contexting), before the re-specification."""
    from simulation.contexting import explore
    explore("levy", "hours", "hours", None, "evaluation-hours-none.json", ["load", "agentday", "elapsed"])
