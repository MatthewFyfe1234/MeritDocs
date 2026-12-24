"""Choosing from small runs (2026-12-23), for DataDecide's question (data/datadecide/SNN.md 1 and 2): whether what the
smallest projects show of a choice holds at the largest. Each project's score is the mean of the metrics' recorded values
(each the mean of its runs, business recorded_value), the choice and the size its descriptors.

   order   the choices' order at the smallest size against at the largest: the share of pairs of choices ordered
           alike. Pass mark, fixed before its first run (SNN.md 1): 75% or more.
   cost    the choice best at the smallest size, taken to the largest: its score there less the largest's best, in
           points. Pass mark (SNN.md 2): within 1 point.

Each also at every size between, against the largest, so where the order starts to hold shows. Read on the projects at
the end of their training (the share descriptor at 1), the checkpoints apart.

   forecast  each largest project, held out whole (its fold, preparation fold_of: the sizes below it alone), forecast
             at each metric (business distribution, the dataset's uses, its median), the metrics' mean against the
             actual: the typical error, and the share of pairs the forecasts order as the actual scores do. Pass mark
             (SNN.md 3): the typical error 2% or under and the pairs 75% or more.
   early     at each size, the choices' order at a checkpoint part way (EARLY of the training) against at the end: the
             share of pairs alike. Pass mark (SNN.md 4): 80% or more at each size from FROM up.

   below     at each size with two below it, each choice forecast as in forecast, against two rivals: the copy, the
             same choice's score at the size below; the copy and shift, the copy plus the median shift of all choices
             between the two sizes below. Each size's median error in points and pairs ordered as the actual; pooled,
             the model's median error less each rival's, 95% resampling the projects. Pass mark (SNN.md 5): both
             differences' intervals below zero.
   fit       the same projects against each choice's own line, its score fitted to the log of the size over the sizes
             below (least squares) and read at the size held out. Pass mark (SNN.md 6): the interval below zero.
   scrambled the link broken, a control: the copy from a random choice at the size below, the labels shuffled, its
             median error and pairs against the real copy's. Pass mark (SNN.md 7): twice the error, or pairs 60% or
             under.

   py -m simulation.small_runs <dataset> order|cost|forecast|early|below|fit|scrambled     writes the dataset's
                                                                                  section of
                                                        data/prospectingclaude/small-runs.txt"""

import math
import statistics as st
import sys
from itertools import combinations

import business
import preparation
from business.analysis.forecasting import distribution, percentile, recorded_value
from simulation import across
from simulation.progress import Progress, records_by_project
from simulation.scoring import interval, median

# for each dataset: the step, the metrics scored, the descriptors of the choice and of the size, higher better
SOURCES = {"datadecide": {"step": "evaluate", "choice": "recipe", "size": "parameters", "share": "trained share",
                          "metrics": ["arc_challenge", "arc_easy", "boolq", "csqa", "hellaswag", "mmlu", "openbookqa",
                                      "piqa", "socialiqa", "winogrande"]}}


EARLY, FROM = 0.1, 150e6


def root(M, i):
    return next(x for x in M["selections"][i].instances.values() if x.node == M["T"].root).values


def scores(M, c, share=1.0, ids=False):
    """{size: {choice: score}} at that share of training, the score the metrics' mean, in points ({size: {choice:
       project}} with ids)."""
    own = records_by_project(M["trace"])
    out = {}
    for i, rs in own.items():
        v = root(M, i)
        if v.get(c["share"], 1.0) != share:
            continue
        ys = [recorded_value(rs, c["step"], i, m) for m in c["metrics"]]
        if all(y is not None for y in ys):
            out.setdefault(v[c["size"]], {})[v[c["choice"]]] = i if ids else 100 * st.fmean(ys)
    return out


def alike(a, b):
    """The share of pairs of choices both orders rank the same way."""
    keys = sorted(set(a) & set(b))
    pairs = [(x, y) for x, y in combinations(keys, 2) if a[x] != a[y] and b[x] != b[y]]
    return sum((a[x] > a[y]) == (b[x] > b[y]) for x, y in pairs) / len(pairs)


def order(M, c, say):
    S = scores(M, c)
    sizes = sorted(S)
    top = S[sizes[-1]]
    say(f"{len(top)} choices; the share of pairs ordered alike, each size against the largest ({sizes[-1]:g}):")
    for n in sizes[:-1]:
        say(f"  {n:g}: {100 * alike(S[n], top):.0f}%")
    share = alike(S[sizes[0]], top)
    say(f"the smallest ({sizes[0]:g}) against the largest: {100 * share:.0f}%; pass mark 75% or more: "
        f"{'passed' if share >= 0.75 else 'not passed'}")


def cost(M, c, say):
    S = scores(M, c)
    sizes = sorted(S)
    top = S[sizes[-1]]
    best = max(top.values())
    say(f"the largest ({sizes[-1]:g}): best {max(top, key=top.get)}, {best:.2f} points; the choice best at each size, "
        f"taken to the largest:")
    for n in sizes[:-1]:
        pick = max(S[n], key=S[n].get)
        say(f"  {n:g}: {pick}, {top[pick] - best:+.2f}")
    pick = max(S[sizes[0]], key=S[sizes[0]].get)
    lost = best - top[pick]
    say(f"the smallest's pick costs {lost:.2f} points at the largest; pass mark within 1: "
        f"{'passed' if lost <= 1 else 'not passed'}")


def forecast(M, c, say):
    given = business.dataset_info(M["id"]).get("preparation", {})
    largest = max(scores(M, c))
    projects = scores(M, c, ids=True)[largest]
    actual = scores(M, c)[largest]
    bar, made, errors = Progress("forecast", len(projects)), {}, []
    for choice, i in sorted(projects.items()):
        past = preparation.fold_of(M, given, i).past
        fs = [distribution(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
              for m in c["metrics"]]
        if all(fs):
            made[choice] = 100 * st.fmean(percentile(f, 0.5) for f in fs)
            errors.append(abs(made[choice] - actual[choice]) / actual[choice])
        bar.step()
    typical = st.median(errors)
    share = alike(made, actual)
    say(f"the largest ({largest:g}): {len(made)} of {len(projects)} choices forecast from the sizes below; the "
        f"benchmarks' mean, typical error {100 * typical:.1f}%, pairs ordered as the actual {100 * share:.0f}%")
    for choice in sorted(made, key=lambda k: -actual[k])[:5]:
        say(f"  {choice}: forecast {made[choice]:.2f}, actual {actual[choice]:.2f}")
    say(f"pass mark error 2% or under and pairs 75% or more: "
        f"{'passed' if typical <= 0.02 and share >= 0.75 else 'not passed'}")


def early(M, c, say):
    end, part = scores(M, c), scores(M, c, EARLY)
    say(f"the choices' order at {100 * EARLY:.0f}% of training against at the end, the share of pairs alike, by size:")
    held = []
    for n in sorted(part):
        share = alike(part[n], end[n])
        say(f"  {n:g}: {100 * share:.0f}%")
        if n >= FROM:
            held.append(share >= 0.8)
    say(f"pass mark 80% or more at each size from {FROM:g}: {'passed' if held and all(held) else 'not passed'}")


def made(M, c, given, i):
    """Project i's forecast, the metrics' mean of their medians in points, from its fold's past; None where any is
       missing."""
    past = preparation.fold_of(M, given, i).past
    fs = [distribution(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
          for m in c["metrics"]]
    return 100 * st.fmean(percentile(f, 0.5) for f in fs) if all(fs) else None


def line(xs, ys, at):
    """The least-squares line of ys on xs, read at at."""
    mx, my = st.fmean(xs), st.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
    return my + b * (at - mx)


def rivalled(M, c):
    """At each size with two below it, each choice: {"size", "choice", "actual", "model", "copy", "copy and shift",
       "fit"}, the rivals as in below and fit."""
    given = business.dataset_info(M["id"]).get("preparation", {})
    S, ids = scores(M, c), scores(M, c, ids=True)
    sizes = sorted(S)
    rows = []
    bar = Progress("rivals", sum(len(S[n]) for n in sizes[2:]))
    for k, n in enumerate(sizes[2:], 2):
        a, b = S[sizes[k - 1]], S[sizes[k - 2]]
        shift = median([a[x] - b[x] for x in a if x in b])
        for choice, y in sorted(S[n].items()):
            f = made(M, c, given, ids[n][choice])
            seen = [(math.log(m), S[m][choice]) for m in sizes[:k] if choice in S[m]]
            if f is not None and choice in a and len(seen) >= 2:
                rows.append({"size": n, "choice": choice, "actual": y, "model": f, "copy": a[choice],
                             "copy and shift": a[choice] + shift,
                             "fit": line([x for x, _ in seen], [v for _, v in seen], math.log(n))})
            bar.step()
    return rows


def against(rows, rivals, say):
    """Each size's median error in points and pairs ordered as the actual, the model and each rival; pooled, the
       model's median error less each rival's, 95% resampling the projects; whether every interval is below zero."""
    names = ("model",) + rivals
    say(f"each size forecast from those below; median error in points, pairs ordered as the actual, for "
        f"{', '.join(names)}:")
    for n in sorted({r["size"] for r in rows}):
        rs = [r for r in rows if r["size"] == n]
        cells = [f"{k} {median([abs(r['actual'] - r[k]) for r in rs]):.2f}, "
                 f"{100 * alike({r['choice']: r[k] for r in rs}, {r['choice']: r['actual'] for r in rs}):.0f}%"
                 for k in names]
        say(f"  {n:g} (n {len(rs)}): " + "; ".join(cells))
    passed = []
    for k in rivals:
        less = lambda rs, k=k: median([abs(r["actual"] - r["model"]) for r in rs]) - \
            median([abs(r["actual"] - r[k]) for r in rs])
        low, high = interval(rows, less)
        passed.append(high < 0)
        say(f"pooled (n {len(rows)}): the model's median error less the {k}'s {less(rows):+.2f} points "
            f"({low:+.2f} to {high:+.2f})")
    say(f"pass mark {'each' if len(rivals) > 1 else 'the'} interval below zero: "
        f"{'passed' if all(passed) else 'not passed'}")


def below(M, c, say):
    against(rivalled(M, c), ("copy", "copy and shift"), say)


def fit(M, c, say):
    against(rivalled(M, c), ("fit",), say)


def scrambled(M, c, say):
    import random
    S, rng = scores(M, c), random.Random(0)
    sizes = sorted(S)
    real, broken = [], []                                 # (size, choice, actual, copy)
    for k, n in enumerate(sizes[1:], 1):
        a = S[sizes[k - 1]]
        dealt = list(a.values())
        rng.shuffle(dealt)
        dealt = dict(zip(a, dealt))
        for choice, y in S[n].items():
            if choice in a:
                real.append((n, choice, y, a[choice]))
                broken.append((n, choice, y, dealt[choice]))
    err = lambda rs: median([abs(y - f) for _, _, y, f in rs])
    pairs = lambda rs: st.fmean(alike({r[1]: r[3] for r in rs if r[0] == n}, {r[1]: r[2] for r in rs if r[0] == n})
                                for n in sizes[1:])
    a, b, p = err(real), err(broken), pairs(broken)
    say(f"the copy from the size below, {len(real)} projects: median error in points, real {a:.2f}, the labels "
        f"shuffled {b:.2f} ({b / a if a else float('inf'):.1f} times); pairs ordered as the actual, the mean over "
        f"sizes, real {100 * pairs(real):.0f}%, shuffled {100 * p:.0f}%")
    say(f"pass mark twice the error or pairs 60% or under: {'passed' if b >= 2 * a or p <= 0.6 else 'not passed'} "
        f"(a control, passing by construction)")


MODES = {"order": order, "cost": cost, "forecast": forecast, "early": early, "below": below, "fit": fit,
         "scrambled": scrambled}


def main(dataset, mode):
    if dataset not in SOURCES or mode not in MODES:
        sys.exit(f"small_runs: one of {', '.join(SOURCES)}, and one of {', '.join(MODES)}")
    M = business.load_model(dataset)
    with across("small-runs.txt", f"{dataset} {mode}", [f"{d} {k}" for d in SOURCES for k in MODES]):
        MODES[mode](M, SOURCES[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
