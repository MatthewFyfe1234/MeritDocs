"""Why the heparin adjustments lost ground on the rebuild (2026-11-29): before it, the rate set at an adjustment was
forecast 227 units an hour off from the previous rate, against the plain median's 350; after it, 285 against 329
(responses-heparin-rate.txt). The rebuild made a ventilated medical stay's ventilation a step of its own, its ICU step
only the time after extubation, and the test takes its cases from the stays with an ICU step. Here, with no forecast
made, every adjustment the test could read: whether its stay still has an ICU step (so whether the test keeps it),
whether the stay is ventilated and whether the adjustment falls during the ventilation; for each group the
adjustments, the stays, and how far the rate set lies from the previous rate and from the group's median rate, the two
plain forecasts the model's improve on. Reads only.

   py -m simulation.mimic_iv.heparin_check      writes data/mimic-iv/prospectingclaude/heparin-check.txt"""

import statistics as st
from collections import defaultdict
from datetime import datetime

import polars as pl

import business
import preparation
from simulation import results
from simulation.mimic_iv.decisions import icu_decisions, state
from simulation.mimic_iv.source import patients, timed_labs


def main():
    M = business.load_model("mimic-iv")
    times = preparation.step_times(M)
    stays = {int(p.rsplit("-", 1)[1]): p for p in M["selections"]}
    steps = defaultdict(set)
    for (p, s) in times:
        steps[p].add(s)
    d = (state(icu_decisions().filter(pl.col("decision") == "heparin infusion start"), timed_labs(), patients())
         .filter(pl.col("previous").is_not_null() & pl.col("value").is_not_null() & pl.col("dose").is_not_null()
                 & pl.col("hadm_id").is_in(list(stays))))
    groups = defaultdict(list)
    for r in d.iter_rows(named=True):
        p = stays[r["hadm_id"]]
        kept = "icu" in steps[p]
        vent = times.get((p, "ventilate"))
        t = datetime.fromisoformat(str(r["time"])[:19])
        during = vent is not None and vent[0] <= t <= vent[1]
        key = ("kept by the test" if kept else "left out: no ICU step") + ", " + \
              ("during ventilation" if during else "ventilated stay, outside it" if vent else "not ventilated")
        groups[key].append((p, float(r["dose"]), float(r["previous"])))
    lines = ["Heparin adjustments, by whether the rate test keeps them (the stay has an ICU step) and the ventilation:",
             f"  {'group':55} {'adjustments':>11} {'stays':>6}  off from the previous rate | the group's median"]
    for key in sorted(groups):
        rows = groups[key]
        mid = st.median(dose for _, dose, _ in rows)
        prev = st.median(abs(dose - before) for _, dose, before in rows)
        plain = st.median(abs(dose - mid) for _, dose, _ in rows)
        lines.append(f"  {key:55} {len(rows):>11} {len({p for p, _, _ in rows}):>6}  {prev:8.0f} | {plain:.0f}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results("mimic-iv") / "heparin-check.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
