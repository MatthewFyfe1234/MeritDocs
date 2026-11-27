"""Whether some agents, or tools, carry less risk than others: the spread of their work around the usual, apart from
its typical level. Each record naming one agent (or one tool) has its log ratio to the step's median in the first half
of the dates (random halves where the dates are shifted, MIMIC-IV); each agent's own median of these is their level,
and the spread of their records around their own level is their risk.

   persistence   agents with at least MIN records at a step in each half: the rank correlation between halves of
                 their spread (the interquartile range of their log ratios), against that of their level
   percentile    the second half's records of agents with MIN or more in the first, each forecast at its agent's own
                 level, its spread read either from everyone's first-half records around their own levels (pooled) or
                 from the agent's own: the share over the r 0.8 value and the width from r 0.2 to r 0.8, for the
                 steadiest third of agents and the most erratic third (by first-half spread)

   py -m simulation.risk      writes data/prospectingclaude/risk.txt"""

import contextlib
import math
import statistics as st
import sys
import zlib

import business
from simulation import results
from simulation.prospecting import Tee
from simulation.trust import spearman

MIN = 10
RUNS = [("levy", "hours", "agents"), ("levy", "hours", "tools"), ("mimic-iv", "duration", "agents"),
        ("mimic-iv", "duration", "tools"), ("lade", "minutes", "agents"), ("hot", "work", "agents"),
        ("msha", "hours", "agents"), ("sf-buildings", "days", "agents"), ("bpic2012", "work", "agents"),
        ("moodle", "work", "agents"), ("scales", "duration", "agents"), ("wahis", "days", "agents")]


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def iqr(xs):
    return q(xs, 0.75) - q(xs, 0.25)


def relative(groups, half):
    """Each group's spread, (step, who): ([first half], [second half]), over the median spread of the groups at its
       step in that half, so that a step's own variability is not read as its agents'."""
    at = {}
    for (s, _), v in groups.items():
        at.setdefault(s, []).append(iqr(v[half]))
    typical = {s: st.median(v) for s, v in at.items()}
    return {k: iqr(v[half]) / typical[k[0]] if typical[k[0]] > 0 else 1.0 for k, v in groups.items()}


def run(dataset, metric, field, say):
    M = business.load_model(dataset)
    recs = [r for r in M["trace"] if r.metric == metric and isinstance(r.value, (int, float)) and r.value > 0
            and getattr(r, field) and len(getattr(r, field)) == 1]
    if dataset == "mimic-iv":
        first = lambda r: zlib.crc32(r.project.encode()) % 2 == 0
    else:
        timed = sorted(r.time for r in recs if r.time)
        cut = timed[len(timed) // 2] if timed else None
        first = lambda r: r.time is not None and r.time < cut
    med = {}
    for r in recs:
        if first(r):
            med.setdefault(r.step, []).append(r.value)
    med = {s: st.median(v) for s, v in med.items()}
    by = {}                                              # (step, who) -> ([first half], [second half])
    for r in recs:
        if r.step in med:
            who = next(iter(getattr(r, field)))
            by.setdefault((r.step, who), ([], []))[0 if first(r) else 1].append(math.log(r.value / med[r.step]))
    both = {k: v for k, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
    noun = "tools" if field == "tools" else "agents"
    if len(both) < 10:
        say(f"{dataset} {metric}, {noun}: {len(both)} with {MIN}+ records at a step in each half, too few")
        return
    r0, r1 = relative(both, 0), relative(both, 1)
    spread = spearman([r0[k] for k in both], [r1[k] for k in both])     # each against its step's typical spread
    level = spearman([st.median(v[0]) for v in both.values()], [st.median(v[1]) for v in both.values()])
    lo, hi = q([iqr(v[0]) for v in both.values()], 0.25), q([iqr(v[0]) for v in both.values()], 0.75)
    say(f"{dataset} {metric}, {noun}: {len(both)} {noun} at a step with {MIN}+ records in each half; spread from "
        f"{math.exp(lo):.2f} to {math.exp(hi):.2f} times (quartiles of the interquartile ratio); rank correlation between "
        f"halves, spread {spread:+.2f}, level {level:+.2f}")
    # the percentile: own level, pooled against own spread
    fitted = {k: v for k, v in by.items() if len(v[0]) >= MIN and v[1]}
    around = {}
    for (s, who), (a, _) in fitted.items():
        c = st.median(a)
        around.setdefault(s, []).extend(x - c for x in a)
    rel = relative({k: (v[0], v[0]) for k, v in fitted.items()}, 0)
    ranked = sorted(fitted, key=lambda k: rel[k])                      # steady or erratic for its step
    third = len(ranked) // 3
    groups = {"steadiest third": ranked[:third], "most erratic third": ranked[-third:]}
    cells = []
    for name, keys in groups.items():
        res = {"pooled": [], "own": []}
        for k in keys:
            a, b = fitted[k]
            c = st.median(a)
            own = [x - c for x in a]
            for kind, d in (("pooled", around[k[0]]), ("own", own)):
                p20, p80 = c + q(d, 0.2), c + q(d, 0.8)
                res[kind] += [(x > p80, p80 - p20) for x in b]
        cells.append(f"{name}: over r 0.8 pooled {st.mean(o for o, _ in res['pooled']):.2f}, own "
                     f"{st.mean(o for o, _ in res['own']):.2f}; width pooled {math.exp(st.median(w for _, w in res['pooled'])):.2f}x, "
                     f"own {math.exp(st.median(w for _, w in res['own'])):.2f}x")
    say("  " + " | ".join(cells))


def main():
    with open(results(None) / "risk.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        say = lambda s="": print(s, flush=True)
        for dataset, metric, field in RUNS:
            try:
                run(dataset, metric, field, say)
            except Exception as e:
                say(f"{dataset} {metric} {field}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
