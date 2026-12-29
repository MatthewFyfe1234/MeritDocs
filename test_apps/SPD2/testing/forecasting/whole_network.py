"""Whether learning at each step forecasts whole projects as well as training the network end to end (2026-12-20), for SNN's
local training, "no error is passed back": one network, the same for every step, its steps' times carried along each
project's own process to the whole (the longest path), learnt four ways:

   local            from each step's own records, every step ended by the cut, unfinished projects' too
   local, finished  the same, finished projects' steps alone, as end to end must have
   end to end       from finished projects' whole times alone, the error passed back through the process to the steps on
                    its longest path
   both             local, then trained on end to end

The dates cut in half (simulation.agent_view View), the second half's whole times forecast, projects whose every step
is recorded. The network is testing.forecasting.neural's (two hidden layers, SEEDS averaged), trained on the median. As medians
along a path do not add to the median of the whole, each way's forecast is also scaled by one number, its median miss on
the finished projects, which by the cut are the quicker ones, so the scaling can mislead too. The typical ratio error of the whole, each less the local way's with its 95% interval over the
projects, and that of the steps, which shows whether a step's own forecast still means its time.

   py -m testing.forecasting.whole_network <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/whole-network.txt"""

import math
import statistics as st
import sys
import zlib

import numpy as np

from business.analysis.accumulation import along
from business.implementation.ordering import ordering
from business.structure.derivation import derive
from simulation import across, evenly
from simulation.agent_view import View
from testing.forecasting.neural import Inputs, Network, values
from simulation.progress import Progress
from simulation.scoring import interval, ratio

SEEDS, EPOCHS, PATIENCE, BATCH, CAP = 3, 40, 5, 64, 3000  # BATCH projects at a time
RUNS = {"washington": "days", "sf-buildings": "days", "taipei": "days",      # whole times along a process, steps dated
        "scales": "duration", "msha": "days", "moodle": "turnaround", "hot": "turnaround",          # 2026-12-22
        "cincinnati-fleet": "days", "llm-training": "minutes"}                                    # 2026-12-23


class Net(Network):
    """A network trained from the gradient of any loss on its first output."""

    def push(self, layers, g, rate=1e-3):
        g = np.stack([g, np.zeros_like(g)], 1).astype(np.float32)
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


class Project:
    """A project's steps in order, what each waits on, and where its rows start."""

    def __init__(self, M, metric, p):
        ops, G = M["operators"][metric], M["G"]
        process = along(derive(M["selections"][p], M["mu"], G), G, ops)
        self.id, self.steps = p, ordering(process)
        at = {s: k for k, s in enumerate(self.steps)}
        self.before = [[at[u] for u, w in process.precedence if w == s and u in at] for s in self.steps]

    def path(self, own):
        """(the longest path's length, the steps on it) with the steps' own values."""
        X, came = [], []
        for y, before in zip(own, self.before):
            u = max(before, key=X.__getitem__, default=None)
            X.append(y + (X[u] if u is not None else 0.0))
            came.append(u)
        k = max(range(len(X)), key=X.__getitem__)
        whole, on = X[k], []
        while k is not None:
            on.append(k)
            k = came[k]
        return whole, on


def trained(net, batches, loss_grad, aside_loss):
    """The network trained over the batches until the projects aside no longer gain, its best weights kept."""
    best, since = (aside_loss(net), list(net.P)), 0
    for _ in range(EPOCHS):
        for batch in batches(net.rng):
            loss_grad(net, batch)
        now = aside_loss(net)
        since = 0 if now < best[0] else since + 1
        best = (now, list(net.P)) if now < best[0] else best
        if since >= PATIENCE:
            break
    net.P = best[1]
    return net


def run(dataset, metric, say):
    view = View(dataset, metric)
    M = view.M
    total, _ = values(view.past, metric, M["selections"])
    every, _ = values(M["trace"], metric, M["selections"])
    later = sorted({p for p, *_ in view.work})
    recorded = {}
    for r in M["trace"]:
        if r.metric == metric:
            recorded[r.project, r.step] = recorded.get((r.project, r.step), 0.0) + r.value
    ended = {(r.project, r.step) for r in view.past}
    # (2026-12-23) whole where every step the metric is measured at is recorded; a step outside them adds nothing
    measured = M["G"].metrics[metric].steps
    timed = lambda s: measured is None or s in measured
    only = lambda x, own: [v if timed(s) else 0.0 for s, v in zip(x.steps, own)]   # the steps it is measured at
    whole = lambda p, have: (x := Project(M, metric, p)) and x if all(
        (p, s) in have for s in derive(M["selections"][p], M["mu"], M["G"]).steps if timed(s)) else None
    past = [x for p in sorted({p for p, _ in total}) if (x := whole(p, ended))]
    test = [x for p in evenly(later, CAP) if (x := whole(p, recorded))]
    inputs = Inputs(M, metric, list(total), bears=True)
    keys = sorted(total)
    y = np.array([math.log(total[k]) for k in keys], dtype=np.float32)
    mid, sd = float(y.mean()), float(y.std()) or 1.0
    aside = lambda p: zlib.crc32(f"aside {p}".encode()) % 10 == 0

    def rows(projects):
        """The projects' steps as one table, each project's rows and its actual whole."""
        X = inputs.rows([(x.id, s) for x in projects for s in x.steps])
        out, n = [], 0
        for x in projects:
            actual, _ = x.path([recorded[x.id, s] if timed(s) else 0.0 for s in x.steps])
            if actual > 0:
                out.append((x, n, math.log(actual)))
            n += len(x.steps)
        return X, out
    Xp, ps = rows(past)
    Xt, ts = rows(test)
    say(f"{dataset} {metric}: {len(total)} steps ended by the cut, {len(ps)} projects finished, {len(ts)} later "
        f"projects read")
    if min(len(ps), len(ts)) < 100:
        say("  too few")
        return
    values_of = lambda net, X: np.exp(np.clip(net.out(X)[:, 0] * sd + mid, -5, 12))

    def local(net, table, want, hold):
        fit, rest = np.flatnonzero(~hold), np.flatnonzero(hold)
        size = 4 * BATCH

        def batches(rng):
            order = rng.permutation(fit)
            return [order[k:k + size] for k in range(0, len(order), size)]

        def grad(net, at):
            layers = []
            e = want[at] - net.out(table[at], layers)[:, 0]
            net.push(layers, np.where(e > 0, -0.5, 0.5) / len(at))
        return trained(net, batches, grad, lambda net: float(np.abs(want[rest] - net.out(table[rest])[:, 0]).mean()))

    fit, rest = [x for x in ps if not aside(x[0].id)], [x for x in ps if aside(x[0].id)]

    def end_to_end(net, rate):
        def batches(rng):
            order = rng.permutation(len(fit))
            return [[fit[j] for j in order[k:k + BATCH]] for k in range(0, len(order), BATCH)]

        def grad(net, batch):
            at = np.concatenate([np.arange(n, n + len(x.steps)) for x, n, _ in batch])
            layers = []
            own = np.exp(np.clip(net.out(Xp[at], layers)[:, 0] * sd + mid, -5, 12))
            g, k = np.zeros(len(at)), 0
            for x, _, actual in batch:
                mine = only(x, own[k:k + len(x.steps)].tolist())
                got, on = x.path(mine)
                way = (-0.5 if actual > math.log(got) else 0.5) / len(batch)
                for j in on:                             # the whole's log moves by a step's share of it
                    g[k + j] = way * sd * mine[j] / got
                k += len(x.steps)
            net.push(layers, g, rate)

        def off(net):
            own = values_of(net, Xp)
            return st.fmean(abs(actual - math.log(x.path(only(x, own[n:n + len(x.steps)].tolist()))[0])) for x, n, actual in rest)
        return trained(net, batches, grad, off)

    X, z = inputs.rows(keys), (y - mid) / sd
    hold = np.array([aside(p) for p, _ in keys])
    done = np.array([(p in finished) for p, _ in keys]) if (finished := {x.id for x, _, _ in ps}) else None
    ways, bar = {}, Progress(f"{dataset} networks", 4 * SEEDS)
    for seed in range(SEEDS):
        for way in ("local", "local, finished", "end to end", "both"):
            bar.step()
            net = Net(X.shape[1], seed)
            if way == "local, finished":
                net = local(net, X[done], z[done], hold[done])
            elif way != "end to end":
                net = local(net, X, z, hold)
            if way in ("end to end", "both"):
                net = end_to_end(net, 1e-3 if way == "end to end" else 3e-4)
            ways.setdefault(way, []).append(net)
    got, steps = {}, {}
    for way, nets in ways.items():
        mean = lambda X: np.exp(np.clip(sum(net.out(X)[:, 0] for net in nets) / SEEDS * sd + mid, -5, 12))
        own_p, own_t = mean(Xp), mean(Xt)
        told = lambda own, table: [(math.exp(actual), x.path(only(x, own[n:n + len(x.steps)].tolist()))[0])
                                   for x, n, actual in table]
        lean = st.median(math.log(a / f) for a, f in told(own_p, ps))
        got[way] = told(own_t, ts)
        got[f"{way}, scaled"] = [(a, f * math.exp(lean)) for a, f in got[way]]
        steps[way] = ratio([(recorded[x.id, s], own_t[n + k]) for x, n, _ in ts for k, s in enumerate(x.steps)
                            if timed(s) and recorded[x.id, s] > 0])
    for way in ways:
        a, b = got[way], got[f"{way}, scaled"]
        line = f"  {way}: the whole {ratio(a):.1%} off, scaled {ratio(b):.1%}; the steps {steps[way]:.0%} off"
        if way != "local":
            for label, mine, base in (("less local", a, got["local"]), ("scaled", b, got["local, scaled"])):
                less = lambda ks: ratio([mine[k] for k in ks]) - ratio([base[k] for k in ks])
                low, high = interval(list(range(len(ts))), less, draws=500)
                line += f"; {label} {100 * less(range(len(ts))):+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})"
        say(line)
    line = "  from the same finished projects, end to end less local"
    for label, kind in (("", ""), (" scaled", ", scaled")):
        mine, base = got[f"end to end{kind}"], got[f"local, finished{kind}"]
        less = lambda ks: ratio([mine[k] for k in ks]) - ratio([base[k] for k in ks])
        low, high = interval(list(range(len(ts))), less, draws=500)
        line += f";{label} {100 * less(range(len(ts))):+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})"
    say(line)


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"whole_network: {which} is not one of {', '.join(RUNS)}")
    for dataset, metric in RUNS.items():
        if which in ("all", dataset):
            with across("whole-network.txt", dataset, list(RUNS)):
                run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
