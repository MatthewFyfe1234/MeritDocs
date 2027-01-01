"""The records against the baseline (2026-12-30, after risk_analysis: the baseline durations met the recorded spans
with 0% typical error). Whether the houses' tracking follows their plan so closely the spans cannot tell a forecast
from the plan, or the plan merely lands right on the whole. Each house's last tracking period (as the importer reads
it, importers.import_dslib_construction read_house) against its Baseline Schedule:

   activities   each leaf activity with an actual duration: the share whose actual duration equals the baseline's,
                the median ratio of actual to baseline and its quartiles; of those with an actual start, the share
                starting on the baseline's day, and the median shift in calendar days
   house        the root's actual duration against its baseline duration (the sheets' own row 0), and the house's
                recorded span (testing.forecasting.calendar_span project_spans, working hours) against both, each as
                a ratio, house by house

   py -m testing.sources.dslib_construction.as_planned dslib-construction
                                     writes data/dslib-construction/prospectingclaude/as-planned.txt"""

import re
import statistics as st
import sys

import business
from importers.import_dslib import hours
from importers.import_dslib_construction import PROJECTS, SOURCE
from importers.xlsx import workbook
from simulation import results
from testing.forecasting.calendar_span import project_spans

DATASET = "dslib-construction"
SAME = 0.01                                              # within 1%, or the same day, counts as as planned


def house(code):
    """[(baseline hours, actual hours, baseline start, actual start)] of the leaf activities, and the root's
       (baseline hours, actual hours); starts as Excel serials, None where not recorded."""
    sheets, rows = workbook(next(SOURCE.glob(f"{code}*.xlsx")))
    plan = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None and r[2]]
    codes = [str(r[2]) for r in plan]
    leaf = {str(r[0]) for r in plan if not any(c.startswith(str(r[2]) + ".") for c in codes)}
    tracking = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)][-1]
    actual = {str(r[0]): r for r in rows(tracking)[3:] if r and r[0] is not None}
    cell = lambda a, k: a[k] if a and len(a) > k and a[k] not in (None, "None", "") else None
    num = lambda x: float(x) if x is not None else None
    acts = [(hours(r[7]), hours(cell(actual.get(str(r[0])), 12)) if cell(actual.get(str(r[0])), 12) else None,
             num(r[5]), num(cell(actual.get(str(r[0])), 11))) for r in plan if str(r[0]) in leaf]
    root = actual.get(str(plan[0][0]))
    return acts, (hours(plan[0][7]), hours(cell(root, 12)) if cell(root, 12) else None)


def main():
    M = business.load_model(DATASET)
    span = project_spans(M)
    acts, houses = [], []
    for code in PROJECTS:
        print(f"reading {code}", file=sys.stderr, flush=True)
        a, root = house(code)
        acts += a
        p = next((p for p in M["selections"] if p.startswith(code) or code in p), None)
        houses.append((code, root, span.get(p)))
    lines = [f"{DATASET}: {len(houses)} workbooks, {len(acts)} leaf activities, the last tracking period against the "
             f"baseline (as planned: within {SAME:.0%}, or the same day)"]
    d = [(b, y) for b, y, *_ in acts if b and y is not None]
    if d:
        r = sorted(y / b for b, y in d)
        lines.append(f"  durations ({len(d)}): as planned {sum(abs(x - 1) <= SAME for x in r) / len(r):.0%}; actual / "
                     f"baseline median {st.median(r):.2f} (quartiles {r[len(r) // 4]:.2f} to {r[3 * len(r) // 4]:.2f})")
    s = [(b, y) for *_, b, y in acts if b is not None and y is not None]
    if s:
        shift = sorted(y - b for b, y in s)
        lines.append(f"  starts ({len(s)}): on the baseline's day {sum(abs(x) < 1 for x in shift) / len(s):.0%}; "
                     f"shift median {st.median(shift):+.1f} days (quartiles {shift[len(shift) // 4]:+.1f} to "
                     f"{shift[3 * len(shift) // 4]:+.1f})")
    # who and when (2026-12-30, after the write-ups: 11 houses off the plan, C2016-11, 13, 15 and 27 to 34, and the
    # model overshooting on them; whether they are one block of time or of agents, a regime, not a forecast's miss)
    began, agents = {}, {}
    for r in M["trace"]:
        if r.time:
            began[r.project] = min(began.get(r.project, str(r.time)), str(r.time))
        for a in r.agents or ():
            agents.setdefault(r.project, {}).setdefault(a, 0)
            agents[r.project][a] += 1
    lines.append("  house by house: the root's actual / baseline duration; the recorded span / baseline, / actual; "
                 "its first record; its agents, the commonest first")
    for code, (b, y), sp in houses:
        ratio = lambda x, z: f"{x / z:.2f}" if x and z else "?"
        p = next((p for p in M["selections"] if p.startswith(code) or code in p), None)
        who = sorted((agents.get(p) or {}).items(), key=lambda kv: -kv[1])
        lines.append(f"    {code}: {ratio(y, b)}; {ratio(sp, b)}, {ratio(sp, y)}; {began.get(p, '?')[:10]}; "
                     + (", ".join(a for a, _ in who[:4]) or "none named"))
    text = "\n".join(lines)
    print(text, flush=True)
    (results(DATASET) / "as-planned.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
