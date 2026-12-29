"""Whether recording difficulty betters a rating, with the descriptors the sources really hold (2026-12-19), for TBP's
separability; testing.agents.allocated_share asks it of planted difficulty.

Each project step one agent did, its log of actual over expected read two ways:

   described   over the model's forecast, which reads the dataset's descriptors (simulation.outcomes residuals)
   bare        over the step's median, as if nothing were known of the work

An agent's rating is the median of either on one part of its work, MIN or more, set against its other part: its other
clients' work against its main client's (testing.trace.identification CLIENT), and random halves of its projects. The bare
rating carries the difficulty of the work the agent is given, and an agent given the same work again looks the same
again, so the two are each set against both readings of the other part. The descriptors better a rating where the
described one forecasts the described work better than the bare does; where it forecasts even the bare work better, that
is beyond doubt. Differences with 95% intervals over the agents. "given" is how far the bare rating is the work given:
its rank correlation with the median of the model's forecast over the step's median.

   py -m testing.agents.described_rating <dataset>|all     writes the dataset's section of
                                                       data/prospectingclaude/described-rating.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.agent_view import units
from simulation.dated import METRIC
from testing.trace.identification import CLIENT
from simulation.outcomes import MIN, half, load, residuals
from simulation.scoring import interval, shown, spearman

DATASETS = ("washington", "scales", "taipei", "mimic-iv-hospital", "sf-buildings", "bpic2012",
            "cincinnati-fleet", "llm-training")                    # the last two 2026-12-23
WAYS = ("described", "bare")


def compared(pairs, label, say):
    """pairs [((the rating's described, bare), (the other part's described, bare))]."""
    if len(pairs) < 10:
        say(f"  {label}: {len(pairs)} agents with {MIN}+ in each part, too few")
        return
    say(f"  {label}, {len(pairs)} agents:")
    rank = lambda ps, way, target: spearman([a[way] for a, _ in ps], [b[target] for _, b in ps])
    for target, name in enumerate(WAYS):
        gap = lambda ps: None if None in (g := (rank(ps, 0, target), rank(ps, 1, target))) else g[0] - g[1]
        low, high = interval(pairs, gap)
        say(f"    against its other work {name}: rated described {shown(rank(pairs, 0, target))}, bare "
            f"{shown(rank(pairs, 1, target))}, the difference {gap(pairs):+.2f} ({low:+.2f} to {high:+.2f})")


def run(dataset, say):
    M, metric = load(dataset), METRIC[dataset]
    value = {(p, s): math.log(v) for p, s, _, _, v in units(M, metric)}
    by_step = {}
    for (_, s), v in value.items():
        by_step.setdefault(s, []).append(v)
    mid = {s: st.median(v) for s, v in by_step.items()}
    rows = [(p, who, (e, value[(p, s)] - mid[s])) for p, s, who, e in residuals(M, dataset, metric=metric)]
    by = {}
    for p, who, e in rows:
        by.setdefault(who, []).append((p, e))
    rate = lambda v: tuple(st.median(e[k] for _, e in v) for k in range(2))
    rated = {w: v for w, v in by.items() if len(v) >= MIN}
    bare = [rate(v)[1] for v in rated.values()]
    given = [st.median(e[1] - e[0] for _, e in v) for v in rated.values()]
    say(f"{dataset} {metric}: {len(rows)} project steps, {len(rated)} agents with {MIN}+; the spread "
        f"{st.pstdev(e[1] for *_, e in rows):.2f} bare, {st.pstdev(e[0] for *_, e in rows):.2f} described (log); given "
        f"{shown(spearman(bare, given))}; the two ratings together {shown(spearman(bare, [rate(v)[0] for v in rated.values()]))}")
    if dataset in CLIENT:
        name, make = CLIENT[dataset]
        client, pairs = make(M), []
        for v in by.values():
            cs = {}
            for p, e in v:
                if client(p) is not None:
                    cs.setdefault(client(p), []).append((p, e))
            if not cs:
                continue
            main = max(cs, key=lambda c: len(cs[c]))
            rest = [x for c, xs in cs.items() if c != main for x in xs]
            if min(len(rest), len(cs[main])) >= MIN:
                pairs.append((rate(rest), rate(cs[main])))
        compared(pairs, f"from its other {name}s to its main one", say)
    pairs = []
    for v in by.values():
        a, b = [x for x in v if half(x[0])], [x for x in v if not half(x[0])]
        if min(len(a), len(b)) >= MIN:
            pairs.append((rate(a), rate(b)))
    compared(pairs, "between random halves", say)


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"described_rating: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("described-rating.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
