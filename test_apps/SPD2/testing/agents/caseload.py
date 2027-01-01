"""Whether an agent's effect is its own or its caseload's (2026-12-18). An agent cannot change a step done by others
before it arrives, so an "effect" on one is the work it is given: the agency's bid and award before a subcontractor
starts, the city's plan review before the contractor, the summons served before the judge rules. EARLY names that step
and, where not every later step, those whose agents are read. Each agent's effect is the median of its projects'
residuals (simulation.outcomes), at its own steps and at the early one, agents with MIN projects timed at both and MIN
// 2 or more in each random half of the projects:

   does it tell     the rank correlation over projects of the early step's residual with the agents' own steps': an
                    early step blind to how hard a project is cannot show a caseload
   own, early       each effect's rank correlation across agents between the halves; the early one above zero is a
                    caseload that keeps to the agent
   shared           the own effect in one half against the early one in the other (both ways about, the mean), and
                    corrected for the noise in each (over the root of the product of the two above): the part of the
                    lasting differences the caseload goes with
   client held      where CLIENT names the step whose agent is the client: the own effect between halves with each
                    residual less its step's median at that client, clients with FEW or more there; and on the same
                    records without: agents who keep to one client carry its ways

Each with its 95% interval over the agents resampled, and the early effect against the early residuals shuffled among
the projects (SHUFFLES times). A caseload the early step does not show stays in the own effect, so a null here does not
clear it.

   py -m testing.agents.caseload <dataset>|all     writes the dataset's section of data/prospectingclaude/caseload.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.outcomes import MIN, at_step, half, load, residuals
from simulation.scoring import interval, shown, spearman

SHUFFLES, FEW = 200, 5
EARLY = {"washington": ("bid", None), "taipei": ("permit", ("build",)),
         "sf-buildings": ("review", None),
         # the judges' steps: their cases are drawn at random, so an early effect here would be the test's own fault
         "scales": ("serve", ("mtd-ruling", "sj-ruling", "close")),
         # (2026-12-22) the inspection, before the operator abates; the mapping, before the validator; the
         # development, before the review, integration and test
         "msha": ("inspect", ("abate",)), "hot": ("map", ("validate",)),
         "moodle": ("develop", ("peer-review", "integrate", "test")),
         # (2026-12-30) the loans' leads, handled before the application is assessed; the shop's machining, before the
         # checks, grinding and finishing
         "bpic2012": ("leads", None), "levy": ("machining", None)}
CLIENT = {"washington": "bid"}


def halves(rows):
    """{agent: (effect, effect)} of rows [(project, agent, residual)], MIN projects or more, MIN // 2 in each half."""
    by = {}
    for p, who, e in rows:
        by.setdefault(who, {}).setdefault(p, []).append(e)
    out = {}
    for who, ps in by.items():
        sides = [[st.median(v) for p, v in ps.items() if half(p) == h] for h in (True, False)]
        if len(ps) >= MIN and min(map(len, sides)) >= MIN // 2:
            out[who] = tuple(st.median(s) for s in sides)
    return out


def rho(pairs):
    return spearman(*zip(*pairs)) if len(pairs) >= 10 else None


def told(cases, measure):
    """A measure of the cases with its 95% interval."""
    span = interval(cases, measure, draws=500)
    return f"{shown(measure(cases))}" + (f" ({shown(span[0])} to {shown(span[1])})" if span else "")


def by_chance(seen, before, agents, shuffles=SHUFFLES):
    """The agents' early effects between halves, and how many shuffles of the early residuals (before) among the
       projects read as high; seen: [(project, agent)]."""
    lead = halves([(p, who, before[p]) for p, who in seen])
    real, beat = rho([lead[a] for a in agents]), 0
    rng, projects = random.Random(0), sorted({p for p, _ in seen})
    values = [before[p] for p in projects]
    for _ in range(shuffles):
        rng.shuffle(values)
        moved = dict(zip(projects, values))
        got = halves([(p, who, moved[p]) for p, who in seen])
        beat += (rho([got[a] for a in agents if a in got]) or 0) >= real
    return real, beat


def run(dataset, say):
    M = load(dataset)
    early, steps = EARLY[dataset]
    before = {p: e for p, s, _, e in residuals(M, dataset, field=None) if s == early}
    prior = at_step(M, early)                            # not an agent of the early step itself
    rows = [(p, s, who, e) for p, s, who, e in residuals(M, dataset)
            if s != early and (steps is None or s in steps) and prior.get(p) != who]
    if dataset == "washington":                          # nor the prime, whose bid it was
        prime = at_step(M, "start")
        rows = [x for x in rows if x[0] in prime and prime[x[0]] != x[2]]
    both = [x for x in rows if x[0] in before]
    mine = {}
    for p, s, who, e in both:
        mine.setdefault(p, []).append(e)
    say(f"{dataset}: {early}, done before they arrive, against the agents' own steps; {len(both)} project steps on "
        f"{len(mine)} projects; 95% intervals")
    say(f"  does it tell: the project's residual at {early} against its later steps' "
        f"{told([(before[p], st.median(v)) for p, v in sorted(mine.items())], rho)}")
    own = halves([(p, who, e) for p, _, who, e in both])
    seen = sorted({(p, who) for p, _, who, _ in both})
    lead = halves([(p, who, before[p]) for p, who in seen])
    agents = sorted(set(own) & set(lead))
    if len(agents) < 10:
        say(f"  {len(agents)} agents, too few")
        return
    cases = [(*own[a], *lead[a]) for a in agents]        # own in each half, early in each half

    def shared(cs):
        got = [rho([(c[0], c[3]) for c in cs]), rho([(c[1], c[2]) for c in cs])]
        return None if None in got else sum(got) / 2

    def corrected(cs):
        a, b, c = rho([x[:2] for x in cs]), rho([x[2:] for x in cs]), shared(cs)
        return None if None in (a, b, c) or a <= 0 or b <= 0 else c / (a * b) ** 0.5
    _, beat = by_chance(seen, before, agents)
    say(f"  {len(agents)} agents, between halves: own {told(cases, lambda cs: rho([c[:2] for c in cs]))}; {early}, "
        f"theirs in name only, {told(cases, lambda cs: rho([c[2:] for c in cs]))}, shuffled as high in {beat} of "
        f"{SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f})")
    say(f"  shared: own in one half against {early} in the other {told(cases, shared)}; corrected for noise "
        f"{told(cases, corrected)}")
    if dataset in CLIENT:
        client, groups = at_step(M, CLIENT[dataset]), {}
        for p, s, who, e in rows:
            if p in client:
                groups.setdefault((s, client[p]), []).append((p, who, e))
        groups = [g for g in groups.values() if len(g) >= FEW]
        plain = halves([x for g in groups for x in g])
        held = halves([(p, who, e - mid) for g in groups for mid in [st.median(x[2] for x in g)] for p, who, e in g])
        keys = sorted(set(plain) & set(held))
        pairs = [(plain[a], held[a]) for a in keys]
        say(f"  the client held, clients with {FEW}+ at the step ({len(keys)} agents): own between halves "
            f"{told(pairs, lambda cs: rho([c[0] for c in cs]))} as it is, "
            f"{told(pairs, lambda cs: rho([c[1] for c in cs]))} with the client held")


def main(which):
    if which not in ("all", *EARLY):
        sys.exit(f"caseload: no early step set for {which}; one of {', '.join(EARLY)}")
    for dataset in EARLY:
        if which in ("all", dataset):
            with across("caseload.txt", dataset, list(EARLY)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
