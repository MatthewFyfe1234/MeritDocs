"""Monitoring and the plan revised (2026-12-30, data/scales/testing-ideas.md, Control: Monitoring and the plan
revised). The judge monitors a case at status hearings, and strikes or resets hearings and dates: the Control
definition's monitoring and corrective action, recorded on the docket. Whether corrective action early in a step marks
the step that goes on to run over its forecast.

Each step the trace records with a duration, begun its value in days before its entry; its forecast the model's
(simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8). Read over the same window for every step, from its
start to its forecast median, on the steps that lasted at least that long, so a long step does not gather more entries
by lasting longer. In that window, the docket's entries (testing.sources.scales.deadlines entries):

   reset      an entry striking, resetting, rescheduling or continuing a hearing or a date (RESET), the act and the
              hearing or date in one clause, so a filing struck is not read as one
   monitored  a status hearing held (HEARING)

For each, the share of steps over r 0.8 (nominal 0.20 overall, higher here as every step read has outlasted its
median) with one or more in the window against with none, step by step and over all, with the difference's 95%
interval.

   py -m testing.sources.scales.resets scales     writes data/scales/prospectingclaude/resets.txt"""

import math
import re
import statistics as st
from datetime import date, timedelta

import business
from simulation import results
from simulation.agent_view import readings
from testing.sources.scales.deadlines import entries

DATASET = "scales"
# the act named within the same clause as a hearing or date, so a filing struck from the record is not read as one
EVENT, ACT = r"\b(hearings?|conferences?|trial|deadlines?|dates?)\b", r"\b(stricken|struck|re-?set|rescheduled|continued)\b"
RESET = re.compile(rf"{EVENT}[^.;]{{0,80}}?{ACT}|{ACT}[^.;]{{0,80}}?{EVENT}", re.I)
HEARING = re.compile(r"status hearing held", re.I)
MARKS = {"reset": RESET, "monitored": HEARING}


def steps(M):
    """{(project, step): (start, end)} for each step recorded with a duration above zero."""
    out = {}
    for r in M["trace"]:
        if r.metric == "duration" and r.time and isinstance(r.value, (int, float)) and r.value > 0 \
                and r.project in M["selections"]:
            end = date.fromisoformat(str(r.time)[:10])
            out[(r.project, r.step)] = (end - timedelta(days=r.value), end, r.value)
    return out


def main():
    M = business.load_model(DATASET)
    found = steps(M)
    f = readings(M, "duration", sorted(found), (0.5, 0.8), f"{DATASET} duration")
    docket = entries()
    rows = []                                            # (step, over r 0.8, {mark: any in the window})
    for (p, s), (start, _, value) in found.items():
        if (p, s) not in f:
            continue
        median, high = f[(p, s)]
        if value < median:
            continue                                     # ended before its window closed
        until = start + timedelta(days=median)
        window = [e["text"] for e in docket.get(p, ()) if start < e["date"] <= until]
        rows.append((s, value > high, {k: any(x.search(t) for t in window) for k, x in MARKS.items()}))
    lines = []
    say = lambda t="": (print(t, flush=True), lines.append(t))
    say(f"scales duration: {len(rows)} steps that lasted their forecast median; share over r 0.8 with an entry of the "
        "kind before the median elapsed | with none (difference, 95% interval)")
    for mark in MARKS:
        say(f"{mark}:")
        for label in ["all"] + sorted({r[0] for r in rows}):
            part = [r for r in rows if label == "all" or r[0] == label]
            a = [r[1] for r in part if r[2][mark]]
            b = [r[1] for r in part if not r[2][mark]]
            if len(a) < 20 or len(b) < 20:
                say(f"  {label}: {len(a)} with, {len(b)} without, too few")
                continue
            pa, pb = st.mean(a), st.mean(b)
            half = 1.96 * math.sqrt(pa * (1 - pa) / len(a) + pb * (1 - pb) / len(b))
            say(f"  {label}: {pa:.2f} of {len(a)} | {pb:.2f} of {len(b)} ({pa - pb:+.2f}, {pa - pb - half:+.2f} to "
                f"{pa - pb + half:+.2f})")
    (results(DATASET) / "resets.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()                                               # the dataset named first, for the suite's folders
