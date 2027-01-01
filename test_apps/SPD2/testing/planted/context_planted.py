"""A context's effect planted (2026-12-30, after the write-ups: most contexts read today told nothing, filtered with the
fallback, and some of them marked slow steps within like units all the same). Whether "nothing" is no effect or one
the context machinery cannot see on the dataset: a made-up context, "marked" on a random SHARE of the metric's steps
(project and step; seeded), "plain" on the rest, its effect planted by multiplying the marked steps' records by each
of FACTORS in a copy of the trace. Each factor's trace forecast without context and with the made-up context filtered,
with the fallback (simulation.prospecting fallback), as the real contexts were read; the two scored on the projects
both forecast (simulation.prospecting common). A factor of 1 is the null: the context should then cost a little,
splitting the past, and the smallest factor where it gains is the effect the dataset's contexts could have shown.

   py -m testing.planted.context_planted <dataset> <metric> [share] [projects a fold]
                                       writes the dataset's section of data/prospectingclaude/context-planted.txt"""

import random
import sys
from dataclasses import replace

import business
from business.implementation.contexts import CONTEXTS
from simulation import across
from simulation.contexting import stamped
from simulation.prospecting import common, evaluate, fallback, model

FACTORS = (1.0, 1.25, 1.5, 2.0, 3.0)
SHARE = 0.2
NAME = "planted-context"


def marked(M, metric, share, seed=0):
    """{(project, step): "marked" or "plain"} over the steps with the metric recorded."""
    keys = sorted({(r.project, r.step) for r in M["trace"] if r.metric == metric})
    rng = random.Random(seed)
    return {k: "marked" if rng.random() < share else "plain" for k in keys}


def planted(trace, metric, labels, factor):
    """The trace with each marked step's numerical records of the metric multiplied by factor."""
    return [replace(r, value=r.value * factor)
            if r.metric == metric and isinstance(r.value, (int, float)) and labels.get((r.project, r.step)) == "marked"
            else r for r in trace]


def run(dataset, metric, share, per_fold):
    M = business.load_model(dataset)
    labels = marked(M, metric, share)
    steps = sorted({r.step for r in M["trace"] if r.metric == metric})
    base = stamped(M)
    print(f"{dataset} {metric}: {sum(v == 'marked' for v in labels.values())} of {len(labels)} steps marked "
          f"(share {share}), the effect planted at each of {FACTORS}", flush=True)
    CONTEXTS[NAME] = lambda t: labels.get((getattr(t, "project", None), getattr(t, "step", None)), "?")
    for factor in FACTORS:
        trace = planted(base, metric, labels, factor)
        tag = f"{metric}-planted-{share:g}-{factor:g}"
        print(f"\n== factor {factor:g}", flush=True)
        with model(trace=trace):
            evaluate(dataset, f"evaluation-{tag}-none", metric, per_fold, contexts=False)
            with fallback(), model(trace=trace, contexts={s: NAME for s in steps}):
                evaluate(dataset, f"evaluation-{tag}-context", metric, per_fold)
        common(dataset, {f"factor {factor:g}, none": f"evaluation-{tag}-none.json",
                         f"factor {factor:g}, the planted context": f"evaluation-{tag}-context.json"})


def main(dataset, metric, share=SHARE, per_fold=None):
    share = float(share)
    per_fold = int(per_fold) if per_fold else None
    with across("context-planted.txt", f"{dataset} {metric} share {share:g}", []):
        run(dataset, metric, share, per_fold)


if __name__ == "__main__":
    main(*sys.argv[1:])
