"""The agent tests themselves on known answers (2026-12-18): a dataset's own projects, steps, agents and partners, its
residuals dealt afresh among each step's records so no agent has any effect, and one known effect planted at a time.
Each test is then asked whether it finds something, in WORLDS worlds of each kind:

   nothing      no effect: every yes is false, 5% expected
   own          each agent quicker or slower by its own amount, the same at every step
   by step      an amount of its own at each step, unrelated between them
   caseload     no agent differs, but each is given harder or easier projects, at the early step too
   caseload, faint   the same, the early step showing only SHOWS of the difficulty, as the sources' early steps say
                little of how hard a project is (testing.agents.caseload "does it tell", +0.06 to +0.25)
   client       no agent differs, but each client (the client's step, or the partner's) an amount of its own, and
                agents keep to their clients as the dataset's do
   pairs        each pair of agent and partner an amount of its own
   learning     every agent LEARN quicker at each doubling of its count

   holds        testing.agents.effects_hold: the effects kept between halves beyond every shuffle of SHUFFLES
   carries      testing.agents.step_specific: the effects at two steps going together, the interval above zero
   early        testing.agents.caseload: an effect on the step before the agent arrives, beyond every shuffle
   pair         testing.agents.pairs: the pair's share beyond 95% of the shuffles
   quicker      testing.agents.learning: the slope's interval clear of zero

   Its planted amounts have the standard deviation SPREAD in log, about what the sources show. A yes for "holds" in
   the caseload world is the known limit the early step is there to catch.

   py -m testing.planted.planted <dataset>|all     writes the dataset's section of data/prospectingclaude/planted.txt"""

import math
import random
import sys

from simulation import across
from testing.agents.caseload import EARLY, by_chance, halves
from testing.agents.effects_hold import held, shuffled
from testing.agents.learning import slope
from simulation.outcomes import MIN, at_step, first, load, residuals
from testing.agents.pairs import PARTNERS, read
from simulation.progress import Progress
from simulation.scoring import interval, spearman
from testing.agents.step_specific import two_steps

WORLDS, SHUFFLES, SPREAD, LEARN, SHOWS = 40, 40, 0.3, -0.05, 0.25
KINDS = ("nothing", "own", "by step", "caseload", "caseload, faint", "client", "pairs", "learning")
TESTS = ("holds", "carries", "early", "pair", "quicker")


def world(kind, rows, early, count, rng, client):
    """(rows with the kind's effect, the early step's residuals), rows [(project, step, agent, partner, residual)],
       client {project: its client}."""
    dealt = {}
    for k, r in enumerate(rows):
        dealt.setdefault(r[1], []).append(r[4])
    for v in dealt.values():
        rng.shuffle(v)
    taken = {s: iter(v) for s, v in dealt.items()}
    noise = [next(taken[r[1]]) for r in rows]
    before = list(early.values())
    rng.shuffle(before)
    before, amount = dict(zip(early, before)), {}
    of = lambda key: amount.setdefault(key, rng.gauss(0, SPREAD))
    if kind.startswith("caseload"):                      # a project as hard as its agents' lots, the mean of them,
        lots = {}                                        # shown at the early step in full or at SHOWS of it
        for p, _, who, _, _ in rows:
            lots.setdefault(p, set()).add(who)
        hard = {p: sum(of(w) for w in sorted(ws)) / len(ws) for p, ws in lots.items()}
        shows = SHOWS if kind == "caseload, faint" else 1.0
        before = {p: e + shows * hard.get(p, 0.0) for p, e in before.items()}
    add = {"nothing": lambda k, r: 0.0, "own": lambda k, r: of(r[2]), "by step": lambda k, r: of((r[2], r[1])),
           "caseload": lambda k, r: hard[r[0]], "caseload, faint": lambda k, r: hard[r[0]],
           "client": lambda k, r: of(("client", client[r[0]])) if r[0] in client else 0.0,
           "pairs": lambda k, r: of((r[2], r[3])) if r[3] else 0.0,
           "learning": lambda k, r: LEARN * math.log2(count[k] + 1)}[kind]
    return [(*r[:4], e + add(k, r)) for k, (r, e) in enumerate(zip(rows, noise))], before


def asked(rows, before, time, count, rng, client):
    """{test: whether it finds something}, None where it cannot be read."""
    got, res = {}, [(p, s, who, e) for p, s, who, _, e in rows]
    real = held(res, {}, {})[0][0]
    got["holds"] = None if real is None else not any(
        (held(shuffled(res, rng), {}, {})[0][0] or 0) >= real for _ in range(SHUFFLES))
    pairs, _ = two_steps(res)
    span = interval(pairs, lambda cs: spearman(*zip(*cs)), draws=200) if len(pairs) >= 10 else None
    got["carries"] = span and span[0] > 0
    seen = sorted({(p, who) for p, _, who, _ in res if p in before})
    agents = sorted(halves([(p, who, before[p]) for p, who in seen]))
    got["early"] = by_chance(seen, before, agents, SHUFFLES)[1] == 0 if len(agents) >= 10 else None
    both = [(p, s, who, partner, time[p][:4], client.get(p), e) for p, s, who, partner, e in rows if partner]
    got["pair"] = read(both, SHUFFLES)[3] <= 0.05 if len(both) >= 100 else None
    n = {}
    for r in res:
        n[(r[2], r[1])] = n.get((r[2], r[1]), 0) + 1
    kept = [(who, (who, s), (s, time[p][:4]), math.log2(count[k] + 1), e) for k, (p, s, who, e) in enumerate(res)
            if n[(who, s)] >= MIN]
    who, own, cell, x, y = zip(*kept)
    _, low, high = slope(x, y, who, own, cell)
    got["quicker"] = low > 0 or high < 0
    return got


def run(dataset, say):
    M, time = load(dataset), None
    time, step = first(M), EARLY[dataset][0]
    side, _, by = PARTNERS.get(dataset, (None, None, None))
    partner, client = at_step(M, side) if side else {}, at_step(M, by) if by else {}
    rows = [(p, s, who, partner.get(p) if partner.get(p) != who else None, e)
            for p, s, who, e in sorted(residuals(M, dataset), key=lambda x: (time.get(x[0], ""), x[:3]))
            if p in time and s != step and s != side]
    early = {p: e for p, s, _, e in residuals(M, dataset, field=None) if s == step}
    seen, count = {}, []                                 # how many the agent had begun at the step before each
    for p, s, who, _, _ in rows:
        count.append(seen.get((who, s), 0))
        seen[(who, s)] = count[-1] + 1
    owner = client or partner                            # the client, else the partner (Taipei's designer)
    kinds = [k for k in KINDS if k != "client" or owner]
    told, bar = {}, Progress(f"{dataset} worlds", WORLDS * len(kinds))
    for kind in kinds:
        for n in range(WORLDS):
            bar.step()
            rng = random.Random(f"{kind} {n}")
            made, before = world(kind, rows, early, count, rng, owner)
            for test, yes in asked(made, before, time, count, rng, client).items():
                if yes is not None:
                    told.setdefault((kind, test), []).append(yes)
    say(f"{dataset}: {len(rows)} project steps, {len({r[2] for r in rows})} agents, {len(early)} projects with the early "
        f"step ({step}); the share of {WORLDS} made-up worlds of each kind in which each test finds something")
    for kind in kinds:
        say(f"  {kind}: " + ", ".join(f"{t} {sum(v) / len(v):.0%}" if (v := told.get((kind, t))) else f"{t} -"
                                      for t in TESTS))


def main(which):
    if which not in ("all", *EARLY):
        sys.exit(f"planted: {which} is not one of {', '.join(EARLY)}")
    for dataset in EARLY:
        if which in ("all", dataset):
            with across("planted.txt", dataset, list(EARLY)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
