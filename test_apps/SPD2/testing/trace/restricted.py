"""What the commons keeps where competitors may not see one another's records as they come (2026-12-19), for TBP's
competition law: they are delayed, or shown as averages.

The parties, the cut and the steps forecast as testing.trace.commons. Each of a party's later steps is forecast from its
own past mixed with a pool at the own share h / (h + k) (business.project mix), the pool:

   open        every party's records by the cut
   1 year, 2 years   its own by the cut, the others' only where they had ended a year, or two, before it
   averages    for every party together, the step's spread of values with no descriptor of the work behind them, what a
               published benchmark gives

Each way's typical error and its difference from the party's own records alone and from the open commons, 95% intervals
over the parties. The hospital's dates are shifted, so only its averages are read.

Since 2026-12-23 (a review, for the hub's scores) as testing.trace.commons: metric another than the outcome's, backoff
to k like cases; and delays, the lags in days in place of a year and two.

   py -m testing.trace.restricted <dataset>|all [metric=<m>] [backoff=<k>] [delays=<days>,<days>]     writes the
                                                 dataset's section (with the variant named) of
                                                 data/prospectingclaude/restricted.txt"""

import sys
from datetime import timedelta

import preparation
from business.analysis.forecasting import distribution as forecast, percentile
from business.implementation.contexts import CONTEXT_K, mix
from simulation import across, evenly
from simulation.agent_view import SHIFTED, View
from testing.trace.commons import CAP, PARTY
from simulation.descriptors import named
from simulation.hooks import backed_off
from simulation.outcomes import MEASURED
from simulation.progress import Progress
from simulation.scoring import interval, typical

SAMPLES, YEARS = 1001, (1, 2)
DATASETS = ("washington", "scales", "sf-buildings", "taipei", "mimic-iv-hospital",
            "cincinnati-fleet", "llm-training")                    # the last two 2026-12-23


def run(dataset, say, metric=None, backoff=None, delays_in=None):
    metric, (name, of) = metric or MEASURED[dataset]["metric"], PARTY[dataset]
    view = View(dataset, metric)
    M = view.M
    combine = M.get("combine", {}).get(metric)           # as testing.trace.commons reads another metric (2026-12-23)
    like = M.get("like", {}).get(metric)
    fc = backed_off(backoff)(forecast) if backoff else forecast
    distribution = lambda *a, **kw: fc(*a, combine=combine, like=like, **kw)
    lags = delays_in or tuple(365 * y for y in YEARS)
    party, times = of(M), preparation.step_times(M)
    past, steps = {}, {}
    for r in view.past:
        if r.metric == metric and r.project in party:
            past.setdefault((party[r.project], r.step), set()).add(r.project)
    for r in M["trace"]:
        if r.metric == metric and r.project in party and not view.first(r.project) \
                and isinstance(r.value, (int, float)) and (party[r.project], r.step) in past:
            steps[(r.project, r.step)] = steps.get((r.project, r.step), 0) + r.value
    keys = evenly(sorted(k for k, v in steps.items() if v > 0), CAP)
    delays = {}
    if dataset not in SHIFTED:
        cut = max(times[(r.project, r.step)][1] for r in view.past if (r.project, r.step) in times)
        for d in lags:
            label = f"{d // 365} year{'s' if d > 365 else ''}" if d % 365 == 0 else f"{d} days"
            delays[label] = {
                (r.project, r.step) for r in view.past
                if (r.project, r.step) in times and times[(r.project, r.step)][1] <= cut - timedelta(days=d)}
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get(metric)
    contexts, memo, got = {}, {}, {}

    def context(g, way):
        if (g, way) not in contexts:
            seen = delays.get(way, ())
            contexts[(g, way)] = lambda r: party.get(r.project) == g or (r.project, r.step) in seen
            contexts[(g, way)].kept = True
        return contexts[(g, way)]

    ways, bar = ["open", *delays, "averages"], Progress(f"{dataset} {metric} by {name}", len(keys))
    for i, s in keys:
        bar.step()
        g = party[i]
        read = lambda c=None, u=uses: distribution(s, metric, i, view.past, S, mu, T, c, uses=u, memo=memo,
                                                   samples=SAMPLES)
        pools = {"open": read(), "averages": read(u=set()), **{w: read(context(g, w)) for w in delays}}
        own = read(context(g, "own"))
        if own is None or any(f is None for f in pools.values()):
            continue
        h = len(past[(g, s)])
        got[(i, s)] = {"own": percentile(own, 0.5),
                       **{w: percentile(mix(own, pools[w], h, CONTEXT_K, f"{i}|{s}"), 0.5) for w in ways}}
    by = {}
    for k in got:
        by.setdefault(party[k[0]], []).append(k)
    cases = list(by.values())
    err = lambda way, ks: typical([(steps[k], got[k][way]) for k in ks])
    every = list(got)
    say(f"{dataset} {metric}: {len(got)} of {len(keys)} steps every way forecasts, {len(cases)} {name}s"
        f"{', too few to trust the intervals' if len(cases) < 20 else ''}; own alone {err('own', every):.0%}"
        + "".join(f"; {w} back, {len(d) / len({(r.project, r.step) for r in view.past}):.0%} of the steps"
                  for w, d in delays.items()))
    for way in ways:
        cell = f"  {way}: {err(way, every):.0%}"
        for against in ("own", "open"):
            if way != against and len(cases) >= 5:
                gap = lambda cs: (lambda ks: err(way, ks) - err(against, ks))([k for c in cs for k in c])
                span = interval(cases, gap, draws=500)
                cell += f"; less {against} {100 * gap(cases):+.1f} points ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})"
        say(cell)


def main(which, *how):
    if which not in ("all", *DATASETS):
        sys.exit(f"restricted: {which} is not one of {', '.join(DATASETS)}")
    metric = next((h.split("=", 1)[1] for h in how if h.startswith("metric=")), None)
    backoff = next((int(h.split("=", 1)[1]) for h in how if h.startswith("backoff=")), None)
    delays = next((tuple(int(d) for d in h.split("=", 1)[1].split(",")) for h in how if h.startswith("delays=")),
                  None)
    variant = " ".join(x for x in (metric or "", f"backoff {backoff}" if backoff else "",
                                   f"delays {','.join(map(str, delays))}" if delays else "") if x)
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("restricted.txt", f"{dataset} {variant}".strip(), list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True), metric and named(dataset, metric), backoff, delays)


if __name__ == "__main__":
    main(*sys.argv[1:])
