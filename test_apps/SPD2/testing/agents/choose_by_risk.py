"""Whether choosing agents at a higher risk level buys fewer overruns (2026-12-20), for SNN's priorities, which include the
level at which forecasts are read. Each step's agents are ranked by the model on the earlier half of the dates (random
halves where they are shifted), each one's forecast in its own context read at the median or at LEVEL (simulation.outcomes
ratings; 2026-12-28, before, their residuals' quantiles shrunk towards the step's by 10 records); the best quarter by
either is taken, at steps with LEAST agents or more, each with MIN records in both
halves. What the chosen agents' later work did, each agent weighing the same:

   typical     its median against the forecast
   bad day     its LEVEL quantile, the time exceeded one time in five
   far over    the share of it beyond the step's own LEVEL in the earlier half

for either choice, less all the ranked agents', and one choice less the other with its 95% interval over the agents; and
how many of the agents both choose. "holds" is the rank correlation between halves of the agents' spread (their LEVEL
quantile less their median), without which a risk level has nothing to choose by.

least=<n> (2026-12-23) a floor below MIN, for sources with few agents of MIN, named in the section.

   py -m testing.agents.choose_by_risk <dataset>|all [least=<n>]     writes the dataset's section of
                                                     data/prospectingclaude/choose-by-risk.txt"""

import math
import statistics as st
import sys

from simulation import across, hashed
from simulation.agent_view import SHIFTED
from simulation.dated import METRIC, dated
from simulation.outcomes import ratings, residuals
from simulation.scoring import interval, q, shown, spearman

MIN, LEAST, LEVEL, BOOT = 10, 4, 0.8, 1000


def run(dataset, say):
    if dataset in SHIFTED:
        from simulation.outcomes import load
        M = load(dataset)
        rows = [(p, s, who, hashed(p) == 0, e) for p, s, who, e in residuals(M, dataset)]
        past = [rec for rec in M["trace"] if hashed(rec.project) == 0]
    else:
        M, rows = dated(dataset)                         # in order of time
        cut = rows[len(rows) // 2][3]
        rows = [(p, s, who, t < cut, e) for p, s, who, t, e in rows]
        past = [rec for rec in M["trace"] if rec.time and str(rec.time) < cut]
    # the agents rated by the model on the earlier half, at the median and at LEVEL (simulation.outcomes ratings)
    earlier = [(p, s, who, e) for p, s, who, first, e in rows if first]
    rated = {r: ratings(M, dataset, earlier, lambda p: True, MIN, METRIC[dataset], r, f"{dataset} ratings at {r}",
                        past) for r in (0.5, LEVEL)}
    by, level = {}, {}
    for _, s, who, first, e in rows:
        by.setdefault((s, who), ([], []))[0 if first else 1].append(e)
        if first:
            level.setdefault(s, []).append(e)
    by = {k: v for k, v in by.items() if min(map(len, v)) >= MIN and all(k in rated[r] for r in rated)}
    steps = {}
    for s, who in sorted(by):
        steps.setdefault(s, []).append((s, who))
    steps = {s: ks for s, ks in steps.items() if len(ks) >= LEAST}
    if sum(map(len, steps.values())) < 20:
        say(f"{dataset}: {sum(map(len, steps.values()))} agents at a step, too few")
        return
    step_at = {s: {r: q(level[s], r) for r in (0.5, LEVEL)} for s in steps}
    picks = {r: {k for ks in steps.values() for k in sorted(ks, key=lambda k: rated[r][k])[:max(1, len(ks) // 4)]}
             for r in (0.5, LEVEL)}
    late = {}
    for ks in steps.values():
        read = {k: (q(by[k][1], 0.5), q(by[k][1], LEVEL), st.fmean(e > step_at[k[0]][LEVEL] for e in by[k][1]))
                for k in ks}
        mean = [st.fmean(v[m] for v in read.values()) for m in range(3)]
        late.update({k: tuple(a - b for a, b in zip(v, mean)) for k, v in read.items()})
    agents = {}
    for k in late:
        agents.setdefault(k[1], []).append(k)
    cases = [agents[a] for a in sorted(agents)]

    def of(r, m):
        return lambda cs: (lambda v: st.fmean(v) if v else None)([late[k][m] for c in cs for k in c if k in picks[r]])

    def less(m):
        def gap(cs):
            a, b = of(LEVEL, m)(cs), of(0.5, m)(cs)
            return None if None in (a, b) else a - b
        return gap
    tell = lambda m, x: f"{math.exp(x) - 1:+.1%}" if m < 2 else f"{100 * x:+.1f} points"
    spread = lambda h: [q(by[k][h], LEVEL) - q(by[k][h], 0.5) for k in late]
    n = len(picks[0.5])
    say(f"{dataset}: {len(late)} agents at {len(steps)} steps, {n} chosen; both choose {len(picks[0.5] & picks[LEVEL]) / n:.0%}; "
        f"holds {shown(spearman(spread(0), spread(1)))}")
    for m, name in enumerate(("typical", "bad day", "far over")):
        low, high = interval(cases, less(m), draws=BOOT)
        say(f"  {name}: chosen at the median {tell(m, of(0.5, m)(cases))}, at {LEVEL} {tell(m, of(LEVEL, m)(cases))}; "
            f"the second less the first {tell(m, less(m)(cases))} ({tell(m, low)} to {tell(m, high)})")


def main(which, floor=None):
    global MIN
    MIN = floor or MIN                                   # least=<n>, a lower floor, named in the section (2026-12-23)
    if which not in ("all", *METRIC):
        sys.exit(f"choose_by_risk: {which} is not one of {', '.join(METRIC)}")
    for dataset in METRIC:
        if which in ("all", dataset):
            with across("choose-by-risk.txt", dataset + (f" least {floor}" if floor else ""), list(METRIC)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1], next((int(a.split("=", 1)[1]) for a in sys.argv[2:] if a.startswith("least=")), None))
