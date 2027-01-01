"""A weak context mixed in rather than filtered: each step forecast from everyone's records mixed with those sharing
its context's value, the value's share h / (h + 20), h the past projects sharing it at the step
(simulation.hooks.pooled, as for agents), so a context never thins the records it forecasts from. Against the
forecast without it, the context filtered with the fallback (simulation.prospecting.fallback), and the mix of a
placebo (the values shuffled within each step). Whether a real but weak context, differing within agents but not
sharpening the forecast as a filter, can be used at all. Each run on the projects every run forecast.

   py -m testing.forecasting.mixed_contexts <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/mixed-contexts.txt"""

import random
import sys
from collections import defaultdict

import business
from business.implementation.contexts import CONTEXTS
from simulation import across
from simulation.coupled import generic
from simulation.hooks import forecasting as wrapped, pooled
from simulation.prospecting import common, evaluate, fallback, model

# dataset: (metric, projects a fold, [(context name, builder)])
RUNS = {"moodle": ("turnaround", 200, [("month", generic("month")), ("week", generic("week")),
                                        ("weekday", generic("weekday"))]),
        "bpic2012": ("turnaround", 300, [("hour", generic("hour"))]),
        # (2026-12-30) contexts that mark slow steps within like units yet tell nothing filtered, splitting the past
        "washington": ("days", 300, [("chain", lambda M, m: _source("washington").labels("chain")(M, m)),
                                     ("late-start", lambda M, m: _source("washington").labels("late-start")(M, m))]),
        "sf-buildings": ("days", 300, [("failed-before", lambda M, m: _source("sf_buildings").failed_labels(M))])}


def _source(name):
    import importlib
    return importlib.import_module(f"testing.sources.{name}.prospecting")


def shuffled(labels, seed=0):
    """The labels shuffled among each step's own projects: the step keeps its mix of values, meaning nothing."""
    by, out, rng = defaultdict(list), {}, random.Random(seed)
    for k in labels:
        by[k[1]].append(k)
    for keys in by.values():
        values = [labels[k] for k in keys]
        rng.shuffle(values)
        out.update(zip(keys, values))
    return out


def run(dataset):
    metric, per_fold, contexts = RUNS[dataset]
    M = business.load_model(dataset)
    steps = sorted({r.step for r in M["trace"] if r.metric == metric})
    name = lambda tag: f"mixed-{metric}-{tag}"
    runs = {"none": f"{name('none')}.json"}
    evaluate(dataset, name("none"), metric, per_fold, contexts=False)
    for c, build in contexts:
        labels = build(M, metric)
        with wrapped(pooled(labels, metric)):
            evaluate(dataset, name(f"{c}-mixed"), metric, per_fold, contexts=False)
        with wrapped(pooled(shuffled(labels), metric)):
            evaluate(dataset, name(f"{c}-mixed-placebo"), metric, per_fold, contexts=False)
        # filtered, with the fallback: the context read from the labels at each step
        CONTEXTS[f"labels-{c}"] = (lambda vs: lambda t: vs.get(
            (getattr(t, "project", None), getattr(t, "step", None)), "?"))(labels)
        from simulation.contexting import stamped
        with fallback(), model(trace=stamped(M), contexts={s: f"labels-{c}" for s in steps}):
            evaluate(dataset, name(f"{c}-filtered"), metric, per_fold)
        runs.update({f"{c} mixed": f"{name(f'{c}-mixed')}.json", f"{c} mixed placebo": f"{name(f'{c}-mixed-placebo')}.json",
                     f"{c} filtered": f"{name(f'{c}-filtered')}.json"})
    common(dataset, runs)


def main(which):
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("mixed-contexts.txt", dataset, list(RUNS)):
                run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
