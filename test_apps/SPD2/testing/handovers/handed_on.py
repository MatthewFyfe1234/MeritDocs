"""Whether a step's forecast gains from what the step received (2026-12-20), for SNN's weights on the properties of products,
which join its steps into one network: the later step of each pair a product is handed across (simulation.handovers),
forecast by the model, then corrected by what is known of the earlier one.

   what it recorded   a failed inspection, the wood left, the map's outcome, the ruling (simulation.handovers PASSED)
   how it ran         the earlier step's time against its forecast, in fifths
   who did it         the agent who gave it

The dates cut in half (simulation.agent_view View). Each correction is learnt on the first half, the records ended by
the cut forecast leave-one-out: the median miss (in log) of the work with that value, mixed with everyone's at
h / (h + k), and read on the second half. All are beside the same forecast corrected by everyone's miss alone, and then
from the model's forecast in the receiver's context, as who gives may go with who receives (2026-12-28; before, the
receiver's own miss, mixed alike, taken out by hand).

The average miss in log on the second half, less that with everyone's correction and as a share of it, its 95% interval over the projects;
and the share of SHUFFLES shuffles gaining as much (p), the value dealt afresh among projects with the same categorical
descriptors, in both halves, so a property only standing for the kind of project gains nothing.

Where the later step records whether it failed (FAILS), the same for that: the share failing with each value, learnt
and mixed alike, and its Brier skill over everyone's share.

   py -m testing.handovers.handed_on <dataset>|all     writes the dataset's section of data/prospectingclaude/handed-on.txt"""

import math
import random
import statistics as st
import sys

import preparation
from business.implementation.contexts import CONTEXT_K
from simulation import across, evaluation, evenly
from simulation.agent_view import View, read
from simulation.handovers import PAIRS, PASSED, doers, passed
from simulation.progress import Progress
from simulation.scoring import interval

CAP, SHUFFLES, LEAST = 3000, 200, 100
FAILS = {"hot": ("outcome", lambda v: v == "invalidated"), "sf-buildings": ("failed", lambda v: v != "none")}


def learnt(train, value, level):
    """{a value: its correction}, the level of the train rows [(project, y)] with it mixed with everyone's."""
    by, all_of = {}, level([y for _, y in train])
    for p, y in train:
        if p in value:
            by.setdefault(value[p], []).append(y)
    w = {a: len(v) / (len(v) + CONTEXT_K) for a, v in by.items()}
    return {a: w[a] * level(v) + (1 - w[a]) * all_of for a, v in by.items()}, all_of


def gain(train, test, value, level, loss):
    """Each test row's loss with the value's correction less its loss with everyone's."""
    at, all_of = learnt(train, value, level)
    return [loss(y, at.get(value.get(p), all_of)) - loss(y, all_of) for p, y in test]


def shuffled(value, groups, rng):
    """The values dealt afresh among the projects of each group."""
    out = {}
    for ps in groups:
        vs = [value.get(p) for p in ps]
        rng.shuffle(vs)
        out.update((p, v) for p, v in zip(ps, vs) if v is not None)
    return out


def compare(name, train, test, value, groups, level, loss, say, scale, unit):
    """One value's line: its gain, its interval, and its p against shuffles."""
    known = sum(p in value for p, _ in test)
    if known < LEAST or len({value[p] for p, _ in train if p in value}) < 2:
        say(f"      {name}: known on {known} later projects, too few or all alike")
        return
    got = gain(train, test, value, level, loss)
    low, high = interval(got, st.fmean, draws=500)
    rng = random.Random(name)
    as_good = sum(st.fmean(gain(train, test, shuffled(value, groups, rng), level, loss)) <= st.fmean(got)
                  for _ in range(SHUFFLES))
    say(f"      {name}: {scale * st.fmean(got):+.2f}{unit} ({scale * low:+.2f} to {scale * high:+.2f}), p "
        f"{(as_good + 1) / (SHUFFLES + 1):.3f}")


def run(dataset, say):
    metric, pairs = PAIRS[dataset]
    view = View(dataset, metric)
    M, S = view.M, view.M["selections"]
    kept = set(preparation.projects(M, preparation.settings(dataset)))
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    uses = evaluation.case_mix(M, metric)
    total = {}
    for r in M["trace"]:
        if r.metric == metric and r.project in kept:
            total[r.project, r.step] = total.get((r.project, r.step), 0.0) + r.value
    ended = {(r.project, r.step) for r in view.past}
    by = doers(M, {s for pair in pairs for s in pair})
    miss = {}

    def misses(s, ps, label, of=miss, agent=None):
        """The log of actual over the forecast from the first half, for the projects at a step; with agent, {project:
           an agent}, the forecast in that agent's context."""
        bar = Progress(label, len(ps))
        for p in ps:
            bar.step()
            if (p, s) not in of and total.get((p, s), 0) > 0 and (agent is None or p in agent):
                f = read(view.forecast(p, (s,), agent=agent and agent[p]), 0.5)
                if f and f > 0:
                    of[p, s] = math.log(total[p, s] / f)

    say(f"{dataset}, {metric}: the later step's average miss in log with what is known of the earlier, less without, as "
        f"a share of it")
    for u, v in pairs:
        both = [p for p in sorted(kept) if (p, u) in total and (p, v) in total]
        train = evenly([p for p in both if view.first(p) and (p, v) in ended], CAP)
        test = evenly([p for p in both if not view.first(p)], CAP)
        for s in (u, v):
            misses(s, train + test, f"{dataset} {u} to {v}: {s}")
        a, b = ([(p, miss[p, v]) for p in ps if (p, v) in miss] for ps in (train, test))
        if min(len(a), len(b)) < LEAST:
            say(f"  {u} to {v}: {len(a)} projects learnt from, {len(b)} read on, too few")
            continue
        fifths = st.quantiles([miss[p, u] for p in train if (p, u) in miss] or [0, 0], n=5)
        ran = {p: sum(miss[p, u] > c for c in fifths) for p in train + test if (p, u) in miss}
        values = {f"what it recorded, {m}": passed(M, m, u) for m in PASSED.get(dataset, ())}
        values = {k: x for k, x in values.items() if x}
        values |= {"how it ran": ran, "who did it": by[u]}
        alike = {}
        for p in train + test:
            alike.setdefault((view.first(p), evaluation.like(S[p], kinds, uses)), []).append(p)
        groups = list(alike.values())
        base = st.fmean(abs(y - st.median(x for _, x in a)) for _, y in b)
        say(f"  {u} to {v}: learnt from {len(a)} projects, read on {len(b)}, the average miss with everyone's "
            f"correction {base:.2f}")
        off = lambda y, c: abs(y - c)
        own = {}
        misses(v, train + test, f"{dataset} {u} to {v}: {v} in the receiver's context", own, by[v])
        less = [[(p, own[p, v]) for p, _ in rows if (p, v) in own] for rows in (a, b)]
        for label, (x, y) in (("as it is", (a, b)), ("the receiver's own miss out first", less)):
            say(f"    {label}")
            for name, value in values.items():
                compare(name, x, y, value, groups, st.median, off, say, 100 / base, "%")
        if dataset in FAILS:
            m, bad = FAILS[dataset]
            failed = {p: float(bad(x)) for p, x in passed(M, m, v).items()}
            a, b = ([(p, failed[p]) for p in ps if p in failed] for ps in (train, test))
            if min(len(a), len(b)) < LEAST or not 0 < st.fmean(y for _, y in a) < 1:
                say(f"    failing at {v}: too few, or never")
                continue
            base = st.fmean((y - st.fmean(x for _, x in a)) ** 2 for _, y in b)
            say(f"    failing at {v} ({st.fmean(y for _, y in b):.0%}): the Brier score with it less without, as a "
                f"share of that without ({base:.3f})")
            for name, value in {**values, "who does it": by[v]}.items():
                compare(name, a, b, value, groups, st.fmean, lambda y, c: (y - c) ** 2, say, 100 / base, "%")


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"handed_on: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("handed-on.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
