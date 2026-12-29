"""Whether a risk limit can be mended where few past projects are like the one forecast (2026-12-20), after
testing.forecasting.new_method found the model's too near there. Five ways from the same past, h its records of like projects:

   model       the model as it is, no forecast where h is 0
   fallback    the model, and every record of the step where h is 0
   further     fallback, the limit read further out for the few, at rank 0.8 (h + 1) of the h; every record's limit
               where that is past the largest (h under 4)
   mixed       the model mixed with every record of the step at h / (h + k), as it mixes an agent's (business.implementation.contexts.mix)
   plain       every record of the step, no descriptors

First for a step treated as new, from n of its records (simulation.few_records); then for ordinary forecasts, CAP later
steps from the whole past at the cut (simulation.agent_view View), where a remedy must do no harm. The share over the
limit at r 0.8 (nominal 0.20), the typical ratio error, and the pinball score of the limit, lower better, less
fallback's with its 95% interval: over the draws for a new step, over the projects for the ordinary ones. The trials on
whole projects' forecasts are in IMPLEMENTATION.md (WIDEN, SHRINK_K, STEP_FALLBACK).

   py -m testing.forecasting.few_like <dataset>|all     writes the dataset's section of data/prospectingclaude/few-like.txt"""

import statistics as st
import sys

from business.analysis.forecasting import distribution, percentile
from business.implementation.fitting import least_squares
from business.implementation.contexts import mix
from simulation import across, evenly
from simulation.agent_view import View
from simulation.few_records import RUNS, draws
from simulation.outcomes import PAPERWORK
from simulation.progress import Progress
from simulation.scoring import interval, over, pinball, ratio

WAYS = ("model", "fallback", "further", "mixed", "plain")
SHOWN, CAP, R, SAMPLES = (5, 10, 20, 50, 200), 3000, 0.8, 1001


class Like:
    """How many like projects' records the last forecast was drawn from, read where the fit is given them."""

    def __init__(self):
        self.h, group, fitted = 0, least_squares.group_samples, least_squares.fitted_samples

        def of_group(memo, gkey, points, *rest):
            self.h = len(points)                         # no project forecast here is in the past it is read from
            return group(memo, gkey, points, *rest)

        def of_points(points, *rest):
            self.h = len(points)
            return fitted(points, *rest)
        least_squares.group_samples, least_squares.fitted_samples = of_group, of_points


def told(M, metric, like, s, p, trace, memo):
    """{way: (the median, the limit)}, None where there is no record of the step."""
    ask = lambda uses: distribution(s, metric, p, trace, M["selections"], M["mu"], M["T"], uses=uses,
                                    samples=SAMPLES, memo=memo)
    two = lambda f: (percentile(f, 0.5), percentile(f, R))
    like.h = 0
    f = ask(M["uses"].get(metric))                       # first, as where it reads nothing every is the same, kept
    h = like.h if f else 0
    every = ask(frozenset())
    if every is None:
        return None
    out = {"plain": two(every), "fallback": two(f or every), "mixed": two(mix(f, every, h, seed=f"{s} {p}"))}
    if f:
        out["model"] = two(f)
    reach = R * (h + 1) / h if h else 2
    out["further"] = (out["fallback"][0], percentile(f, reach) if reach <= 1 else out["plain"][1])
    return out


def table(say, cases):
    """The ways' scores over the cases, [[(actual, {way: (median, limit)})]], resampled case by case."""
    flat = lambda cs: [x for c in cs for x in c]
    rows = flat(cases)
    score = lambda way, cs: st.fmean(pinball(a, f[way][1], R) for a, f in flat(cs))
    for way in WAYS:
        mine = [(a, f[way]) for a, f in rows if way in f]
        if not mine:
            continue
        line = (f"      {way}: {len(mine) / len(rows):.0%} forecast, {over([(a, x[1]) for a, x in mine]):.2f} over, "
                f"{ratio([(a, x[0]) for a, x in mine]):.0%} off")
        if way not in ("model", "fallback"):
            less = lambda cs: score(way, cs) - score("fallback", cs)
            low, high = interval(cases, less, draws=400)
            line += f"; pinball {score(way, cases):.3f}, less fallback's {less(cases):+.3f} ({low:+.3f} to {high:+.3f})"
        elif way == "fallback":
            line += f"; pinball {score(way, cases):.3f}"
        say(line)


def run(dataset, say):
    metric, like, found = RUNS[dataset], Like(), {}
    for view, s, n, later, trace, _, tests, _ in draws(dataset, lambda k: Progress(f"{dataset} draws", k)):
        if n in SHOWN:
            memo = {}
            found.setdefault((later, n), []).append(
                [(a, x) for p, a in tests if (x := told(view.M, metric, like, s, p, trace, memo))])
    say(f"{dataset} {metric}")
    for later in (False, True):
        for n in SHOWN:
            if cases := [c for c in found.get((later, n), []) if c]:
                say(f"    a new step from {n} records, read on {'later projects' if later else 'others of the same dates'}")
                table(say, cases)
    view, memo, by = View(dataset, metric), {}, {}
    work = evenly([w for w in view.work if w[1][0] not in PAPERWORK.get(dataset, ())], CAP)
    bar = Progress(f"{dataset} ordinary", len(work))
    for p, steps, _, actual in work:
        bar.step()
        if x := told(view.M, metric, like, steps[0], p, view.past, memo):
            by.setdefault(p, []).append((actual, x))
    say(f"    ordinary forecasts, {sum(map(len, by.values()))} later steps of {len(by)} projects from the whole past")
    table(say, list(by.values()))


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"few_like: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("few-like.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
