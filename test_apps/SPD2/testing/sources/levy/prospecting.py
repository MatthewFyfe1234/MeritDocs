"""Levy's machine shop: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting levy-...)."""

import csv
import statistics as st
from dataclasses import replace
from datetime import datetime

from simulation import evaluation, results
from testing.agents import executors
from simulation.prospecting import evaluate, model, transfers
from simulation.scoring import beyond, error, sign_test

STEPS = ["machining", "machining-qc", "laser", "flat-grinding", "heat", "lapping", "round-grinding", "fix",
         "final-qc", "packing"]


def rejected():
    """Rejected parts as the metric."""
    evaluate("levy", "evaluation-rejected", "rejected")


def executors_():
    """The worker's own records against pooled (testing.agents.executors)."""
    executors.report("levy", "hours", executors.executors("levy", "hours", STEPS, 150))


def machines():
    """The same with the machine as the agent."""
    with model(trace=lambda M: [replace(r, agents=set(r.tools)) if r.tools else replace(r, agents=None)
                                for r in M["trace"]]):
        executors.report("levy", "hours", executors.executors("levy", "hours", STEPS, 150))


def machines_4_5():
    """The same part on machine 4 and machine 5 (both turning and milling, at machining), within like orders: the
       part's type and the order's quantity within a doubling (2026-12-05). Each record naming one of the two
       against its cell's median, log; per cell with both machines, the difference of their medians; pooled as the
       median over cells (machine 5 against 4, as a ratio), the cells where 5 is quicker, and the sign test."""
    import math
    import business
    M = business.load_model("levy")
    S = M["selections"]
    kind = lambda i: (next(x.values["type"] for x in S[i].instances.values() if x.node == "part"),
                      int(math.log2(max(1, next(x.values["quantity"] for x in S[i].instances.values()
                                                if x.node == "order")))))
    four, five = "machine-4-turning-milling", "machine-5-turning-milling"
    cells = {}
    for r in M["trace"]:
        if r.step == "machining" and r.metric == "hours" and r.value and r.value > 0 and r.tools \
                and len(r.tools) == 1 and set(r.tools) & {four, five} and r.project in S:
            cells.setdefault(kind(r.project), {four: [], five: []})[next(iter(r.tools))].append(math.log(r.value))
    both = {k: v for k, v in cells.items() if v[four] and v[five]}
    print(f"Machining hours, machine 5 against machine 4 within like orders (part type, quantity within a doubling): "
          f"{sum(len(v[four]) for v in cells.values())} records on 4, {sum(len(v[five]) for v in cells.values())} on 5, "
          f"{len(cells)} cells, {len(both)} with both")
    if not both:
        return
    diffs = {k: st.median(v[five]) - st.median(v[four]) for k, v in both.items()}
    quicker = sum(d < 0 for d in diffs.values())
    slower = sum(d > 0 for d in diffs.values())
    print(f"  machine 5 / machine 4, median over cells: {math.exp(st.median(diffs.values())):.2f} times; 5 quicker in "
          f"{quicker} cells, slower in {slower} (sign test p {sign_test(quicker, slower):.3f})")
    for k, d in sorted(diffs.items(), key=lambda kv: -len(both[kv[0]][four]) - len(both[kv[0]][five]))[:10]:
        print(f"    {k[0]}, quantity 2^{k[1]}: {math.exp(d):.2f} (n {len(both[k][four])} on 4, {len(both[k][five])} on 5)")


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


def shift_check():
    """The one context hit in forty (2026-12-05): the shift at the machining check, 55% against 63% with no context
       (contexts_steps), one placebo draw. Checked again on each half of the orders by date apart, with 20 placebo
       draws: each order's machining-check hours forecast leave-one-out (business.analysis.forecasting.distribution,
       the dataset's uses) from the orders sharing its shift (the step's first record's), the step's records alone
       where fewer than 20 share it, against no context and against the shifts shuffled among the step's orders.
       Typical error at r 0.5 and over at r 0.8, and how many placebo draws do as well as the shift."""
    import random
    import business
    from business.analysis.forecasting import distribution, percentile, recorded_value
    from simulation.progress import Progress, records_by_project
    M = business.load_model("levy")
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get("hours")
    step = "machining-qc"
    shift = {k: shift_of(r.time) for k, r in context_labels_first(M).items() if k[1] == step}
    own = records_by_project(M["trace"])
    orders = sorted((r.time, p) for (p, s), r in context_labels_first(M).items() if s == step)
    rng = random.Random(0)
    draws = []
    for _ in range(20):
        vals = list(shift.values())
        rng.shuffle(vals)
        draws.append(dict(zip(shift.keys(), vals)))

    def forecast(i, labels):
        value = labels.get((i, step))
        sharing = sum(1 for (p, s), v in labels.items() if v == value and p != i)
        ctx = (lambda r, value=value: labels.get((r.project, r.step)) == value) if sharing >= 20 else None
        return distribution(step, "hours", i, M["trace"], S, mu, T, context=ctx, uses=uses)

    half = len(orders) // 2
    print(f"The shift at the machining check, each half of the orders apart ({len(orders)} orders; shifts "
          f"{dict((v, list(shift.values()).count(v)) for v in set(shift.values()))}): typical error at r 0.5 (over at "
          f"r 0.8); placebos as good as the shift")
    for name, part in (("first half", orders[:half]), ("second half", orders[half:])):
        rows = {"none": [], "shift": [], **{d: [] for d in range(len(draws))}}
        bar = Progress(name, len(part))
        for _, i in part:
            bar.step()
            a = recorded_value(own.get(i, []), step, i, "hours")
            if not a:
                continue
            fs = {"none": distribution(step, "hours", i, M["trace"], S, mu, T, uses=uses), "shift": forecast(i, shift)}
            fs.update({d: forecast(i, labels) for d, labels in enumerate(draws)})
            if any(f is None for f in fs.values()):
                continue
            for k, f in fs.items():
                rows[k].append((a, percentile(f, 0.5), percentile(f, 0.8)))
        score = lambda rs: (st.median(error(a, m) for a, m, _ in rs), st.mean(beyond(a, h) for a, _, h in rs))
        none, sh = score(rows["none"]), score(rows["shift"])
        plac = [score(rows[d])[0] for d in range(len(draws))]
        print(f"  {name} (n {len(rows['shift'])}): none {none[0]:.0%} ({none[1]:.2f}) | the shift {sh[0]:.0%} "
              f"({sh[1]:.2f}) | placebos {min(plac):.0%}-{max(plac):.0%}, as good as the shift in "
              f"{sum(p <= sh[0] for p in plac)} of {len(plac)}")


def context_labels_first(M):
    from simulation.contexting import first_records
    return first_records(M, "hours")


def contexts_steps():
    """Each context scored at the step it applies to, forecast once the step is ready, as the other sources' contexts
       are (2026-12-05): the worker, the machine, the shift, the weekday and the load, each with the fallback to
       everyone's records below 20 past orders sharing the value (simulation.contexting.explore), and beside each a
       placebo, its values shuffled among the step's orders. Per step, each one's typical error and share over at
       r 0.8 against no context, on steps with 30 or more orders; a hit 2 points or more below no context."""
    import json
    import business
    from simulation import results
    from simulation.contexting import BUILDERS, explore
    from testing.forecasting.material_context import shuffled
    M = business.load_model("levy")
    built = {**context_labels(M), "load": BUILDERS["load"](M, "hours", "hours")}
    labels = {}
    for name, values in built.items():
        labels[f"step-{name}"] = values
        labels[f"step-{name}-placebo"] = shuffled(values)
    evaluate("levy", "evaluation-hours-step-none", "hours", None, contexts=False)
    explore("levy", "hours", "hours", None, "evaluation-hours-step-none.json", [], labels=labels)
    d = results("levy")
    none = json.loads((d / "evaluation-hours-step-none.json").read_text(encoding="utf-8"))["steps"]
    print("\nEach context at the step, forecast once ready: typical error (over at r 0.8) against no context; "
          "steps with 30+ orders; a hit 2 points or more better")
    for name in built:
        cells, hits = [], {"": 0, "-placebo": 0}
        for tag in ("", "-placebo"):
            steps = json.loads((d / f"evaluation-hours-step-{name}{tag}.json").read_text(encoding="utf-8"))["steps"]
            for s, v in sorted(steps.items()):
                m, b = v["typical"].get("model"), none.get(s, {}).get("typical", {}).get("model")
                if m is None or b is None or v["n"] < 30 or none[s]["n"] < 30:
                    continue
                hits[tag] += m <= b - 0.02
                if not tag:
                    p = json.loads((d / f"evaluation-hours-step-{name}-placebo.json").read_text(
                        encoding="utf-8"))["steps"].get(s, {}).get("typical", {}).get("model")
                    cells.append(f"{s} {m:.0%} ({v['summary']['0.8']['model']:.2f}) against {b:.0%}"
                                 + (f", placebo {p:.0%}" if p is not None else ""))
        print(f"  {name}: hits {hits['']}, placebo hits {hits['-placebo']}; " + " | ".join(cells))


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
    """Workers on a step (testing.agents.teams)."""
    from testing.agents.teams import main
    main("levy", "hours", "hours", size=("order", "quantity"))


def contexts():
    """Load, the worker's day and time elapsed as contexts (simulation.contexting), before the re-specification."""
    from simulation.contexting import explore
    explore("levy", "hours", "hours", None, "evaluation-hours-none.json", ["load", "agentday", "elapsed"])
