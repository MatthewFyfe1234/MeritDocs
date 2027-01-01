"""The planner's estimate as a rival, step by step (2026-12-30, data/cincinnati-fleet/testing-ideas.md, Plans as
rivals: The estimate as the shop's plan). testing.forecasting.plan_paired sets the model against a plan on the whole
project, where the plan is the project's total; here the plan is each step's, carried on the node that brings it
(simulation.plans step_plans), as a shop's estimated hours on each order.

Each project step with a plan and a recorded value (the step's records and plans combined, as the model takes its
instances), the model's forecast leave-one-out (simulation.agent_view readings, at r 0.5 and 0.8), against:

   plan          the estimate as it is
   scaled plan   the estimate times the median ratio of actual to planned over the other projects at the step, its
                 bias taken out (as plan_paired's)

the typical error at r 0.5 of each, how many steps the model is the closer on against the scaled plan, a sign test, and
the share the plan gives exactly. The model's share over r 0.8 beside it (nominal 0.20); the plan gives no level.
Where the records copy the plan, the exact share shows it and the plan wins by it. The model reads the estimate too,
as a descriptor, where the dataset's uses name it for the metric.

A plan may be several descriptors, one a step (2026-12-30, data/nyc-parks/testing-ideas.md, The agency's plan as a
rival: the days projected for each phase, each informing its own step); the steps with 30 or more are then read one by
one too. The tracker keeps only the latest projection, revised to the actual on many, so the exact share is read
first there.

Each again on the steps whose record is off the plan by more than DIFFER (2026-12-30), the plan scaled by the other
projects off theirs alone, so a plan copied into the records wins nothing.

   py -m testing.forecasting.plan_steps <dataset> [limit]     writes data/<dataset>/prospectingclaude/plan-steps.txt
                                                              (limit, default 3000, the steps tested, evenly spaced)"""

import statistics as st
import sys
from collections import defaultdict

import business
from simulation import results
from simulation.agent_view import readings, units
from simulation.plans import step_plans
from simulation.scoring import beyond, error, sign_test

# dataset: (the metric planned, the planned descriptor, or several, each its own step's)
RUNS = {"cincinnati-fleet": ("labour hours", "estimated hours"),
        "nyc-parks": ("days", ("planned design days", "planned procure days", "planned construct days"))}
DIFFER = 0.01                                            # the record off the plan by more than this share


def plan_values(M, planned, actual):
    """{(project, step): plan} for the steps with a recorded value in actual and a plan above zero; planned one
       descriptor's name or several."""
    plans = {}
    T = M["T"]
    for i, S in M["selections"].items():
        root = next(x for x in S.instances.values() if x.node == T.root)
        for name in ([planned] if isinstance(planned, str) else planned):
            got = step_plans(S, T, M["mu"], name)
            # step_plans leaves out the root; a plan on the root naming its steps (nyc-parks' phases) read here
            for d in T.nodes[T.root].descriptors:
                if d.name == name and d.steps and isinstance(root.values.get(name), (int, float)):
                    for s in d.steps:
                        got[s] = got.get(s, 0) + root.values[name]
            for s, p in got.items():
                if (i, s) in actual and p > 0:
                    plans[(i, s)] = p
    return plans


def main(dataset, limit=3000):
    limit = int(limit)
    metric, planned = RUNS[dataset]
    M = business.load_model(dataset)
    actual = {(i, s): v for i, s, _, _, v in units(M, metric, field=None)}
    plans = plan_values(M, planned, actual)
    planned = planned if isinstance(planned, str) else ", ".join(planned)
    keys = sorted(plans)
    if len(keys) > limit:
        keys = [keys[k * len(keys) // limit] for k in range(limit)]
    print(f"{dataset} {metric}: {len(plans)} steps with a plan and a record, {len(keys)} tested", file=sys.stderr,
          flush=True)
    f = readings(M, metric, keys, (0.5, 0.8), f"{dataset} {metric} plan steps")
    ratios = defaultdict(list)                           # each step's actual over planned, every project
    for (i, s), p in plans.items():
        ratios[s].append((i, actual[(i, s)] / p))
    rows, differing = [], []
    for i, s in keys:
        if (i, s) not in f:
            continue
        others = [x for j, x in ratios[s] if j != i]
        if not others:
            continue
        y, p = actual[(i, s)], plans[(i, s)]
        rows.append((y, f[(i, s)][0], f[(i, s)][1], p, p * st.median(others), s))
        # the record off the plan (2026-12-30, after the plan matched the record exactly on 47% of cincinnati's steps
        # and 31% of nyc-parks' construct steps): the plan scaled by the others off theirs alone
        off = [x for x in others if abs(x - 1) > DIFFER]
        if abs(y / p - 1) > DIFFER and off:
            differing.append((y, f[(i, s)][0], f[(i, s)][1], p, p * st.median(off), s))
    lines = [f"{dataset} {metric}: {len(rows)} steps with a plan ({planned}), the model's forecast against the plan"]
    if not rows:
        lines = [f"{dataset} {metric}: no step with a plan forecast"]
    by_step = sorted({r[5] for r in rows})
    blocks = [("all", rows)] + ([(s, [r for r in rows if r[5] == s]) for s in by_step] if len(by_step) > 1 else [])
    blocks += [(f"the record off the plan by more than {DIFFER:.0%}, {label}", [r for r in differing if label in ("all", r[5])])
               for label, _ in blocks]
    for label, part in blocks:
        if not part or (label != "all" and len(part) < 30):
            continue
        m_err = [error(y, m) for y, m, *_ in part]
        p_err = [error(y, p) for y, _, _, p, *_ in part]
        s_err = [error(y, q) for y, _, _, _, q, _ in part]
        wins = sum(a < b for a, b in zip(m_err, s_err))
        losses = sum(a > b for a, b in zip(m_err, s_err))
        lines += [f" {label} (n {len(part)}): typical error: model {st.median(m_err):.0%}, plan {st.median(p_err):.0%}, "
                  f"scaled plan {st.median(s_err):.0%}",
                  f"  the model closer than the scaled plan on {wins}, further on {losses}, p "
                  f"{sign_test(wins, losses):.3g}",
                  f"  the plan exactly the record on {sum(abs(y - p) < 1e-9 for y, _, _, p, *_ in part) / len(part):.0%}; "
                  f"the model over at r 0.8 {sum(beyond(y, h) for y, _, h, *_ in part) / len(part):.2f}"]
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "plan-steps.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
