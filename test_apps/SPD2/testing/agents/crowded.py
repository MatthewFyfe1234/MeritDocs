"""What is left of choosing the best agents when every project wants them (2026-12-20), for SNN's choice of agents by their
forecasts. Each step's agents are rated by the model on the earlier half of the dates (simulation.outcomes ratings, from
the records before the cut; 2026-12-28, before, their mean residual shrunk by 10 records), MIN records or more in both
halves. The later half's work at the step is then handed out
again, quarter by quarter, to the best rated first, each taking no more than it did in that quarter and SLACK of it
besides, until the quarter's work is done:

   slack 0%        as it was, nothing to gain
   no limit        the best rated who worked that quarter takes it all

What is delivered is read by each agent's level over the later half, which the rating has not seen: the time saved
against the work as it was shared, with its 95% interval over the agents, each agent's work drawn with it; and the share
of the unlimited gain kept. Agents are taken to work as well however much they are given, and the queue that forms for the
best is not counted.

   py -m testing.agents.crowded <dataset>|all     writes the dataset's section of data/prospectingclaude/crowded.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.dated import METRIC, centred, dated
from simulation.outcomes import ratings
from simulation.scoring import interval

MIN, SLACKS, BOOT = 10, (0.1, 0.25, 0.5, 1.0, 3.0, math.inf), 400
RUNS = [d for d in METRIC if d != "mimic-iv-hospital"]   # its dates are shifted


def delivered(agents, slack):
    """The mean level of the work handed out again less that of the work as it was, over every step and quarter;
       agents [(step, rating, later level, {quarter: pieces})]."""
    at = {}
    for s, rating, level, pieces in agents:
        for k, n in pieces.items():
            at.setdefault((s, k), []).append((rating, level, n))
    was = now = total = 0.0
    for v in at.values():
        left = work = sum(n for *_, n in v)
        total += work
        was += sum(level * n for _, level, n in v)
        for _, level, n in sorted(v):
            take = min(left, n * (1 + slack))
            now += level * take
            left -= take
            if left <= 0:
                break
    return (now - was) / total if total else None


def run(dataset, say):
    M, rows = dated(dataset)
    rows = centred(rows)
    cut = rows[len(rows) // 2][3]
    by = {}
    for _, s, who, t, e in rows:
        by.setdefault((who, s), ([], []))[0 if t < cut else 1].append((t, e))
    rated = ratings(M, dataset, [(p, s, who, e) for p, s, who, t, e in rows if t < cut], lambda p: True, MIN,
                    METRIC[dataset], past=[rec for rec in M["trace"] if rec.time and str(rec.time) < cut])
    agents = {}
    for (who, s), (a, b) in sorted(by.items()):
        if min(len(a), len(b)) >= MIN and (s, who) in rated:
            pieces = {}
            for t, _ in b:
                quarter = (t[:4], (int(t[5:7]) - 1) // 3)
                pieces[quarter] = pieces.get(quarter, 0) + 1
            agents.setdefault(who, []).append((s, rated[s, who], st.fmean(e for _, e in b), pieces))
    cases = [agents[a] for a in sorted(agents)]
    if len(cases) < 10:
        say(f"{dataset}: {len(cases)} agents rated in both halves, too few")
        return
    flat = lambda cs: [x for c in cs for x in c]
    per = {}
    for s, _, _, pieces in flat(cases):
        for k in pieces:
            per[s, k] = per.get((s, k), 0) + 1
    say(f"{dataset}: {len(cases)} agents, {len({x[0] for x in flat(cases)})} steps, a median of "
        f"{st.median(per.values()):.0f} rated agents at work in a step and quarter")
    full = delivered(flat(cases), math.inf)
    for slack in SLACKS:
        real = delivered(flat(cases), slack)
        low, high = interval(cases, lambda cs: delivered(flat(cs), slack), draws=BOOT)
        name = "no limit" if slack == math.inf else f"slack {slack:.0%}"
        saved = lambda x: f"{1 - math.exp(x):.1%}"
        say(f"  {name}: {saved(real)} of the time saved ({saved(high)} to {saved(low)})"
            + (f", {real / full:.0%} of the unlimited" if full < 0 and slack != math.inf else ""))


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"crowded: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("crowded.txt", dataset, RUNS):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
