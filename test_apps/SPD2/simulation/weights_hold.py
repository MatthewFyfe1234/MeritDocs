"""Whether a step's weights mean something (2026-12-20), for SNN's white box, "every weight is the effect of a descriptor".
Each step with LEAST records or more is fitted by itself: the log of its time on what bears on it (simulation.neural
Inputs, as the model reads it), a category against the commonest of its descriptor, numbers over their spread, lightly
held in. A weight is clear where it is over twice its standard error.

   holds      the weights clear in one half, read in the other: how many keep their sign, and how much of their size is
              left (the slope through zero, short of 1 partly as the clear ones were picked for being large). The halves:
              at random by project; by date; and by client (simulation.identification CLIENT), half of them each
   recovered  the step's weights as fitted taken as true, its times made again from them with the misses dealt afresh:
              of the weights that were clear, how many come back with their sign, and their median miss as a share of
              their size, for descriptors that stand apart and for those TIED, which the step's others explain by half
              or more

   py -m simulation.weights_hold <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/weights-hold.txt"""

import random
import statistics as st
import sys

import numpy as np

from simulation import across
from simulation.agent_view import units
from simulation.identification import CLIENT
from simulation.neural import Inputs
from simulation.outcomes import PAPERWORK, half, load
from simulation.progress import Progress

LEAST, TIED, WORLDS, HOLD = 200, 0.5, 20, 1.0
RUNS = {"washington": "days", "sf-buildings": "days", "taipei": "days", "scales": "duration", "moodle": "work",
        "msha": "hours", "bpic2012": "work",
        "mimic-iv-hospital": "duration", "nyc-trees": "days", "hot": "work",     # 2026-12-22
        "cincinnati-fleet": "downtime hours", "llm-training": "minutes"}           # 2026-12-23


def fit(X, y):
    """(the weights, their standard errors, the residuals), an intercept held apart."""
    Z, t = X - X.mean(0), y - y.mean()
    A = np.linalg.inv(Z.T @ Z + HOLD * np.eye(X.shape[1]))
    b = A @ (Z.T @ t)
    e = t - Z @ b
    s2 = float(e @ e) / max(len(y) - X.shape[1] - 1, 1)
    return b, np.sqrt(np.maximum(s2 * np.diag(A @ (Z.T @ Z) @ A), 1e-12)), e


def table(inputs, ps, s):
    """The step's inputs with the columns that vary, each category against its descriptor's commonest."""
    X = inputs.rows([(p, s) for p in ps]).astype(float)
    count, common = X.sum(0), {}
    for c, j in inputs.at.items():
        if c[0] == "is" and count[j] > count[common.get(c[:-1], j)] - 1:
            common[c[:-1]] = j
    least = 10                                           # records with and without, for a column to be read
    keep, seen = [], set()
    for c, j in sorted(inputs.at.items(), key=lambda x: x[1]):
        one = X[:, j]
        varies = np.count_nonzero(one != one[0]) >= least and len(one) - np.bincount(
            np.unique(one, return_inverse=True)[1]).max() >= least
        if c[0] != "step" and j not in common.values() and varies and (k := one.tobytes()) not in seen:
            seen.add(k)
            keep.append(j)
    return X[:, keep]


def run(dataset, say):
    metric, M = RUNS[dataset], load(dataset)
    by, when = {}, {}
    for p, s, _, t, v in units(M, metric, field=None):
        if s not in PAPERWORK.get(dataset, ()):
            by.setdefault(s, []).append((p, np.log(v)))
            when[p, s] = t
    by = {s: v for s, v in sorted(by.items()) if len(v) >= LEAST}
    inputs = Inputs(M, metric, [(p, s) for s, v in by.items() for p, _ in v], bears=True)
    halves = {"random": lambda p, s, cut: half(p), "date": lambda p, s, cut: when[p, s] < cut}
    if dataset in CLIENT:
        client = CLIENT[dataset][1](M)
        names = sorted({str(client(p)) for v in by.values() for p, _ in v})
        one = set(random.Random(0).sample(names, len(names) // 2))
        halves["client"] = lambda p, s, cut: str(client(p)) in one
    held, back = {k: [] for k in halves}, {"apart": [], "tied": []}
    bar, weights, clear = Progress(f"{dataset} steps", len(by)), 0, 0
    for s, v in by.items():
        bar.step()
        ps, y = [p for p, _ in v], np.array([x for _, x in v])
        X = table(inputs, ps, s)
        if not X.shape[1] or len(y) < 3 * X.shape[1]:
            continue
        b, se, e = fit(X, y)
        sure = np.abs(b) > 2 * se
        weights, clear = weights + len(b), clear + int(sure.sum())
        cut = sorted(when[p, s] for p in ps)[len(ps) // 2]
        for name, first in halves.items():
            at = np.array([first(p, s, cut) for p in ps])
            if min(at.sum(), (~at).sum()) < max(LEAST // 2, 2 * X.shape[1]):
                continue
            there = [(np.ptp(X[h], axis=0) > 0) for h in (at, ~at)]
            both = there[0] & there[1]                   # a descriptor that varies in both
            if not both.any():
                continue
            fits = [fit(X[h][:, both], y[h]) for h in (at, ~at)]
            for (b1, se1, _), (b2, *_) in (fits, fits[::-1]):
                k = np.abs(b1) > 2 * se1
                held[name] += list(zip(b1[k].tolist(), b2[k].tolist()))
        if sure.any():
            Z = X - X.mean(0)
            explained = []
            for j in range(X.shape[1]):
                rest = np.delete(Z, j, 1)
                if rest.shape[1]:
                    left = fit(rest, Z[:, j])[2]
                    explained.append(1 - float(left @ left) / float(Z[:, j] @ Z[:, j]))
                else:
                    explained.append(0.0)
            rng = np.random.default_rng(0)
            for _ in range(WORLDS):
                made, *_ = fit(X, Z @ b + e[rng.permutation(len(e))])
                for j in np.flatnonzero(sure):
                    back["tied" if explained[j] >= TIED else "apart"].append((b[j], made[j]))
    say(f"{dataset} {metric}: {len(by)} steps with {LEAST}+ records, {weights} weights, {clear} clear")
    for name, v in held.items():
        if len(v) < 10:
            say(f"  halves by {name}: {len(v)} clear weights in both, too few")
            continue
        slope = sum(a * b for a, b in v) / sum(a * a for a, _ in v)
        # the halves are two readings of the same steps: the interval is over the weights, taken as separate
        rng, wide = random.Random(0), []
        for _ in range(500):
            w = rng.choices(v, k=len(v))
            wide.append(st.fmean(a * b > 0 for a, b in w))
        wide.sort()
        say(f"  halves by {name}: {len(v)} clear in one, {st.fmean(a * b > 0 for a, b in v):.0%} keep their sign in the "
            f"other ({wide[12]:.0%} to {wide[487]:.0%}), {slope:.0%} of their size left")
    for name, v in back.items():
        if v:
            say(f"  recovered, {name}: {len(v) // WORLDS} weights, the sign in {st.fmean(a * b > 0 for a, b in v):.0%}, "
                f"missed by {st.median(abs(b - a) / abs(a) for a, b in v):.0%} of their size")


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"weights_hold: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("weights-hold.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
