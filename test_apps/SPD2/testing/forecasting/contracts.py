"""The contract's forecast, checked against what the agent who takes it then does. No source records who may take a
   job, so the floor is zero: every agent eligible, the contract forecast from everyone's records, as the model offers
   it. The dates split in half by each project's first record; each second-half project's job with every step's
   value recorded and an agent named on any of its steps, its contract forecast (business.offer, the job's forecast
   read at r 0.5 and r 0.8) from the first half's records dated before the cut, scored on the job's total as
   recorded: the typical error at r 0.5 and the share over r 0.8 (nominal 0.20), over all jobs and job by job. The
   forecast is everyone's, so who held the job does not enter it.

   With eligible (2026-12-05): each job's contract as the model offers it with the agents in Elig(j) as context,
   scored beside everyone's on the same jobs, with the jobs where the eligible agents' forecast is the closer.

   With floor=<n>: a floor on exposure set in the model, n or more executions of each of the job's steps in the
   first half, since no source sets one (2026-12-07; before, the floor counted and the trace thinned here, not by
   the model); the job's holder may then be outside the eligible agents.

   With bounded (2026-12-08): the steps running at the cut added to the past at least as long as they had run
   (simulation.running_bound), so the long steps missing from a cut's past are not missing: whether the contracts'
   overrun is the window.

   py -m testing.forecasting.contracts <dataset>|all     writes the dataset's section of data/prospectingclaude/contracts.txt
   py -m testing.forecasting.contracts <dataset>|all bounded     ... of data/prospectingclaude/contracts-bounded.txt
   py -m testing.forecasting.contracts <dataset>|all eligible [floor=<n>]     ... of data/prospectingclaude/
                                                                       contracts-eligible[-floor<n>].txt"""

import statistics as st
import sys

import business
from business.analysis.forecasting import recorded_value
from business.structure.derivation import derive
from simulation import across
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error

CAP = 300
DATASETS = {"sf-buildings": "days", "scales": "duration", "levy": "hours", "moodle": "turnaround", "msha": "days",
            "cincinnati-fleet": "days", "llm-training": "minutes"}                    # the last two 2026-12-23
# the verified sources, for the eligible agents' check (2026-12-05); DSLIB construction records no agents
ELIGIBLE = {"dslib-it": "duration", "dslib-construction": "cost", "levy": "hours", "moodle": "turnaround",
            "etp": "turnaround",                        # work is recorded at the draft alone, not a whole job
            # every other source with agents (2026-12-05)
            "sf-buildings": "days", "scales": "duration", "msha": "days", "bpic2012": "turnaround", "hot": "work",
            "wahis": "days", "lade": "minutes", "taipei": "days",   # not MIMIC: its dates are shifted by patient
            "cincinnati-fleet": "days", "llm-training": "minutes"}  # 2026-12-23


def eligible_run(dataset, metric, say, floor=0):
    """The contract check with each job's forecast also read over the eligible agents' pooled records (see the
       module's docstring): the same second-half projects and jobs, scored both ways."""
    M = business.load_model(dataset)
    S, G = M["selections"], M["G"]
    own = records_by_project(M["trace"])
    import preparation
    times = preparation.step_times(M)
    began = {}
    for (p, _), (a, _) in times.items():
        began[p] = min(began.get(p, a.isoformat()), a.isoformat())
    cut = sorted(began.values())[len(began) // 2]
    ended_by = lambda r: (r.project, r.step) in times and times[(r.project, r.step)][1].isoformat() < cut
    past = [r for r in M["trace"] if began.get(r.project, "") < cut and ended_by(r)]
    tested = sorted(i for i, t in began.items() if t >= cut and i in S)
    if len(tested) > CAP:
        tested = [tested[k * len(tested) // CAP] for k in range(CAP)]
    bar = Progress(f"{dataset} {metric}, eligible agents{f', floor {floor}' if floor else ''}", len(tested))
    rows, skipped = {}, 0                                # job: [(actual, everyone's r 0.5, r 0.8, eligible's r 0.5, r 0.8)]
    # the floor as the model sets one (2026-12-07; before, counted here and the trace thinned to the eligible
    # agents): on executions, on every node that brings a step, so Elig(j) is the model's and the contract is
    # forecast in its context by the model itself, drawing on everyone's where their records are few
    floored = {**M, "floors": {x: ("executions", floor) for x, ss in M["mu"].steps.items() if ss}} if floor else M
    memo = {}                                            # shared: the floor moves who is eligible, not the past
    for i in tested:
        bar.step()
        steps = derive(S[i], M["mu"], G).steps
        no_floor = {**M, "floors": {}}                   # every qualified agent eligible: everyone's records
        everyone = {r: business.offer({**no_floor, "trace": past}, S, i, r, memo=memo) for r in (0.5, 0.8)}
        theirs = {r: business.offer({**floored, "trace": past}, S, i, r, memo=memo) for r in (0.5, 0.8)}
        for j in {G.steps[s].job for s in steps}:
            js = [s for s in steps if G.steps[s].job == j]
            values = [recorded_value(own[i], s, i, metric) for s in js]
            if any(v is None for v in values) or not any(r.agents for r in own[i] if r.step in js):
                continue
            f = [o[r].contracts.get(j) for o in (everyone, theirs) for r in (0.5, 0.8)]
            if all(c is not None and metric in c.forecasts for c in f):
                rows.setdefault(j, []).append((sum(values), *(c.forecasts[metric] for c in f)))
            else:
                skipped += 1
    every = [r for rs in rows.values() for r in rs]
    if not every:
        say(f"{dataset} {metric}: no job forecast both ways ({skipped} jobs one way only)")
        return
    score = lambda rs, k: (st.median(error(x[0], x[k]) for x in rs), st.mean(beyond(x[0], x[k + 1]) for x in rs))
    closer = lambda rs: sum(abs(x[0] - x[3]) < abs(x[0] - x[1]) for x in rs)
    further = lambda rs: sum(abs(x[0] - x[3]) > abs(x[0] - x[1]) for x in rs)
    (e1, o1), (e2, o2) = score(every, 1), score(every, 3)
    say(f"{dataset} {metric}: {len(tested)} second-half projects, each job's contract forecast from the first half's "
        f"records, everyone's against the eligible agents' pooled; all jobs (n {len(every)}, {skipped} forecast one "
        f"way only, left out): everyone's {e1:.0%} (over at r 0.8 {o1:.2f}) | eligible agents' {e2:.0%} ({o2:.2f}); "
        f"eligible closer {closer(every)}, further {further(every)}")
    say("  by job: " + " | ".join(f"{G.jobs[j].name} {score(rs, 1)[0]:.0%} / {score(rs, 3)[0]:.0%} (n {len(rs)})"
                                  for j, rs in sorted(rows.items()) if len(rs) >= 10))


def run(dataset, metric, say, bounded=False):
    M = business.load_model(dataset)
    S, G = M["selections"], M["G"]
    own = records_by_project(M["trace"])
    # each project's start and each step's end, as the importer dates its records (preparation.step_times)
    import preparation
    times = preparation.step_times(M)
    began = {}
    for (p, _), (a, _) in times.items():
        began[p] = min(began.get(p, a.isoformat()), a.isoformat())
    cut = sorted(began.values())[len(began) // 2]
    # the past: first-half projects' records whose steps had ended by the cut, a value known only then, so no record
    # known after it forecasts a later job
    ended_by = lambda r: (r.project, r.step) in times and times[(r.project, r.step)][1].isoformat() < cut
    past = [r for r in M["trace"] if began.get(r.project, "") < cut and ended_by(r)]
    tested = sorted(i for i, t in began.items() if t >= cut and i in S)
    if len(tested) > CAP:
        tested = [tested[k * len(tested) // CAP] for k in range(CAP)]
    if bounded:                                          # the steps running at the cut, at least as long as they
        import random                                    # had run (simulation.running_bound, 2026-12-08)
        from datetime import datetime
        from simulation.running_bound import Running
        added = Running(M).added(past, datetime.fromisoformat(cut), set(tested), random.Random(0))
        say(f"{dataset} {metric}: {len(added)} steps running at the cut added at least as long as they had run")
        past = past + added
    bar = Progress(f"{dataset} {metric}{', bounded' if bounded else ''}", len(tested))
    rows = {}                                            # job: [(actual, r 0.5, r 0.8)]
    memo = {}
    for i in tested:
        bar.step()
        steps = derive(S[i], M["mu"], G).steps
        offers = {r: business.offer({**M, "trace": past}, S, i, r, memo=memo) for r in (0.5, 0.8)}
        for j in {G.steps[s].job for s in steps}:
            js = [s for s in steps if G.steps[s].job == j]
            values = [recorded_value(own[i], s, i, metric) for s in js]
            if any(v is None for v in values) or not any(r.agents for r in own[i] if r.step in js):
                continue
            f = [offers[r].contracts.get(j) for r in (0.5, 0.8)]
            if all(c is not None and metric in c.forecasts for c in f):       # 0 or less kept, a miss
                rows.setdefault(j, []).append((sum(values), f[0].forecasts[metric], f[1].forecasts[metric]))
    score = lambda rs: (st.median(error(y, f) for y, f, _ in rs), st.mean(beyond(y, f8) for y, _, f8 in rs))
    every = [r for rs in rows.values() for r in rs]
    if not every:
        say(f"{dataset} {metric}: no job forecast")
        return
    e, o = score(every)
    say(f"{dataset} {metric}: {len(tested)} second-half projects, each job's contract forecast from everyone's "
        f"first-half records against what its holder did: all jobs (n {len(every)}) {e:.0%} (over at r 0.8 {o:.2f})")
    say("  by job: " + " | ".join(f"{G.jobs[j].name} {score(rs)[0]:.0%} ({score(rs)[1]:.2f}, n {len(rs)})"
                                  for j, rs in sorted(rows.items()) if len(rs) >= 10))


def main(which, mode=None, *rest):
    if mode == "eligible":
        floor = next((int(a.split("=")[1]) for a in rest if a.startswith("floor=")), 0)
        name = f"contracts-eligible{f'-floor{floor}' if floor else ''}.txt"
        for dataset, metric in ELIGIBLE.items():
            if which in ("all", dataset):
                with across(name, dataset, list(ELIGIBLE)):
                    eligible_run(dataset, metric, lambda s="": print(s, flush=True), floor)
        return
    bounded = mode == "bounded"
    for dataset, metric in DATASETS.items():
        if which in ("all", dataset):
            with across("contracts-bounded.txt" if bounded else "contracts.txt", dataset, list(DATASETS)):
                run(dataset, metric, lambda s="": print(s, flush=True), bounded)


if __name__ == "__main__":
    main(*sys.argv[1:])
