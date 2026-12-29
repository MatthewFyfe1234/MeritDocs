"""Whether a step's time is its own agent's or carries an earlier agent's too (2026-12-18): each project's residual
at the step (simulation.outcomes residuals) read as the sum of an effect of the step's agent and one of the agent of an
earlier step (Taipei: the contractor at Build and the designer whose drawings the permit approved), fitted by turns
(each effect the mean of its projects' residuals less the other's, ROUNDS times), on the projects whose two agents
differ and both have MIN or more (one agent at both steps cannot tell them apart; 2026-12-18). For each
kind of agent, its effects' rank correlation between random halves of the projects, fitted alone and with the other held; the share of the residuals' variance each carries alone and the two together;
and, for each kind, the same correlation with the other held and what the kind adds to the variance carried, against
those with its agents shuffled among the projects of each of the other's (SHUFFLES times; 2026-12-18 for both kinds,
before for the earlier agent's alone): many small groups carry some variance by chance. "within=<by>" takes each
residual within its step's group first (simulation.outcomes within), "band" the era.

   py -m testing.agents.two_agents <dataset> <step> <earlier step> [within=<by>]
                                            writes the section "<dataset> <step> <earlier>" (with the variant named) of
                                            data/prospectingclaude/two-agents.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MEASURED, MIN, at_step, half, load, residuals, within
from simulation.scoring import shown, spearman

ROUNDS, SHUFFLES = 20, 100


def fit(rows, both=True):
    """rows [(project, a, b, residual)]: the effects ({a: effect}, {b: effect}), a's alone where not both."""
    ea, eb = {}, {}
    for _ in range(ROUNDS if both else 1):
        for which, mine, other in ((0, ea, eb), (1, eb, ea)):
            sums = {}
            for row in rows:
                key, against = row[1 + which], row[2 - which]
                sums.setdefault(key, []).append(row[3] - (other.get(against, 0.0) if both else 0.0))
            mine.clear()
            mine.update({k: sum(v) / len(v) for k, v in sums.items()})
    return ea, eb


def explained(rows, ea, eb, use):
    """The share of the residuals' variance the effects in use (0 a, 1 b) carry."""
    r = [x[3] for x in rows]
    left = [x[3] - sum((ea, eb)[k][x[1 + k]] for k in use) for x in rows]
    return 1 - st.pvariance(left) / st.pvariance(r)


def holds(rows, which, both):
    """The rank correlation between random halves of the projects of kind which's effects."""
    a, b = (fit([x for x in rows if half(x[0]) == h], both)[which] for h in (True, False))
    keys = [k for k in a if k in b]
    return spearman([a[k] for k in keys], [b[k] for k in keys]) if len(keys) >= 10 else None, len(keys)


def run(dataset, step, earlier, say, by=None):
    M = load(dataset)
    res = residuals(M, dataset)
    if by:
        res = within(M, dataset, res, by)
    first = at_step(M, earlier)
    rows = [(p, who, first[p], e) for p, s, who, e in res if s == step and p in first and first[p] != who]
    while True:                                          # both agents with MIN or more among the projects kept
        count = {}
        for _, a, b, _ in rows:
            count[("a", a)] = count.get(("a", a), 0) + 1
            count[("b", b)] = count.get(("b", b), 0) + 1
        kept = [x for x in rows if count[("a", x[1])] >= MIN and count[("b", x[2])] >= MIN]
        if len(kept) == len(rows):
            break
        rows = kept
    if len(rows) < 100:
        say(f"{dataset} {step}: {len(rows)} projects whose two agents both have {MIN}+, too few")
        return
    ea, eb = fit(rows)
    la, lb = fit(rows, False)                            # each alone, the other not taken out
    say(f"{dataset} {step}{f', within {by}' if by else ''}, its agent against {earlier}'s: {len(rows)} projects, "
        f"{len(ea)} and {len(eb)} agents with {MIN}+; the residual's variance carried by {step}'s agent alone {explained(rows, la, {}, [0]):.0%}, "
        f"{earlier}'s alone {explained(rows, {}, lb, [1]):.0%}, the two together {explained(rows, ea, eb, [0, 1]):.0%}")
    for which, name in ((0, f"{step}'s agent"), (1, f"{earlier}'s agent")):
        (r1, n1), (r2, n2) = holds(rows, which, False), holds(rows, which, True)
        say(f"  {name}: effects between halves {shown(r1)} alone ({n1}), {shown(r2)} with the other held ({n2})")
    alone = (explained(rows, {}, lb, [1]), explained(rows, la, {}, [0]))     # the other kind's, without this one
    total = explained(rows, ea, eb, [0, 1])
    for which, name, other in ((0, step, earlier), (1, earlier, step)):
        real, _ = holds(rows, which, True)
        adds, rng, beat, more, chance = total - alone[which], random.Random(which), 0, 0, []
        groups = {}
        for i, x in enumerate(rows):
            groups.setdefault(x[2 - which], []).append(i)
        for n in range(SHUFFLES):
            if n % 20 == 0:
                print(f"  {name}'s agents, shuffles {n} of {SHUFFLES}", flush=True)
            moved = list(rows)
            for idx in groups.values():                  # this kind shuffled among each of the other's projects
                mine = [rows[i][1 + which] for i in idx]
                rng.shuffle(mine)
                for i, m in zip(idx, mine):
                    moved[i] = (rows[i][0], m, rows[i][2], rows[i][3]) if which == 0 else \
                        (rows[i][0], rows[i][1], m, rows[i][3])
            rho, _ = holds(moved, which, True)
            beat += rho is not None and real is not None and rho >= real
            chance.append(explained(moved, *fit(moved), [0, 1]) - alone[which])
            more += chance[-1] >= adds
        p = lambda k: f"as high in {k} of {SHUFFLES}, p {(k + 1) / (SHUFFLES + 1):.3f}"
        say(f"  {name}'s agents shuffled among each {other} agent's projects: the correlation with the other held "
            f"{p(beat)}; the variance they add {adds:.1%}, by chance a median {st.median(chance):.1%} ({p(more)})")


def main(dataset, step, earlier, *how):
    if dataset not in MEASURED:
        sys.exit(f"two_agents: {dataset} is not in simulation.outcomes MEASURED")
    by = next((h.split("=", 1)[1] for h in how if h.startswith("within=")), None)
    key = f"{dataset} {step} {earlier}" + (f" within {by}" if by else "")
    with across("two-agents.txt", key, list(MEASURED)):
        run(dataset, step, earlier, lambda s="": print(s, flush=True), by)


if __name__ == "__main__":
    main(*sys.argv[1:])
