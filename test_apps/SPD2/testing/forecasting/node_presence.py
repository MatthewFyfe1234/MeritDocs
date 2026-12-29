"""Node presence as context: does a step's forecast gain from whether another node is in the project's selection, a
   node the step does not serve? A step reads only the nodes it serves (its descriptors and their numbers); here each
   other node selected by between 10% and 90% of projects is tried in turn as a context, the step forecast from the
   past projects that match the project on it (business.analysis.forecasting.distribution, context), with the
   fallback to no context where fewer than FALLBACK past projects at the step match. On the dataset's folds.

   For each step and node, on the projects both forecast: the typical error at the step (median |actual - forecast| /
   forecast at r 0.5) with the node against without, and the share over the forecast at r 0.8. Many nodes are tried
   at each step, so a gain of a point or two is within what trying many allows.

   py -m testing.forecasting.node_presence <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/node-presence.txt"""

import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import distribution, recorded_value, served
from simulation import across
from simulation.descriptors import RUNS
from simulation.progress import Memo, Progress, plan, records_by_project
from simulation.scoring import beyond, error, q

FALLBACK, SAMPLES, CAP = 20, 2000, 300
DATASETS = ("dslib-it", "dslib-construction", "levy", "bpic2012", "scales", "sf-buildings", "msha", "wahis",
            "taipei", "washington", "nyc-parks", "cincinnati-fleet", "llm-training")   # the last two 2026-12-23


def run(dataset, metric, say):
    M = business.load_model(dataset)
    S, mu, T, G = M["selections"], M["mu"], M["T"], M["G"]
    own = records_by_project(M["trace"])
    nodes = {i: {x.node for x in S[i].instances.values()} for i in S}
    share = {}
    for ns in nodes.values():
        for n in ns:
            share[n] = share.get(n, 0) + 1 / len(nodes)
    optional = sorted(n for n, f in share.items() if 0.1 <= f <= 0.9)
    has = {n: {i for i in S if n in nodes[i]} for n in optional}
    contexts = {(n, flag): (lambda r, n=n, flag=flag: (r.project in has[n]) == flag) for n in optional
                for flag in (True, False)}
    steps = [s for s in sorted(G.steps) if G.metrics[metric].steps is None or s in G.metrics[metric].steps]
    actual = {(i, s): y for i, rs in own.items() for s in steps if (y := recorded_value(rs, s, i, metric)) is not None}
    planned = plan(preparation.folds(M, preparation.settings(dataset)),
                   lambda i: any((i, s) in actual for s in steps), cap=CAP)
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    rows = {}                                            # (step, node or None): {project: (actual, r 0.5, r 0.8)}
    memo = Memo()
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        at = {s: {r.project for r in fold.past if r.step == s and r.metric == metric} for s in steps}
        for i in chosen:
            bar.step()
            for s in steps:
                if (i, s) not in actual:
                    continue
                served_nodes = {x.node for x in served(s, S[i], mu)}
                tried = [None] + [n for n in optional if n not in served_nodes]
                for n in tried:
                    context = None
                    if n is not None:
                        flag = i in has[n]
                        if sum((p in has[n]) == flag for p in at[s] if p != i) >= FALLBACK:
                            context = contexts[(n, flag)]
                    f = distribution(s, metric, i, fold.past, S, mu, T, context, uses=M["uses"].get(metric),
                                     combine=M.get("combine", {}).get(metric), samples=SAMPLES, memo=shared)
                    if f is not None:
                        rows.setdefault((s, n), {})[i] = (actual[(i, s)], q(f, 0.5), q(f, 0.8))
    say(f"{dataset} {metric}, at most {CAP} projects, {len(optional)} optional nodes")
    err = lambda d, ps: st.median(error(d[p][0], d[p][1]) for p in ps)          # 0 or less a miss
    over = lambda d, ps: st.mean(beyond(d[p][0], d[p][2]) for p in ps)
    for s in steps:
        base = rows.get((s, None), {})
        if len(base) < 10:
            continue
        found = []
        for (t, n), d in rows.items():
            if t == s and n is not None:
                ps = [p for p in d if p in base]
                if len(ps) >= 10:
                    found.append((err(d, ps) - err(base, ps), n, err(base, ps), err(d, ps), over(base, ps),
                                  over(d, ps), len(ps)))
        if not found:
            continue
        found.sort()
        best = found[0]
        gains = sum(g <= -0.02 for g, *_ in found)
        say(f"  {s} ({len(base)} forecast, {len(found)} nodes tried): best {best[1]}, {best[2]:.0%} to {best[3]:.0%}, "
            f"over at r 0.8 {best[4]:.2f} to {best[5]:.2f} (n {best[6]}); {gains} nodes gain 2 points or more, "
            f"worst {found[-1][1]} {found[-1][2]:.0%} to {found[-1][3]:.0%}")


def main(which, chosen=None):
    for dataset, metric, _ in RUNS:
        if dataset in DATASETS and which in ("all", dataset):
            metric = chosen or metric                    # metric=<m>, another of the dataset's (2026-12-23)
            with across("node-presence.txt", dataset + (f" {metric}" if chosen else ""), list(DATASETS)):
                run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1], next((a.split("=", 1)[1].replace("_", " ") for a in sys.argv[2:] if a.startswith("metric=")),
                           None))
