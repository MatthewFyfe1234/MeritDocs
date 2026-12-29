"""The executor test: does forecasting a step from the past records of the agent doing it beat forecasting it from
   everyone's? Forward in time, on the dataset's folds (see preparation), through the model's own distribution.

   pooled   the step forecast from every agent's past records at it
   own      from the past records of the agent doing it alone, the agent as context
   both     own once the agent has MIN past records at the step, pooled before
   wK       own and pooled mixed, own's share h / (h + K) for an agent with h past records at the step: weighted
            by how much the agent's own record says, a credibility weight, for K in WEIGHTS

   Only steps one agent did alone (one record, naming one agent) are tested, and every forecast is fitted on such
   steps only, whose steps ended before the step tested began, so the actual value and every forecast are one agent's work, never
   several agents' summed, and no later work forecasts earlier, the leave-one-out folds included; an undated record
   is not known to be earlier, so is left out. h counts the agent's earlier solo projects at the step of the same
   kind (the categorical descriptors there), those its own forecast is fitted on. Every forecast is scored on the
   cases all of them forecast (an agent with no past has no own forecast, so is not scored). For each
   step, by how many past records the agent had there: the typical error (median |actual - forecast| / forecast at
   r 0.5) and the share over the forecast at r 0.8, against 0.20.

   py -m testing.agents.executors <dataset> <metric> <step,step,...> [per_fold] [most folds, evenly spaced] [placebo]
       writes data/<dataset>/prospectingclaude/executors-weighted.txt; with placebo, the agents shuffled among each
       step's solo records, written to executors-weighted-placebo.txt"""

import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import distribution, percentile
from simulation import evenly
from simulation.hooks import credible
from simulation.progress import Progress
from simulation.scoring import beyond, error

MIN = 20
BINS = [(0, 5), (5, 20), (20, 100), (100, 10 ** 9)]
WEIGHTS = (5, 20, 50)
SHIFTED = {"mimic-iv", "mimic-iv-hospital"}                         # dates shifted per patient: no order across projects


def executors(dataset_id, metric, steps, per_fold=150, most=None, placebo=False):
    """{step: {bin: {forecast: [(actual, at r 0.5, at r 0.8)]}}}, the bins by the agent's past records at the step.
       placebo: the agents shuffled among each step's solo records (2026-11-28), so "own" is a random group of the
       same size: how often the mix beats both by chance."""
    import bisect
    import dataclasses
    M = business.load_model(dataset_id)
    S, mu, T = M["selections"], M["mu"], M["T"]
    uses = M["uses"].get(metric)
    # (project, step): (value, agent, time), for steps done alone: one record, naming one agent
    alone, several = {}, set()
    for r in M["trace"]:
        if r.metric == metric and r.step in steps and r.agents:
            if (r.project, r.step) in alone or len(r.agents) > 1:
                several.add((r.project, r.step))
            alone[(r.project, r.step)] = (r.value, min(r.agents), str(r.time or ""))
    for k in several:
        alone.pop(k, None)
    if placebo:                                      # each step's agents dealt at random among its solo records
        import random as _random
        deal = _random.Random(1)
        swapped = {}
        for s in steps:
            keys = [k for k in alone if k[1] == s]
            agents = [alone[k][1] for k in keys]
            deal.shuffle(agents)
            swapped.update(dict(zip(keys, agents)))
        alone = {k: (v, swapped[k], t) for k, (v, _, t) in alone.items()}
        M = {**M, "trace": [dataclasses.replace(r, agents={swapped[(r.project, r.step)]})
                            if (r.project, r.step) in swapped and r.agents else r for r in M["trace"]]}
    single = lambda r: (r.project, r.step) in alone
    # a project's kind at a step: its categorical descriptors there, which separate the points the forecast fits on,
    # so h counts the agent's earlier projects of the same kind, those their own forecast is fitted on
    from business.analysis.forecasting import descriptor_values
    kinds = {(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
    kind_memo = {}

    def kind(p, s):
        if (p, s) not in kind_memo:
            kind_memo[(p, s)] = tuple(sorted((k, tuple(sorted(map(str, v)))) for k, v in
                                             descriptor_values(s, p, S, mu).items()
                                             if kinds.get(k) == "categorical" and (uses is None or k in uses)))
        return kind_memo[(p, s)]

    import random
    rng = random.Random(0)
    names = ["pooled", "own", "both"] + [f"w{k}" for k in WEIGHTS]
    results = {s: {b: {n: [] for n in names} for b in BINS} for s in steps}
    every = preparation.folds(M, preparation.settings(dataset_id))
    if most and len(every) > most:                   # at most `most` folds, evenly spaced (MIMIC's one per admission)
        every = [every[k * len(every) // most] for k in range(most)]
    bar = Progress(f"{dataset_id} {metric}, folds", len(every))   # to stderr, the queue's log
    for n, fold in enumerate(every, 1):
        bar.step()
        tested = evenly(fold.tested, per_fold)
        # each agent's solo projects at each step, by time: h counts those before the step tested, the records the
        # agent's own forecast is fitted on
        # a record is known, with its value, once its step has ended (preparation.step_times), so "before" is its
        # step's end before the step tested began; an undated record is not known to be earlier
        times = preparation.step_times(M)
        end_of = lambda r: times[(r.project, r.step)][1].isoformat() if (r.project, r.step) in times else None
        done = {}
        for r in fold.past:
            if r.metric == metric and single(r) and r.agents and end_of(r):   # a record naming no agent not counted
                done.setdefault((min(r.agents), r.step, kind(r.project, r.step)), set()).add((end_of(r), r.project))
        done = {k: sorted(v) for k, v in done.items()}
        memo = {}                                         # each past project's descriptors, kept across the fold
        for i in tested:
            for key in [k for k in memo if k[0] == "records"]:
                del memo[key]                             # the records each context read, a new context each time
            for s in steps:
                if (i, s) not in alone:
                    continue
                y, a, _ = alone[(i, s)]
                # forward in time: only records whose step ended before the step tested began, the leave-one-out
                # folds (Levy) included, so no agent's later work forecasts their earlier; an undated step tested is
                # forecast from every dated record
                # where the dates are shifted per project (SHIFTED), "before" orders nothing across projects: every
                # other project's records count, the agent's other projects their own
                t = times[(i, s)][0].isoformat() if (i, s) in times and dataset_id not in SHIFTED else ""
                before = (lambda r, t=t: (end_of(r) or "~") < t) if t else (lambda r: end_of(r) is not None)
                mine = done.get((a, s, kind(i, s)), [])
                h = bisect.bisect_left(mine, (t, "")) if t else sum(p != i for _, p in mine)
                pooled = distribution(s, metric, i, fold.past, S, mu, T, uses=uses, memo=memo,
                                      context=lambda r: single(r) and before(r))
                own = distribution(s, metric, i, fold.past, S, mu, T, uses=uses, memo=memo,
                                   context=lambda r, a=a: single(r) and before(r) and a in (r.agents or ())) if h else None
                both = own if h >= MIN and own is not None else pooled
                b = next(b for b in BINS if b[0] <= h < b[1])
                weighted = [(f"w{k}", credible(own, pooled, h, k, rng) if pooled else pooled)
                            for k in WEIGHTS]
                arms = [("pooled", pooled), ("own", own), ("both", both)] + weighted
                if any(f is None for _, f in arms):
                    continue                              # every arm scored on the cases all of them forecast
                for name, f in arms:
                    results[s][b][name].append((y, percentile(f, 0.5), percentile(f, 0.8)))
        print(f"  fold {fold.name} done, {n} of {len(every)}", flush=True)
    return results


def report(dataset_id, metric, results):
    def cells(rows):
        out = []
        for name, rs in rows.items():
            err = [error(y, f) for y, f, _ in rs]                         # 0 or less a miss
            over = sum(beyond(y, f8) for y, _, f8 in rs) / len(rs) if rs else None
            out.append(f"{name} {st.median(err):.2f} ({over:.2f}, n {len(rs)})" if err else f"{name} -")
        return " | ".join(out)

    for s, bins in results.items():
        print(f"\n{dataset_id} {s} {metric}")
        for b, rows in bins.items():
            print(f"  agent's past records {b[0]}-{b[1] if b[1] < 10 ** 9 else '+'}: " + cells(rows))
        every = {}                                       # every test at the step, whatever the agent's past (2026-11-30)
        for rows in bins.values():
            for name, rs in rows.items():
                every.setdefault(name, []).extend(rs)
        print("  over all tests: " + cells(every))


if __name__ == "__main__":
    import contextlib
    from simulation import ran, results
    from simulation.prospecting import Tee
    placebo = "placebo" in sys.argv[4:]
    numbers = [int(a) for a in sys.argv[4:] if a.isdigit()]
    dataset, metric, steps = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    found = executors(dataset, metric, steps, numbers[0] if numbers else 150, numbers[1] if len(numbers) > 1 else None,
                      placebo=placebo)
    name = "executors-weighted-placebo.txt" if placebo else "executors-weighted.txt"
    with open(results(dataset) / name, "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        print(ran())
        report(dataset, metric, found)
