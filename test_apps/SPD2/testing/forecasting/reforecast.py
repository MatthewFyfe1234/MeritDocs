"""The contract re-issued at an event (2026-12-30, after the write-ups: a second offer in bpic2012, a status hearing in
scales, each marking a step that runs over its forecast; and an extension granted in msha; later, a failed inspection in
sf-buildings and a breakdown in levy, both nothing as contexts known at the step's start). WAHIS's declaration of a
measure not implemented cannot be read so: the source keeps each outbreak's last state, and of the 278 declaring
outbreaks whose last report is dated, none is dated before the outbreak ended. An event during a step is known once it happens; here the
step is forecast again from that point, the paper's re-issued contract, and scored against the forecast at its start.

Each step with an event inside it (EVENTS: the elapsed time at the event, in the metric's units, after the step's start
and before its end), its forecast from every other project's records (business.step_forecast, leave-one-out):

   at the start     the forecast as it was
   elapsed known    the same samples, those beyond the time elapsed at the event (the step known to have run so long)
   event known      those, scaled by the median ratio of actual to their median over the other steps with the event:
                    what the event has meant elsewhere

each's typical error at r 0.5 and share over r 0.8 (nominal 0.20), and the event known against elapsed known, closer
or further (sign test). The event known is the step's own; a step with no sample beyond the elapsed time is left out.

   py -m testing.forecasting.reforecast <dataset> [limit] [cases]
                                    writes data/<dataset>/prospectingclaude/reforecast.txt (limit, default 600, the
                                    steps tested, evenly spaced; cases, each step's numbers listed, up to CASES)"""

import math
import statistics as st
import sys
from datetime import date, datetime

import business
from business.analysis.forecasting import percentile
from simulation import results
from simulation.progress import Progress
from simulation.scoring import beyond, error, sign_test

R = (0.5, 0.8)
CASES = 40


def bpic2012(M):
    """The second offer made (O_CREATED) during the offers' follow-up, its hours after the step began."""
    from importers import import_bpic2012 as B
    print("reading the event log", file=sys.stderr, flush=True)
    log = B.read_log()
    begun = {r.project: datetime.fromisoformat(str(r.time)) for r in M["trace"]
             if r.step == "offers" and r.metric == "turnaround" and r.time}
    out = {}
    for i, t in begun.items():
        made = [e["time:timestamp"] for e in log.get(i, (None, []))[1] if e["concept:name"] == "O_CREATED"]
        if len(made) >= 2:
            second = datetime.fromisoformat(str(made[1]))
            out[(i, "offers")] = (second - t).total_seconds() / 3600
    return "turnaround", out


def scales(M):
    """The first status hearing held during a step (testing.sources.scales.resets HEARING), its days after the step
       began."""
    from testing.sources.scales.deadlines import entries
    from testing.sources.scales.resets import HEARING, steps
    docket, out = entries(), {}
    for (p, s), (start, end, _) in steps(M).items():
        held = sorted(e["date"] for e in docket.get(p, ()) if start < e["date"] < end and HEARING.search(e["text"]))
        if held:
            out[(p, s)] = (held[0] - start).days
    return "duration", out


def msha(M):
    """An extension granted (2026-12-30, data/msha/testing-ideas.md, From EVIDENCE.md: An extension as a control
       event): the inspections with a violation whose latest due date is after its original one, the event at the
       original term, by when the extension was granted (its grant date is not recorded), days from the
       inspection's end as the abatement's days are counted (testing.forecasting.terms msha)."""
    from importers import import_msha as I
    print("reading the violations", file=sys.stderr, flush=True)
    data = I.extract()
    later = {}
    for r in I.rows("Violations", lambda r: r["VIOLATION_NO"] in data["violations"]):
        a, b = I.day(r.get("ORIG_TERM_DUE_DT")), I.day(r.get("LATEST_TERM_DUE_DT"))
        if a and b and b > a:
            later[r["VIOLATION_NO"]] = a
    out = {}
    for no, v in data["violations"].items():
        i = data["inspections"].get(v["event"])
        if no in later and i and i["end"] and v["event"] in M["selections"]:
            e = (date.fromisoformat(later[no]) - date.fromisoformat(i["end"])).days
            k = (v["event"], "abate")
            out[k] = min(out.get(k, e), e)               # the first extension's original term
    return "days", out


def sf_buildings(M):
    """The stage's first failed inspection (2026-12-30, after the write-ups: as a context, inspections failed before a
       stage told nothing, yet late failures go with the permit's overrun, sf-trace-overrun.txt), its days after the
       stage began (preparation.step_times)."""
    import preparation
    from importers import import_sf_buildings as B
    print("reading the inspections", file=sys.stderr, flush=True)
    times = preparation.step_times(M)
    by = {}
    for p, found in B.extract()["inspections"].items():
        for when, _, result, _ in found:
            if result == "FAILED" and when:
                by.setdefault(p, []).append(date.fromisoformat(when[:10]))
    out = {}
    for (p, s), (a, b) in times.items():
        inside = sorted(d for d in by.get(p, ()) if a.date() < d < b.date())
        if inside:
            out[(p, s)] = (inside[0] - a.date()).days
    return "days", out


def levy(M):
    """A breakdown during the step (2026-12-30, after the write-ups: as a context it told nothing, yet the order's
       later steps run over 0.33 after one): the step's hours worked before the breakdown began, the hours its
       records dated earlier hold (Report Type B, testing.sources.levy.prospecting breakdowns)."""
    import csv
    from importers import import_levy as L
    began = {}
    with open(L.SOURCE, encoding="latin-1") as f:
        for r in csv.DictReader(f):
            if r["Report Type"].strip() != "B":
                continue
            activity = r["Activity"].split(" - ")[0].strip()
            step = L.STEP_OF.get(activity)
            t = L.at(r["Start Timestamp"]).replace("T", " ") if r["Start Timestamp"].strip() else None
            if step and t:
                k = (r["Case ID"], step)
                began[k] = min(began.get(k, t), t)
    out = {}
    for r in M["trace"]:
        k = (r.project, r.step)
        if k in began and r.metric == "hours" and r.time and isinstance(r.value, (int, float)):
            out.setdefault(k, 0.0)
            if str(r.time)[:19].replace("T", " ") < began[k][:19]:
                out[k] += r.value
    return "hours", out


EVENTS = {"bpic2012": bpic2012, "scales": scales, "msha": msha, "sf-buildings": sf_buildings, "levy": levy}


def main(dataset, *how):
    cases = "cases" in how
    limit = int(next((h for h in how if h.isdigit()), 600))
    M = business.load_model(dataset)
    metric, events = EVENTS[dataset](M)
    actual = {}
    for r in M["trace"]:
        if r.metric == metric and (r.project, r.step) in events and isinstance(r.value, (int, float)):
            actual[(r.project, r.step)] = actual.get((r.project, r.step), 0) + r.value
    keys = sorted(k for k, e in events.items() if k in actual and 0 < e < actual[k])
    if len(keys) > limit:
        keys = [keys[k * len(keys) // limit] for k in range(limit)]
    bar = Progress(f"{dataset} re-forecast", len(keys))
    found = {}
    for i, s in keys:
        bar.step()
        past = [r for r in M["trace"] if r.project != i]
        x = business.step_forecast(M, i, s, metric, trace=past, memo={})
        if not x:
            continue
        later = [v for v in x if v > events[(i, s)]]
        if later:
            found[(i, s)] = (x, later)
    mid = {j: percentile(v, 0.5) for j, (_, v) in found.items()}
    rows = []
    for k, (x, later) in found.items():
        ratios = [math.log(actual[j] / mid[j]) for j in found if j != k and j[1] == k[1] and mid[j] > 0]
        if not ratios:
            continue
        g = math.exp(st.median(ratios))
        rows.append((k[1], actual[k], {"at the start": x, "elapsed known": later,
                                       "event known": [v * g for v in later]}, k, g))
    lines = [f"{dataset} {metric}: {len(rows)} steps with the event inside them, forecast again at it; typical error "
             f"at r 0.5, over at r 0.8 (nominal 0.20)"]
    for label in ["all"] + sorted({r[0] for r in rows}):
        part = [r for r in rows if label in ("all", r[0])]
        if len(part) < 20:
            continue
        cells = []
        for name in ("at the start", "elapsed known", "event known"):
            q = [(y, percentile(f[name], 0.5), percentile(f[name], 0.8)) for _, y, f, *_ in part]
            cells.append(f"{name} {st.median(error(y, m) for y, m, _ in q):.0%} "
                         f"({sum(beyond(y, h) for y, _, h in q) / len(q):.2f})")
        gap = lambda f, y, n: abs(y - percentile(f[n], 0.5))
        w = sum(gap(f, y, "event known") < gap(f, y, "elapsed known") for _, y, f, *_ in part)
        l = sum(gap(f, y, "event known") > gap(f, y, "elapsed known") for _, y, f, *_ in part)
        lines.append(f"  {label} (n {len(part)}): " + " | ".join(cells)
                     + f"; event known closer {w}, further {l}, p {sign_test(w, l):.3g}")
    if cases:                                            # (2026-12-30, a review: scales' 21 all further) each step
        lines.append(f"  the cases (up to {CASES}): project step: event at | actual | the median at the start, "
                     "elapsed known, event known | the scale g")
        for s, y, f, (i, _), g in rows[:CASES]:
            lines.append(f"    {i} {s}: {events[(i, s)]:.4g} | {y:.4g} | " + ", ".join(
                f"{percentile(f[n], 0.5):.4g}" for n in ("at the start", "elapsed known", "event known"))
                + f" | {g:.3f}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "reforecast.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
