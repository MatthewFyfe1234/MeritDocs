"""The tablet batches: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting pharma-...)."""

import copy
import json
import statistics as st
from datetime import datetime

import business
from business.structure.specification import Descriptor
from simulation import results
from simulation.prospecting import coarser, contexted, evaluate, model, pct, transfers, two
from simulation.scoring import beyond, error

BATCH = {("batch", "code"), ("batch", "strength"), ("batch", "tablets"), ("batch", "opens campaign")}


def lab():
    """Each laboratory result added alone to the batch's descriptors."""
    M = business.load_model("pharma")
    found = [(x.id, d.name) for x in M["T"].nodes.values() if x.id != "batch" for d in x.descriptors]
    for node, name in found:
        with model(uses={"hours": BATCH | {(node, name)}}):
            evaluate("pharma", f"evaluation-hours-{node}-{name.replace(' ', '-')}", "hours")


def waste():
    """Waste as the metric, on the batch's descriptors."""
    with model(uses={"hours": BATCH, "waste": BATCH}):
        evaluate("pharma", "evaluation-waste", "waste")


def material():
    """The material a batch uses, as the tablets pressed (made and rejected), forecast whole through the evaluation on
       the batch's descriptors, its tablets to make the minimum derivable from them (2026-12-05). Three checks: the
       share of batches whose forecast at r 0.5 sits at or above the minimum; the typical error and the share over at
       r 0.8 (nominal 0.20); and the records below the minimum, counted and listed as tells."""
    with model(uses={"hours": BATCH, "tablets pressed": BATCH}):
        e = evaluate("pharma", "evaluation-pressed", "tablets pressed")
    M = business.load_model("pharma")
    size = {i: next(x.values["tablets"] for x in sel.instances.values() if x.node == "batch")
            for i, sel in M["selections"].items()}
    ps = [p for p in e["projects"] if p["model"].get(0.5) is not None]
    above = sum(p["model"][0.5] >= size[p["project"]] for p in ps)
    print(f"\nTablets pressed against the minimum (the batch's tablets to make), {len(ps)} batches forecast:")
    print(f"  forecast at r 0.5 at or above the minimum: {above} of {len(ps)}; at r 0.8: "
          f"{sum(p['model'][0.8] >= size[p['project']] for p in ps)}")
    print(f"  typical error {pct(st.median(error(p['actual'], p['model'][0.5]) for p in ps))}, over at r 0.8 "
          f"{two(sum(beyond(p['actual'], p['model'][0.8]) for p in ps) / len(ps))} (nominal 0.20); median waste "
          f"above the minimum {pct(st.median(p['actual'] / size[p['project']] - 1 for p in ps))}")
    done = {}
    for r in M["trace"]:
        if r.metric == "tablets pressed":
            done[r.project] = done.get(r.project, 0) + r.value
    below = sorted((i, y, size[i]) for i, y in done.items() if y < size[i])
    print(f"  records below the minimum (tells): {len(below)} of {len(done)} batches")
    for i, y, s in below:
        print(f"    batch {i}: {y:,.0f} pressed against {s:,.0f} to make ({y / s - 1:+.1%})")


def opening():
    """The opening batch of a campaign against the rest: start-up, waste and the forecasts' errors."""
    M = business.load_model("pharma")
    opens = {i: next(x.values.get("opens campaign") for x in sel.instances.values() if x.node == "batch")
             for i, sel in M["selections"].items()}
    print("Opens campaign values:", sorted({str(v) for v in opens.values()}))
    at = {}
    for r in M["trace"]:
        at.setdefault((r.project, r.step, r.metric), 0)
        at[(r.project, r.step, r.metric)] += r.value
    for s in ("start-up", "production"):
        for m in ("hours", "waste"):
            for v in sorted({str(v) for v in opens.values()}):
                ys = [y for (i, step, metric), y in at.items() if step == s and metric == m and str(opens[i]) == v]
                if ys:
                    print(f"  {s} {m}, opens campaign {v}: n {len(ys)}, median {st.median(ys):.2f}, "
                          f"quartiles {st.quantiles(ys, n=4)[0]:.2f}-{st.quantiles(ys, n=4)[2]:.2f}")
    e = json.loads((results("pharma") / "evaluation-hours.json").read_text(encoding="utf-8"))
    for v in sorted({str(v) for v in opens.values()}):
        ps = [p for p in e["projects"] if str(opens[p["project"]]) == v and p["model"]["0.5"] is not None]
        err = st.median(error(p["actual"], p["model"]["0.5"]) for p in ps) if ps else None   # 0 or less a miss
        over = sum(beyond(p["actual"], p["model"]["0.8"]) for p in ps) / len(ps) if ps else None
        print(f"  whole batch forecast, opens campaign {v}: n {len(ps)}, typical error {pct(err)}, over at r 0.8 "
              f"{two(over)}")


def weekday():
    """The weekday a step became ready as context, with a placebo of seven random values."""
    contexted("pharma", "evaluation-hours", "hours", "weekday", 7)


def coarse():
    """Weekday or weekend in place of the weekday, and both with the fallback, on common batches."""
    coarser("pharma", "hours", ["start-up", "production"], "weekday", "weekpart", "evaluation-hours", None,
            {"none": "evaluation-hours-none.json", "weekday": "evaluation-hours-weekday.json"})


def lab_waste():
    """Each laboratory result added alone to the batch's descriptors, against waste: the lots' quality may bear on
       the tablets rejected rather than the press's time."""
    M = business.load_model("pharma")
    found = [(x.id, d.name) for x in M["T"].nodes.values() if x.id != "batch" for d in x.descriptors]
    for node, name in found:
        with model(uses={"hours": BATCH, "waste": BATCH | {(node, name)}}):
            evaluate("pharma", f"evaluation-waste-{node}-{name.replace(' ', '-')}", "waste")


def changeover():
    """Two descriptors known before a batch starts, added to the batch: the days since its product last ran on the
       press (capped at a year, a product's first batch taking the cap) and the hours since the press's previous
       batch of any product ended (its start plus its hours), a long gap a cold start; both from the previous
       batch's end; for hours and waste."""
    from datetime import timedelta
    M = business.load_model("pharma")
    start, hours = {}, {}
    for r in M["trace"]:
        if r.time:
            start[r.project] = min(start.get(r.project, r.time), r.time)
        if r.metric == "hours" and isinstance(r.value, (int, float)):
            hours[r.project] = hours.get(r.project, 0.0) + r.value          # start-up and production, in turn
    code = {i: next(x.values["code"] for x in sel.instances.values() if x.node == "batch")
            for i, sel in M["selections"].items()}
    last, previous, since, gap = {}, None, {}, {}
    for i in sorted(start, key=start.get):
        t = datetime.fromisoformat(start[i])
        since[i] = min(365.0, (t - last[code[i]]).total_seconds() / 86400) if code[i] in last else 365.0
        # from the previous batch's end, its start plus its hours, so a long batch before is not a cold start
        gap[i] = max(0.0, (t - previous).total_seconds() / 3600) if previous else 0.0
        end = t + timedelta(hours=hours.get(i, 0.0))
        last[code[i]], previous = end, end
    added = {"days since product": since, "hours since press": gap}
    T = copy.deepcopy(M["T"])
    T.nodes["batch"].descriptors += [Descriptor(name, "numerical") for name in added]
    selections = copy.deepcopy(M["selections"])
    for i, sel in selections.items():
        for x in sel.instances.values():
            if x.node == "batch":
                x.values.update({name: v.get(i, 365.0 if name == "days since product" else 0.0)
                                 for name, v in added.items()})
    print("days since product, median", st.median(since.values()), "| hours since press, median",
          round(st.median(gap.values()), 1))
    for extra, label in ((set(), "none"), ({("batch", "days since product")}, "days"),
                         ({("batch", "hours since press")}, "gap"),
                         ({("batch", "days since product"), ("batch", "hours since press")}, "both")):
        with model(T=T, selections=selections, uses={"hours": BATCH | extra, "waste": BATCH | extra}):
            evaluate("pharma", f"evaluation-hours-changeover-{label}", "hours")
            evaluate("pharma", f"evaluation-waste-changeover-{label}", "waste")


def campaign():
    """Domain-specific: the batch's place in its run of the same product on the press (1, 2, 3 to 5, 6 or later), as
       a context, and the last 90 days."""
    from simulation.contexting import explore
    M = business.load_model("pharma")
    start = {}
    for r in M["trace"]:
        if r.time:
            start[r.project] = min(start.get(r.project, r.time), r.time)
    code = {i: next(x.values["code"] for x in sel.instances.values() if x.node == "batch")
            for i, sel in M["selections"].items()}
    place, run, before = {}, 0, None
    for i in sorted(start, key=start.get):
        run = run + 1 if code[i] == before else 1
        place[i], before = "1" if run == 1 else "2" if run == 2 else "3-5" if run <= 5 else "6+", code[i]
    steps = sorted({r.step for r in M["trace"]})
    explore("pharma", "hours", "hours", None, "evaluation-hours-none.json", [], days=90,
            labels={"campaign": {(i, s): v for i, v in place.items() for s in steps}})


def transfer():
    """Product codes with few batches, forecast from the other codes."""
    transfers("pharma", "batch.code", "hours", ["1", "21", "15"], (5, 10, 30), 30)
