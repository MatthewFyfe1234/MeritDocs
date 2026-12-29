"""Departures and knowledge loss: agents with MIN or more project steps in a year band (simulation.outcomes band) and
none in any later band have left. At each step and pair of consecutive bands, the share of the step's work in the
first band done by agents who then left, and the change in the step's median residual against the model's forecast
(simulation.outcomes residuals) from that band to the next; across step-bands with STEP or more in each, the rank
correlation of the leavers' share with the change (positive where steps run longer after their agents leave), and the
change where the share is above its median against below. Coarse: the work's mix changes across bands too.

   py -m testing.agents.departures <dataset>|all     writes the dataset's section of data/prospectingclaude/departures.txt"""

import math
import statistics as st
import sys

from simulation import across, each
from simulation.outcomes import MIN, OUTCOMES, band, load, residuals
from simulation.scoring import shown, spearman

STEP = 30


def run(dataset, say):
    M = load(dataset)
    rows = [(p, s, who, e, b) for p, s, who, e in residuals(M, dataset) if (b := band(M, dataset, p))]
    bands = sorted({b for *_, b in rows})
    count = {}
    for _, _, who, _, b in rows:
        count[(who, b)] = count.get((who, b), 0) + 1
    left = {(a, b) for (a, b), n in count.items() if n >= MIN and b != bands[-1]
            and not any(count.get((a, c), 0) for c in bands[bands.index(b) + 1:])}
    at = {}
    for _, s, who, e, b in rows:
        at.setdefault((s, b), []).append((e, (who, b) in left))
    pairs = []
    for b, c in zip(bands, bands[1:]):
        for s in {s for s, x in at if x == b}:
            now, nxt = at.get((s, b), []), at.get((s, c), [])
            if len(now) >= STEP and len(nxt) >= STEP:
                pairs.append((sum(g for _, g in now) / len(now), st.median(e for e, _ in nxt) - st.median(e for e, _ in now)))
    if len(pairs) < 10:
        say(f"{dataset}: {len(pairs)} step-bands with {STEP}+ in a band and the next, too few")
        return
    cut = st.median(x for x, _ in pairs)
    hi, lo = [d for x, d in pairs if x > cut], [d for x, d in pairs if x <= cut]
    say(f"{dataset} {OUTCOMES[dataset]['metric']}: {len(left)} agent-bands followed by leaving; {len(pairs)} step-bands; "
        f"rank correlation of the leavers' share with the change by the next band {shown(spearman(*zip(*pairs)))}; "
        f"median change, more leavers {math.exp(st.median(hi)):.2f} times ({len(hi)}), fewer "
        f"{math.exp(st.median(lo)):.2f} ({len(lo)})")


def main(which):
    def act(dataset):
        with across("departures.txt", dataset, list(OUTCOMES)):
            run(dataset, lambda s="": print(s, flush=True))
    each([d for d in OUTCOMES if which in ("all", d)], act)


if __name__ == "__main__":
    main(sys.argv[1])
