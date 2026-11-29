"""The authoring check, where a descriptor made a step's forecast worse than the step's plain past median: does the
   spread left around the model's forecast vary with the descriptor's values? If it does, the descriptor bears on the
   work in a form the fit does not take (a share, a threshold, a different scale); if not, it does not drive the
   work. Each project's step forecast through the model (distribution, its median) and plainly (the past values'
   median), on the dataset's folds; the projects split into thirds by the descriptor's value.

   rank        the rank correlation of the model's absolute log error with the descriptor's value
   thirds      in each third: the typical error (median |actual - forecast| / forecast) of the model and the plain
               median, and the spread of the model's log errors (interquartile range, as a ratio)

   py -m simulation.authoring      writes data/prospectingclaude/authoring.txt"""

import math
import statistics as st

import business
import preparation
from business.analysis.forecasting import descriptor_values, distribution, numbers, recorded_value
from simulation import across
from simulation.progress import Memo, Progress, plan, records_by_project
from simulation.scoring import error, shown
from simulation.trust import spearman

# (dataset, metric, step, the descriptor: (node, name), or ("count", node) for the number of its instances)
CASES = [("dslib-it", "duration", "technical-design", ("count", "component-design")),
         ("dslib-it", "duration", "coding", ("count", "component-code")),
         ("dslib-it", "duration", "test-execution", ("count", "component-tests")),
         ("bpic2012", "work", "leads", ("application", "amount")),
         ("bpic2012", "work", "offers", ("application", "amount")),
         ("dslib-construction", "cost", "underfloor", ("underfloor-heating", "planned cost, underfloor")),
         ("dslib-construction", "cost", "roof-insulation", ("roof-insulation", "planned cost, roof-insulation"))]


def value(s, i, S, mu, key):
    if key[0] == "count":
        return numbers(s, i, S, mu).get(key[1], 0)
    return sum(descriptor_values(s, i, S, mu).get(key, [0]))


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def check(dataset, metric, step, key, say):
    M = business.load_model(dataset)
    S, mu, T = M["selections"], M["mu"], M["T"]
    own = records_by_project(M["trace"])
    actual = {i: y for i, rs in own.items() if (y := recorded_value(rs, step, i, metric)) is not None}
    planned = plan(preparation.folds(M, preparation.settings(dataset)), lambda i: i in actual)
    bar = Progress(f"{dataset} {step}", sum(len(c) for _, c in planned))
    rows, memo = [], Memo()                              # (descriptor's value, actual, model median, plain median)
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        past = {}
        for r in fold.past:
            if r.step == step and r.metric == metric:
                past[r.project] = past.get(r.project, 0) + r.value
        for i in chosen:
            bar.step()
            others = [y for p, y in past.items() if p != i]
            samples = distribution(step, metric, i, fold.past, S, mu, T, uses=M["uses"].get(metric), memo=shared)
            if samples is None or not others:
                continue
            m, p, y = q(samples, 0.5), q(others, 0.5), actual[i]
            if p > 0 and y > 0:                          # a model forecast of 0 or less kept, a miss
                rows.append((value(step, i, S, mu, key), y, m, p))
    label = f"{key[1]} count" if key[0] == "count" else f"{key[0]}.{key[1]}"
    if len(rows) < 6:
        say(f"  {dataset} {metric}, {step}, by {label}: {len(rows)} forecast, too few")
        return
    err = error
    logerr = lambda y, f: math.log(y / f) if f > 0 else math.inf
    rank = spearman([r[0] for r in rows], [abs(logerr(r[1], r[2])) for r in rows])
    rows.sort(key=lambda r: r[0])
    cells = []
    for k, name in enumerate(("low", "middle", "high")):
        part = rows[k * len(rows) // 3:(k + 1) * len(rows) // 3]
        logs = [logerr(r[1], r[2]) for r in part]
        cells.append(f"{name} ({part[0][0]:g}-{part[-1][0]:g}, n {len(part)}): model "
                     f"{st.median(err(r[1], r[2]) for r in part):.0%}, plain {st.median(err(r[1], r[3]) for r in part):.0%}, "
                     f"spread {math.exp(q(logs, 0.75) - q(logs, 0.25)):.1f}")
    say(f"  {dataset} {metric}, {step}, by {label} ({len(rows)} forecast): rank correlation of the model's error with "
        f"it {shown(rank)}")
    say("    " + " | ".join(cells))


def main():
    with across("authoring.txt", "authoring", ["authoring"]):
        for case in CASES:
            check(*case, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main()
