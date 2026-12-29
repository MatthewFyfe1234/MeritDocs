"""Experience as the model counts it: the quantity of a descriptor an agent has worked at the step (area mapped, parts
machined, employees at the mines inspected), against the count of their records there. Each record naming one agent
has its log ratio to the step's median; agents ordered by time at each step (MIMIC-IV, whose dates are shifted, not
run).

   trend    within each agent at each step (MIN or more records), each record against the agent's own median there:
            the rank correlation, pooled, with the quantity worked before it, and with the count before it
   floor    a floor at each step from the first half of the dates, admitting the agents at or above the median of
            first-half experience among the agents with any first-half records, set from what is known at the cut
            (newcomers excluded): by quantity, and by count; every agent's second-half records, the admitted's and
            the excluded's, the typical value against
            the step's median and the share over its r 0.8 value (all records)

   py -m testing.agents.exposure_quantity <dataset>|all     writes data/prospectingclaude/exposure-quantity.txt"""

import math
import statistics as st
import sys

import business
from business.analysis.exposure import exposure
from simulation import across, each
from testing.agents.risk import q
from simulation.scoring import beyond, shown
from testing.checks.trust import spearman
from testing.agents.workers import when

MIN = 10
RUNS = [("hot", "work", ("task", "area")), ("levy", "hours", ("order", "quantity")),
        ("msha", "hours", ("inspection", "employees")), ("sf-buildings", "days", ("permit", "units")),
        ("bpic2012", "work", ("application", "amount")),
        # 2026-12-23: a repair order's estimated hours; a run's accelerators
        ("cincinnati-fleet", "downtime hours", ("repair", "estimated hours")),
        ("llm-training", "minutes", ("model", "accelerators"))]


def run(dataset, metric, key, say):
    M = business.load_model(dataset)
    # each record's addition to its agent's exposure at the step, as the model counts it (2026-12-07; before, the
    # descriptor summed here on the named node's instances): n_a,d over that one record, the descriptor's values on
    # the instances that necessitate the step (business.analysis.exposure.exposure)
    adds = lambda r: exposure([r], r.step, lambda _: True, bound=key[1], selections=M["selections"], mu=M["mu"])
    recs = []
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.value > 0 and r.agents \
                and len(r.agents) == 1 and r.project in M["selections"]:
            t = when(r.time)
            if t is not None:
                recs.append((r.step, next(iter(r.agents)), t, r.value, adds(r)))
    med = {}
    for s, a, t, v, z in recs:
        med.setdefault(s, []).append(v)
    p80 = {s: math.log(q(v, 0.8) / st.median(v)) for s, v in med.items()}
    med = {s: st.median(v) for s, v in med.items()}
    seq = {}
    for r in sorted(recs, key=lambda r: r[2]):
        seq.setdefault((r[0], r[1]), []).append((r[2], math.log(r[3] / med[r[0]]), r[4]))
    # trend
    res, qty, cnt = [], [], []
    for rs in seq.values():
        if len(rs) < MIN:
            continue
        c = st.median(y for _, y, _ in rs)
        Q = 0.0
        for n, (_, y, z) in enumerate(rs):
            res.append(y - c)
            qty.append(Q)
            cnt.append(n)
            Q += z
    say(f"{dataset} {metric}, experience as {key[0]} {key[1]}: {len(recs)} records with one agent")
    if len(res) < 100:
        say("  too few")
        return
    if not any(z for *_, z in recs):
        say(f"  no quantity counted: {key[0]}.{key[1]} is on no instance that necessitates these steps, so the model's "
            f"exposure by it is zero")
        return
    say(f"  trend, against the agent's own median ({len(res)} records): rank correlation with the quantity worked "
        f"before {shown(spearman(res, qty), '+.3f')}, with the count before {shown(spearman(res, cnt), '+.3f')}")
    # floor
    times = sorted(r[2] for r in recs)
    cut = times[len(times) // 2]
    out = {k: {"admitted": [], "excluded": []} for k in ("quantity", "count")}
    steps = 0
    by = {}
    for (s, a), rs in seq.items():
        by.setdefault(s, {})[a] = ([r for r in rs if r[0] < cut], [r for r in rs if r[0] >= cut])
    for s, agents in by.items():
        # the floor set from the first half alone, what is known at the cut (as floors.py): picking agents by their
        # second-half work would choose on the future; every agent then counts on the second-half work they did
        pool = {a: v for a, v in agents.items() if v[0]}
        later = {a: v for a, v in agents.items() if v[1]}
        if len(pool) < 4 or len(later) < 4:
            continue
        steps += 1
        for kind, f in (("quantity", lambda v: sum(z for _, _, z in v[0])), ("count", lambda v: len(v[0]))):
            line = st.median(f(v) for v in pool.values())
            for v in later.values():
                out[kind]["admitted" if v[0] and f(v) >= line else "excluded"] += [(y, beyond(y, p80[s]))
                                                                                    for _, y, _ in v[1]]
    if not steps:
        say("  floor: too few steps with four or more agents")
        return
    for kind, g in out.items():
        if g["admitted"] and g["excluded"]:
            say(f"  floor by {kind} ({steps} steps): " + " | ".join(
                f"{k} ({len(v)}) typical {math.exp(st.median(y for y, _ in v)):.2f}, over r 0.8 "
                f"{st.mean(o for _, o in v):.2f}" for k, v in g.items()))


def main(which):
    names = [d for d, *_ in RUNS]

    def act(item):
        dataset, metric, key = item
        with across("exposure-quantity.txt", dataset, names):
            run(dataset, metric, key, lambda s="": print(s, flush=True))
    each([r for r in RUNS if which in ("all", r[0])], act)


if __name__ == "__main__":
    main(sys.argv[1])
