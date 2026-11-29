"""A context within each agent's own work: does the time a step was ready (the hour, the weekday) bear on its value
   once who did it is held fixed? Comparing hours across agents mixes the hour with who works then; within one
   agent's records the agent cannot explain the difference.

   At each step, on the steps one agent did alone, the log of the value (above zero): the share of its variance the
   context explains (between the context's values over the total), across everyone and within agents (each agent's
   own mean taken out first, agents with MIN or more records at the step and two or more of the context's values),
   the agent's own share beside them. Against SHUFFLES placebos, the context shuffled among each agent's own records:
   the share of shuffles explaining as much (p), and the placebos' mean share, the part a context of so many values
   explains by chance.

   Not a forecast: whether the context differs within an agent, the first half of the checklist's question.

   With by-year, each agent's years apart (the agent in 2015, in 2016), so a context tied to the agent's growing
   experience, as the month for an agent active a year or two, is not read as the context's own. Below each step, each
   value's effect within agents, as times the agent's usual.

   With described, each value is first taken against the mean of like cases at the step (the same categorical
   descriptors), so a context tied to the kind of case (emergency surgery at night) is not read as its own.

   py -m simulation.within_agent <dataset>|all [context] [by-year] [described]     writes the dataset's section of
                                                             data/prospectingclaude/within-agent.txt (with another
                                                             context, such as month, or by-year, a section of its own)"""

import math
import random
import sys
import time
from collections import defaultdict

import business
from simulation import across
from simulation.coupled import generic

# dataset: (metric, the context)
RUNS = {"lade": ("minutes", "hour"), "moodle": ("turnaround", "weekday"), "bpic2012": ("turnaround", "hour"),
        "msha": ("days", "month"), "sf-buildings": ("days", "month"), "hot": ("work", "hour"),
        "levy": ("hours", "hour"), "mimic-iv": ("duration", "hour")}
MIN = 10
SHUFFLES = 100


def explained(ys, groups):
    """The share of ys' variance between the groups' means."""
    mean = sum(ys) / len(ys)
    total = sum((y - mean) ** 2 for y in ys)
    by = defaultdict(list)
    for y, g in zip(ys, groups):
        by[g].append(y)
    between = sum(len(v) * (sum(v) / len(v) - mean) ** 2 for v in by.values())
    return between / total if total else 0.0


def like_cases(M, metric, s, rows):
    """rows with each log value less the mean of like cases at the step: those with the same categorical
       descriptors there, every one, whether or not the dataset's forecast reads it (the question is the case mix,
       not the forecast); a group of fewer than MIN left out."""
    from business.analysis.forecasting import descriptor_values
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    kind = lambda p: tuple(sorted((k, tuple(sorted(map(str, v)))) for k, v in
                                  descriptor_values(s, p, M["selections"], M["mu"]).items()
                                  if kinds.get(k) == "categorical"))
    groups = defaultdict(list)
    for row in rows:
        groups[kind(row[3])].append(row)
    out = []
    for g in groups.values():
        if len(g) >= MIN:
            m = sum(y for y, *_ in g) / len(g)
            out += [(y - m, a, c, p) for y, a, c, p in g]
    return out


def run(dataset, other=None, by_year=False, described=False):
    metric, context = RUNS[dataset]
    context = other or context
    M = business.load_model(dataset)
    agents, contexts = generic("agent")(M, metric), generic(context)(M, metric)
    if by_year:                                          # an agent in each year apart: their experience then held fixed
        years = generic("year")(M, metric)
        agents = {k: f"{a}|{years.get(k)}" for k, a in agents.items()}
    value, several = defaultdict(float), set()
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.agents:
            if len(r.agents) > 1:
                several.add((r.project, r.step))
            value[(r.project, r.step)] += r.value
    by_step = defaultdict(list)                          # step: [(log value, agent, context)]
    for k, v in value.items():
        if k not in several and v > 0 and agents.get(k) is not None and contexts.get(k) is not None:
            by_step[k[1]].append((math.log(v), agents[k], contexts[k], k[0]))
    if described:                                        # each value against like cases': the case cannot stand in
        by_step = {s: like_cases(M, metric, s, rows) for s, rows in by_step.items()}
    by_step = {s: [(y, a, c) for y, a, c, _ in rows] for s, rows in by_step.items()}
    rng = random.Random(0)
    what = "the log value, less like cases' mean," if described else "the log value's"
    print(f"{dataset} {metric}, the {context} within each agent; at each step: share of {what} variance the "
          f"{context} explains, across everyone | within agents (the placebos' mean, p) | the agent's own share")
    start = time.time()
    for s in sorted(by_step):
        rows = by_step[s]
        mine = defaultdict(list)
        for y, a, c in rows:
            mine[a].append((y, c))
        kept = {a: v for a, v in mine.items() if len(v) >= MIN and len({c for _, c in v}) >= 2}
        n = sum(len(v) for v in kept.values())
        if n < 50:
            print(f"  {s}: {len(kept)} agents with {MIN}+ records, too few")
            continue
        across_all = explained([y for y, _, _ in rows], [c for _, _, c in rows])
        agent_share = explained([y for v in kept.values() for y, _ in v], [a for a, v in kept.items() for _ in v])
        # each agent's own mean taken out: what is left varies within the agent
        ys, cs = [], []
        for v in kept.values():
            m = sum(y for y, _ in v) / len(v)
            ys += [y - m for y, _ in v]
            cs += [c for _, c in v]
        within = explained(ys, cs)
        placebo = []
        for k in range(SHUFFLES):
            shuffled = []
            for v in kept.values():
                c = [c for _, c in v]
                rng.shuffle(c)
                shuffled += c
            placebo.append(explained(ys, shuffled))
        p = (1 + sum(x >= within for x in placebo)) / (1 + SHUFFLES)
        print(f"  {s} ({len(kept)} agents, {n} steps): {100 * across_all:.1f}% | {100 * within:.1f}% "
              f"({100 * sum(placebo) / SHUFFLES:.1f}%, p {p:.2f}) | {100 * agent_share:.1f}%, "
              f"{(time.time() - start) / 60:.0f} min", flush=True)
        # each value's effect within agents: the geometric mean of the value over the agent's own, as a ratio
        effect = defaultdict(list)
        for y, c in zip(ys, cs):
            effect[c].append(y)
        print("    within agents, times the agent's usual: " + ", ".join(
            f"{c} {math.exp(sum(v) / len(v)):.2f} (n {len(v)})" for c, v in sorted(effect.items())))


def main(which, other=None, by_year=False, described=False):
    for dataset in RUNS:
        if which in ("all", dataset):
            # another context, agents by year, or like cases taken out, a section of its own
            key = " ".join([dataset] + ([other] if other else []) + (["by year"] if by_year else [])
                           + (["described"] if described else []))
            with across("within-agent.txt", key, list(RUNS)):
                run(dataset, other, by_year, described)


if __name__ == "__main__":
    flags = ("by-year", "described")
    args = [a for a in sys.argv[1:] if a not in flags]
    main(args[0] if args else "all", args[1] if len(args) > 1 else None, "by-year" in sys.argv[1:],
         "described" in sys.argv[1:])
