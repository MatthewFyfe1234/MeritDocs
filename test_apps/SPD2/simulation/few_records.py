"""The shared reading of the tests of a step with few records of its own (2026-12-20), as a method newly added has: each of
a source's commonest steps treated as new, its forecast learnt from n of its records alone.

The dates cut in half (simulation.agent_view View). At each step with PAST or more projects ended by the cut and LATER
or more after it, n of the past ones drawn at random, DRAWS times, and TESTS projects forecast from those: later ones, as
in use, or others of the same past, which shows how much of a miss is the dates moving on and not the records being
few."""

import random

from simulation import evenly
from simulation.agent_view import View
from simulation.outcomes import PAPERWORK

RUNS = {"washington": "days", "sf-buildings": "days", "taipei": "days", "scales": "duration", "moodle": "work",
        "msha": "days", "hot": "work", "nyc-trees": "days",       # 2026-12-22
        "cincinnati-fleet": "downtime hours", "llm-training": "minutes"}            # 2026-12-23
NS = (1, 2, 3, 5, 10, 20, 50, 100, 200)
PAST, LATER, STEPS, DRAWS, TESTS = 400, 100, 12, 6, 20


def draws(dataset, bar, running=False, metric=None):
    """Yields (the view, step, n, whether later, the n past records as a trace, their values, [(project, actual)], every
       past value) for each draw; bar a function of the number of draws to come giving the progress bar. With running,
       the steps still running at the cut are in the past at least as long as they had run (View's bounded), as without
       them the past lacks the slowest. With metric, one other than RUNS gives, its steps read whether or not they are
       paperwork (2026-12-23: the hub's method steps' days)."""
    paper = () if metric else PAPERWORK.get(dataset, ())
    metric = metric or RUNS[dataset]
    view = View(dataset, metric, bounded=running)
    records, later = {}, {}
    for r in view.past:
        if r.metric == metric and isinstance(r.value, (int, float)):
            records.setdefault(r.step, {}).setdefault(r.project, []).append(r)
    for p, steps, _, v in view.work:
        later.setdefault(steps[0], []).append((p, v))
    total = lambda rs: sum(r.value for r in rs)
    records = {s: {p: rs for p, rs in ps.items() if total(rs) > 0} for s, ps in records.items()}
    steps = sorted((s for s in records if len(records[s]) >= PAST and len(later.get(s, ())) >= LATER
                    and s not in paper), key=lambda s: (-len(records[s]), s))[:STEPS]
    progress = bar(len(steps) * len(NS) * DRAWS)
    for s in steps:
        names = sorted(records[s])
        every = [total(records[s][p]) for p in names]
        for n in NS:
            for d in range(DRAWS):
                progress.step()
                rng = random.Random(f"{s} {n} {d}")
                picked = rng.sample(names, n + TESTS)
                trace = [r for p in picked[:n] for r in records[s][p]]
                known = [total(records[s][p]) for p in picked[:n]]
                yield view, s, n, True, trace, known, evenly(rng.sample(later[s], len(later[s])), TESTS), every
                yield view, s, n, False, trace, known, [(p, total(records[s][p])) for p in picked[n:]], every
