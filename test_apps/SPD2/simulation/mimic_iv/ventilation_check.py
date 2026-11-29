"""Ventilation in the medical stays, before giving it a step of its own (2026-11-28): for bypass, intensive care is
timed from extubation, so ventilation runs before it; for a septic or renal patient on a ventilator it sits inside
intensive care. How it sits decides how a step can be cut: how many medical stays are ventilated, in how many
episodes, how long in intensive care before the first intubation and after the last extubation, and how much of
intensive care the ventilation fills. From the importer's caches (cases.json, arrival.json), not the built model.

   py -m simulation.mimic_iv.ventilation_check     writes data/mimic-iv/prospectingclaude/ventilation-check.txt"""

import json
import statistics as st
from datetime import datetime

from business import DATA
from simulation import results

SOURCE = DATA / "mimic-iv" / "source"


def hours(a, b):
    return (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600


def quartiles(xs):
    if not xs:
        return "none"
    xs = sorted(xs)
    q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return f"median {st.median(xs):.1f}, quartiles {q(0.25):.1f}-{q(0.75):.1f}"


def main():
    cases = json.loads((SOURCE / "cases.json").read_text(encoding="utf-8"))
    arrival = json.loads((SOURCE / "arrival.json").read_text(encoding="utf-8"))
    lines = []
    for kind in ("renal", "sepsis", "cabg"):
        mine = {i: c for i, c in cases.items() if c["type"] == kind and i in arrival}
        icu = {i: [(a, b) for a, b in c["steps"]["icu"][0] if a and b] for i, c in mine.items() if "icu" in c["steps"]}
        vented = {i: arrival[i]["vent"] for i in mine if arrival[i]["vent"]}
        both = [i for i in vented if icu.get(i)]
        episodes = [len(vented[i]) for i in both]
        before, after, inside, share = [], [], 0, []
        for i in both:
            first_in, last_out = min(a for a, _ in icu[i]), max(b for _, b in icu[i])
            intubated, extubated = min(a for a, _ in vented[i]), max(b for _, b in vented[i])
            before.append(max(0.0, hours(first_in, intubated)))
            after.append(max(0.0, hours(extubated, last_out)))
            inside += first_in <= intubated and extubated <= last_out
            v = sum(hours(a, b) for a, b in vented[i])
            share.append(v / max(1e-9, sum(hours(a, b) for a, b in icu[i])))
        lines += [f"{kind}: {len(mine)} stays, {len(icu)} with intensive care, {len(vented)} ventilated "
                  f"({len(vented) / max(1, len(mine)):.0%}), {len(both)} ventilated with intensive care",
                  f"  episodes: one {sum(e == 1 for e in episodes)}, two {sum(e == 2 for e in episodes)}, three or "
                  f"more {sum(e >= 3 for e in episodes)}",
                  f"  hours in intensive care before the first intubation: {quartiles(before)}; none (intubated on "
                  f"arrival or before) {sum(b < 1 for b in before)}",
                  f"  hours in intensive care after the last extubation: {quartiles(after)}",
                  f"  ventilation within the intensive care spans in {inside} of {len(both)}; the share of intensive "
                  f"care ventilated: {quartiles(share)}"]
        print("\n".join(lines[-5:]), flush=True)
    (results("mimic-iv") / "ventilation-check.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
