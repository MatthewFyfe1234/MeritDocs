"""Effects across the network: does who did an earlier step change how a later step goes, done by others?

For each project, the agent who did the upstream step alone, and the downstream value: the metric at the downstream
steps named (summed where several, as for the rest of a project), against the model's forecast of it, leave-one-out
(the steps' samples summed, simulation.agent_view expected_totals; 2026-12-07, before, the median of projects with the
same categorical descriptors), as a log ratio. Three checks over the upstream agents:

   persistence   the agents with at least MIN projects in each half (of the dates, or a random half where the dates
                 are shifted), ranked by their median downstream ratio in each half: the rank correlation between
                 halves, whether the same agents keep producing long or short downstream steps
   forecast      each second-half project's downstream value forecast by the model from the first half's records,
                 against that times the model's rating of the upstream agent: the forecast with the first half's
                 projects it did upstream as a further context, as a share of everyone's (simulation.agent_view
                 rated_in; 2026-12-28, before, the agent's first-half ratio shrunk at h / (h + K) by hand): typical
                 error, median |actual - forecast| / forecast
   share         the share of the downstream ratios' variation lying between upstream agents (agents with MIN or
                 more projects), against the same with the agents shuffled within strata (projects with the same
                 categorical descriptors), 200 times: how often a shuffle reaches it

An association: work is not handed out at random, so an agent who takes harder projects looks to slow the steps after.

With "fair", only projects whose downstream step names one agent count, each downstream agent's own tendency (their
mean log ratio) is taken out first, and only upstream agents whose projects passed to at least MIX different
downstream agents are compared: the upstream individual's effect apart from who happened to take the work after them.

With by=hour, by=weekday or by=month, the upstream step is described not by who did it but by its context, read from
its record's time, and the same three checks run over the context's values: whether when an earlier step happened
carries on into the later ones.

   py -m testing.handovers.downstream <dataset> <metric> <upstream step> <downstream step,...> [random] [by=hour|weekday|month]
       writes its section of data/<dataset>/downstream.txt, keeping the others"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
from simulation import evaluation, results, section
from simulation.agent_view import expected_totals, rated_in
from simulation.scoring import shown
from simulation.scoring import between, spearman

MIN = 10
MIX = 3                                          # different downstream agents an upstream agent's projects reached


def between_share(rows):
    """The share of the ratios' variation between agents with MIN or more projects."""
    by = defaultdict(list)
    for _, a, y, _ in rows:
        by[a].append(y)
    return between(by, MIN, 3)


def main(dataset_id, metric, upstream, downstream, random_halves=False, by=None, fair=False):
    from business.implementation.contexts import CONTEXTS
    M = business.load_model(dataset_id)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    stratum = {i: evaluation.like(S, kinds, evaluation.case_mix(M, metric)) for i, S in M["selections"].items()}
    agent, time, value, after = {}, {}, defaultdict(float), {}
    for r in M["trace"]:
        if fair and r.step == downstream[0] and r.agents and len(r.agents) == 1:
            after.setdefault(r.project, next(iter(r.agents)))
        if r.step == upstream and r.metric == metric:
            if by and r.time:                            # the upstream step's context, in place of its agent
                agent.setdefault(r.project, CONTEXTS[by](r.time))
                time.setdefault(r.project, r.time)
            elif not by and r.agents and len(r.agents) == 1:
                agent.setdefault(r.project, next(iter(r.agents)))
                time.setdefault(r.project, r.time or "")
        if r.step in downstream and r.metric == metric:
            value[(r.project, r.step)] += r.value
    rows = []                                            # (time, upstream agent, log ratio, project)
    totals = {i: sum(value[(i, s)] for s in downstream) for i in agent if all((i, s) in value for s in downstream)}
    exp = expected_totals(M, metric, sorted(totals), downstream, f"{dataset_id} downstream, the model's forecast")
    for i, y in totals.items():
        if y > 0 and i in exp and (not fair or i in after):
            rows.append((time[i], agent[i], math.log(y / exp[i]), i))
    if fair:                                             # the downstream agent's own tendency taken out
        own = defaultdict(list)
        for _, _, y, i in rows:
            own[after[i]].append(y)
        tendency = {b: st.mean(v) for b, v in own.items()}
        rows = [(t, a, y - tendency[after[i]], i) for t, a, y, i in rows]
        reached = defaultdict(set)
        for _, a, _, i in rows:
            reached[a].add(after[i])
        rows = [r for r in rows if len(reached[r[1]]) >= MIX]
    rows.sort()
    if random_halves:
        rng = random.Random(1)
        first = {r[3] for r in rows if rng.random() < 0.5}
        halves = [[r for r in rows if r[3] in first], [r for r in rows if r[3] not in first]]
    else:
        halves = [rows[: len(rows) // 2], rows[len(rows) // 2:]]
    med = [defaultdict(list), defaultdict(list)]
    for h, part in enumerate(halves):
        for _, a, y, _ in part:
            med[h][a].append(y)
    both = [a for a in med[0] if len(med[0][a]) >= MIN and len(med[1].get(a, [])) >= MIN]
    rho = spearman([st.median(med[0][a]) for a in both], [st.median(med[1][a]) for a in both]) if len(both) >= 5 \
        else None
    # the forecast of the second half from the first alone: the model's forecast from the first half's records (each
    # first-half project's leave-one-out within it) and each upstream agent's tendency fitted on the first half's
    # projects, so nothing scored is fitted on
    learnt = {i for *_, i in halves[0]}
    expected_first = expected_totals(M, metric, sorted(i for *_, i in rows), downstream,
                                     f"{dataset_id} downstream, from the first half",
                                     trace=[r for r in M["trace"] if r.project in learnt])
    first, memo = [r for r in M["trace"] if r.project in learnt], {}
    theirs = {}                                          # each upstream agent's projects, the most its context matches
    for p, a in agent.items():
        theirs.setdefault(a, set()).add(p)
    theirs = {a: frozenset(ps) for a, ps in theirs.items()}
    errs_pooled, errs_agent = [], []
    for _, a, _, i in halves[1]:
        e = expected_first.get(i)
        if not e:
            continue                                     # no forecast from the first half
        after = lambda rec, a=a: agent.get(rec.project) == a
        after.projects = theirs.get(a, frozenset())      # read on its projects alone (contexts.records_in)
        lean = rated_in(M, i, downstream, metric, f"after {a}", after, memo, trace=first)
        f = e * math.exp(lean) if lean is not None else e
        actual = totals[i]
        errs_pooled.append(abs(actual - e) / e)
        errs_agent.append(abs(actual - f) / f)
    share = between_share(rows)
    rng, reached = random.Random(0), 0
    if share is not None:
        for _ in range(200):
            shuffled, by_s = [], defaultdict(list)
            for r in rows:
                by_s[stratum[r[3]]].append(r)
            for group in by_s.values():
                labels = [r[1] for r in group]
                rng.shuffle(labels)
                shuffled += [(r[0], l, r[2], r[3]) for r, l in zip(group, labels)]
            s = between_share(shuffled)
            reached += s is not None and s >= share
    what = f"the {by} of" if by else ("who did (fair)" if fair else "who did")
    unit = "values" if by else "agents"
    line = (f"{dataset_id} {metric}: {what} {upstream} -> {','.join(downstream)}, {len(rows)} projects, "
            f"{len({r[1] for r in rows})} upstream {unit}\n"
            f"  persistence: {len(both)} {unit} in both halves, rank correlation "
            f"{'too few' if rho is None else f'{rho:.2f}'}\n"
            f"  forecast of the downstream value, second half from the first: pooled "
            f"{shown(st.median(errs_pooled) if errs_pooled else None, '.0%')}, with the upstream agent "
            f"{shown(st.median(errs_agent) if errs_agent else None, '.0%')}\n"
            f"  share of downstream variation between upstream agents: "
            f"{'too few' if share is None else f'{share:.1%}, shuffled as high {reached} of 200'}")
    print(line)
    section(results(dataset_id) / "downstream.txt", f"{metric}: {what} {upstream} -> {'+'.join(downstream)}"
            + (" (random halves)" if random_halves else ""), line)


if __name__ == "__main__":
    by = next((a.split("=", 1)[1] for a in sys.argv[5:] if a.startswith("by=")), None)
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(","), "random" in sys.argv[5:], by,
         "fair" in sys.argv[5:])
