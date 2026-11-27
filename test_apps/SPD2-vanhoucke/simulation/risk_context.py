"""Whether some contexts carry more risk than others: the spread of a step's records around the usual within each value
of a context read from the record's time (the weekday, the hour, the month), apart from its typical level. As
simulation.risk, with the context's value in place of the agent: each record's log ratio to the step's median in the
first half of the dates (random halves where the dates are shifted, MIMIC-IV, which keeps the hour only).

   persistence   values with at least MIN records at a step in each half: the rank correlation between halves of
                 their spread (interquartile range), against that of their level (median)
   percentile    the second half forecast at the value's own level, its spread everyone's at the step or the value's
                 own: the share over r 0.8 and the width from r 0.2 to r 0.8, for the steadiest third of values and
                 the most erratic third

   py -m simulation.risk_context      writes data/prospectingclaude/risk-context.txt"""

import contextlib
import math
import statistics as st
import sys
import zlib

import business
from business.analysis.forecasting import CONTEXTS
from simulation import results
from simulation.prospecting import Tee
from simulation.risk import iqr, q, relative
from simulation.trust import spearman

MIN = 30
RUNS = [("lade", "minutes"), ("levy", "hours"), ("pharma", "hours"), ("hot", "work"), ("msha", "hours"),
        ("sf-buildings", "days"), ("bpic2012", "work"), ("moodle", "work"), ("scales", "duration"), ("wahis", "days"),
        ("mimic-iv", "duration")]


def run(dataset, metric, say):
    M = business.load_model(dataset)
    recs = [r for r in M["trace"] if r.metric == metric and isinstance(r.value, (int, float)) and r.value > 0 and r.time]
    if dataset == "mimic-iv":
        first = lambda r: zlib.crc32(r.project.encode()) % 2 == 0
        names = ["hour"]
    else:
        cut = sorted(r.time for r in recs)[len(recs) // 2]
        first = lambda r: r.time < cut
        names = ["weekday", "month", "hour"]
    med = {}
    for r in recs:
        if first(r):
            med.setdefault(r.step, []).append(r.value)
    med = {s: st.median(v) for s, v in med.items()}
    for name in names:
        value = CONTEXTS[name]
        by = {}
        for r in recs:
            if r.step in med:
                try:
                    v = value(r.time)
                except ValueError:
                    continue
                by.setdefault((r.step, v), ([], []))[0 if first(r) else 1].append(math.log(r.value / med[r.step]))
        if len({v for _, v in by}) < 3:
            continue                                     # times without hours, say
        both = {k: v for k, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
        if len(both) < 8:
            say(f"{dataset} {metric}, {name}: {len(both)} values at a step with {MIN}+ records in each half, too few")
            continue
        r0, r1 = relative(both, 0), relative(both, 1)
        spread = spearman([r0[k] for k in both], [r1[k] for k in both])  # each against its step's typical spread
        level = spearman([st.median(v[0]) for v in both.values()], [st.median(v[1]) for v in both.values()])
        lo, hi = q([iqr(v[0]) for v in both.values()], 0.25), q([iqr(v[0]) for v in both.values()], 0.75)
        pooled = {}
        for (s, _), (a, _) in both.items():
            c = st.median(a)
            pooled.setdefault(s, []).extend(x - c for x in a)
        ranked = sorted(both, key=lambda k: r0[k])
        third = max(1, len(ranked) // 3)
        cells = []
        for label, keys in (("steadiest third", ranked[:third]), ("most erratic third", ranked[-third:])):
            res = {"all": [], "own": []}
            for k in keys:
                a, b = both[k]
                c = st.median(a)
                for kind, d in (("all", pooled[k[0]]), ("own", [x - c for x in a])):
                    p20, p80 = c + q(d, 0.2), c + q(d, 0.8)
                    res[kind] += [(x > p80, p80 - p20) for x in b]
            over = {k: st.mean(o for o, _ in v) for k, v in res.items()}
            width = {k: math.exp(st.median(w for _, w in v)) for k, v in res.items()}
            cells.append(f"{label}: over {over['all']:.2f} -> {over['own']:.2f}, width {width['all']:.2f}x -> "
                         f"{width['own']:.2f}x")
        say(f"{dataset} {metric}, {name}: {len(both)} values at a step; spread {math.exp(lo):.2f}-{math.exp(hi):.2f} "
            f"times (quartiles); between halves, spread {spread:+.2f}, level {level:+.2f}")
        say("  everyone's spread -> the value's own, over r 0.8 and width: " + " | ".join(cells))


def main():
    with open(results(None) / "risk-context.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        say = lambda s="": print(s, flush=True)
        for dataset, metric in RUNS:
            try:
                run(dataset, metric, say)
            except Exception as e:
                say(f"{dataset} {metric}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
