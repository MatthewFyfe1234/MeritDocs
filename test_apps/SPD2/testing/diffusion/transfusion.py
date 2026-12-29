"""Restrictive transfusion as the diffusion case: a known-answer innovation (TRICC, 1999, and the trials after it: a
lower haemoglobin threshold is as safe), its adoption read from records already in the trace. Each first transfusion
(TRANSFUSION: its metric, and the selection's haemoglobin before it), restrictive where that haemoglobin is below
THRESHOLD. By year band (simulation.outcomes band): the median haemoglobin before and the restrictive share; by unit
(testing.diffusion.diffusion_units UNIT) and band, cells of MIN or more; and across the agents giving it, the exposure test
of testing.diffusion.diffusion_caregivers with the restrictive threshold as the practice.

   py -m testing.diffusion.transfusion <dataset>|all     writes the dataset's section of data/prospectingclaude/transfusion.txt"""

import statistics as st
import sys

from simulation import across
from testing.diffusion import diffusion_caregivers
from testing.diffusion.diffusion_units import UNIT
from simulation.outcomes import MIN, band, categorical, load, root
from simulation.scoring import shown, spearman

TRANSFUSION = {"mimic-iv-hospital": ("first transfusion", "haemoglobin before transfusion")}
THRESHOLD = 8.0                                          # g/dL; the restrictive trials' 7, the liberal 9 to 10


def before(M, dataset):
    """{project: the haemoglobin before its first transfusion}."""
    metric, lab = TRANSFUSION[dataset]
    out = {}
    for r in M["trace"]:
        if r.metric == metric and r.project in M["selections"]:
            h = root(M, r.project).get(lab)
            if isinstance(h, (int, float)):
                out[r.project] = h
    return out


def restrictive(M, dataset):
    return {p: int(h < THRESHOLD) for p, h in before(M, dataset).items()}


def run(dataset, say):
    M = load(dataset)
    hb = before(M, dataset)
    of = {p: b for p in hb if (b := band(M, dataset, p))}
    bands = sorted(set(of.values()))
    say(f"{dataset}: {len(hb)} first transfusions with the haemoglobin before; restrictive below {THRESHOLD} g/dL")
    cells = []
    for b in bands:
        v = [hb[p] for p in of if of[p] == b]
        cells.append(f"{b}: median {st.median(v):.1f}, restrictive {sum(x < THRESHOLD for x in v) / len(v):.0%} ({len(v)})")
    say("  by band: " + "; ".join(cells))
    index = {b: k for k, b in enumerate(bands)}
    ps = sorted(of)
    say(f"  rank correlation of band with the haemoglobin before {shown(spearman([index[of[p]] for p in ps], [hb[p] for p in ps]))}")
    if dataset in UNIT:
        unit = categorical(M, UNIT[dataset])
        table = {}
        for p in of:
            if p in unit:
                table.setdefault(unit[p], {}).setdefault(of[p], []).append(hb[p] < THRESHOLD)
        for u in sorted(table):
            row = [f"{sum(v) / len(v):.0%}" if len(v := table[u].get(b, [])) >= MIN else "-" for b in bands]
            if any(x != "-" for x in row):
                say(f"  {u}: " + " | ".join(row))
    diffusion_caregivers.run(dataset, say, restrictive, "restrictive")


def main(which):
    for dataset in TRANSFUSION:
        if which in ("all", dataset):
            with across("transfusion.txt", dataset, list(TRANSFUSION)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
