"""The discharge-hour lever: a step's residual against the model's forecast (simulation.outcomes residuals, every
project step), by the hour of the decision that releases it (LEVER: the step, and the metric whose record's time is
the decision, MIMIC-IV's destination, dated at the last discharge order). The median residual by band of hours, and
the rank correlation of hour with residual, against the hours shuffled among like cases (SHUFFLES times), the share
of shuffles correlating as far from none (p).

   py -m testing.forecasting.discharge_hour <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/discharge-hour.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import OUTCOMES, like, load, residuals
from simulation.scoring import shown, spearman

LEVER = {"mimic-iv-hospital": ("bed-manager-patient-access-bed-management-4", "destination")}
BANDS = ((0, 11, "before 11"), (11, 14, "11 to 14"), (14, 17, "14 to 17"), (17, 24, "17 on"))
SHUFFLES = 200


def run(dataset, say):
    M = load(dataset)
    step, decision = LEVER[dataset]
    hour = {}
    for r in M["trace"]:
        if r.metric == decision and r.time:
            t = str(r.time)
            hour[r.project] = int(t[11:13]) + int(t[14:16]) / 60
    rows = [(p, hour[p], e) for p, s, _, e in residuals(M, dataset, field=None) if s == step and p in hour]
    if len(rows) < 30:
        say(f"{dataset}: {len(rows)} projects with {step} and its decision's hour, too few")
        return
    say(f"{dataset} {step}: {len(rows)} projects; median ratio to forecast by the decision's hour")
    for lo, hi, name in BANDS:
        v = [e for _, h, e in rows if lo <= h < hi]
        if v:
            say(f"  {name}: {math.exp(st.median(v)):.2f} ({len(v)})")
    real = spearman([h for _, h, _ in rows], [e for *_, e in rows])
    groups = {}
    for k, (p, _, _) in enumerate(rows):
        groups.setdefault(like(M, dataset, p), []).append(k)
    rng, beat = random.Random(0), 0
    for n in range(SHUFFLES):
        if n % 50 == 0:
            print(f"  shuffles {n} of {SHUFFLES}", flush=True)
        hours = [h for _, h, _ in rows]
        for ks in groups.values():
            hs = [hours[k] for k in ks]
            rng.shuffle(hs)
            for k, h in zip(ks, hs):
                hours[k] = h
        rho = spearman(hours, [e for *_, e in rows])
        beat += rho is not None and abs(rho) >= abs(real)
    say(f"  rank correlation of hour with ratio {shown(real)}; hours shuffled among like cases as far in {beat} of "
        f"{SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in LEVER:
        if which in ("all", dataset):
            with across("discharge-hour.txt", dataset, list(LEVER)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
