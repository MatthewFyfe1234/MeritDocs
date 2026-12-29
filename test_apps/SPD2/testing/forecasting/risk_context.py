"""Whether some contexts carry more risk than others: the spread of a step's records around the usual within each value
of a context read from the record's time (the weekday, the hour, the month), apart from its typical level. As
testing.agents.risk, with the context's value in place of the agent: each project step's log ratio to the model's
forecast of it, leave-one-out (simulation.agent_view expected; 2026-12-07, before, each record's to the step's
first-half median), the value read from its first record's time, in each half of the dates (random halves where the
dates are shifted, MIMIC-IV, which keeps the hour only).

   persistence   values with at least MIN steps at a step in each half: the rank correlation between halves of
                 their spread (interquartile range), against that of their level (median)

Whether a context's own records forecast better is the model's context weighting, tested in testing.forecasting.mixed_contexts
and testing.forecasting.two_contexts (2026-12-07; before, a percentile arm here, the value's own level and spread set by hand).

   py -m testing.forecasting.risk_context      writes data/prospectingclaude/risk-context.txt"""

import math
import statistics as st
import sys

import business
from business.implementation.contexts import CONTEXTS
from simulation import across, each, hashed
from simulation.agent_view import SHIFTED, expected, units
from testing.agents.risk import iqr, q, relative
from testing.checks.trust import spearman

MIN = 10                    # project steps, as testing.agents.risk (2026-12-07; before, 30 records)
RUNS = [("lade", "minutes"), ("levy", "hours"), ("pharma", "hours"), ("hot", "work"), ("msha", "hours"),
        ("sf-buildings", "days"), ("bpic2012", "work"), ("moodle", "work"), ("scales", "duration"), ("wahis", "days"),
        ("taipei", "days")]


def run(dataset, metric, say):
    M = business.load_model(dataset)
    recs = [u for u in units(M, metric, field=None) if u[3]]
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], f"{dataset} expected")
    if dataset in SHIFTED:
        first = lambda p, t: hashed(p) == 0
        names = ["hour"]
    else:
        cut = sorted(t for *_, t, _ in recs)[len(recs) // 2]
        first = lambda p, t: t < cut
        names = ["weekday", "month", "hour"]
    for name in names:
        value = CONTEXTS[name]
        by = {}
        for p, s, _, t, y in recs:
            if (p, s) in exp:
                try:
                    v = value(t)
                except ValueError:
                    continue
                by.setdefault((s, v), ([], []))[0 if first(p, t) else 1].append(math.log(y / exp[(p, s)]))
        if len({v for _, v in by}) < 3:
            continue                                     # times without hours, say
        both = {k: v for k, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
        if len(both) < 8:
            say(f"{dataset} {metric}, {name}: {len(both)} values at a step with {MIN}+ steps in each half, too few")
            continue
        r0, r1 = relative(both, 0), relative(both, 1)
        spread = spearman([r0[k] for k in both], [r1[k] for k in both])  # each against its step's typical spread
        level = spearman([st.median(v[0]) for v in both.values()], [st.median(v[1]) for v in both.values()])
        lo, hi = q([iqr(v[0]) for v in both.values()], 0.25), q([iqr(v[0]) for v in both.values()], 0.75)
        say(f"{dataset} {metric}, {name}: {len(both)} values at a step; spread {math.exp(lo):.2f}-{math.exp(hi):.2f} "
            f"times (quartiles); between halves, spread {spread:+.2f}, level {level:+.2f}")


def main(which="all"):
    def act(item):                                       # each its own section (2026-12-16; before, one file rewritten)
        with across("risk-context.txt", " ".join(item), [" ".join(r) for r in RUNS]):
            run(*item, lambda s="": print(s, flush=True))
    each([r for r in RUNS if which in ("all", r[0])], act)   # one dataset, or all (2026-12-17)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
