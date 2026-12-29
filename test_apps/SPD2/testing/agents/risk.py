"""Whether some agents, or tools, carry less risk than others: the spread of their work around the model's forecast,
apart from its typical level. Each project step done by one agent (or with one tool) has its log ratio to the model's
forecast of it, leave-one-out (simulation.agent_view expected; 2026-12-07, before, to the step's first-half median);
each agent's own median of these in a half of the dates (random halves where the dates are shifted, MIMIC-IV) is
their level there, and the spread of their steps around it their risk.

   persistence   agents with at least MIN steps at a step in each half: the rank correlation between halves of
                 their spread (the interquartile range of their log ratios), against that of their level

Whether an agent's own spread forecasts better than everyone's is testing.agents.risk_model's, through the model's agent
context (2026-12-07; before, a percentile arm here, the agent's own level and spread set by hand).

   py -m testing.agents.risk      writes data/prospectingclaude/risk.txt"""

import math
import statistics as st
import sys

import business
from simulation import across, each, hashed
from simulation.agent_view import SHIFTED, expected, units
from simulation.scoring import q                 # here for the tests importing it from risk (one copy, 2026-12-05)
from testing.checks.trust import spearman

MIN = 10
RUNS = [("levy", "hours", "agents"), ("levy", "hours", "tools"), ("lade", "minutes", "agents"), ("hot", "work", "agents"),
        ("msha", "hours", "agents"), ("sf-buildings", "days", "agents"), ("bpic2012", "work", "agents"),
        ("moodle", "work", "agents"), ("scales", "duration", "agents"), ("wahis", "days", "agents"),
        ("taipei", "days", "agents"), ("washington", "days", "agents"),
        ("llm-training", "minutes", "agents")]                                  # 2026-12-23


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
    recs = units(M, metric, field=field)
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], f"{dataset} {field} expected")
    if dataset in SHIFTED:
        first = lambda p, t: hashed(p) == 0
    else:
        timed = sorted(t for *_, t, _ in recs if t)
        cut = timed[len(timed) // 2] if timed else None
        first = lambda p, t: bool(t) and t < cut
    by = {}                                              # (step, who) -> ([first half], [second half])
    for p, s, who, t, v in recs:
        if (p, s) in exp and (t or dataset in SHIFTED):
            by.setdefault((s, who), ([], []))[0 if first(p, t) else 1].append(math.log(v / exp[(p, s)]))
    both = {k: v for k, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
    noun = "tools" if field == "tools" else "agents"
    if len(both) < 10:
        say(f"{dataset} {metric}, {noun}: {len(both)} with {MIN}+ steps at a step in each half, too few")
        return
    r0, r1 = relative(both, 0), relative(both, 1)
    spread = spearman([r0[k] for k in both], [r1[k] for k in both])     # each against its step's typical spread
    level = spearman([st.median(v[0]) for v in both.values()], [st.median(v[1]) for v in both.values()])
    lo, hi = q([iqr(v[0]) for v in both.values()], 0.25), q([iqr(v[0]) for v in both.values()], 0.75)
    say(f"{dataset} {metric}, {noun}: {len(both)} {noun} at a step with {MIN}+ steps in each half; spread from "
        f"{math.exp(lo):.2f} to {math.exp(hi):.2f} times (quartiles of the interquartile ratio); rank correlation between "
        f"halves, spread {spread:+.2f}, level {level:+.2f}")


def main(which="all"):
    def act(item):                                       # each its own section (2026-12-16; before, one file rewritten)
        with across("risk.txt", " ".join(item), [" ".join(r) for r in RUNS]):
            run(*item, lambda s="": print(s, flush=True))
    each([r for r in RUNS if which in ("all", r[0])], act)   # one dataset, or all (2026-12-17)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
