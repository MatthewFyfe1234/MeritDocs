"""The contract's forecast, checked against what the agent who takes it then does. No source records who may take a
   job, so the floor is zero: every agent eligible, the contract forecast from everyone's records, as the model offers
   it. The dates split in half by each project's first record; each second-half project's job with every step's
   value recorded and an agent named on any of its steps, its contract forecast (business.offer, the job's forecast
   read at r 0.5 and r 0.8) from the first half's records dated before the cut, scored on the job's total as
   recorded: the typical error at r 0.5 and the share over r 0.8 (nominal 0.20), over all jobs and job by job. The
   forecast is everyone's, so who held the job does not enter it.

   py -m simulation.contracts <dataset>|all     writes the dataset's section of data/prospectingclaude/contracts.txt"""

import statistics as st
import sys

import business
from business.analysis.forecasting import recorded_value
from business.structure.derivation import derive
from simulation import across
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error

CAP = 300
DATASETS = {"sf-buildings": "days", "scales": "duration", "levy": "hours", "moodle": "turnaround", "msha": "days"}


def run(dataset, metric, say):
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
    bar = Progress(f"{dataset} {metric}", len(tested))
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


def main(which):
    for dataset, metric in DATASETS.items():
        if which in ("all", dataset):
            with across("contracts.txt", dataset, list(DATASETS)):
                run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
