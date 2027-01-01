"""Agents of two types at one decision (2026-12-30, data/bpic2012/testing-ideas.md, Agents of two types). The bank's
system (resource 112, source/ARCHITECTURE.md) makes some of the decisions on an application and staff the rest: the
Discussion's artificial agents beside humans, on the same decision.

The first decision on each application after submission, pre-acceptance (A_PREACCEPTED) or decline (A_DECLINED),
whichever comes first, its agent the system or staff:

   which     the share each type makes of each decision, within quarters of the amount requested, so the system's
             share is not the amount's
   speed     the hours from submission (A_SUBMITTED) to the decision, median and 90th percentile, by type and decision;
             the system decides at submission, almost at once, so its speed against staff's is expected, and the
             reading is staff's own spread
   after     for pre-acceptances, what the application came to (activated, declined, cancelled, open), by type within
             quarters of the amount: whether the system's pre-acceptances end otherwise than staff's

   py -m testing.sources.bpic2012.decision_agents bpic2012     writes data/bpic2012/prospectingclaude/decision-agents.txt"""

import statistics as st
import sys
from collections import Counter
from datetime import datetime

from importers import import_bpic2012 as B
from simulation import results

DATASET = "bpic2012"
SYSTEM = "112"
DECISIONS = {"A_PREACCEPTED": "pre-accepted", "A_DECLINED": "declined"}
ENDS = [("A_ACTIVATED", "activated"), ("A_DECLINED", "declined"), ("A_CANCELLED", "cancelled")]


def decisions():
    """[(amount, decision, type, hours from submission, end)], one per application with a first decision."""
    print("reading the event log", file=sys.stderr, flush=True)
    out = []
    for _, (amount, events) in B.read_log().items():
        names = [e["concept:name"] for e in events]
        sub = next((e for e in events if e["concept:name"] == "A_SUBMITTED"), None)
        first = next((e for e in events if e["concept:name"] in DECISIONS), None)
        if sub is None or first is None:
            continue
        hours = (datetime.fromisoformat(first["time:timestamp"]) -
                 datetime.fromisoformat(sub["time:timestamp"])).total_seconds() / 3600
        later = names[names.index(first["concept:name"]) + 1:]
        end = next((label for name, label in ENDS if name in later), "open")
        out.append((amount, DECISIONS[first["concept:name"]],
                    "system" if first.get("org:resource") == SYSTEM else "staff", hours, end))
    return out


def main():
    rows = decisions()
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    cuts = sorted(r[0] for r in rows)
    quarter = lambda a: sum(a > cuts[len(cuts) * q // 4] for q in (1, 2, 3))
    say(f"bpic2012: {len(rows)} applications with a first decision after submission")
    say("which: the system's share of each decision, by quarter of the amount requested (lowest first)")
    for d in DECISIONS.values():
        cells = []
        for q in range(4):
            v = [r for r in rows if r[1] == d and quarter(r[0]) == q]
            cells.append(f"{sum(r[2] == 'system' for r in v) / len(v):.0%} of {len(v)}" if v else "none")
        say(f"  {d}: " + " | ".join(cells))
    say("speed: hours from submission to the decision, median and 90th percentile")
    for d in DECISIONS.values():
        for t in ("system", "staff"):
            v = sorted(r[3] for r in rows if r[1] == d and r[2] == t)
            if len(v) >= 20:
                say(f"  {d} by {t} ({len(v)}): {st.median(v):.2f} and {v[int(0.9 * (len(v) - 1))]:.2f}")
            else:
                say(f"  {d} by {t}: {len(v)}, too few")
    say("after: what pre-accepted applications came to, by who pre-accepted them, within quarters of the amount")
    for q in range(4):
        cells = []
        for t in ("system", "staff"):
            v = [r[4] for r in rows if r[1] == "pre-accepted" and r[2] == t and quarter(r[0]) == q]
            c = Counter(v)
            cells.append(f"{t} {len(v)}: " + ", ".join(f"{e} {c[e] / len(v):.0%}" for _, e in ENDS + [(None, "open")])
                         if v else f"{t} none")
        say(f"  quarter {q + 1}: " + " | ".join(cells))
    (results(DATASET) / "decision-agents.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
