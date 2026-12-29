"""A stronger whole-project baseline: a regression on the project's information as a whole, against the model and
   the matched baseline. The matched baseline (simulation.evaluation.baseline) forecasts a project only from past
   projects matching it in every categorical value and node, so a rare combination has nothing to match and the rest
   are split thin. This one fits every past project at once: the log of the project's value on its numerical
   descriptors (standardised, with whether each is present), each categorical value held by at least LEAST past
   projects (the MOST most common), and each node's count, by least squares with a ridge penalty RIDGE, the spread its
   residuals held out in GROUPS parts of the past, so not read from the very projects it was fitted to. The forecast
   at r is the fit plus the residuals' r quantile, on the log scale.

   Whether the step structure adds beyond a flat model given the same information. Read against a saved run, contexts
   off (simulation.descriptors' descriptors-on-<metric>.json): its projects, each fitted on that run's fold, the
   projects whole by then (forward in time), or where the folds are the others, on the others in PARTS parts by id, a
   tenth held out at a time (refitting for every project too slow without numpy; the regression so learns from 90% of
   the others, the model from all).

   On the projects all three forecast: typical error and share over at r 0.8; how often the model's median is closer
   to the actual than the regression's, with the sign test.

   With the difference in typical error between the model and the regression, a 95% interval resampling the
   projects (2026-12-08).

   py -m testing.forecasting.flat_baseline <dataset>|all    writes the dataset's section of data/prospectingclaude/flat-baseline.txt"""

import json
import math
import sys

import business
import preparation
from business.structure.derivation import derive
from simulation import across, evaluation, results
from simulation.descriptors import RUNS
from simulation.progress import Progress, records_by_project
from simulation.prospecting import pct, two
from simulation.scoring import beyond, sign_test, typical

LEAST, MOST, RIDGE, GROUPS, PARTS = 5, 200, 1.0, 5, 10


def features(info, kinds):
    """{feature: value} of a project's information (simulation.evaluation.whole): each numerical descriptor's sum
       and its presence, each categorical value, each node's count."""
    D, n = info
    f = {}
    for key, vs in D.items():
        if kinds.get(key) == "numerical":
            f[("num", key)] = float(sum(vs))
            f[("has", key)] = 1.0
        else:
            for v in vs:
                f[("cat", key, str(v))] = 1.0
    for x, c in n.items():
        f[("node", x)] = float(c)
    return f


def solve(A, b):
    """x with A x = b, A symmetric positive definite (Cholesky); None where it is not."""
    d = len(A)
    L = [[0.0] * d for _ in range(d)]
    for i in range(d):
        Li = L[i]
        for j in range(i + 1):
            Lj = L[j]
            s = A[i][j] - sum(Li[k] * Lj[k] for k in range(j))
            if i == j:
                if s <= 0:
                    return None
                Li[i] = math.sqrt(s)
            else:
                Li[j] = s / Lj[j]
    y = [0.0] * d
    for i in range(d):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * d
    for i in reversed(range(d)):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, d))) / L[i][i]
    return x


class Fit:
    """The regression fitted on rows [(features, value)], the values above zero; .quantile(features, r)."""

    def __init__(self, rows):
        rows = [(f, math.log(y)) for f, y in rows if y > 0]
        self.ok = len(rows) >= 10
        if not self.ok:
            return
        counts = {}
        for f, _ in rows:
            for k in f:
                counts[k] = counts.get(k, 0) + 1
        cats = sorted((k for k in counts if k[0] == "cat" and counts[k] >= LEAST), key=lambda k: -counts[k])[:MOST]
        cols = [k for k in sorted(counts, key=str) if k[0] != "cat"] + cats
        self.index = {k: j + 1 for j, k in enumerate(cols)}       # 0, the intercept
        self.scale = {}
        for k in cols:
            if k[0] in ("num", "node"):
                vs = [f[k] for f, _ in rows if k in f]
                m = sum(vs) / len(vs) if k[0] == "num" else 0.0   # a node's count kept at zero where absent
                sd = math.sqrt(sum((v - m) ** 2 for v in vs) / len(vs)) or 1.0
                self.scale[k] = (m, sd)
        d = len(cols) + 1
        groups = [([[0.0] * d for _ in range(d)], [0.0] * d) for _ in range(GROUPS)]
        coded = [(self.code(f), y) for f, y in rows]
        for n, (x, y) in enumerate(coded):
            A, b = groups[n % GROUPS]
            for a, va in x:
                b[a] += va * y
                Aa = A[a]
                for c, vc in x:
                    Aa[c] += va * vc
        total = [[sum(g[0][i][j] for g in groups) for j in range(d)] for i in range(d)]
        tb = [sum(g[1][i] for g in groups) for i in range(d)]

        def fitted(A, b):
            A = [row[:] for row in A]
            for j in range(1, d):
                A[j][j] += RIDGE
            return solve(A, b)

        self.beta = fitted(total, tb)
        if self.beta is None:
            self.ok = False
            return
        held = []                                         # residuals of each group from a fit without it
        for g, (A, b) in enumerate(groups):
            beta = fitted([[total[i][j] - A[i][j] for j in range(d)] for i in range(d)],
                          [tb[i] - b[i] for i in range(d)])
            if beta is None:
                continue
            held += [y - sum(beta[a] * v for a, v in x) for n, (x, y) in enumerate(coded) if n % GROUPS == g]
        self.residuals = sorted(held) or [0.0]

    def code(self, f):
        """The features as [(column, value)], the intercept first, scaled; those not fitted left out."""
        out = [(0, 1.0)]
        for k, v in f.items():
            j = self.index.get(k)
            if j is None:
                continue
            m, sd = self.scale.get(k, (0.0, 1.0))
            out.append((j, (v - m) / sd))
        return out

    def quantile(self, f, r):
        mu = sum(self.beta[a] * v for a, v in self.code(f))
        q = self.residuals[min(len(self.residuals) - 1, int(r * len(self.residuals)))]
        return math.exp(min(mu + q, 700))


def run(dataset, metric):
    path = results(dataset) / f"descriptors-on-{metric}.json"
    if not path.is_file():
        print(f"{dataset}: no saved run {path.name}")
        return
    saved = json.loads(path.read_text(encoding="utf-8"))
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    own = records_by_project(M["trace"])
    done = {}                                             # each project's delivered value, as the evaluation reads it
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) and d.value \
                and metric in d.value:
            done[i] = d.value[metric]
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    info = lambda i: features(evaluation.whole(M["selections"][i], M["uses"].get(metric)), kinds)
    timed = given.get("folds", {}).get("kind", "others") == "time"
    closed = {f.name: f.closed for f in preparation.folds(M, given)} if timed else {}
    ids = sorted(done)
    part = {p: k % PARTS for k, p in enumerate(ids)}
    fits, tested = {}, []
    bar = Progress(f"{dataset} flat baseline", len(saved["projects"]))
    for p in saved["projects"]:
        bar.step()
        i = p["project"]
        key = p["fold"] if timed else part.get(i)
        if key not in fits:
            train = sorted(closed.get(key, ())) if timed else [q for q in ids if part[q] != key]
            fits[key] = Fit([(info(q), done[q]) for q in train if q in done and isinstance(done[q], (int, float))])
        fit = fits[key]
        flat = {r: fit.quantile(info(i), r) for r in evaluation.RS} if fit.ok and i in M["selections"] else None
        m = {float(r): v for r, v in p["model"].items()}
        b = {float(r): v for r, v in p["baseline"].items()}
        tested.append((p["actual"], m, b, flat))
    every = [t for t in tested if t[1].get(0.5) is not None and t[2].get(0.5) is not None and t[3]]
    print(f"{dataset} {metric}: {len(tested)} projects from {path.name}; forecast by the model "
          f"{sum(t[1].get(0.5) is not None for t in tested)}, the matched baseline "
          f"{sum(t[2].get(0.5) is not None for t in tested)}, the regression {sum(bool(t[3]) for t in tested)}")
    side = lambda ps, k: (pct(typical([(a, f[k][0.5]) for a, *f in ps])),
                          two(sum(beyond(a, f[k][0.8]) for a, *f in ps) / len(ps)) if ps else "-")
    if every:
        cells = [f"{name} {e} ({o})" for name, k in (("model", 0), ("matched", 1), ("regression", 2))
                 for e, o in [side(every, k)]]
        print(f"  on the {len(every)} all three forecast: " + " | ".join(cells))
    pair = [t for t in tested if t[1].get(0.5) is not None and t[3]]
    if pair:
        cells = [f"{name} {e} ({o})" for name, k in (("model", 0), ("regression", 2)) for e, o in [side(pair, k)]]
        closer = sum(abs(a - m[0.5]) < abs(a - f[0.5]) for a, m, _, f in pair)
        further = sum(abs(a - m[0.5]) > abs(a - f[0.5]) for a, m, _, f in pair)
        print(f"  on the {len(pair)} the model and the regression forecast: " + " | ".join(cells) +
              f"; the model's median closer in {closer}, the regression's in {further}, sign test p "
              f"{sign_test(closer, further):.3g}")
        # the difference in typical error with its 95% interval, the projects resampled (2026-12-08)
        from simulation.scoring import error, interval, median
        diff = lambda cs: median([error(a, m[0.5]) for a, m, _, _ in cs]) - median([error(a, f[0.5])
                                                                                   for a, _, _, f in cs])
        lo, hi = interval(pair, diff)
        print(f"  model less regression: {diff(pair):+.1%}, 95% interval {lo:+.1%} to {hi:+.1%}")


def main(which):
    for dataset, metric, _ in RUNS:
        if which in ("all", dataset):
            with across("flat-baseline.txt", dataset, [d for d, *_ in RUNS]):
                run(dataset, metric)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
