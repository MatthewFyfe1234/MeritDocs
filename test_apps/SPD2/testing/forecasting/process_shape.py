"""Whether the process's links help forecast the whole (2026-12-20), for SNN's architecture that represents a real process:
the same step forecasts (simulation.agent_view View, learnt from the first half of the dates) carried to the whole
project's time along different structures:

   the process      the project's own, its longest path
   in sequence      every step one after another
   side by side     every step at once, the longest alone
   steps dealt      the process's shape with its steps dealt at random among its places
   links at random  as many links as the process has, between steps in a random order
   no process       no steps at all: the past projects' whole times, those alike in every category (evaluation.like)
                    mixed with every project's at h / (h + k)

The target is the time read from the records' dates, the first step's start to the last one's end, which no structure
shapes; it holds the waits between steps, which none of them forecast. So each is read as it is, and scaled by one number,
its median miss on the past's finished projects. The typical ratio error and the rank correlation with the actual, each
less the process's with its 95% interval over the projects, and the share over at r 0.8 as it is. Where the process is one
chain (Taipei, the permits) it is the sequence, and so is any dealing of its steps.

   py -m testing.forecasting.process_shape <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/process-shape.txt"""

import math
import random
import statistics as st
import sys

import numpy as np

import preparation
from business.analysis.accumulation import along
from business.implementation.ordering import ordering
from business.implementation.contexts import CONTEXT_K
from business.structure.derivation import derive
from simulation import across, evaluation, evenly
from simulation.agent_view import View
from simulation.progress import Progress
from simulation.scoring import interval, over, ratio, shown, spearman

CAP, DRAWS = 800, 5
RUNS = {"washington": "days", "scales": "duration", "msha": "days", "bpic2012": "turnaround", "sf-buildings": "days",
        "taipei": "days", "cincinnati-fleet": "days", "llm-training": "minutes"}     # the last two 2026-12-23
WAYS = ("the process", "in sequence", "side by side", "steps dealt", "links at random", "no process")


def longest(own, links, order):
    """The longest path's length, sample by sample, along links over the steps in order."""
    X = {}
    for s in order:
        before = [X[u] for u, v in links if v == s]
        X[s] = own[s] + (np.maximum.reduce(before) if before else 0.0)
    return np.maximum.reduce(list(X.values()))


def run(dataset, say):
    metric = RUNS[dataset]
    view = View(dataset, metric)
    M, S = view.M, view.M["selections"]
    G, ops = M["G"], M["operators"][metric]
    hours = (M["records"] or {}).get("hours per unit") or 24
    times = preparation.step_times(M)
    timed = {(r.project, r.step) for r in M["trace"] if r.metric == metric}
    ended = {(r.project, r.step) for r in view.past}
    kept = sorted(preparation.projects(M, preparation.settings(dataset)))
    process, span, past, test = {}, {}, [], []
    for p in kept:
        x = derive(S[p], M["mu"], G)
        if not x.steps or any((p, s) not in timed or (p, s) not in times for s in x.steps):
            continue
        a, b = min(times[p, s][0] for s in x.steps), max(times[p, s][1] for s in x.steps)
        span[p] = (b - a).total_seconds() / 3600 / hours
        if span[p] > 0:
            process[p] = along(x, G, ops)
            if not view.first(p):
                test.append(p)
            elif all((p, s) in ended for s in x.steps):
                past.append(p)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    uses = evaluation.case_mix(M, metric)
    alike, every = {}, [math.log(span[p]) for p in past]
    for p in past:
        alike.setdefault(evaluation.like(S[p], kinds, uses), {})[p] = math.log(span[p])

    def without(p):
        """The whole forecast from past wholes, at the median and r 0.8."""
        mine = [v for q, v in alike.get(evaluation.like(S[p], kinds, uses), {}).items() if q != p]
        w = len(mine) / (len(mine) + CONTEXT_K)
        mix = lambda r: w * np.quantile(mine, r) + (1 - w) * np.quantile(every, r) if mine else np.quantile(every, r)
        return math.exp(mix(0.5)), math.exp(mix(0.8))

    told = {}
    chosen = [(p, True) for p in evenly(past, CAP)] + [(p, False) for p in evenly(test, CAP)]
    bar = Progress(f"{dataset} projects", len(chosen))
    for p, _ in chosen:
        bar.step()
        own = {}
        for s in process[p].steps:
            f = view.forecast(p, (s,))
            if f is None:
                break
            own[s] = np.array(f)
        else:
            order = ordering(process[p])
            links = {(u, v) for u, v in process[p].precedence if u in own and v in own}
            two = lambda x: (float(np.quantile(x, 0.5)), float(np.quantile(x, 0.8)))
            f = {"the process": two(longest(own, links, order)), "in sequence": two(sum(own.values())),
                 "side by side": two(np.maximum.reduce(list(own.values()))), "no process": without(p)}
            rng, dealt, linked = random.Random(p), [], []
            for _ in range(DRAWS):
                names = rng.sample(order, len(order))
                at = dict(zip(order, names))
                dealt.append(two(longest(own, {(at[u], at[v]) for u, v in links}, names)))
                could = [(u, v) for k, u in enumerate(names) for v in names[k + 1:]]
                linked.append(two(longest(own, set(rng.sample(could, min(len(links), len(could)))), names)))
            for way, x in (("steps dealt", dealt), ("links at random", linked)):
                f[way] = tuple(math.exp(st.fmean(math.log(max(v[k], 1e-6)) for v in x)) for k in (0, 1))
            if min(v for x in f.values() for v in x) > 0:
                told[p] = f
    a, b = ([p for p, first in chosen if first is want and p in told] for want in (True, False))
    say(f"{dataset} {metric}: {len(a)} past projects, {len(b)} later ones read, a median of "
        f"{st.median(len(process[p].steps) for p in b):.0f} steps" if b else f"{dataset}: none read")
    if min(len(a), len(b)) < 50:
        say("  too few")
        return
    lean = {way: st.median(math.log(span[p] / told[p][way][0]) for p in a) for way in WAYS}
    err = lambda way, ps, scaled=False: ratio(
        [(span[p], told[p][way][0] * (math.exp(lean[way]) if scaled else 1)) for p in ps])
    rank = lambda way, ps: spearman([span[p] for p in ps], [told[p][way][0] for p in ps])
    for way in WAYS:
        line = (f"  {way}: {err(way, b):.0%} off, {err(way, b, True):.0%} scaled, rank correlation {shown(rank(way, b))}, "
                f"{over([(span[p], told[p][way][1]) for p in b]):.2f} over at r 0.8")
        if way != "the process":
            for label, of in (("off", lambda ps: 100 * (err(way, ps) - err("the process", ps))),
                              ("scaled", lambda ps: 100 * (err(way, ps, True) - err("the process", ps, True))),
                              ("rank", lambda ps: 100 * ((rank(way, ps) or 0) - (rank("the process", ps) or 0)))):
                low, high = interval(b, of, draws=400)
                line += f"; {label} less the process {of(b):+.1f} ({low:+.1f} to {high:+.1f})"
        say(line)


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"process_shape: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("process-shape.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
