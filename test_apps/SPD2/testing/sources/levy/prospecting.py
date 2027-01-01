"""Levy's machine shop: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting levy-...)."""

import csv
import statistics as st
from dataclasses import replace
from datetime import datetime, timedelta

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


def lots():
    """Products in lots (2026-12-30, data/levy/testing-ideas.md, Products on the arcs): the master lets a step start
       once its last input arrives; here an order passes between operations in lots, the next step often starting on
       the first. Each order that reached packing, its steps in the route's order (importers.import_levy.ROUTE), each
       step's span its earliest report's start to its latest report's end (preparation.step_times).

          pairs   per consecutive pair of an order's steps, the share where the next began before the previous
                  ended, and where it did, how far into the previous step's span (0 its start, 1 its end), median
          span    the order's span, its first start to its last end, against its span by order: each step begun no
                  sooner than the one before it ended, keeping its own span and any wait before it, as the master's
                  elapsed time reads; the ratio's median and quartiles, by the order's quantity in halves, lots
                  saving more on the larger"""
    import sys
    import business
    import preparation
    from importers import import_levy as L
    M = business.load_model("levy")
    times, S = preparation.step_times(M), M["selections"]
    print("levy: reading each order's steps", file=sys.stderr, flush=True)
    qty = {i: next(x.values["quantity"] for x in S[i].instances.values() if x.node == "order") for i in S}
    pairs, rows = {}, []
    for i in S:
        steps = [s for s in L.ROUTE if (i, s) in times]
        if "packing" not in steps or len(steps) < 2:
            continue
        by_order = (times[(i, steps[0])][1] - times[(i, steps[0])][0]).total_seconds()
        for u, v in zip(steps, steps[1:]):
            (a, b), (c, d) = times[(i, u)], times[(i, v)]
            span_u = (b - a).total_seconds()
            pairs.setdefault((u, v), []).append(None if c >= b else
                                                 max(0.0, (c - a).total_seconds()) / span_u if span_u else 0.0)
            by_order += max(0.0, (c - b).total_seconds()) + (d - c).total_seconds()
        actual = (max(times[(i, s)][1] for s in steps) - min(times[(i, s)][0] for s in steps)).total_seconds()
        if by_order > 0:
            rows.append((qty[i], actual / by_order))
    print(f"levy: {len(rows)} orders reaching packing; consecutive steps, the next begun before the previous ended "
          f"(share), and how far into the previous step's span (median, 0 its start, 1 its end)")
    for (u, v), xs in sorted(pairs.items(), key=lambda kv: -len(kv[1])):
        early = [x for x in xs if x is not None]
        if len(xs) >= 10:
            print(f"  {u} to {v} ({len(xs)}): {len(early) / len(xs):.0%}"
                  + (f", {st.median(early):.2f} into it" if early else ""))
    cut = st.median(q for q, _ in rows)

    def quartiles(v):
        v = sorted(v)
        return f"median {st.median(v):.2f} (quartiles {v[len(v) // 4]:.2f} to {v[3 * len(v) // 4]:.2f}; n {len(v)})"
    print("The order's span against its span by order (each step after the one before it ended):")
    for label, part in (("all", rows), (f"quantity up to {cut:g}", [r for r in rows if r[0] <= cut]),
                        (f"quantity above {cut:g}", [r for r in rows if r[0] > cut])):
        if len(part) >= 10:
            print(f"  {label}: {quartiles([x for _, x in part])}")


def lots_rule():
    """Lots as a rule (2026-12-30, after lots: an order's span 0.85 of its span by order, 0.65 on large orders).
       Whether starting each step on a share of the one before it rebuilds the order's span better than finish to
       start. The dataset records worked hours only, so the steps' own spans are taken as recorded (preparation.
       step_times) and only the rule joining them is tested; each order's offsets are learned from the other orders
       alone, by consecutive pair of steps and by the order's quantity half (the pair alone below FEW orders):

          master   each step begins when the one before it ends, no wait
          order    each step begins when the one before it ends, plus the pair's median wait (0 or more)
          lots     each step begins its pair's median share into the one before it (its start offset over the
                   previous step's span; above 1 where it waited)

       The order's span rebuilt from its first start to its last end; per rule, the typical error against the
       recorded span, the median ratio, and lots against order, closer or further (sign test)."""
    import sys
    import math
    import business
    import preparation
    from importers import import_levy as L
    FEW = 5
    M = business.load_model("levy")
    times, S = preparation.step_times(M), M["selections"]
    print("levy: reading each order's steps", file=sys.stderr, flush=True)
    qty = {i: next(x.values["quantity"] for x in S[i].instances.values() if x.node == "order") for i in S}
    orders = {}
    for i in S:
        steps = [s for s in L.ROUTE if (i, s) in times]
        if "packing" in steps and len(steps) >= 2:
            orders[i] = steps
    cut = st.median(qty[i] for i in orders)
    half = {i: qty[i] > cut for i in orders}
    # (2026-12-30, after the first run: lots 53% against order 49%) the share learned by the part's type, the
    # product's own way of overlapping, before the quantity half and the pair alone
    kind = {i: next((x.values.get("type") for x in S[i].instances.values() if x.node == "part"), None) for i in orders}
    obs = {}                                   # (pair, order): (wait after the previous ended, share into it)
    for i, steps in orders.items():
        for u, v in zip(steps, steps[1:]):
            (a, b), (c, _) = times[(i, u)], times[(i, v)]
            span = (b - a).total_seconds()
            obs[((u, v), i)] = (max(0.0, (c - b).total_seconds()), (c - a).total_seconds() / span if span > 0 else None)

    def learned(pair, i, k, by_type=False):
        own = [x[k] for (p, j), x in obs.items() if p == pair and j != i and x[k] is not None]
        same = [x[k] for (p, j), x in obs.items() if p == pair and j != i and half[j] == half[i] and x[k] is not None]
        typed = [x[k] for (p, j), x in obs.items() if p == pair and j != i and kind[j] == kind[i] and x[k] is not None]
        use = typed if by_type and len(typed) >= FEW else same if len(same) >= FEW else own
        return st.median(use) if use else None

    rows = []
    for n, (i, steps) in enumerate(orders.items()):
        if n % 50 == 0:
            print(f"levy: order {n} of {len(orders)}", file=sys.stderr, flush=True)
        span = {s: (times[(i, s)][1] - times[(i, s)][0]).total_seconds() for s in steps}
        actual = (max(times[(i, s)][1] for s in steps) - min(times[(i, s)][0] for s in steps)).total_seconds()
        if actual <= 0:
            continue
        built = {}
        for rule in ("master", "order", "lots", "lots by type"):
            start, end = 0.0, span[steps[0]]
            for u, v in zip(steps, steps[1:]):
                if rule == "master":
                    nxt = start + span[u]
                elif rule == "order":
                    nxt = start + span[u] + (learned((u, v), i, 0) or 0.0)
                else:
                    f = learned((u, v), i, 1, rule == "lots by type")
                    nxt = start + span[u] * (1.0 if f is None else f)
                start = nxt
                end = max(end, start + span[v])
            built[rule] = end
        if all(x > 0 for x in built.values()):
            rows.append((half[i], actual, built))
    print(f"levy: {len(rows)} orders reaching packing, each span rebuilt from its steps' recorded spans; typical "
          f"error, median rebuilt / recorded; lots against order, closer / further")
    for label, part in (("all", rows), (f"quantity up to {cut:g}", [r for r in rows if not r[0]]),
                        (f"quantity above {cut:g}", [r for r in rows if r[0]])):
        if len(part) < 10:
            continue
        cells = [f"{rule} {st.median(error(y, b[rule]) for _, y, b in part):.0%} "
                 f"({math.exp(st.median(math.log(b[rule] / y) for _, y, b in part)):.2f})"
                 for rule in ("master", "order", "lots", "lots by type")]
        w = sum(abs(b["lots"] - y) < abs(b["order"] - y) for _, y, b in part)
        l = sum(abs(b["lots"] - y) > abs(b["order"] - y) for _, y, b in part)
        w2 = sum(abs(b["lots by type"] - y) < abs(b["order"] - y) for _, y, b in part)
        l2 = sum(abs(b["lots by type"] - y) > abs(b["order"] - y) for _, y, b in part)
        print(f"  {label} (n {len(part)}): {'; '.join(cells)}; lots closer {w}, further {l}, p {sign_test(w, l):.3g}; "
              f"lots by type closer {w2}, further {l2}, p {sign_test(w2, l2):.3g}")


def round_grinding():
    """One step on several tools (2026-12-30, data/levy/testing-ideas.md, One step on several tools): round grinding
       on machines 3, 2, 27 (its reports named manual, and its grinding rework), 12 and a few others. A tool providing
       the step's function, read as machine 4 against 5 for turning (machines_4_5): each record naming one machine
       against the median of its cell's other records, the cell like orders (the part's type, the quantity within a
       doubling), the machine's own left out so they do not pull the difference towards zero; per machine with 30 or more records, the median over its cells of
       its own median less the cell's, as a ratio, the cells where it is quicker and slower, and the sign test."""
    import math
    import business
    M = business.load_model("levy")
    S = M["selections"]
    kind = lambda i: (next(x.values["type"] for x in S[i].instances.values() if x.node == "part"),
                      int(math.log2(max(1, next(x.values["quantity"] for x in S[i].instances.values()
                                                if x.node == "order")))))
    cells, mine = {}, {}                                 # cell -> [(machine or None, log hours)]
    for r in M["trace"]:
        if r.step == "round-grinding" and r.metric == "hours" and r.value and r.value > 0 and r.project in S:
            y = math.log(r.value)
            tool = next(iter(r.tools)) if r.tools and len(r.tools) == 1 else None
            cells.setdefault(kind(r.project), []).append((tool, y))
            if tool is not None:
                mine.setdefault(tool, {}).setdefault(kind(r.project), []).append(y)
    print(f"Round grinding hours by machine within like orders (part type, quantity within a doubling), each machine "
          f"against the cell's other records: {sum(len(v) for v in cells.values())} records in {len(cells)} cells")
    for tool, by in sorted(mine.items(), key=lambda kv: -sum(len(v) for v in kv[1].values())):
        n = sum(len(v) for v in by.values())
        rest = {k: [y for t, y in cells[k] if t != tool] for k in by}     # the machine's own records left out
        diffs = [st.median(v) - st.median(rest[k]) for k, v in by.items() if rest[k]]
        if n < 30 or len(diffs) < 3:
            print(f"  {tool}: {n} records, {len(diffs)} cells shared with others, too few")
            continue
        q, s = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        print(f"  {tool}: {n} records, {len(diffs)} cells shared: {math.exp(st.median(diffs)):.2f} times the cell's "
              f"median, quicker in {q}, slower in {s} (sign test p {sign_test(q, s):.3f})")


def breakdowns():
    """The tool's state (2026-12-30, data/levy/testing-ideas.md, The tool's state): 53 breakdown reports (Report Type
       B) on 37 orders, their hours among the step's. Whether a breakdown marks the step and those after it as running
       over the model's forecast (simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8, every order's
       step). Per order and step from the source's reports: the hours of its breakdowns. Against the forecast, the
       median ratio and the share over r 0.8 (nominal 0.20), for the steps with a breakdown as recorded and less its
       breakdown hours, the later steps of the same order (the route's order, importers.import_levy.ROUTE), and the
       steps of orders with no breakdown."""
    import math
    import sys
    import business
    from importers import import_levy as L
    from simulation.agent_view import readings, units
    M = business.load_model("levy")
    broke = {}
    with open(L.SOURCE, encoding="latin-1") as f:
        for r in csv.DictReader(f):
            if r["Report Type"].strip() != "B":
                continue
            activity = r["Activity"].split(" - ")[0].strip() if " - " in r["Activity"] else r["Activity"].strip()
            step = L.STEP_OF.get(activity) or L.STEP_OF.get(r["Activity"].split(" - ")[0])
            a, b = L.at(r["Start Timestamp"]), L.at(r["Complete Timestamp"])
            if step is not None and a and b and b >= a:      # a blank timestamp reads as None
                h = (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600
                broke[(r["Case ID"], step)] = broke.get((r["Case ID"], step), 0) + h
    value = {(i, s): v for i, s, _, _, v in units(M, "hours", field=None)}
    print(f"levy: {len(broke)} order steps with a breakdown; forecasting {len(value)} order steps", file=sys.stderr,
          flush=True)
    f = readings(M, "hours", sorted(value), (0.5, 0.8), "levy breakdowns")
    orders = {i for i, _ in broke}
    later = {(i, s) for i, b in broke for s in L.ROUTE[L.ROUTE.index(b) + 1:]}
    groups = {"the step, as recorded": [(value[k], f[k]) for k in broke if k in f],
              "the step, less its breakdowns": [(value[k] - broke[k], f[k]) for k in broke
                                                if k in f and value[k] - broke[k] > 0],
              "later steps of the order": [(value[k], f[k]) for k in later if k in f and k not in broke],
              "steps of orders with none": [(v, f[k]) for k, v in value.items() if k in f and k[0] not in orders]}
    print("Order steps against the model's forecast: median actual / forecast, over at r 0.8 (nominal 0.20)")
    for label, v in groups.items():
        if len(v) < 10:
            print(f"  {label}: {len(v)}, too few")
            continue
        ratio = math.exp(st.median(math.log(y / m) for y, (m, _) in v if m > 0))
        print(f"  {label} ({len(v)}): {ratio:.2f}, over {sum(beyond(y, h) for y, (_, h) in v) / len(v):.2f}")


RECENT = 30                                              # days before a step's start a machine's breakdown counts


def breakdown_contexts():
    """The tool's state as a context (2026-12-30, after breakdowns: the order's later steps over r 0.8 on 0.33 after a
       breakdown, against 0.20). Two contexts, each known when the step begins, with the fallback (simulation.
       contexting explore), against a run without context made alongside:

          after-breakdown   the order's steps begun after one of its reports was a breakdown (Report Type B): "after a
                            breakdown" or "none before"; the re-issued forecast of the rest of the order
          machine-broke     the step's machine (its first record's tool) broken down within RECENT days before the
                            step began, on any order: "broke lately" or "not lately"; known in advance"""
    import bisect
    import sys
    from collections import defaultdict
    import business
    from importers import import_levy as L
    from simulation.contexting import explore
    machine = lambda text: "-".join(text.lower().replace(" - ", " ").split()[:2])     # "Machine 8 ..." as machine-8
    ended = defaultdict(list)                            # order: breakdown ends; machine: breakdown ends
    by_machine = defaultdict(list)
    with open(L.SOURCE, encoding="latin-1") as f:
        for r in csv.DictReader(f):
            if r["Report Type"].strip() == "B" and r["Complete Timestamp"].strip():
                t = datetime.fromisoformat(L.at(r["Complete Timestamp"]))
                ended[r["Case ID"]].append(t)
                if r["Resource"].lower().startswith("machine"):
                    by_machine[machine(r["Resource"])].append(t)
    for v in by_machine.values():
        v.sort()
    M = business.load_model("levy")
    first = {}
    for r in M["trace"]:
        if r.metric == "hours" and r.time:
            k, t = (r.project, r.step), datetime.fromisoformat(str(r.time)[:19])
            if k not in first or t < first[k][0]:
                first[k] = (t, next(iter(r.tools)) if r.tools else None)
    after, broke = {}, {}
    for (i, s), (t, tool) in first.items():
        after[(i, s)] = "after a breakdown" if any(e <= t for e in ended.get(i, ())) else "none before"
        if tool:
            v = by_machine.get("-".join(tool.split("-")[:2]), [])
            lo, hi = bisect.bisect_left(v, t - timedelta(days=RECENT)), bisect.bisect_right(v, t)
            broke[(i, s)] = "broke lately" if hi > lo else "not lately"
    print(f"levy: {sum(x == 'after a breakdown' for x in after.values())} steps after a breakdown, "
          f"{sum(x == 'broke lately' for x in broke.values())} on a machine broken down within {RECENT} days",
          file=sys.stderr, flush=True)
    evaluate("levy", "evaluation-hours-breakdown-none", "hours", contexts=False)
    explore("levy", "hours", "hours", None, "evaluation-hours-breakdown-none.json", [],
            labels={"after-breakdown": after, "machine-broke": broke})
