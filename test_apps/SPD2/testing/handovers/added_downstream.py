"""Does who did an earlier step change what a project goes on to include? Not how long the later steps take, but which
steps, nodes and materials the project adds after it: the kind of effect that balloons, each addition bringing its
own work.

For each project, the agent who did the upstream step alone, and an outcome counted on what the project went on to
include, against its stratum's mean (projects with the same categorical descriptors, of those the dataset says the
metric uses):

   node:<id>        whether the selection holds the node (1 or 0)
   count:<id>       how many instances of the node it holds
   materials        how many distinct materials its records name
   tools            how many distinct tools its records name
   steps            how many steps its records reach

Over the upstream agents with at least MIN projects: the share of the outcome's variation between them, against the
agents shuffled within strata 200 times; the rank correlation of their mean outcome between two halves (of the
dates, or random halves); and the spread, the mean outcome of the quarter of agents adding most against the quarter
adding least, each against its stratum's mean. And the consequence: the total of the metric over the project per
unit of the outcome, within strata (least squares on both against their strata's means); and the cascade, the
quarter of agents adding most in the first half of the dates, their excess over the median agent in the second half,
times that slope: an association, at most what bringing them to the median would save.

A comparator throughout: the model forecasts no further selection (testing.forecasting.next_nodes), so what a project goes on
to include has no forecast of the model's to measure against, and like projects' mean stands in for one.

   py -m testing.handovers.added_downstream <dataset> <metric> <upstream step> <outcome> [random]
       writes its section of data/<dataset>/added-downstream.txt, keeping the others"""

import random
import statistics as st
import sys
from collections import defaultdict

import business
from simulation import evaluation, results, section
from simulation.scoring import between, spearman

MIN = 20


def between_share(rows):
    by = defaultdict(list)
    for a, y in rows:
        by[a].append(y)
    return between(by, MIN, 4)


def main(dataset_id, metric, upstream, outcome, random_halves=False):
    M = business.load_model(dataset_id)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    stratum = {i: evaluation.like(S, kinds, evaluation.case_mix(M, metric)) for i, S in M["selections"].items()}
    agent, time, total = {}, {}, defaultdict(float)
    mats, tools, steps = defaultdict(set), defaultdict(set), defaultdict(set)
    for r in M["trace"]:
        if r.step == upstream and r.agents and len(r.agents) == 1:
            agent.setdefault(r.project, next(iter(r.agents)))
            time.setdefault(r.project, r.time or "")
        if r.metric == metric:
            total[r.project] += r.value
        mats[r.project] |= set(r.materials or ())
        tools[r.project] |= set(r.tools or ())
        steps[r.project].add(r.step)

    def measure(i):
        nodes = [x.node for x in M["selections"][i].instances.values()]
        if outcome.startswith("node:"):
            return float(outcome[5:] in nodes)
        if outcome.startswith("count:"):
            return float(nodes.count(outcome[6:]))
        return float(len({"materials": mats, "tools": tools, "steps": steps}[outcome][i]))

    ys = {i: measure(i) for i in agent}
    by_stratum = defaultdict(list)
    for i, y in ys.items():
        by_stratum[stratum[i]].append(y)
    mean = {k: st.mean(v) for k, v in by_stratum.items()}
    rows = [(agent[i], ys[i] - mean[stratum[i]]) for i in sorted(ys, key=lambda i: time[i])]
    share = between_share(rows)
    rng, reached = random.Random(0), 0
    if share is not None:
        groups = defaultdict(list)
        for i in ys:
            groups[stratum[i]].append(i)
        for _ in range(200):
            shuffled = []
            for g in groups.values():
                labels = [agent[i] for i in g]
                rng.shuffle(labels)
                shuffled += [(l, ys[i] - mean[stratum[i]]) for i, l in zip(g, labels)]
            s = between_share(shuffled)
            reached += s is not None and s >= share
    order = sorted(ys, key=lambda i: time[i])
    if random_halves:
        r2 = random.Random(1)
        first = {i for i in order if r2.random() < 0.5}
    else:
        first = set(order[: len(order) // 2])
    halves = [defaultdict(list), defaultdict(list)]
    for i in order:
        halves[i not in first][agent[i]].append(ys[i] - mean[stratum[i]])
    both = [a for a in halves[0] if len(halves[0][a]) >= MIN // 2 and len(halves[1].get(a, [])) >= MIN // 2]
    rho = spearman([st.mean(halves[0][a]) for a in both], [st.mean(halves[1][a]) for a in both]) \
        if len(both) >= 5 else None
    # the spread, on each project's outcome against its stratum's mean, as the share and persistence are, so agents
    # taking harder kinds of project do not read as adding more
    by_agent = defaultdict(list)
    for i in ys:
        by_agent[agent[i]].append(ys[i] - mean[stratum[i]])
    means = sorted(st.mean(v) for v in by_agent.values() if len(v) >= MIN)
    q = max(1, len(means) // 4)
    spread = (st.mean(means[:q]), st.mean(means[-q:])) if len(means) >= 4 else None
    # the consequence within strata: outcome and total each against its stratum's mean, fitted on the first half's
    # projects only, so the cascade's second half is not scored on a slope fitted on it
    tot = defaultdict(list)
    for i in ys:
        if i in total and i in first:
            tot[stratum[i]].append(total[i])
    tmean = {k: st.mean(v) for k, v in tot.items()}
    with_total = [(ys[i] - mean[stratum[i]], total[i] - tmean[stratum[i]], ys[i], total[i]) for i in ys
                  if i in total and i in first and stratum[i] in tmean]
    xs, ts = [x for x, *_ in with_total], [t for _, t, *_ in with_total]
    sxx = sum(x * x for x in xs)
    per = sum(x * t for x, t in zip(xs, ts)) / sxx if sxx else 0
    if outcome.startswith("node:"):
        yes = [t for _, _, y, t in with_total if y == 1]
        no = [t for _, _, y, t in with_total if y == 0]
        consequence = (f"mean {metric} with it {st.mean(yes):.0f}, without {st.mean(no):.0f}; within like projects "
                       f"{per:+.0f} with it" if yes and no else "no comparison")
    else:
        consequence = f"each one more goes with {per:+.1f} {metric} within like projects"
    # the cascade: the quarter adding most in the first half of the dates, their excess over the median agent measured
    # in the second, so the choice is not scored on the records that made it; an association, an upper bound on what
    # bringing them to the median would save
    first_mean = {a: st.mean(halves[0][a]) for a in both}
    later = {a: halves[1][a] for a in both}
    median_rate = st.median(st.mean(v) for v in later.values()) if later else 0
    top = sorted(both, key=lambda a: first_mean[a])[-max(1, len(both) // 4):] if len(both) >= 4 else []
    excess = sum(len(later[a]) * (st.mean(later[a]) - median_rate) for a in top)
    cascade = (f"\n  cascade: the quarter adding most in the first half ({len(top)} agents), in the second half "
               f"{excess:+.0f} additions against the median agent over {sum(len(later[a]) for a in top)} projects, "
               f"about {excess * per:+,.0f} {metric} downstream (within like projects; an association, at most what "
               f"bringing them to the median would save)" if top else "")
    line = (f"{dataset_id}: who did {upstream} -> {outcome}, {len(ys)} projects, "
            f"{len({a for a, v in by_agent.items() if len(v) >= MIN})} agents with {MIN}+\n"
            f"  share of its variation between agents: {'too few' if share is None else f'{share:.1%}'}"
            f"{'' if share is None else f', shuffled as high {reached} of 200'}; persistence: "
            f"{'too few' if rho is None else f'rank correlation {rho:.2f} ({len(both)} agents)'}\n"
            f"  quarter adding least {spread[0]:.2f}, quarter adding most {spread[1]:.2f}; {consequence}{cascade}"
            if spread else f"{dataset_id}: who did {upstream} -> {outcome}: too few agents")
    print(line)
    section(results(dataset_id) / "added-downstream.txt",
            f"{upstream} -> {outcome}{' (random halves)' if random_halves else ''}", line)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], "random" in sys.argv[5:])
