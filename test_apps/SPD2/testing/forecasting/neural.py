"""A conventional neural network beside the model (2026-12-18). The dates cut in half (simulation.agent_view View): both
learn from the steps ended by the cut and forecast the second half's steps done by one agent alone, CAP evenly spaced.
The network is given what the model is: the step, the descriptors and node counts the metric uses (simulation.hooks
reads), categories with RARE projects or more; two hidden layers of WIDTH, trained on the log of the value for the
levels 0.5 and 0.8 (the pinball loss, Adam), stopped when a tenth of the past's projects held aside no longer gain,
SEEDS of them averaged. Scored on the steps every forecast covers:

   median       the step's past median, and its 0.8 quantile
   model        the model's forecast, everyone's records; "with the agent", in the agent's own context
   network      the network; "with the agent", who does the step given to it as well
   typical error (median |actual - forecast| / forecast), ratio error, and the share over at r 0.8 (0.20 right); the
   network's typical error less the model's with its 95% interval over the projects resampled

"added" asks what a new option does to the forecasts already there. An option is a node of the specification (OPTIONS
of them, the commonest in 5% to 40% of the past's projects): the past without the projects that have it, then with
them, and the second half's steps of projects without it, ADDED of them, forecast either way:

   moved        the median change in the forecast, |log after / before|
   error        the typical error before and after; and on the projects with the option, after
   of the model; of the network trained again from the start; of the same trained on only the new projects' records,
   the cheap way, which is where a network forgets; and, as the yardstick, of the network trained again on the same
   records from another start

"lead" asks where the network's lead comes from, four networks crossing what is seen with how it is learnt:

   sees         the whole selection at every step; or only what bears on the step, as the model reads it
   learnt       the steps together, one network; or each apiece, from its own records as the model's fits are (ALONE or
                more)

"projects" asks whether the lead carries to the whole project: the evaluation run as it is (simulation.evaluation, its
folds, its accumulation along the process, contexts off), the steps' forecasts the model's, then the network's, seeing
either; the whole-project baseline beside them.

"trees" adds gradient-boosted trees (Boosted) to the first comparison, its section "<dataset> trees"; "deep" the same
with more capacity (depth 7, up to 2,000 rounds), its section "<dataset> trees deep"; each states the trees kept.

"held" (2026-12-22, after a review: the network forecasts each step better than the model, so an agent's strength read
against the model may be case mix the model misses): every second-half step done by one agent alone (no cap), PAPERWORK
left out, its log ratio to the model's forecast and to the network's, both from the same past; each agent's median in
two random halves of the projects (simulation.outcomes half), agents with 10 or more in each, the rank correlation
between halves against the labels shuffled at each step (testing.agents.effects_hold), read against either forecast. Pass
mark, fixed before its first run: where against the model p is 0.05 or under, against the network it is too.

   py -m testing.forecasting.neural <dataset>|all [added|lead|projects|trees|held]     writes the dataset's section of
                              data/prospectingclaude/neural.txt (neural-added.txt, neural-lead.txt, neural-projects.txt,
                              neural-held.txt)"""

import math
import statistics as st
import sys
import zlib

import numpy as np

import business
from business.analysis.forecasting import bearing, descriptor_values, numbers
from business.implementation.sampling import SAMPLES
from simulation import across, evaluation, evenly
from simulation.agent_view import View, read
from testing.agents.allocation import RUNS
from simulation.descriptors import RUNS as WHOLE
from simulation.hooks import forecasting, reads
from simulation.progress import Progress
from simulation.scoring import error, interval, over, q, ratio, sign_test, typical

CAP, RARE, WIDTH, SEEDS, EPOCHS, PATIENCE, BATCH = 1500, 20, 64, 3, 60, 6, 256
ALONE = 50                                               # a step's records for a network of its own
TRY = set()                                              # "trees": boosted trees beside the network (see main)
OPTIONS, ADDED = 3, 300
LEVELS = np.array([0.5, 0.8])


class Inputs:
    """What the network is given of a project step, as numbers, read from the past's projects alone: each step and
       category its own column, numbers on a log scale where none is negative, scaled, with a column for a missing one."""

    def __init__(self, M, metric, keys, who=None, bears=False):
        """bears: only what the model reads at the step (business.analysis.forecasting distribution: the nodes it
           serves and their ancestors, and those bearing on it), not the whole selection (2026-12-18)."""
        self.M, self.S, self.uses, self.bears = M, M["selections"], set(reads(M, metric)), bears
        descriptors = {(x.id, d.name): d for x in M["T"].nodes.values() for d in x.descriptors}
        self.kinds = {k: descriptors[k].kind for k in self.uses if k in descriptors}
        self.informs = {k: descriptors[k].steps for k in self.kinds} if bears else {}
        self.also, self.kept = {}, {}                    # the step's nodes from elsewhere; what each project reads
        self.at, cats, nums = {}, {}, {}
        for s in sorted({s for _, s in keys}):
            self.at[("step", s)] = len(self.at)
            if bears:
                self.also[s] = bearing(s, M["T"], M["uses"].get(metric))
        for p, s in sorted(keys) if bears else [(p, None) for p in sorted({p for p, _ in keys})]:
            c, n = self.read(p, s)
            for k in c:
                cats.setdefault(k, set()).add(p)
            for k, v in n.items():
                nums.setdefault(k, []).append(v)
        for k in sorted((k for k, ps in cats.items() if len(ps) >= RARE), key=str):
            self.at[k] = len(self.at)
        self.scale = {}
        for k in sorted((k for k, v in nums.items() if len(v) >= RARE), key=str):
            v = nums[k]
            log = min(v) >= 0
            v = [math.log1p(x) if log else x for x in v]
            self.scale[k] = (log, st.mean(v), st.pstdev(v) or 1.0)
            self.at[k], self.at[(k, "missing")] = len(self.at), len(self.at) + 1
        if who:                                          # the agents with RARE steps or more
            count = {}
            for w in who.values():
                count[w] = count.get(w, 0) + 1
            for w in sorted(w for w, n in count.items() if n >= RARE):
                self.at[("agent", w)] = len(self.at)

    def read(self, p, s):
        """(the project's categories, its numbers by descriptor, summed over instances, and node counts), at the step
           where only what bears on it is read."""
        key = (p, s) if self.bears else p
        if key not in self.kept:
            if self.bears:
                D = descriptor_values(s, p, self.S, self.M["mu"], self.also.get(s, frozenset()))
                count = numbers(s, p, self.S, self.M["mu"])
            else:
                D, count = {}, {}
                for x in self.S[p].instances.values():
                    count[x.node] = count.get(x.node, 0) + 1
                    for d, v in x.values.items():
                        D.setdefault((x.node, d), []).append(v)
            cats, nums = set(), {("count", n): c for n, c in count.items() if n in self.uses}
            for k, vs in D.items():
                if self.informs.get(k) is not None and s not in self.informs[k]:
                    continue
                kind = self.kinds.get(k)
                if kind == "categorical":
                    cats |= {("is", *k, str(v)) for v in vs if v is not None}
                elif kind == "numerical" and (vs := [v for v in vs if isinstance(v, (int, float))]):
                    nums[k] = sum(vs)
            self.kept[key] = cats, nums
        return self.kept[key]

    def rows(self, keys, who=None):
        X = np.zeros((len(keys), len(self.at)), dtype=np.float32)
        for k, (p, s) in enumerate(keys):
            cats, nums = self.read(p, s)
            for c in [("step", s), *cats, *([("agent", who[(p, s)])] if who and (p, s) in who else [])]:
                if c in self.at:
                    X[k, self.at[c]] = 1
            for c, (log, mean, sd) in self.scale.items():
                v = nums.get(c, 0 if c[0] == "count" else None)
                if v is None:
                    X[k, self.at[(c, "missing")]] = 1
                else:                                    # no further out than the past's own range, about
                    X[k, self.at[c]] = max(-5.0, min(5.0, ((math.log1p(max(v, 0)) if log else v) - mean) / sd))
        return X


class Network:
    def __init__(self, wide, seed):
        self.rng = np.random.default_rng(seed)
        sizes = [wide, WIDTH, WIDTH, len(LEVELS)]
        self.P = [x for a, b in zip(sizes, sizes[1:]) for x in (
            self.rng.normal(0, math.sqrt(2 / a), (a, b)).astype(np.float32), np.zeros(b, dtype=np.float32))]
        self.m, self.v, self.t = [np.zeros_like(x) for x in self.P], [np.zeros_like(x) for x in self.P], 0

    def out(self, X, keep=None):
        for k in range(0, 6, 2):
            if keep is not None:
                keep.append(X)
            X = X @ self.P[k] + self.P[k + 1]
            if k < 4:
                X = np.maximum(X, 0)
        return X

    def step(self, X, y, rate):
        layers = []
        e = y[:, None] - self.out(X, layers)
        g = (np.where(e > 0, -LEVELS, 1 - LEVELS) / len(y)).astype(np.float32)
        grads = [None] * 6
        for k in (4, 2, 0):
            grads[k], grads[k + 1] = layers[k // 2].T @ g, g.sum(0)
            if k:
                g = (g @ self.P[k].T) * (layers[k // 2] > 0)
        self.t += 1
        for k, d in enumerate(grads):
            self.m[k] = 0.9 * self.m[k] + 0.1 * d
            self.v[k] = 0.999 * self.v[k] + 0.001 * d * d
            self.P[k] = self.P[k] - rate * (self.m[k] / (1 - 0.9 ** self.t)) / (
                np.sqrt(self.v[k] / (1 - 0.999 ** self.t)) + 1e-8)

    def loss(self, X, y):
        e = y[:, None] - self.out(X)
        return float(np.maximum(LEVELS * e, (LEVELS - 1) * e).mean())

    def train(self, X, y, aside, rate=1e-3):
        """Trained until the rows aside no longer gain, its best weights kept."""
        mine, best, since = np.flatnonzero(~aside), (math.inf, self.P), 0
        for _ in range(EPOCHS):
            order = self.rng.permutation(mine)
            for k in range(0, len(order), BATCH):
                at = order[k:k + BATCH]
                self.step(X[at], y[at], rate)
            now = self.loss(X[aside], y[aside])
            since = 0 if now < best[0] else since + 1
            best = (now, list(self.P)) if now < best[0] else best
            if since >= PATIENCE:
                break
        self.P = best[1]
        return self


class Boosted:
    """Gradient-boosted trees (2026-12-18), the usual strong learner on tables, written here as no library is to hand:
       on the log of the value, squared loss, trees of DEPTH grown on BINS quantile bins of each input, each from half
       the rows, at RATE, until the rows held aside no longer gain for STALL rounds (at most ROUNDS). The 0.8 level is
       the median forecast times the 0.8 quantile of the held-aside rows' misses, the step's where it has RARE."""

    DEPTH, BINS, RATE, ROUNDS, STALL, LEAF = 4, 32, 0.1, 400, 20, 20

    def __init__(self, inputs, total, seed=0):
        keys = sorted(total)
        self.inputs, self.projects = inputs, {p for p, _ in keys}
        X = inputs.rows(keys)
        y = np.log(np.array([total[k] for k in keys]))
        aside = np.array([zlib.crc32(f"aside {p}".encode()) % 10 == 0 for p, _ in keys])
        self.cuts = [np.unique(np.quantile(X[:, j], np.linspace(0, 1, self.BINS + 1)[1:-1])) for j in range(X.shape[1])]
        B = self.binned(X)
        rng, self.base, self.trees = np.random.default_rng(seed), float(y[~aside].mean()), []
        fit, best, since, n = np.full(len(y), self.base), (math.inf, 0), 0, 0
        while n < self.ROUNDS and since < self.STALL:
            rows = np.flatnonzero(~aside & (rng.random(len(y)) < 0.5))
            tree = self.grow(B[rows], y[rows] - fit[rows])
            fit += self.RATE * self.apply(tree, B)
            self.trees.append(tree)
            n += 1
            now = float(np.mean((y[aside] - fit[aside]) ** 2)) if aside.any() else -n
            best, since = ((now, n), 0) if now < best[0] else (best, since + 1)
        self.trees, self.grown = self.trees[:best[1]], n         # kept, and grown before stopping
        mid = self.median(B)
        miss = {None: np.exp(y[aside] - mid[aside])}
        for (p, s), a, m in zip(keys, aside, y - mid):
            if a:
                miss.setdefault(s, []).append(math.exp(m))
        self.high = {s: float(np.quantile(v, 0.8)) for s, v in miss.items() if len(v) >= RARE or s is None}

    def binned(self, X):
        return np.stack([np.searchsorted(c, X[:, j], side="right") for j, c in enumerate(self.cuts)], 1).astype(np.int32)

    def grow(self, B, g):
        """A tree as [(feature, bin, left, right) or (value,)], its root first."""
        n, F = B.shape
        node, tree, todo = np.zeros(n, dtype=np.int64), [None], [0]
        for depth in range(self.DEPTH + 1):
            live = sorted(set(node.tolist()) & set(todo))
            if not live:
                break
            at = {v: k for k, v in enumerate(live)}
            mine = np.isin(node, live)
            local = np.array([at.get(v, 0) for v in node[mine].tolist()])
            flat = (local[:, None] * F + np.arange(F)) * (self.BINS + 1) + B[mine]
            size = len(live) * F * (self.BINS + 1)
            G = np.bincount(flat.ravel(), np.repeat(g[mine], F), size).reshape(len(live), F, -1)
            N = np.bincount(flat.ravel(), None, size).reshape(len(live), F, -1)
            gl, nl = G.cumsum(2), N.cumsum(2)
            gt, nt = gl[:, :, -1:], nl[:, :, -1:]
            gr, nr = gt - gl, nt - nl
            ok = (nl >= self.LEAF) & (nr >= self.LEAF)
            with np.errstate(divide="ignore", invalid="ignore"):
                gain = np.where(ok, gl ** 2 / nl + gr ** 2 / nr - gt ** 2 / nt, -np.inf)
            todo = []
            for v, k in at.items():
                total, count = G[k, 0].sum(), N[k, 0].sum()
                j, b = np.unravel_index(np.argmax(gain[k]), gain[k].shape)
                if depth == self.DEPTH or not np.isfinite(gain[k, j, b]) or gain[k, j, b] <= 0:
                    tree[v] = (float(total / max(count, 1)),)
                    continue
                left, right = len(tree), len(tree) + 1
                tree += [None, None]
                tree[v] = (int(j), int(b), left, right)
                rows = np.flatnonzero(mine)[local == k]
                node[rows] = np.where(B[rows, j] <= b, left, right)
                todo += [left, right]
        return tree

    @staticmethod
    def apply(tree, B):
        node = np.zeros(len(B), dtype=np.int64)
        for _ in range(Boosted.DEPTH + 1):
            inner = np.array([len(tree[v]) == 4 for v in range(len(tree))])
            go = inner[node]
            if not go.any():
                break
            parts = np.array([tree[v] if len(tree[v]) == 4 else (0, 0, v, v) for v in range(len(tree))])
            j, b, l, r = parts[node].T
            node = np.where(go, np.where(B[np.arange(len(B)), j] <= b, l, r), node)
        return np.array([tree[v][0] for v in range(len(tree))])[node]

    def median(self, B):
        return self.base + self.RATE * sum((self.apply(t, B) for t in self.trees), np.zeros(len(B)))

    def forecast(self, keys, who=None):
        mid = np.exp(self.median(self.binned(self.inputs.rows(keys))))
        return {k: (float(m), float(m) * self.high.get(k[1], self.high[None])) for k, m in zip(keys, mid)}


def values(records, metric, S):
    """({(project, step): the records' sum}, {(project, step): its one agent}) of what is timed above zero."""
    total, who = {}, {}
    for r in records:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.project in S:
            k = (r.project, r.step)
            total[k] = total.get(k, 0.0) + r.value
            who.setdefault(k, set()).update(r.agents or ())
    total = {k: v for k, v in total.items() if v > 0}
    return total, {k: next(iter(who[k])) for k in total if len(who[k]) == 1}


class Trained:
    """SEEDS networks learnt from the values, one forecast of them averaged on the log scale."""

    def __init__(self, inputs, total, who=None, seed=0):
        keys = sorted(total)
        self.inputs, self.who, self.projects = inputs, who, {p for p, _ in keys}
        X, y, aside = self.ready(keys, total)
        self.mid, self.sd = float(y.mean()), float(y.std()) or 1.0
        self.nets = [Network(X.shape[1], seed + k).train(X, (y - self.mid) / self.sd, aside) for k in range(SEEDS)]

    def ready(self, keys, total):
        y = np.array([math.log(total[k]) for k in keys], dtype=np.float32)
        aside = np.array([zlib.crc32(f"aside {p}".encode()) % 10 == 0 for p, _ in keys])
        if not aside.any() or aside.all():
            aside = np.arange(len(keys)) % 10 == 0
        return self.inputs.rows(keys, self.who), y, aside

    def more(self, total):
        """Trained on from here on these values alone."""
        X, y, aside = self.ready(sorted(total), total)
        for net in self.nets:
            net.train(X, (y - self.mid) / self.sd, aside)
        return self

    def forecast(self, keys, who=None):
        X = self.inputs.rows(keys, who)
        z = sum(net.out(X) for net in self.nets) / SEEDS * self.sd + self.mid
        z[:, 1] = np.maximum(z[:, 0], z[:, 1])
        return {k: (math.exp(a), math.exp(b)) for k, (a, b) in zip(keys, z.tolist())}


def run(dataset, metric, say):
    view = View(dataset, metric, cap=CAP)
    M = view.M
    total, who = values(view.past, metric, M["selections"])
    work = {(i, steps[0]): (a, v) for i, steps, a, v in view.work}
    keys = sorted(work)
    doing = {k: a for k, (a, _) in work.items()}
    at = {}
    for (_, s), v in total.items():
        at.setdefault(s, []).append(v)
    two = lambda f: None if f is None else (read(f, 0.5), read(f, 0.8))
    got, bar = {"median": {k: (st.median(at[k[1]]), q(at[k[1]], 0.8)) for k in keys if k[1] in at},
                "model": {}, "model with the agent": {}}, Progress(f"{dataset} steps by the model", len(keys))
    for i, s in keys:
        bar.step()
        got["model"][(i, s)] = two(view.forecast(i, (s,)))
        got["model with the agent"][(i, s)] = two(view.forecast(i, (s,), doing[(i, s)]))
    got["network"] = Trained(Inputs(M, metric, list(total)), total).forecast(keys)
    print(f"  {dataset}: the network trained on {len(total)} steps", file=sys.stderr, flush=True)
    got["network with the agent"] = Trained(Inputs(M, metric, list(total), who), total, who).forecast(keys, doing)
    if "trees" in TRY:
        trees = Boosted(Inputs(M, metric, list(total)), total)
        got["boosted trees"] = trees.forecast(keys)
        print(f"  {dataset}: the trees grown", file=sys.stderr, flush=True)
        grown = (f"boosted trees: depth {Boosted.DEPTH}, {len(trees.trees)} trees kept of {trees.grown} grown, at most "
                 f"{Boosted.ROUNDS}" + (", the cap reached" if trees.grown >= Boosted.ROUNDS else ", stopped early"))
    both = [k for k in keys if all(f.get(k) and f[k][0] > 0 for f in got.values())]
    if len(both) < 50:
        say(f"{dataset} {metric}: {len(both)} steps every forecast covers, too few")
        return
    say(f"{dataset} {metric}: learnt from {len(total)} steps, read on the {len(both)} of {len(keys)} later steps every "
        f"forecast covers")
    for name, f in got.items():
        say(f"  {name}: typical error {typical([(work[k][1], f[k][0]) for k in both]):.0%}, ratio error "
            f"{ratio([(work[k][1], f[k][0]) for k in both]):.0%}, over at r 0.8 "
            f"{over([(work[k][1], f[k][1]) for k in both]):.2f}")
    projects = {}
    for k in both:
        projects.setdefault(k[0], []).append(k)
    for tail in ("", " with the agent"):
        less = lambda cs: (lambda ks: typical([(work[k][1], got[f"network{tail}"][k][0]) for k in ks])
                           - typical([(work[k][1], got[f"model{tail}"][k][0]) for k in ks]))([k for c in cs for k in c])
        cases = [projects[p] for p in sorted(projects)]
        low, high = interval(cases, less)
        say(f"  the network's error less the model's{tail}: {100 * less(cases):+.1f} points ({100 * low:+.1f} to "
            f"{100 * high:+.1f})")
    if "boosted trees" in got:
        say(f"  {grown}")
        for other in ("model", "network"):
            less = lambda cs: (lambda ks: typical([(work[k][1], got["boosted trees"][k][0]) for k in ks])
                               - typical([(work[k][1], got[other][k][0]) for k in ks]))([k for c in cs for k in c])
            low, high = interval(cases, less)
            say(f"  the trees' error less the {other}'s: {100 * less(cases):+.1f} points ({100 * low:+.1f} to "
                f"{100 * high:+.1f})")


def apiece(M, metric, total, keys, bears):
    """Each step forecast by networks of its own, learnt from its records alone, steps with ALONE or more."""
    at, out = {}, {}
    for k in total:
        at.setdefault(k[1], []).append(k)
    bar = Progress(f"networks apiece{', what bears' if bears else ''}", len({s for _, s in keys}))
    for s in sorted({s for _, s in keys}):
        bar.step()
        if len(at.get(s, ())) >= ALONE:
            mine = {k: total[k] for k in at[s]}
            out.update(Trained(Inputs(M, metric, list(mine), bears=bears), mine).forecast([k for k in keys if k[1] == s]))
    return out


def lead(dataset, metric, say):
    """Where the network's lead comes from: what it sees by how it learns."""
    view = View(dataset, metric, cap=CAP)
    M = view.M
    total, _ = values(view.past, metric, M["selections"])
    work = {(i, steps[0]): v for i, steps, _, v in view.work}
    keys, got = sorted(work), {"model": {}}
    bar = Progress(f"{dataset} steps by the model", len(keys))
    for i, s in keys:
        bar.step()
        f = view.forecast(i, (s,))
        got["model"][(i, s)] = f and (read(f, 0.5), read(f, 0.8))
    for bears, sees in ((False, "the whole selection"), (True, "what bears on the step")):
        got[(sees, "together")] = Trained(Inputs(M, metric, list(total), bears=bears), total).forecast(keys)
        got[(sees, "apiece")] = apiece(M, metric, total, keys, bears)
    both = [k for k in keys if all(f.get(k) and f[k][0] > 0 for f in got.values())]
    if len(both) < 50:
        say(f"{dataset} {metric}: {len(both)} steps every forecast covers, too few")
        return
    projects = {}
    for k in both:
        projects.setdefault(k[0], []).append(k)
    cases = [projects[p] for p in sorted(projects)]

    def less(a, b):
        gap = lambda cs: (lambda ks: typical([(work[k], got[a][k][0]) for k in ks])
                          - typical([(work[k], got[b][k][0]) for k in ks]))([k for c in cs for k in c])
        low, high = interval(cases, gap)
        return f"{100 * gap(cases):+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})"
    say(f"{dataset} {metric}: learnt from {len(total)} steps, read on the {len(both)} of {len(keys)} later steps every "
        f"forecast covers")
    for name, f in got.items():
        label = "model" if name == "model" else f"network seeing {name[0]}, the steps learnt {name[1]}"
        say(f"  {label}: typical error {typical([(work[k], f[k][0]) for k in both]):.0%}, ratio error "
            f"{ratio([(work[k], f[k][0]) for k in both]):.0%}, over at r 0.8 {over([(work[k], f[k][1]) for k in both]):.2f}"
            + ("" if name == "model" else f"; less the model's {less(name, 'model')}"))
    sees = ("the whole selection", "what bears on the step")
    for how in ("together", "apiece"):
        say(f"  seeing the whole selection over what bears, learnt {how}: {less((sees[0], how), (sees[1], how))}")
    for what in sees:
        say(f"  learning together over apiece, seeing {what}: {less((what, 'together'), (what, 'apiece'))}")


def standing_in(M, metric, bears, made, fell=None):
    """A wrap for hooks.forecasting: the metric's step forecasts the network's, learnt once for each past it is asked
       from (made, [(past, network, spread)]); a step with no record above zero the model's, named in fell. Its samples are its median times the ratios its own misses took on the
       past's projects held aside, the step's where it has RARE of them, so steps add up as the model's do."""
    def learnt(trace):
        for past, net, spread in made:
            if past is trace:
                return net, spread
        total, _ = values(trace, metric, M["selections"])
        net = Trained(Inputs(M, metric, list(total), bears=bears), total)
        keys = sorted(total)
        held = [k for k, a in zip(keys, net.ready(keys, total)[2]) if a]
        spread = {None: []}
        for k, (mid, _) in net.forecast(held).items():
            for s in (k[1], None):
                spread.setdefault(s, []).append(total[k] / mid)
        made.append((trace, net, spread))
        print(f"  a network learnt from {len(total)} steps", file=sys.stderr, flush=True)
        return net, spread

    fell = set() if fell is None else fell

    def wrap(forecast):
        def ours(s, m, i, trace, selections, mu, T, context=None, samples=SAMPLES, **kw):
            if m != metric:
                return forecast(s, m, i, trace, selections, mu, T, context, samples=samples, **kw)
            net, spread = learnt(trace)
            if ("step", s) not in net.inputs.at:                 # no record above zero to learn from (Taipei's
                fell.add(s)                                      # application, 0 days): the model's own
                return forecast(s, m, i, trace, selections, mu, T, context, samples=samples, **kw)
            if i in net.projects:
                raise ValueError(f"{i} is among the projects its network learnt from")
            mid = net.forecast([(i, s)])[(i, s)][0]
            ratios = spread[s] if len(spread.get(s, ())) >= RARE else spread[None]
            return (mid * np.random.default_rng(zlib.crc32(f"{s}|{m}".encode())).choice(ratios, samples)).tolist()
        return ours
    return wrap


def projects(dataset, say, metric=None):
    """The whole project: the evaluation's own folds and accumulation, the steps' forecasts the model's or the
       network's; the metric the dataset's whole-project one where none given."""
    whole, per_fold = next((m, p) for d, m, p in WHOLE if d == dataset)
    metric = metric or whole
    M, runs, fell = business.load_model(dataset), {}, set()
    runs["model"] = evaluation.evaluation(dataset, metric=metric, per_fold=per_fold, contexts=False)
    for bears, label in ((False, "network seeing the whole selection"), (True, "network seeing what bears on the step")):
        with forecasting(standing_in(M, metric, bears, [], fell)):
            runs[label] = evaluation.evaluation(dataset, metric=metric, per_fold=per_fold, contexts=False)
    got = {k: {p["project"]: (p["actual"], p["model"]) for p in e["projects"] if p["model"][0.5]} for k, e in runs.items()}
    got["baseline"] = {p["project"]: (p["actual"], p["baseline"]) for p in runs["model"]["projects"] if p["baseline"][0.5]}
    both = sorted(set.intersection(*map(set, got.values())))
    if len(both) < 50:
        say(f"{dataset} {metric}: {len(both)} projects every forecast covers, too few")
        return
    say(f"{dataset} {metric}, whole projects: the {len(both)} of {len(runs['model']['projects'])} every forecast covers"
        + (f"; the model's forecast kept at {', '.join(sorted(fell))}, no record above zero" if fell else ""))
    err = lambda k, ps: typical([(got[k][p][0], got[k][p][1][0.5]) for p in ps])
    for k in got:
        line = (f"  {k}: {len(got[k])} forecast, typical error {err(k, both):.0%}, ratio error "
                f"{ratio([(got[k][p][0], got[k][p][1][0.5]) for p in both]):.0%}, over at r 0.8 "
                f"{over([(got[k][p][0], got[k][p][1][0.8]) for p in both]):.2f}")
        if k != "model":
            low, high = interval(both, lambda ps: err(k, ps) - err("model", ps))
            miss = lambda n, p: error(got[n][p][0], got[n][p][1][0.5])      # an actual of 0 days allowed
            won = sum(miss(k, p) < miss("model", p) for p in both)
            lost = sum(miss(k, p) > miss("model", p) for p in both)
            line += (f"; less the model's {100 * (err(k, both) - err('model', both)):+.1f} points ({100 * low:+.1f} to "
                     f"{100 * high:+.1f}), closer on {won}, further on {lost}, sign test p {sign_test(won, lost):.3f}")
        say(line)


def added(dataset, metric, say):
    view = View(dataset, metric)
    M, S, past = view.M, view.M["selections"], view.past
    nodes = {p: {x.node for x in S[p].instances.values()} for p in {r.project for r in past} | {w[0] for w in view.work}
             if p in S}
    had = {r.project for r in past if r.project in S}
    count = {}
    for p in had:
        for n in nodes[p]:
            count[n] = count.get(n, 0) + 1
    common = sorted((n for n, c in count.items() if 0.05 * len(had) <= c <= 0.4 * len(had) and c >= 2 * RARE),
                    key=lambda n: (-count[n], n))
    options, seen = [], set()
    for n in common:                                     # two nodes of the same projects are one option
        mine = frozenset(p for p in had if n in nodes[p])
        if mine not in seen:
            seen.add(mine)
            options.append(n)
    options = options[:OPTIONS]
    if not options:
        say(f"{dataset} {metric}: no node in 5% to 40% of the past's projects")
        return
    say(f"{dataset} {metric}: a new option's records added, {len(had)} past projects")
    change = lambda a, b, ks: st.median(abs(math.log(b[k] / a[k])) for k in ks)
    for n in options:
        out = [r for r in past if r.project in S and n not in nodes[r.project]]
        new = [r for r in past if r.project in S and n in nodes[r.project]]
        work = {(i, s[0]): v for i, s, _, v in view.work}
        old = evenly([k for k in sorted(work) if n not in nodes[k[0]]], ADDED)
        with_it = evenly([k for k in sorted(work) if n in nodes[k[0]]], ADDED)
        bar, models = Progress(f"{dataset} {n} by the model", 2 * len(old) + len(with_it)), []
        for records, keys in ((out, old), (out + new, old + with_it)):
            view.past, view.memo, f = records, {}, {}
            for i, s in keys:
                bar.step()
                m = read(view.forecast(i, (s,)), 0.5)
                if m and m > 0:
                    f[(i, s)] = m
            models.append(f)
        view.past = past
        before, _ = values(out, metric, S)
        every, _ = values(out + new, metric, S)
        fresh, _ = values(new, metric, S)
        inputs = Inputs(M, metric, list(every))          # one set of columns, so each network can read either
        mid = lambda net, ks: {k: v[0] for k, v in net.forecast(ks).items()}
        first = Trained(inputs, before)
        nets = {"before": mid(first, old), "again": mid(Trained(inputs, every), old + with_it),
                "another start": mid(Trained(inputs, before, seed=100), old),
                "new records only": mid(first.more(fresh), old + with_it)}
        ks = [k for k in old if k in models[0] and k in models[1]]
        ws = [k for k in with_it if k in models[1]]
        if len(ks) < 50:
            say(f"  {n}: {len(ks)} steps without it forecast either way, too few")
            continue
        err = lambda f, at: f"{typical([(work[k], f[k]) for k in at]):.0%}" if len(at) >= RARE else "too few"
        say(f"  {M['T'].nodes[n].name} ({count[n]} past projects); {len(ks)} later steps of projects without it, {len(ws)} with")
        say(f"    model: moved {change(models[0], models[1], ks):.3f}; error {err(models[0], ks)} to {err(models[1], ks)}; "
            f"with the option {err(models[1], ws)}")
        for name, label in (("again", "network trained again"), ("new records only", "network trained on the new only")):
            say(f"    {label}: moved {change(nets['before'], nets[name], ks):.3f}; error {err(nets['before'], ks)} to "
                f"{err(nets[name], ks)}; with the option {err(nets[name], ws)}")
        say(f"    network from another start, nothing added: moved {change(nets['before'], nets['another start'], ks):.3f}")


def held(dataset, metric, say):
    """Agents' strengths read against the model's forecast and the network's (see "held" above)."""
    import random
    from testing.agents import effects_hold
    from simulation.outcomes import PAPERWORK
    view = View(dataset, metric)
    M = view.M
    total, _ = values(view.past, metric, M["selections"])
    work = {(i, steps[0]): (a, v) for i, steps, a, v in view.work
            if len(steps) == 1 and steps[0] not in PAPERWORK.get(dataset, ())}
    keys = sorted(work)
    bar, model = Progress(f"{dataset} steps by the model", len(keys)), {}
    for i, s in keys:
        bar.step()
        f = view.forecast(i, (s,))
        model[(i, s)] = read(f, 0.5) if f is not None else None
    network = {k: v[0] for k, v in Trained(Inputs(M, metric, list(total)), total).forecast(keys).items()}
    both = [k for k in keys if model.get(k) and model[k] > 0 and network.get(k) and work[k][1] > 0]
    say(f"{dataset} {metric}: {len(both)} later steps by one agent, both forecasts from the past at the cut")
    for name, f in (("the model", model), ("the network", network)):
        res = [(p, s, work[(p, s)][0], math.log(work[(p, s)][1] / f[(p, s)])) for p, s in both]
        (rho, n), _ = effects_hold.held(res, {}, {})
        rng, beat = random.Random(0), 0
        for k in range(effects_hold.SHUFFLES):
            if k % 20 == 0:
                print(f"  {name}: shuffles {k} of {effects_hold.SHUFFLES}", file=sys.stderr, flush=True)
            r, _ = effects_hold.held(effects_hold.shuffled(res, rng), {}, {})[0]
            beat += r is not None and rho is not None and r >= rho
        say(f"  against {name}: {n} agents with 10+ in each half; rank correlation between halves "
            f"{'-' if rho is None else f'{rho:+.2f}'}, shuffled labels as high in {beat} of {effects_hold.SHUFFLES} "
            f"(p {(beat + 1) / (effects_hold.SHUFFLES + 1):.3f})")


def main(which, *how):
    if which not in ("all", *RUNS):
        sys.exit(f"neural: {which} is not one of {', '.join(RUNS)}")
    tests = {"added": added, "lead": lead, "projects": lambda dataset, m, say: projects(dataset, say, m), "held": held}
    kind = next((h for h in how if h in tests), None)
    TRY.update(h for h in how if h == "trees")           # boosted trees beside the network, its own section
    if "deep" in how:                                    # more capacity (2026-12-18): deeper, more rounds, longer patience
        TRY.add("trees")
        Boosted.DEPTH, Boosted.ROUNDS, Boosted.STALL = 7, 2000, 50
    chosen = next((h.split("=", 1)[1].replace("_", " ") for h in how if h.startswith("metric=")), None)
    for dataset, metric in RUNS.items():
        if which in ("all", dataset):
            metric = chosen or metric                    # metric=<m>, another of the dataset's (2026-12-23)
            key = (f"{dataset} trees deep" if "deep" in how else f"{dataset} trees") if TRY and not kind else dataset
            key += f" {metric}" if chosen else ""
            with across(f"neural-{kind}.txt" if kind else "neural.txt", key, list(RUNS)):
                tests.get(kind, run)(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
