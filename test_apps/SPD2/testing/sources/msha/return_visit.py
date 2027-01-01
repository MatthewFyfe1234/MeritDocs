"""Completion dated by the inspector's return (2026-12-30, data/msha/testing-ideas.md, Execution: Complete once the
output is recorded). A violation is terminated when an inspector sees it put right, often at a later inspection of the
mine, so the abatement's time is the record's: the Execution definition counts a step complete once its outputs, or
the soonest outputs depending on them, are recorded, and the return inspection is that soonest output. Whether
abatements dated by a return run longer against the model's forecast than those dated otherwise, so how far lateness
at the abatement is the inspector's calendar.

Each inspection with violations, its abatement's end its last violation's termination, dated by a return where that day
falls within another inspection of the mine (any kind, from Inspections.zip, every year): a compliance follow-up (E15)
or another; otherwise not. The abatement's days against the model's forecast (simulation.agent_view readings,
leave-one-out, r 0.5 and 0.8): the median ratio (abatements of a day or more) and the share over r 0.8 (all), by group,
and the difference, by a return less not, within the inspecting office, weighted by the returns.

   py -m testing.sources.msha.return_visit msha     writes data/msha/prospectingclaude/return-visit.txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_msha as I
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "msha"
FOLLOW_UP = "E15"


def visits(mines):
    """{mine: [(begin, end, event, activity)]}, every inspection of the mines given, from Inspections.zip."""
    print("reading every inspection of the mines", file=sys.stderr, flush=True)
    out = defaultdict(list)
    for r in I.rows("Inspections", lambda r: r["MINE_ID"] in mines):
        b, e = I.day(r["INSPECTION_BEGIN_DT"]), I.day(r["INSPECTION_END_DT"])
        if b and e:
            out[r["MINE_ID"]].append((b, e, r["EVENT_NO"], r["ACTIVITY_CODE"]))
    return out


def main():
    M = business.load_model(DATASET)
    data = I.extract()
    last, office = {}, {}
    for no, v in data["violations"].items():
        e = v["event"]
        if e in M["selections"] and v["terminated"]:
            last[e] = max(last.get(e, ""), v["terminated"])
    for r in M["trace"]:
        if r.step == "inspect" and r.metric == "days" and r.agents:
            office[r.project] = min(r.agents)                # agents are a set
    seen = visits({data["inspections"][e]["mine"] for e in last})
    group = {}
    for e, t in last.items():
        i = data["inspections"][e]
        if t <= i["end"]:
            continue                                     # done by the inspection's end: no return to date it
        found = [a for b, f, other, a in seen.get(i["mine"], ()) if other != e and b <= t <= f]
        group[e] = "follow-up" if FOLLOW_UP in found else "another inspection" if found else "no return"
    value = {r.project: r.value for r in M["trace"] if r.step == "abate" and r.metric == "days" and r.project in group}
    f = readings(M, "days", [(e, "abate") for e in sorted(value)], (0.5, 0.8), f"{DATASET} abate days")
    rows = [(group[e], office.get(e), value[e], *f[(e, "abate")]) for e in value if (e, "abate") in f]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"msha: {len(rows)} abatements running past the inspection's end with a forecast, by what dated their end")
    for g in ("follow-up", "another inspection", "no return"):
        v = [x for x in rows if x[0] == g]
        if len(v) < 20:
            say(f"  {g}: {len(v)}, too few")
            continue
        logs = [math.log(y / m) for _, _, y, m, _ in v if y > 0 and m > 0]
        ratio = math.exp(st.median(logs)) if logs else float("nan")
        over = sum(beyond(y, h) for _, _, y, _, h in v) / len(v)
        say(f"  {g} ({len(v)}): median actual / forecast {ratio:.2f}, over at r 0.8 {over:.2f}")
    cells = defaultdict(lambda: ([], []))
    for g, o, y, _, h in rows:
        cells[o][g != "no return"].append(beyond(y, h))
    used = [(a, b) for a, b in cells.values() if len(a) >= 10 and len(b) >= 10]
    w = sum(len(b) for _, b in used)
    diff = sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w if w else None
    say(f"  within offices ({len(used)} with 10+ of each, {w} dated by a return): over at r 0.8, a return less none, "
        f"{'-' if diff is None else f'{diff:+.3f}'}")
    (results(DATASET) / "return-visit.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
