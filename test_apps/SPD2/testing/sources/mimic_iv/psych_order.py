"""Why the psychiatrist's Treat begins before Assess mental state in mimic-iv-hospital (2026-12-01; order-
mimic-iv-hospital.txt: 114 against, none agree). Treat begins when the service takes the patient on, Assess mental
state at a psychiatry consult: so a patient admitted to psychiatry, taken on at admission, would be treated before any
consult. Here the admissions with both steps recorded, split by the first service they were under (hosp/services):
psychiatry from the start, or another first and psychiatry by consult; for each, how often Assess mental state began
first (agree), the same day, or Treat first (against), as the order check counts them.

   py -m testing.sources.mimic_iv.psych_order      writes data/mimic-iv-hospital/prospectingclaude/psych-order.txt"""

import contextlib
import sys
from collections import Counter

import business
from simulation import results
from testing.sources.mimic_iv.roles_scope import table

DATASET = "mimic-iv-hospital"
ASSESS, TREAT = "psychiatrist-psychiatry-addiction-1", "psychiatrist-psychiatry-addiction-2"


def main():
    M = business.load_model(DATASET)
    began = {}
    for r in M["trace"]:
        if r.metric == "duration" and r.step in (ASSESS, TREAT):
            began.setdefault(r.project, {})[r.step] = str(r.time)
    both = {h: t for h, t in began.items() if len(t) == 2}
    first = {}
    for r in table("hosp/services"):
        h = r["hadm_id"]
        if h in both and (h not in first or r["transfertime"] < first[h][0]):
            first[h] = (r["transfertime"], r["curr_service"])
    counts = {"psychiatry from the start": Counter(), "another service first": Counter()}
    for h, t in both.items():
        group = "psychiatry from the start" if first.get(h, ("", ""))[1] == "PSYCH" else "another service first"
        a, b = t[ASSESS][:10], t[TREAT][:10]
        counts[group]["same day" if a == b else "agree" if a < b else "against"] += 1
    print(f"{DATASET}: Assess mental state before Treat, the {len(both)} admissions with both recorded, by the "
          "first service; agree / same day / against")
    for group, c in counts.items():
        print(f"  {group:28} {c['agree']} / {c['same day']} / {c['against']}")


if __name__ == "__main__":
    from simulation.prospecting import Tee
    with open(results(DATASET) / "psych-order.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
