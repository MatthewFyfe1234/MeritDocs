"""Whether an agent's strength is general or of a step: agents with MIN or more project steps at each of two steps
(their two most worked), each one's median residual at either (simulation.outcomes residuals), the one step read on
one random half of the projects and the other on the other half, so the two never share a project's residual
(2026-12-18; before, both on every project, where the two steps were stages of the same stay). The rank correlation
across agents of the one with the other, beside the same agents' correlation within their most worked step between
the halves, the most a general strength could show. With the between-steps figure, its 95% interval from BOOT
resamplings of the agents. "within=<by>" takes each residual within its step's group first (simulation.outcomes within),
"band" the era: an agent of one era is quick or slow at every step with it, which reads as general (2026-12-18).
"related" asks it by job: between the steps of one job against between jobs (see related). "own" and "splits=<n>"
(2026-12-22, after a review), not with related, as in testing.agents.effects_hold: the agents' own pull on the forecast taken
out in each half, and both correlations on n random halves with the median and range. Pass mark for both: the between
steps correlation stays below the within one, as in the plain run. "steps=<a>,<b>" (2026-12-23, for MLPerf's
Initialise against Train, data/llm-training/SNN.md 12): those two steps' records alone, read by their agents even
where one is PAPERWORK.

   py -m testing.agents.step_specific <dataset>|all [related] [within=<by>] [own] [splits=<n>] [steps=<a>,<b>]     writes the dataset's
                                            section (with the variant named) of data/prospectingclaude/step-specific.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import units
from simulation.outcomes import (MEASURED, MIN, half, load, options, own_halves, residuals, salted, spread_of, variant,
                                 within as taken_within)
from simulation.scoring import shown, spearman

BOOT = 1000


def alike(M, metric):
    """The project steps whose agent has the same start and the same value at another step of the project, one span
       given for both: {(project, step)}. An agent so recorded reads alike at both, whatever its strength at each."""
    spans = {}
    for p, s, who, t, v in units(M, metric):
        spans.setdefault((p, who, t, v), []).append((p, s))
    return {k for ks in spans.values() if len(ks) > 1 for k in ks}


def two_steps(res, split=half):
    """Each agent's effects at its two most worked steps, one read on each half of the projects, and at its most
       worked step on both halves: ([(effect, effect)], [(effect, effect)])."""
    at = {}                                            # agent -> step -> [(residual, first half)]
    for p, s, who, e in res:
        at.setdefault(who, {}).setdefault(s, []).append((e, split(p)))
    pairs, within = [], []
    for who, steps in at.items():
        worked = sorted((s for s in steps if len(steps[s]) >= MIN), key=lambda s: -len(steps[s]))
        if len(worked) < 2:
            continue
        one, two = sorted(worked[:2])
        a, b = [e for e, h in steps[one] if h], [e for e, h in steps[two] if not h]
        if len(a) >= MIN // 2 and len(b) >= MIN // 2:
            pairs.append((st.median(a), st.median(b)))
        main = steps[worked[0]]
        a, b = [e for e, h in main if h], [e for e, h in main if not h]
        if len(a) >= MIN // 2 and len(b) >= MIN // 2:
            within.append((st.median(a), st.median(b)))
    return pairs, within


def run(dataset, say, by=None, own=False, splits=1, steps=None):
    M = load(dataset)
    res = ([x for x in residuals(M, dataset, f"{dataset} expected every", every=True) if x[1] in steps] if steps
           else residuals(M, dataset))
    if by:
        res = taken_within(M, dataset, res, by)
    if splits > 1:                                       # the two readings over n random halves, then the usual
        got = [two_steps(own_halves(res, salted(k)) if own else res, salted(k)) for k in range(splits)]
        rho = lambda v: spearman(*zip(*v)) if len(v) >= 10 else None
        a, b = spread_of(rho(g[0]) for g in got), spread_of(rho(g[1]) for g in got)
        say(f"{dataset}: over {splits} random halves, between steps median "
            + (f"{shown(a[0])} ({shown(a[1])} to {shown(a[2])})" if a else "-") + ", within the main step median "
            + (f"{shown(b[0])} ({shown(b[1])} to {shown(b[2])})" if b else "-"))
    pairs, within = two_steps(own_halves(res) if own else res)
    if len(pairs) < 10:
        say(f"{dataset}:{len(pairs)} agents with {MIN}+ at two steps and {MIN // 2}+ in the half each is read on, "
            f"too few")
        return
    rng = random.Random(0)
    boot = [spearman(*zip(*[rng.choice(pairs) for _ in pairs])) for _ in range(BOOT)]
    boot = sorted(b for b in boot if b is not None)
    say(f"{dataset}{f', within {by}' if by else ''}{', own pull taken out' if own else ''}: {len(pairs)} agents with "
        f"{MIN}+ project steps at two steps; rank "
        f"correlation of their effect at one step (first half) with the other (second half) "
        f"{shown(spearman(*zip(*pairs)))}, 95% interval {shown(boot[int(0.025 * len(boot))])} to "
        f"{shown(boot[int(0.975 * len(boot)) - 1])}; within their main step "
        f"between halves {shown(spearman(*zip(*within)) if len(within) >= 10 else None)} ({len(within)} agents)")


def related(dataset, say, by=None):
    """Whether a strength carries between the steps of one job, the skillset, and not between jobs: every pair of
       steps an agent did MIN or more of, those recorded with one span for both left out (alike), each read on a different half of the
       projects (both ways about), the pairs of one job apart from those of two; beside them each step against
       itself. 95% intervals over the agents resampled, the difference's too."""
    M = load(dataset)
    res = residuals(M, dataset)
    every, same = len(res), alike(M, MEASURED[dataset]["metric"])
    res = [x for x in res if x[:2] not in same]
    if by:
        res = taken_within(M, dataset, res, by)
    job, at = {s: x.job for s, x in M["G"].steps.items()}, {}
    for p, s, who, e in res:
        at.setdefault(who, {}).setdefault(s, ([], []))[half(p)].append(e)
    kinds = ("one step", "two steps of one job", "steps of two jobs")
    got = {}                                             # agent: {kind: [(effect, effect)]}
    for who, steps in sorted(at.items()):
        kept = {s: tuple(st.median(v) for v in h) for s, h in sorted(steps.items())
                if sum(map(len, h)) >= MIN and min(map(len, h)) >= MIN // 2}
        for a in kept:
            for b in kept:
                k = kinds[0] if a == b else kinds[1] if job[a] == job[b] else kinds[2]
                got.setdefault(who, {}).setdefault(k, []).append((kept[a][0], kept[b][1]))

    def rho(who, k):
        pairs = [x for w in who for x in got[w].get(k, [])]
        return spearman(*zip(*pairs)) if len(pairs) >= 10 else None
    say(f"{dataset}{f', within {by}' if by else ''}: agents' effects at one step against another, on different halves of "
        f"the projects; {every - len(res)} of {every} steps left out, their agent's span the same at another; 95% intervals")
    rng, every = random.Random(0), sorted(got)
    boot = [{k: rho(who, k) for k in kinds} for who in ([rng.choice(every) for _ in every] for _ in range(BOOT))]
    span = lambda xs: (lambda v: f"{shown(v[int(0.025 * len(v))])} to {shown(v[int(0.975 * len(v)) - 1])}"
                       if len(v) >= BOOT // 2 else "too few")(sorted(x for x in xs if x is not None))
    for k in kinds:
        n = sum(len(got[w].get(k, [])) for w in every) // (1 if k == kinds[0] else 2)
        say(f"  {k}: {shown(rho(every, k))} ({span(b[k] for b in boot)}); {n} {'steps' if k == kinds[0] else 'pairs'}, "
            f"{sum(k in got[w] for w in every)} agents")
    same, other = rho(every, kinds[1]), rho(every, kinds[2])
    if same is not None and other is not None:
        gap = span(b[kinds[1]] - b[kinds[2]] for b in boot if None not in (b[kinds[1]], b[kinds[2]]))
        say(f"  one job less two: {shown(same - other)} ({gap})")


def main(which, *how):
    by = next((h.split("=", 1)[1] for h in how if h.startswith("within=")), None)
    own, splits = options(how)
    steps = next((tuple(h.split("=", 1)[1].split(",")) for h in how if h.startswith("steps=")), None)
    test, tag = (related, " related") if "related" in how else (run, "")
    for dataset in MEASURED:
        if which in ("all", dataset):
            key = f"{dataset}{tag}" + (f" within {by}" if by else "") + (f" {variant(own, splits)}"
                                                                          if variant(own, splits) else "") + (
                f" steps {','.join(steps)}" if steps else "")
            with across("step-specific.txt", key, list(MEASURED)):
                if test is run:
                    run(dataset, lambda s="": print(s, flush=True), by, own, splits, steps)
                else:
                    related(dataset, lambda s="": print(s, flush=True), by)


if __name__ == "__main__":
    main(*sys.argv[1:])
