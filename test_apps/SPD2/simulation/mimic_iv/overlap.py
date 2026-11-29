"""How far the ICU nurse and the ICU hour overlap as contexts (2026-11-29, rebuilt): for each ICU stay with a nurse
named, the nurse (the first of the step's agents, as the agent context reads it) and the hour the stay became ready
(preparation.began, read as the hour context reads it); Cramer's V between them over the stays of nurses with
LEAST or more, the hours as they are. Little overlap means the two contexts carry different information.

   py -m simulation.mimic_iv.overlap      writes data/mimic-iv/prospectingclaude/mimic-overlap.txt"""

from collections import Counter

import business
import preparation
from business.analysis.forecasting import CONTEXTS
from simulation import results
from simulation.progress import Progress
from simulation.scoring import cramers_v

LEAST = 20


def main():
    M = business.load_model("mimic-iv")
    nurse = {}
    for r in M["trace"]:
        if r.step == "icu" and r.agents and r.project not in nurse:
            nurse[r.project] = min(r.agents)
    bar, hour = Progress("mimic-iv ICU stays", len(nurse)), {}
    for p in nurse:
        bar.step()
        t = preparation.began(M, p, "icu")
        if t:
            hour[p] = CONTEXTS["hour"](t)
    stays = Counter(nurse[p] for p in hour)
    kept = [p for p in hour if stays[nurse[p]] >= LEAST]
    v = cramers_v([(nurse[p], hour[p]) for p in kept])
    lines = [f"ICU stays with a nurse {len(nurse)}, an hour read for {len(hour)}; nurses with {LEAST}+ "
             f"{sum(k >= LEAST for k in stays.values())}, holding {len(kept)} stays",
             f"  the nurse against the hour the stay became ready: Cramer's V {v:.2f}" if v is not None else
             "  too few to read"]
    text = "\n".join(lines)
    print(text)
    (results("mimic-iv") / "mimic-overlap.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
