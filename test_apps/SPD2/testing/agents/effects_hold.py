"""Whether agents' strengths hold: each agent's effect on the metric and on the outcome (simulation.outcomes effects)
in two random halves of the projects, agents with MIN or more in each half; the rank correlation between halves,
against the same with the agents' labels shuffled among the project steps at each step (SHUFFLES times), the share of
shuffles correlating as well (p). Two variants (2026-12-18): "dates", the halves early and late by the projects'
first records, so persistence over time rather than consistency; "within=<by>", each residual taken within its step's
group, by the dataset's band ("band", the era) or a descriptor ("space.borough"), so an agent's effect is not its era's
or place's. "alike" (2026-12-22, after a review: a shuffle across the whole step breaks up the kind of work each agent
is given, so an agent always given cases harder than the descriptors show reads as strong in both halves): the labels
shuffled only among the records of like cases at the step (simulation.outcomes like, the case's kind and size band),
so each agent keeps its caseload and only its effect within it is tested. Pass mark, fixed before its first run: where
the whole-step shuffle gave p 0.05 or under, the alike shuffle does too. "own" (2026-12-22, the same review: where an
agent does much of a step's work, its own records set the step's forecast and so pull its residuals toward nothing):
each agent's residuals at a step with that pull taken out (own_out). Pass mark: where the plain reading gave p 0.05 or
under, this does too. "splits=<n>" (the same review: one fixed half may be lucky): the test on n random halves, the
usual first, with the median and range of the correlation and p. Pass mark: p 0.05 or under in most halves where the
usual half gave it. "metric=<m>" (2026-12-22, for MLPerf's rounds): a metric other than the dataset's (MEASURED).
"step=<s>" (2026-12-23, for MLPerf's Initialise and Evaluate, data/llm-training/SNN.md 11): one step's records alone,
read by their agents even where the step is PAPERWORK. "agent=<s>" (2026-12-23, a review: the hub's scores are the
leaderboard's one scorer's, so its agent tests rated the uploads' lifetimes): each record read by the project's agent
at another step, the hub's owner at Upload; "metric=average" the six scores' mean residual (outcomes SCORES); "batch"
the halves by batch (batched), an owner's models of one week on the same bases together; "least=<n>" a floor below
MIN, named in the section. Pass mark for the owners on the scores, fixed before the first run: by batch, between halves
+0.3 or more with p 0.05 or under on the average, and on at least three of the six scores on their own.

   py -m testing.agents.effects_hold <dataset>|all [dates] [within=<by>] [alike] [own] [splits=<n>] [metric=<m>] [step=<s>]
                                 [agent=<s>] [batch] [least=<n>]     writes the
                                                    dataset's section (with
                                                    the variant named) of data/prospectingclaude/effects-hold.txt"""

import random
import statistics as st
import sys
from datetime import date

from simulation import across
from simulation.outcomes import (MEASURED, MIN, SCORES, at_step, early, effects, expected_outcome, first, half, like,
                                 load, outcome, own_out, residuals, salted, within)
from simulation.scoring import shown, spearman

SHUFFLES = 100


def held(res, out, exp, split=half, fix=None):
    """The rank correlation between halves of the effect on the metric and on the outcome, with the agents counted;
       with fix, each half's records as own_out gives them."""
    other = lambda p: not split(p)
    a = effects(fix(res, split) if fix else res, out, exp, split)
    b = effects(fix(res, other) if fix else res, out, exp, other)
    got = []
    for k in (0, 1):
        both = [w for w in a[k] if a[k][w][1] >= MIN and w in b[k] and b[k][w][1] >= MIN]
        got.append((spearman([a[k][w][0] for w in both], [b[k][w][0] for w in both]) if len(both) >= 10 else None,
                    len(both)))
    return got


def shuffled(res, rng, key=None):
    """The agents' labels shuffled among the records at each step; with key (project: its like cases' key), among
       those of like cases at the step only, so each agent keeps the kind and size of work it is given."""
    cell = (lambda p, s: s) if key is None else (lambda p, s: (s, key.get(p)))
    at = {}
    for p, s, who, _ in res:
        at.setdefault(cell(p, s), []).append(who)
    for v in at.values():
        rng.shuffle(v)
    taken = {c: iter(v) for c, v in at.items()}
    return [(p, s, next(taken[cell(p, s)]), e) for p, s, _, e in res]


def stepped(M, dataset, metric, step, field="agents"):
    """The residuals of one step's records, read by their agents even where the step is PAPERWORK; with metric
       "average" (2026-12-23), each project's mean over SCORES, the projects with all of them. step may name several,
       by commas (2026-12-29: the hub's scores, recorded at the step that made the model, with no agent); field None
       reads records with no agent, for agent= to name one."""
    steps = set(step.split(","))
    if metric != "average":
        return [x for x in residuals(M, dataset, f"{dataset} expected every {metric}", field, metric=metric, every=True)
                if x[1] in steps]
    every = {}
    for m in SCORES:
        for p, s, who, e in residuals(M, dataset, f"{dataset} expected every {m}", field, metric=m, every=True):
            if s in steps:
                every.setdefault((p, s, who), []).append(e)
    return [(p, s, who, st.fmean(v)) for (p, s, who), v in every.items() if len(v) == len(SCORES)]


def batched(M, owner):
    """The half of a project by its batch (2026-12-23, a review: an owner's near-identical models uploaded together
       would fall in both random halves and hold by construction): its owner, the week of its first record and its
       bases, together; by blake2b as salted."""
    import hashlib
    time = first(M)
    week = lambda p: date.fromisoformat(time[p][:10]).isocalendar()[:2] if p in time else None
    bases = lambda p: tuple(sorted(str(x.values.get("model")) for x in M["selections"][p].instances.values()
                                   if x.node == "base"))
    return lambda p: hashlib.blake2b(f"{owner.get(p)} {week(p)} {bases(p)}".encode(),
                                     digest_size=8).digest()[0] % 2 == 0


def run(dataset, say, dates=False, by=None, alike=False, own=False, splits=1, metric=None, step=None, agent=None,
        batch=False):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    if step:
        res = stepped(M, dataset, metric, step, None if agent else "agents")
        if not res:
            say(f"{dataset}: no records of {step}" + ("" if agent else " with an agent"))
            return
    else:
        res = residuals(M, dataset, metric=metric)
    owner = None
    if agent:                                            # each read by the project's agent at another step
        owner = at_step(M, agent)
        res = [(p, s, owner[p], e) for p, s, _, e in res if p in owner]
        say(f"{dataset}: {len(res)} records, each read by its agent at {agent}")
    if by:
        res = within(M, dataset, res, by)
    key = None
    if alike:
        if "like" not in MEASURED[dataset]:
            say(f"{dataset}: no like cases set (simulation.outcomes MEASURED), so no shuffle within them")
            return
        key = {p: like(M, dataset, p) for p in {x[0] for x in res}}
    fix = own_out if own else None
    splits = [early(M)] if dates else [batched(M, owner or {})] if batch else [salted(k) for k in range(splits)]
    metric = metric or MEASURED[dataset]["metric"]
    names =(metric, "outcome") if out else (metric,)     # none where no outcome is recorded
    got = {k: [] for k in range(len(names))}
    for i, split in enumerate(splits):
        real = held(res, out, exp, split, fix)
        rng, beat = random.Random(i), [0, 0]
        for n in range(SHUFFLES):
            if n % 20 == 0:
                print(f"  split {i + 1} of {len(splits)}, shuffles {n} of {SHUFFLES}", flush=True)
            for k, (rho, _) in enumerate(held(shuffled(res, rng, key), out, exp, split, fix)):
                beat[k] += rho is not None and real[k][0] is not None and rho >= real[k][0]
        for k in got:
            got[k].append((real[k][0], real[k][1], beat[k]))
    for k, name in enumerate(names):
        rho, n, b = got[k][0]
        say(f"{dataset} {name}: {n} agents with {MIN}+ in each half{' (early and late)' if dates else ''}"
            f"{' (by batch)' if batch else ''}"
            f"{f', within {by}' if by else ''}{', own pull taken out' if own else ''}; rank correlation between "
            f"halves {shown(rho)}, shuffled labels{' within like cases' if alike else ''} as high in {b} of "
            f"{SHUFFLES} (p {(b + 1) / (SHUFFLES + 1):.3f})")
        if len(splits) > 1:
            rhos = [r for r, _, _ in got[k] if r is not None]
            ps = [(b + 1) / (SHUFFLES + 1) for r, _, b in got[k] if r is not None]
            if rhos:
                say(f"  over {len(rhos)} random halves: rank correlation median {shown(st.median(rhos))} "
                    f"({shown(min(rhos))} to {shown(max(rhos))}), p median {st.median(ps):.3f} "
                    f"({min(ps):.3f} to {max(ps):.3f}), p 0.05 or under in {sum(p <= 0.05 for p in ps)}")


def main(which, *how):
    dates, alike, own = "dates" in how, "alike" in how, "own" in how
    by = next((h.split("=", 1)[1] for h in how if h.startswith("within=")), None)
    splits = next((int(h.split("=", 1)[1]) for h in how if h.startswith("splits=")), 1)
    metric = next((h.split("=", 1)[1] for h in how if h.startswith("metric=")), None)
    step = next((h.split("=", 1)[1] for h in how if h.startswith("step=")), None)
    agent = next((h.split("=", 1)[1] for h in how if h.startswith("agent=")), None)
    batch = "batch" in how
    floor = next((int(h.split("=", 1)[1]) for h in how if h.startswith("least=")), None)
    global MIN
    MIN = floor or MIN
    metric = metric and metric.replace("_", " ")
    variant = " ".join(x for x in ("dates" if dates else "", f"within {by}" if by else "",
                                   "alike" if alike else "", "own" if own else "",
                                   f"splits {splits}" if splits > 1 else "", f"metric {metric}" if metric else "",
                                   f"step {step}" if step else "", f"agent {agent}" if agent else "",
                                   "batch" if batch else "", f"least {floor}" if floor else "") if x)
    for dataset in MEASURED:
        if which in ("all", dataset):
            with across("effects-hold.txt", f"{dataset} {variant}".strip(), list(MEASURED)):
                run(dataset, lambda s="": print(s, flush=True), dates, by, alike, own, splits, metric, step, agent,
                    batch)


if __name__ == "__main__":
    main(*sys.argv[1:])
