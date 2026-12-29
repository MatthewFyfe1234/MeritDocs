"""Development in a user, from the trace alone, where the dates are real: does a user's performance at a step change
as they do more of it, and do users keep their places?

Performance is each project step one agent did alone, against what it should take: the model's forecast of it,
leave-one-out (simulation.agent_view expected; 2026-12-07, before, the median of like projects' records), so a user
moving to harder work does not hide a change.

   trend      within each user with at least MIN such steps, in time order: log performance against log2(1 + n), n
              its executions of the step before, the model's count, with any credited by hand (n-tilde), each
              user's own level removed (fixed effects), the slopes pooled: the change
              per doubling of their own experience; and the share of users whose own slope is down (quicker).
   ranks      the users with at least MIN records in both halves of the dates, ranked by median performance in each
              half: the rank correlation (Spearman) between halves, whether the quick stay quick.

   With "adjusted", each record is taken against its month's median at the step as well, so a shift common to every
   user in a period (a growing caseload, a changing market) is not read as a user changing.

   py -m testing.agents.executor_trends <dataset> <metric> <step,step,...> [adjusted]
       prints, and writes its section of data/<dataset>/executor-trends.txt, keeping the others"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
from simulation import results, section
from simulation.agent_view import expected, units
from simulation.scoring import spearman

MIN = 10


def main(dataset_id, metric, steps, adjust=False):
    """adjust: take out each month's common shift."""
    ADJUST = adjust
    M = business.load_model(dataset_id)
    done = [u for u in units(M, metric, set(steps)) if u[3]]
    exp = expected(M, metric, [(p, s) for p, s, *_ in done], f"{dataset_id} expected")
    credited = M["credited"]
    rows = defaultdict(list)                             # step: [(time, agent, log performance)]
    for p, s, a, t, v in done:
        if (p, s) in exp:
            rows[s].append((t, a, math.log(v / exp[(p, s)])))
    lines = [f"{dataset_id} {metric}{', each month adjusted' if ADJUST else ''}"]
    for s in steps:
        perf = sorted(rows[s])
        rs = perf
        if len(rs) < 100:
            continue
        if ADJUST:                                       # each month's shift, common to every user, taken out
            by_month = defaultdict(list)
            for t, _, y in perf:
                by_month[t[:7]].append(y)
            shift = {m: st.median(v) for m, v in by_month.items()}
            perf = [(t, a, y - shift[t[:7]]) for t, a, y in perf]
        users = defaultdict(list)
        for t, a, y in perf:
            users[a].append(y)
        sums, down, fitted = [], 0, 0                    # each user's (sum xy, sum xx), their level removed
        for a, y in users.items():
            if len(y) < MIN:
                continue
            # the agent's executions of the step before each, the model's count (projects in which it executed s,
            # business.analysis.exposure amount), with any credited by hand, n-tilde_a(s)
            prior = credited.get(a, {}).get(s, 0)
            x = [math.log2(1 + prior + k) for k in range(len(y))]
            mx, my = st.mean(x), st.mean(y)
            sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
            sxx = sum((v - mx) ** 2 for v in x)
            if sxx:
                sums.append((sxy, sxx))
                fitted += 1
                down += sxy / sxx < 0
        slope = sum(a for a, _ in sums) / sum(b for _, b in sums) if sums else None
        ci = None
        if len(sums) >= 5:                               # the users resampled with replacement
            rng = random.Random(0)
            boot = sorted(sum(a for a, _ in pick) / sum(b for _, b in pick)
                          for pick in ([rng.choice(sums) for _ in sums] for _ in range(1000)))
            ci = (boot[25], boot[974])
        mid = rs[len(rs) // 2][0]
        halves = [defaultdict(list), defaultdict(list)]
        for t, a, y in perf:
            halves[t >= mid][a].append(y)
        both = [a for a in halves[0] if len(halves[0][a]) >= MIN and len(halves[1].get(a, [])) >= MIN]
        rho = spearman([st.median(halves[0][a]) for a in both], [st.median(halves[1][a]) for a in both]) \
            if len(both) >= 5 else None
        interval = (f" (95% {math.exp(ci[0]) - 1:+.1%} to {math.exp(ci[1]) - 1:+.1%})" if ci else "")
        trend = (f"trend: {fitted} users, per doubling {math.exp(slope) - 1:+.1%}{interval}, "
                 f"{down / fitted:.0%} getting quicker" if slope is not None and fitted else "trend: too few users")
        ranks = f"ranks: {len(both)} users, rho {rho:.2f}" if rho is not None else f"ranks: {len(both)} users, too few"
        lines.append(f"  {s:<14} {trend} | {ranks}")
    text = "\n".join(lines)
    print(text)
    section(results(dataset_id) / "executor-trends.txt", lines[0] + f" ({','.join(steps)})", text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(","), "adjusted" in sys.argv[4:])
