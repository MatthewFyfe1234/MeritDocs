"""Schedule risk analysis as a rival method (2026-12-30, data/dslib-construction/testing-ideas.md, Schedule risk
analysis): the Discussion's method compared, on Vanhoucke's own. Each house's workbook gives every activity a
duration profile (its Risk Analysis sheet: optimistic, most probable and pessimistic as shares of the baseline
duration), ProTrack's standard scenarios rather than the contractor's estimates (the project card), so a weak rival.

Each house's baseline schedule simulated RUNS times: every leaf activity's working hours drawn from its triangular
profile, scheduled through the schedule's links (finish-to-start, start-to-start, finish-to-finish, start-to-finish,
each with its lag; a week 40 working hours, a day 8) from a start of zero, the house's duration the latest finish. Read
at r 0.5, 0.8 and 0.9, and the plan, each activity at its baseline duration, as a single forecast (the schedules'
links reproduce the baselines' project durations so; a skewed profile's most probable value is not the baseline's).

Scored against the house's span on the ground in working hours (testing.forecasting.calendar_span project_spans, its
first start to its last end, 8 hours a weekday), the measure a schedule forecasts: the typical error at r 0.5 and the
share over each r (nominal 0.50, 0.20, 0.10). The model beside it, from the saved evaluation with descriptors on
(descriptors-on-duration.json, leave-one-out): scored against the same span, and against its own actual, the steps'
times along paths, which holds no gap between steps and so runs short of the span (calendar_span). Reads that saved
evaluation.

   py -m testing.sources.dslib_construction.risk_analysis dslib-construction
                                     writes data/dslib-construction/prospectingclaude/risk-analysis.txt"""

import json
import random
import re
import statistics as st
import sys
from collections import Counter

import business
from business.analysis.forecasting import percentile
from importers.import_dslib import hours
from importers.import_dslib_construction import PROJECTS, SOURCE
from importers.xlsx import workbook
from simulation import results
from simulation.scoring import beyond, error
from testing.forecasting.calendar_span import project_spans

DATASET = "dslib-construction"
RUNS = 2000
RS = (0.5, 0.8, 0.9)
LINK = re.compile(r"(\d+)(FS|SS|FF|SF)([+-][\dwdh ]+)?")
UNIT = {"w": 40, "d": 8, "h": 1}                         # working hours in each of a lag's units


def lag_hours(text):
    if not text:
        return 0.0
    h = sum(int(n) * UNIT[u] for n, u in re.findall(r"(\d+)\s*([wdh])", text))
    return -h if text.strip().startswith("-") else h


def schedule(code, kinds):
    """A house's leaf activities, {id: (hours, optimistic, most probable, pessimistic shares)}, and its links,
       [(from, to, kind, lag hours)] between them; kinds counts the profiles' descriptions."""
    _, rows = workbook(next(SOURCE.glob(f"{code}*.xlsx")))
    plan = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None and r[2]]
    codes = [str(r[2]) for r in plan]
    leaf = {str(r[0]) for r in plan if not any(c.startswith(str(r[2]) + ".") for c in codes)}
    acts = {}
    for r in rows("Risk Analysis")[2:]:
        if r and str(r[0]) in leaf:
            share = lambda k: float(r[k]) / 100 if len(r) > k and r[k] not in (None, "None", "") else 1.0
            acts[str(r[0])] = (hours(r[2]), share(22), share(23), share(24))
            kinds[r[3] or "none"] += 1
    links = [(m.group(1), str(r[0]), m.group(2), lag_hours(m.group(3))) for r in plan if str(r[0]) in acts
             for m in LINK.finditer(str(r[3] or "")) if m.group(1) in acts]
    return acts, links


def finish(acts, links, d):
    """The latest finish, d each activity's hours: a forward pass in the links' order (Kahn's)."""
    into = {a: [] for a in acts}
    for u, v, kind, lag in links:
        into[v].append((u, kind, lag))
    left, order = {a: len(into[a]) for a in acts}, [a for a in acts if not into[a]]
    out = {a: [] for a in acts}
    for u, v, *_ in links:
        out[u].append(v)
    k = 0
    while k < len(order):
        for v in out[order[k]]:
            left[v] -= 1
            if left[v] == 0:
                order.append(v)
        k += 1
    if len(order) < len(acts):
        return None                                      # a cycle: not scheduled
    start, end = {}, {}
    for v in order:
        s = 0.0
        for u, kind, lag in into[v]:
            s = max(s, end[u] + lag if kind == "FS" else start[u] + lag if kind == "SS"
                    else end[u] + lag - d[v] if kind == "FF" else start[u] + lag - d[v])
        start[v], end[v] = s, s + d[v]
    return max(end.values(), default=0.0)


def main():
    M = business.load_model(DATASET)
    span = project_spans(M)
    saved = json.loads((results(DATASET) / "descriptors-on-duration.json").read_text(encoding="utf-8"))
    model = {p["project"]: p for p in saved["projects"] if p["model"].get("0.5")}
    rng, kinds, rows = random.Random(0), Counter(), []
    for code in PROJECTS:
        print(f"simulating {code}", file=sys.stderr, flush=True)
        house = next((p for p in M["selections"] if p.startswith(code) or code in p), None)
        if house is None:
            print(f"  {code}: not in the model, left out", file=sys.stderr, flush=True)
            continue
        acts, links = schedule(code, kinds)
        plan = finish(acts, links, {a: h for a, (h, *_) in acts.items()})
        if plan is None or house not in span:
            print(f"  {code}: {'cyclic links' if plan is None else 'no span'}, left out", file=sys.stderr, flush=True)
            continue
        draws = [finish(acts, links, {a: h * (rng.triangular(lo, hi, mp) if hi > lo else mp)
                                      for a, (h, lo, mp, hi) in acts.items()}) for _ in range(RUNS)]
        rows.append((house, span[house], plan, draws, model.get(house)))
    lines = [f"{DATASET}: {len(rows)} houses, each schedule simulated {RUNS} times through its links; the activities' "
             f"profiles: " + ", ".join(f"{k} {n}" for k, n in kinds.most_common()),
             "typical error at r 0.5; share over r 0.5 / 0.8 / 0.9 (nominal 0.50 / 0.20 / 0.10)"]

    def scored(label, pairs):
        if not pairs:
            return
        over = " / ".join(f"{sum(beyond(y, f[r]) for y, f in pairs) / len(pairs):.2f}" for r in RS)
        lines.append(f"  {label} ({len(pairs)}): {st.median(error(y, f[0.5]) for y, f in pairs):.0%}; over {over}")

    scored("risk analysis, against the span", [(y, {r: percentile(d, r) for r in RS}) for _, y, _, d, _ in rows])
    scored("the plan (baseline durations), against the span", [(y, {r: p for r in RS}) for _, y, p, _, _ in rows])
    held = [(y, {r: m["model"][str(r)] for r in RS}, m["actual"]) for _, y, _, _, m in rows if m]
    scored("the model, against the span", [(y, f) for y, f, _ in held])
    scored("the model, against its own actual (along paths)", [(a, f) for _, f, a in held])
    paired = [(y, percentile(d, 0.5), m["model"]["0.5"]) for _, y, _, d, m in rows if m]
    if paired:
        w = sum(abs(y - a) < abs(y - b) for y, a, b in paired)
        lines.append(f"  against the span, risk analysis the closer on {w} of {len(paired)} houses")
    # the houses whose span is off the plan (2026-12-30, after the plan met the spans with 0% typical error, so the
    # records copy the baseline there and the comparison tells nothing): the same, on those alone
    off = [r for r in rows if abs(r[1] / r[2] - 1) > 0.01] if all(r[2] for r in rows) else []
    lines.append(f"  the houses whose span is off the plan by more than 1%: {len(off)}")
    scored("    risk analysis", [(y, {r: percentile(d, r) for r in RS}) for _, y, _, d, _ in off])
    scored("    the plan", [(y, {r: p for r in RS}) for _, y, p, _, _ in off])
    scored("    the model", [(y, {r: m["model"][str(r)] for r in RS}) for _, y, _, _, m in off if m])
    text = "\n".join(lines)
    print(text, flush=True)
    (results(DATASET) / "risk-analysis.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
