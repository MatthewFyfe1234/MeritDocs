"""What declaring the process buys, by how many projects there are to learn from (2026-12-20), for SNN's architecture that
represents a real process. From PROJECTS projects drawn from the earlier half of the dates, the later half's whole times,
the first step's start to the last one's end, are forecast by

   the process      a network learning each step's time from its records, every step ended by the cut, carried along the
                    project's own process (the longest path)
   links dealt      the same step forecasts along as many links dealt at random among the project's steps
   a plain network  the same kind of network given the project's whole selection and nothing of steps, learning from the
                    whole times of those of the projects that had finished
   past wholes      no learning: the middle of those whole times

each scaled by its median miss on the finished projects. The typical ratio error, the mean over DRAWS draws of the
projects, and each less the process's, with the range over the draws; the rank correlation with the actual beside it.

   py -m testing.forecasting.structure_pays <dataset>|all [without=<step>]     writes the dataset's section of
                                                     data/prospectingclaude/structure-pays.txt; without, the projects
                                                     with a record at the step left out"""

import math
import random
import statistics as st
import sys

import preparation
from business.analysis.accumulation import along
from business.implementation.ordering import ordering
from business.structure.derivation import derive
from simulation import across, evenly
from simulation.agent_view import View
from testing.forecasting.neural import Inputs, Trained, values
from testing.forecasting.process_shape import RUNS
from simulation.progress import Progress
from simulation.scoring import ratio, shown, spearman

PROJECTS, DRAWS, CAP, FEWEST = (50, 100, 500, 2000), 5, 800, 20
WAYS = ("the process", "links dealt", "a plain network", "past wholes")


def length(own, links, order):
    X = {}
    for s in order:
        X[s] = own[s] + max((X[u] for u, v in links if v == s), default=0.0)
    return max(X.values())


def run(dataset, say, without=None):
    metric = RUNS[dataset]
    view = View(dataset, metric)
    M, S = view.M, view.M["selections"]
    G, ops = M["G"], M["operators"][metric]
    hours = (M["records"] or {}).get("hours per unit") or 24
    times = preparation.step_times(M)
    # without (2026-12-28, llm-training/SNN.md 38): every project with a record at that step left out, learned from
    # and forecast alike, so a step whose records time no work (the hub's Upload) neither trains nor scores
    gone = {r.project for r in M["trace"] if r.step == without} if without else set()
    if without:
        say(f"projects with a record at {without} left out: {len(gone)}")
    total, _ = values([r for r in view.past if r.project not in gone], metric, S)
    of = {}
    for k, v in total.items():
        of.setdefault(k[0], {})[k] = v
    ended = {(r.project, r.step) for r in view.past}
    process, span, done, later = {}, {}, [], []
    for p in sorted(preparation.projects(M, preparation.settings(dataset))):
        if p in gone:
            continue
        x = derive(S[p], M["mu"], G)
        if not x.steps or any((p, s) not in times for s in x.steps):
            continue
        a, b = min(times[p, s][0] for s in x.steps), max(times[p, s][1] for s in x.steps)
        if (b - a).total_seconds() <= 0:
            continue
        if not view.first(p):
            later.append(p)
        elif all((p, s) in ended for s in x.steps):
            done.append(p)
        else:
            continue
        span[p], process[p] = (b - a).total_seconds() / 3600 / hours, along(x, G, ops)
    finished, tested, started, timed = set(done), evenly(later, CAP), sorted(of), {s for _, s in total}
    say(f"{dataset} {metric}: {len(started)} projects begun by the cut, {len(done)} of them finished; {len(tested)} later "
        "ones forecast")
    links = {}
    for p in [*tested, *done]:
        order = ordering(process[p])
        real = {(u, v) for u, v in process[p].precedence if u in order and v in order}
        names = random.Random(p).sample(order, len(order))
        could = [(u, v) for k, u in enumerate(names) for v in names[k + 1:]]
        links[p] = {"the process": (real, order),
                    "links dealt": (set(random.Random(p).sample(could, min(len(real), len(could)))), names)}
    bar = Progress(f"{dataset} draws", len(PROJECTS) * DRAWS)
    for n in PROJECTS:
        if n > len(started):
            say(f"  {n} projects: more than there are")
            continue
        got = {way: ([], []) for way in WAYS}
        for d in range(DRAWS):
            bar.step()
            drawn = random.Random(f"{n} {d}").sample(started, n)
            ended_here = [p for p in drawn if p in finished]
            if len(ended_here) < FEWEST:
                continue
            steps = {k: v for p in drawn for k, v in of[p].items()}
            known = {s for _, s in steps}
            # a step never timed above zero (Taipei's application) takes none
            can = [p for p in tested if set(links[p]["the process"][1]) & timed <= known]
            asked = [*can, *ended_here]
            net = Trained(Inputs(M, metric, list(steps), bears=True), steps)
            own = {k: v[0] for k, v in net.forecast(
                [(p, s) for p in asked for s in links[p]["the process"][1] if s in known]).items()}
            told = {way: {p: length({s: own.get((p, s), 0.0) for s in links[p][way][1]}, *links[p][way]) for p in asked}
                    for way in ("the process", "links dealt")}
            wholes = {(p, "whole"): span[p] for p in ended_here}
            plain = Trained(Inputs(M, metric, list(wholes)), wholes).forecast([(p, "whole") for p in asked])
            told["a plain network"] = {p: plain[p, "whole"][0] for p in asked}
            told["past wholes"] = dict.fromkeys(asked, st.median(wholes.values()))
            if len(can) < 50:
                continue
            for way, f in told.items():
                lean = st.median(math.log(span[p] / f[p]) for p in ended_here)
                got[way][0].append(ratio([(span[p], f[p] * math.exp(lean)) for p in can]))
                got[way][1].append(spearman([span[p] for p in can], [f[p] for p in can]) or 0.0)
        runs = len(got["the process"][0])
        if not runs:
            say(f"  {n} projects: under {FEWEST} finished in each draw, or too few later ones with known steps")
            continue
        cells = []
        for way in WAYS:
            e, r = got[way]
            cell = f"{way} {st.fmean(e):.0%}, rank {shown(st.fmean(r))}"
            if way != "the process":
                less = [100 * (a - b) for a, b in zip(e, got["the process"][0])]
                cell += f", {st.fmean(less):+.1f} points ({min(less):+.1f} to {max(less):+.1f})"
            cells.append(cell)
        say(f"  {n} projects ({runs} draws): " + "; ".join(cells))


def main(which, without=None):
    if which not in ("all", *RUNS):
        sys.exit(f"structure_pays: {which} is not one of {', '.join(RUNS)}")
    without = without.split("=", 1)[1] if without and without.startswith("without=") else None
    for dataset in RUNS:
        if which in ("all", dataset):
            label = dataset + (f" without {without}" if without else "")
            with across("structure-pays.txt", label, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True), without)


if __name__ == "__main__":
    main(*sys.argv[1:3])
