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

With tool in place of the earlier step (2026-12-30, data/llm/testing-ideas.md, A tool shared across agents): the second
kind is the step's own tool shared across agents, of the tools on its records the one run by the most agents (MLPerf's
framework release, run by many organisations, where each system is its organisation's own), two or more: the tool's
effect apart from the agent's. A tool the project's own descriptor names is not among those (2026-12-30, once MLPerf's
accelerator became a tool too, so plain "tool" reads the release as before); "tool=<descriptor>" reads that one instead,
the record's tool whose name is the descriptor's value (MLPerf's accelerator, data/llm/testing-ideas.md, Agent and
tool apart).

"unit=<sep>" (2026-12-30, after a review): projects whose ids agree before sep are one unit, its residual their
median, so repeat runs of one submission (MLPerf's "--<run>") count once in the effects, the halves and the shuffles.
"within=a+b" takes the residuals within cells of several keys (simulation.outcomes within).
"least=<n>" (2026-12-30, a review: by submission only 6 organisations and 4 accelerators reach 10) each agent and tool
with n or more units in place of MIN, 30 rows in place of 100, and the halves read on 5 agents in place of 10.
"less=<node.name>,..." (2026-12-30, a review: the forecast reading the accelerator takes the chip's effect out before
this test sees it) the forecast blind to those descriptors (simulation.outcomes blind), so the tool and the agent
compete for the same time.

"halves=date" (2026-12-31, data/llm/llm-training/SNN.md 124) the halves the earlier and later projects by the step's
date, split at the median, in place of random ones: whether an effect read on the past holds on what follows.

   py -m testing.agents.two_agents <dataset> <step> <earlier step>|tool|tool=<descriptor> [within=<by>] [unit=<sep>]
                                   [least=<n>] [less=<node.name>,...] [halves=date]
                                            writes the section "<dataset> <step> <earlier>" (with the variant named) of
                                            data/prospectingclaude/two-agents.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MEASURED, MIN, at_step, blind, half, load, residuals, root, within
from simulation.scoring import shown, spearman

ROUNDS, SHUFFLES = 20, 100
TOOL = "tool"                                            # the step's shared tool as the second kind (2026-12-30)
FLOOR = {"least": MIN, "rows": 100, "keys": 10}          # least=<n> lowers them (see the docstring)


def tool_at(M, step, named=None):
    """{project: the step's tool run by the most agents}, where that tool is run by two or more, those the project's
       descriptors name left out; with named, the tool whose name is that descriptor's value."""
    name = lambda t: M["tools"][t].name if t in M["tools"] else t
    used = {}
    for r in M["trace"]:
        if r.step == step and r.tools:
            for t in r.tools:
                used.setdefault(t, set()).update(r.agents or ())
    found = {}
    for r in M["trace"]:
        if r.step != step or not r.tools or r.project not in M["selections"]:
            continue
        values = root(M, r.project)
        if named:
            best = next((t for t in r.tools if name(t) == values.get(named)), None)
        else:
            said = {str(v) for v in values.values()}
            best = max((t for t in r.tools if name(t) not in said), key=lambda t: (len(used[t]), t), default=None)
        if best and len(used[best]) >= 2:
            found[r.project] = best
    return found


def units(rows, sep):
    """rows [(project, a, b, residual)] joined by the project's id before sep: one row a unit, its median residual."""
    joined = {}
    for p, a, b, e in rows:
        joined.setdefault((p.split(sep)[0], a, b), []).append(e)
    return [(u, a, b, st.median(es)) for (u, a, b), es in joined.items()]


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


SPLIT = {"by": half}                                     # halves=date sets an earlier/later split (run)


def holds(rows, which, both):
    """The rank correlation between random halves of the projects of kind which's effects."""
    a, b = (fit([x for x in rows if SPLIT["by"](x[0]) == h], both)[which] for h in (True, False))
    keys = [k for k in a if k in b]
    return spearman([a[k] for k in keys], [b[k] for k in keys]) if len(keys) >= FLOOR["keys"] else None, len(keys)


def run(dataset, step, earlier, say, by=None, sep=None, less=None, dated=False):
    M = blind(load(dataset), less)
    res = residuals(M, dataset)
    if by:
        res = within(M, dataset, res, by)
    named = earlier.partition("=")[2] if earlier.startswith(TOOL + "=") else None
    tool = earlier == TOOL or named
    first = tool_at(M, step, named) if tool else at_step(M, earlier)
    rows = [(p, who, first[p], e) for p, s, who, e in res if s == step and p in first and first[p] != who]
    if sep:
        rows = units(rows, sep)
    second = f"the {named} as tool" if named else "the shared tool" if tool else f"{earlier}'s agent"
    least = FLOOR["least"]
    while True:                                          # both agents with least or more among the projects kept
        count = {}
        for _, a, b, _ in rows:
            count[("a", a)] = count.get(("a", a), 0) + 1
            count[("b", b)] = count.get(("b", b), 0) + 1
        kept = [x for x in rows if count[("a", x[1])] >= least and count[("b", x[2])] >= least]
        if len(kept) == len(rows):
            break
        rows = kept
    what = f"units (projects joined before {sep!r})" if sep else "projects"
    if len(rows) < FLOOR["rows"]:
        say(f"{dataset} {step}: {len(rows)} {what} whose two agents both have {least}+, too few")
        return
    if dated:                                            # the halves the earlier and later by the step's date
        when = {}
        for r in M["trace"]:
            if r.step == step and r.time:
                key = r.project.split(sep)[0] if sep else r.project
                when[key] = min(when.get(key, r.time), r.time)
        cut = st.median_low([when.get(x[0], "9999") for x in rows])
        SPLIT["by"] = lambda p: when.get(p, "9999") <= cut
        say(f"  the halves by date, the earlier to {cut[:10]}")
    ea, eb = fit(rows)
    la, lb = fit(rows, False)                            # each alone, the other not taken out
    say(f"{dataset} {step}{f', within {by}' if by else ''}, its agent against {second}: {len(rows)} {what}, "
        f"{len(ea)} and {len(eb)} with {least}+; the residual's variance carried by {step}'s agent alone {explained(rows, la, {}, [0]):.0%}, "
        f"{second} alone {explained(rows, {}, lb, [1]):.0%}, the two together {explained(rows, ea, eb, [0, 1]):.0%}")
    for which, name in ((0, f"{step}'s agent"), (1, second)):
        (r1, n1), (r2, n2) = holds(rows, which, False), holds(rows, which, True)
        say(f"  {name}: effects between halves {shown(r1)} alone ({n1}), {shown(r2)} with the other held ({n2})")
    alone = (explained(rows, {}, lb, [1]), explained(rows, la, {}, [0]))     # the other kind's, without this one
    total = explained(rows, ea, eb, [0, 1])
    short = f"the {named}" if named else "the shared tool" if tool else earlier
    for which, name, other in ((0, step, short), (1, short, step)):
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
        held = p(beat) if real is not None else f"not read (under {FLOOR['keys']} in both halves)"   # 2026-12-30
        say(f"  {name}'s agents shuffled among each {other} agent's projects: the correlation with the other held "
            f"{held}; the variance they add {adds:.1%}, by chance a median {st.median(chance):.1%} ({p(more)})")


def main(dataset, step, earlier, *how):
    if dataset not in MEASURED:
        sys.exit(f"two_agents: {dataset} is not in simulation.outcomes MEASURED")
    by = next((h.split("=", 1)[1] for h in how if h.startswith("within=")), None)
    sep = next((h.split("=", 1)[1] for h in how if h.startswith("unit=")), None)
    least = next((int(h.split("=", 1)[1]) for h in how if h.startswith("least=")), None)
    less = next((h.split("=", 1)[1] for h in how if h.startswith("less=")), None)
    dated = "halves=date" in how
    if least:
        FLOOR.update(least=least, rows=30, keys=5)
    key = f"{dataset} {step} {earlier}" + (f" within {by}" if by else "") + (f" unit {sep}" if sep else "") + \
          (f" least {least}" if least else "") + (f" less {less}" if less else "") + (" halves date" if dated else "")
    with across("two-agents.txt", key, list(MEASURED)):
        run(dataset, step, earlier, lambda s="": print(s, flush=True), by, sep, less, dated)


if __name__ == "__main__":
    main(*sys.argv[1:])
