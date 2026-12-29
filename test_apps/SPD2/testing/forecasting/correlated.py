"""Steps that run long together (added 2026-11-28): the model draws each step's samples independently and sums them,
though a project slow at one step tends to be slow at the others, so the summed spread may be too narrow. At the
start of each project whose steps run one after another (simulation.unfolding, start), its whole value from the
step forecasts summed three ways:

   independent   as the model does, each step drawn on its own
   together      every step at the same quantile (comonotone), the widest the steps can give
   fitted        a shared factor: each step's quantile from a normal shared with weight rho and its own, rho the
                 correlation of the normal scores of where each pair of a project's steps fell in their forecasts,
                 each step's mean taken out first, over the projects finished before this one began (20 or more,
                 else independent; until 2026-12-16 those begun before it, some not yet finished)

Typical error and the share over at r 0.5, 0.8 and 0.9 (nominal 0.50, 0.20, 0.10), each on the same projects.

   py -m testing.forecasting.correlated <dataset>|all     writes the dataset's section of data/prospectingclaude/correlated.txt"""

import bisect
import math
import random
import statistics as st
import sys
from statistics import NormalDist

from business.analysis.forecasting import percentile
from simulation import across, unfolding
from simulation.scoring import beyond, error

N = NormalDist()
RS = (0.5, 0.8, 0.9)
SAMPLES = 1000
LEAST = 20
RUNS = {"levy": ("hours", None, None), "moodle": ("turnaround", 500, None), "bpic2012": ("turnaround", 500, None),
        "scales": ("duration", 500, None), "sf-buildings": ("days", 500, None),
        "dslib-construction": ("cost", None, None),
        "cincinnati-fleet": ("days", 500, None), "llm-training": ("minutes", None, None)}    # 2026-12-23


def score_at(samples, actual):
    """Where actual falls in the samples, as a normal score (the quantile kept off 0 and 1)."""
    xs = sorted(samples)
    u = (bisect.bisect_left(xs, actual) + bisect.bisect_right(xs, actual)) / 2 / len(xs)
    return N.inv_cdf(min(max(u, 0.5 / len(xs)), 1 - 0.5 / len(xs)))


def run(dataset):
    metric, limit, merge = RUNS[dataset]
    rows = unfolding.unfolding(dataset, metric, limit, merge=merge, start=True, keep={0})   # the start alone kept
    rng = random.Random(0)
    # each project's normal scores, by step, from its steps' actuals against their forecasts; the correlation then
    # read over the earlier projects with each step's mean taken out first, so steps all running long together (a
    # shared bias, as in the forward folds) is not read as their running together (2026-11-28; before, the raw
    # products, which a bias inflates)
    scores = {}
    for _, _, _, i, d in rows:
        if d.get("actuals") is None or len(d["rest"]) < 2:
            continue
        scores[i] = {s: score_at(xs, a) for s, xs, a in zip(d["steps"], d["rest"], d["actuals"])}
    start, end = ({r[3]: r[4][x] for r in rows} for x in ("start", "end"))
    order = sorted((i for i in scores if end.get(i) is not None), key=lambda i: end[i])

    def rho(i):
        if start.get(i) is None:
            return 0.0
        before = [j for j in order if end[j] < start[i]]
        if len(before) < LEAST:
            return 0.0
        by_step = {}
        for j in before:
            for s, z in scores[j].items():
                by_step.setdefault(s, []).append(z)
        mean = {s: st.mean(v) for s, v in by_step.items()}
        centred = [{s: z - mean[s] for s, z in scores[j].items()} for j in before]
        var = st.mean(z * z for c in centred for z in c.values())
        cov = [c[a] * c[b] for c in centred for x, a in enumerate(c) for b in list(c)[x + 1:]]
        return max(0.0, min(0.99, st.mean(cov) / var)) if cov and var > 1e-12 else 0.0

    arms = {"independent": [], "together": [], "fitted": []}
    used = []
    for _, actual, f, i, d in rows:
        steps = [sorted(s) for s in d["rest"]]
        if len(steps) < 2:
            continue
        r = rho(i)
        used.append(r)
        together = [sum(s[min(len(s) - 1, k * len(s) // SAMPLES)] for s in steps) for k in range(SAMPLES)]
        fitted = []
        for _ in range(SAMPLES):
            z0 = rng.gauss(0, 1)
            fitted.append(sum(s[min(len(s) - 1, int(N.cdf(math.sqrt(r) * z0 + math.sqrt(1 - r) * rng.gauss(0, 1))
                                                    * len(s)))] for s in steps))
        for name, samples in (("independent", f["model"]), ("together", together), ("fitted", fitted)):
            arms[name].append((actual, {q: percentile(samples, q) for q in RS}))
    print(f"{dataset} {metric}: {len(arms['independent'])} projects of two or more steps run one after another, "
          f"forecast at the start; rho fitted median {st.median(used) if used else 0:.2f}; typical error, over at r "
          f"0.5 / 0.8 / 0.9 (nominal 0.50 / 0.20 / 0.10)")
    for name, xs in arms.items():
        if not xs:
            continue
        err = st.median(error(a, q[0.5]) for a, q in xs)
        over = " / ".join(f"{sum(beyond(a, q[r]) for a, q in xs) / len(xs):.2f}" for r in RS)
        print(f"  {name}: {err:.0%}, over {over}", flush=True)


def main(which):
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("correlated.txt", dataset, list(RUNS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
