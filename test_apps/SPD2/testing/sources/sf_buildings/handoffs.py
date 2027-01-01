"""Hand-offs (2026-12-30, data/sf-buildings/testing-ideas.md, Hand-offs). A contractor row on a permit's contacts may
carry an end date (To Date); where a second contractor follows and the first one's end falls before the permit's final
passed, the construction job's contract ended before the project and passed to another agent. The importer names the
first contractor on every stage, so the model reads none of this.

First the check the ideas ask for: of the permits kept, how many name two or more contractors, how many of those
have an end date on the first, and how many of those fall before the final passed, so a hand-off rather than the
permit's close. Then, on the permits with such a hand-off, each construction stage begun after it against the model's
forecast (simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8), against the same stages of permits with
one contractor throughout: the median ratio of actual to forecast and the share over r 0.8 (nominal 0.20).

   py -m testing.sources.sf_buildings.handoffs sf-buildings     writes data/sf-buildings/prospectingclaude/handoffs.txt"""

import math
import statistics as st
import sys
from datetime import datetime, timedelta

import business
from importers import import_sf_buildings as B
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "sf-buildings"
METRIC = "days"
STAGES = B.ORDER[1:]


def when(text):
    """A date from "mm/dd/yyyy", None where blank or unread."""
    try:
        return datetime.strptime(text.strip()[:10], "%m/%d/%Y").date() if text else None
    except ValueError:
        return None


def contractors(kept):
    """{permit: [(from, to, licence or firm)]}, its contractor rows by From Date."""
    print("reading the contacts", file=sys.stderr, flush=True)
    out = {}
    for r in B.read("contacts", lambda r: r["Permit Number"] in kept and r["Role"].lower() == "contractor"):
        who = (r["License1"] or r["Firm Name"] or "").strip()
        out.setdefault(r["Permit Number"], []).append((when(r["From Date"]), when(r["To Date"]), who))
    for v in out.values():                               # the first contractor the earliest From Date, undated last
        v.sort(key=lambda x: (x[0] is None, x[0] or datetime.min.date()))
    return out


def main():
    M = business.load_model(DATASET)
    kept = set(M["selections"])
    rows = contractors(kept)
    times = {}                                            # (permit, stage) -> the day it began, from its record's date
    value = {}
    for r in M["trace"]:
        if r.metric == METRIC and r.step in STAGES and isinstance(r.value, (int, float)):
            value[(r.project, r.step)] = value.get((r.project, r.step), 0) + r.value
            times[(r.project, r.step)] = datetime.fromisoformat(str(r.time)[:10]).date()
    final = {p: times[(p, "final")] + timedelta(days=value[(p, "final")])   # the record dated at the stage's start
             for p in kept if (p, "final") in times}
    several = {p: v for p, v in rows.items() if len({w for *_, w in v if w}) >= 2}
    ended = {p: v[0][1] for p, v in several.items() if v[0][1]}
    handed = {p: t for p, t in ended.items() if p in final and t < final[p]}
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"sf-buildings: {len(kept)} permits kept; {len(several)} name two or more contractors, {len(ended)} with an "
        f"end date on the first, {len(handed)} of those before the final passed (a hand-off)")
    single = {p for p, v in rows.items() if len({w for *_, w in v if w}) == 1}
    after = [k for k in value if k[0] in handed and times[k] >= handed[k[0]]]
    alone = [k for k in value if k[0] in single]
    f = readings(M, METRIC, after + alone, (0.5, 0.8), f"{DATASET} expected {METRIC}")
    say("construction stages against their forecast: median actual / forecast, over at r 0.8 (nominal 0.20)")
    for s in ["all"] + STAGES:
        cells = []
        for label, keys in (("begun after a hand-off", after), ("one contractor throughout", alone)):
            v = [(value[k], f[k]) for k in keys if s in ("all", k[1]) and k in f and value[k] > 0 and f[k][0] > 0]
            if len(v) < 20:
                cells.append(f"{label} {len(v)}, too few")
                continue
            ratio = math.exp(st.median(math.log(y / m) for y, (m, _) in v))
            over = sum(beyond(y, h) for y, (_, h) in v) / len(v)
            cells.append(f"{label} {ratio:.2f}, {over:.2f} (n {len(v)})")
        say(f"  {s}: " + " | ".join(cells))
    (results(DATASET) / "handoffs.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
