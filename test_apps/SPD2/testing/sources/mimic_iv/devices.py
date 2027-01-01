"""The ICU's devices and consults (2026-12-30, data/mimic-iv-hospital/testing-ideas.md, From EVIDENCE.md: A tool's own
risk, Position in the network).

vent: the ventilator's make as a tool's own risk. Each admission's ventilator type charted in the ICU (icu/chartevents
   itemid 223848, Ventilator Type), counted first: the admissions and charted days by make. The admission's commonest
   make; its ventilation hours (the respiratory therapist's step) against the model's forecast (simulation.agent_view
   readings, leave-one-out at r 0.5 and 0.8, which reads the machine kind but no make): each make's spread (the
   interquartile range of log actual over median) in the earlier and later half of the steps by start, for the makes
   with MIN or more in each, and the share over r 0.8. Pumps are charted by setting, not by make, so are not read.
consults: consults ordered during the stay (hosp/poe, order_type Consults, New), each step's position by the consults
   ordered before it began (preparation.step_times): none, one, two or more, a deeper place in the network of teams
   called in; each step's duration against the forecast, the share over r 0.8 by position, over all and within case
   types (weighted by the steps with one or more), as testing.sources.mimic_iv.respecified reads its window.

   py -m testing.sources.mimic_iv.devices mimic-iv-hospital vent|consults
                                   writes data/mimic-iv-hospital/prospectingclaude/devices-<test>.txt"""

import math
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime

import business
from importers.import_mimic_hospital import admissions
from simulation import results
from simulation.agent_view import readings, units
from simulation.outcomes import described
from simulation.scoring import beyond
from testing.sources.mimic_iv.roles_scope import table

DATASET = "mimic-iv-hospital"
VENT = "respiratory-therapist-critical-care-2"
TYPE = "223848"
MIN = 20


def vent(say):
    wanted = set(admissions())
    print("reading icu/chartevents for the ventilator type", file=sys.stderr, flush=True)
    days = defaultdict(set)                              # (admission, make): days charted
    for r in table("icu/chartevents"):
        if r["itemid"] == TYPE and r["hadm_id"] in wanted and r["value"]:
            days[(r["hadm_id"], r["value"].strip())].add(r["charttime"][:10])
    count = Counter()
    for (h, m), d in days.items():
        count[m] += len(d)
    makes = {}
    for (h, m), d in days.items():
        if h not in makes or len(d) > len(days[(h, makes[h])]):
            makes[h] = m
    say(f"{DATASET}: ventilator type charted for {len(makes)} admissions; charted days by make: "
        + ", ".join(f"{m} {n}" for m, n in count.most_common()))
    M = business.load_model(DATASET)
    value = {(r.project, r.step): (r.value, str(r.time)) for r in M["trace"]
             if r.step == VENT and r.metric == "ventilation hours" and r.project in makes and r.value > 0}
    f = readings(M, "ventilation hours", sorted(value), (0.5, 0.8), f"{DATASET} ventilation hours")
    rows = sorted((t, makes[i], math.log(y / f[(i, s)][0]), beyond(y, f[(i, s)][1]))
                  for (i, s), (y, t) in value.items() if (i, s) in f)
    if not rows:
        say("  no ventilation step with a forecast and a make")
        return
    middle = rows[len(rows) // 2][0]
    by = defaultdict(lambda: ([], []))
    for t, m, r, _ in rows:
        by[m][t >= middle].append(r)
    iqr = lambda xs: (lambda q: q[2] - q[0])(st.quantiles(xs, n=4))
    say(f"  {len(rows)} ventilation steps with a forecast; by make, over at r 0.8, and the spread (interquartile "
        f"range of log actual over forecast) earlier | later, where {MIN}+ in each half")
    for m, n in Counter(m for _, m, _, _ in rows).most_common():
        over = st.mean(o for _, x, _, o in rows if x == m)
        a, b = by[m]
        spread = f"{iqr(a):.2f} | {iqr(b):.2f}" if len(a) >= MIN and len(b) >= MIN else "too few in a half"
        say(f"    {m} ({n}): over {over:.2f}; spread {spread}")


def consults(say):
    import preparation
    M = business.load_model(DATASET)
    value = {(i, s): v for i, s, _, _, v in units(M, "duration", field=None)}
    wanted = {i for i, _ in value}
    print("reading hosp/poe for consults", file=sys.stderr, flush=True)
    ordered = defaultdict(list)
    for r in table("hosp/poe"):
        if r["order_type"] == "Consults" and r["transaction_type"] == "New" and r["hadm_id"] in wanted and r["ordertime"]:
            ordered[r["hadm_id"]].append(datetime.fromisoformat(r["ordertime"][:19]))
    times = preparation.step_times(M)
    f = readings(M, "duration", sorted(value), (0.5, 0.8), f"{DATASET} duration")
    rows = []
    for (i, s), v in value.items():
        if (i, s) in f and (i, s) in times:
            n = sum(t < times[(i, s)][0] for t in ordered.get(i, ()))
            rows.append((described(M, i, "case type"), "none" if n == 0 else "one" if n == 1 else "two or more",
                         beyond(v, f[(i, s)][1])))
    say(f"{DATASET} duration: {len(rows)} steps; consults ordered before the step began, the share over r 0.8")
    for g in ("none", "one", "two or more"):
        v = [o for _, x, o in rows if x == g]
        say(f"  {g}: {st.mean(v):.2f} of {len(v)}" if v else f"  {g}: none")
    cells = defaultdict(lambda: ([], []))
    for c, g, o in rows:
        cells[c][g != "none"].append(o)
    used = [(a, b) for a, b in cells.values() if len(a) >= 10 and len(b) >= 10]
    w = sum(len(b) for _, b in used)
    if w:
        say(f"  within case types ({len(used)} with 10+ of each): one or more less none "
            f"{sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w:+.3f}")


TESTS = {"vent": vent, "consults": consults}


def main(test="vent"):
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    TESTS[test](say)
    (results(DATASET) / f"devices-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
