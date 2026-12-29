"""Floors on experience, two checks, where an agent's experience at each step can be counted: HOT's volunteers, from
their first Tasking Manager task (their fetched histories), and the machine shop's workers, from their earlier reports
at the step within the export (so from the export's first day, mid-career). The floors are thresholds we set (FLOORS),
not ones the sources record. The dates split in half by each project's first record; the first half is the past.

   contract   each second-half job held by an agent at or above the floor, its contract forecast (business.offer,
              read at r 0.5 and r 0.8) with the floor set in the model, on executions, HOT's histories credited by
              hand, so Elig(j) and the contract in its context are the model's (floored), against everyone's
              (pooled): does forecasting in the eligible agents' context fit what they then do?
   known      each second-half step done by one agent, scored for those at or above the floor (admitted) and below it
              (excluded) against two forecasts of the step: everyone's past records (pooled), and the model's forecast
              in the agent's context, its own records mixed with everyone's at h / (h + K) (agent): does the floor's
              advantage remain once the forecast knows the agent?

   (2026-12-07: the floor, the agent's mix and the machine shop's experience now the model's, before kept here.)

   Typical error at r 0.5 and the share over r 0.8 (nominal 0.20).

   py -m testing.agents.floors_known hot|levy      writes data/<dataset>/prospectingclaude/floors-known.txt"""

import bisect
import statistics as st
import sys

import business
from business.analysis.exposure import amount
from business.analysis.forecasting import distribution, recorded_value
from business.implementation.contexts import agent_samples
from business.structure.derivation import derive
from simulation import results
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error, q

K, SAMPLES, CAP = 20, 2000, 300
FLOORS = {"hot": (10, 50), "levy": (20, 100)}
METRIC = {"hot": "work", "levy": "hours"}


def hot_exposure(M):
    """exposure(agent, step, time): tasks of the kind done before, from the volunteer's history."""
    from importers.common import numbered
    from importers.import_hot import read_tasks
    from testing.agents.hot_exposure import histories
    tasks = read_tasks()
    who = numbered((u for t in tasks.values() for s in t["steps"].values() for u in s["work"]), "v")
    name = {v: k for k, v in who.items()}
    hist = histories()

    def exposure(a, s, t):
        h = hist.get(name.get(a))
        return None if h is None else bisect.bisect_left(h["mapped" if s == "map" else "validated"], t)
    return exposure


def within_exposure(M):
    """exposure(agent, step, time): the agent's executions of the step before the time, the model's count
       (business.analysis.exposure.amount over the records begun before it; 2026-12-07, before, counted here)."""
    timed = sorted((str(r.time), k) for k, r in enumerate(M["trace"]) if r.time)
    keys = [t for t, _ in timed]

    def exposure(a, s, t):
        before = [M["trace"][k] for _, k in timed[:bisect.bisect_left(keys, str(t))]]
        return amount(before, a, s, None, M["selections"], M["mu"])
    return exposure


def run(dataset):
    M = business.load_model(dataset)
    S, mu, T, G = M["selections"], M["mu"], M["T"], M["G"]
    metric = METRIC[dataset]
    exposure = hot_exposure(M) if dataset == "hot" else within_exposure(M)
    own = records_by_project(M["trace"])
    # each project's start and each step's end, as the importer dates its records (preparation.step_times)
    import preparation
    times = preparation.step_times(M)
    began = {}
    for (p, _), (a, _) in times.items():
        began[p] = min(began.get(p, a.isoformat()), a.isoformat())
    cut = sorted(began.values())[len(began) // 2]
    # the past: first-half projects' records whose steps had ended by the cut, a value known only then, so no record
    # known after it forecasts a later step
    ended_by = lambda r: (r.project, r.step) in times and times[(r.project, r.step)][1].isoformat() < cut
    past = [r for r in M["trace"] if began.get(r.project, "") < cut and ended_by(r)]
    later = sorted(i for i, t in began.items() if t >= cut and i in S)
    if len(later) > CAP:
        later = [later[k * len(later) // CAP] for k in range(CAP)]
    lines = [f"{dataset} {metric}, floors on experience ({'from the first task' if dataset == 'hot' else 'from the export'}"
             f"'s first day); typical error (share over r 0.8, nominal 0.20)"]
    # the floor as the model sets one (2026-12-07; before, the trace thinned here to the agents above it): on
    # executions, on every node that brings a step, with HOT's histories beyond the trace credited by hand, n-tilde,
    # as at the cut; Elig(j) and the contract in its context are then the model's
    in_past = {}
    for r in past:
        for a in (r.agents or ()):
            in_past.setdefault((a, r.step), set()).add(r.project)
    credited = {}
    if dataset == "hot":
        cut_time = min((r.time for r in M["trace"] if r.time and began.get(r.project, "") >= cut), default=None)
        for (a, s), ps in in_past.items():
            beyond_trace = (exposure(a, s, cut_time) or 0) - len(ps) if cut_time else 0
            if beyond_trace > 0:
                credited.setdefault(a, {})[s] = beyond_trace
    for floor in FLOORS[dataset]:
        floored = {**M, "trace": past, "credited": credited,
                   "floors": {x: ("executions", floor) for x, ss in mu.steps.items() if ss}}
        bar = Progress(f"{dataset} floor {floor}", len(later))
        contract = {"pooled": [], "floored": []}
        known = {(who, kind): [] for who in ("admitted", "excluded") for kind in ("pooled", "agent")}
        memo_p, memo_f = {}, {}
        for i in later:
            bar.step()
            steps = derive(S[i], mu, G).steps
            offers = {(kind, r): business.offer(model_, S, i, r, memo=mm)
                      for kind, model_, mm in (("pooled", {**M, "trace": past, "floors": {}}, memo_p),
                                               ("floored", floored, memo_f))
                      for r in (0.5, 0.8)}
            for j in {G.steps[s].job for s in steps}:
                js = [s for s in steps if G.steps[s].job == j]
                values = [recorded_value(own[i], s, i, metric) for s in js]
                holders = [r for r in own[i] if r.step in js and r.metric == metric and r.agents and len(r.agents) == 1]
                if any(v is None for v in values) or not holders:
                    continue
                first = min(holders, key=lambda r: r.time)
                a = next(iter(first.agents))
                e = exposure(a, first.step, first.time)
                if e is None or e < floor:
                    continue
                for kind in ("pooled", "floored"):
                    c = [offers[(kind, r)].contracts.get(j) for r in (0.5, 0.8)]
                    if all(x is not None and metric in x.forecasts for x in c) and c[0].forecasts[metric] > 0:
                        contract[kind].append((sum(values), c[0].forecasts[metric], c[1].forecasts[metric]))
            for s in steps:
                rs = [r for r in own[i] if r.step == s and r.metric == metric and r.agents and len(r.agents) == 1]
                y = recorded_value(own[i], s, i, metric)
                if not rs or y is None or y <= 0:
                    continue
                a = next(iter(rs[0].agents))
                e = exposure(a, s, rs[0].time)
                if e is None:
                    continue
                pooled = distribution(s, metric, i, past, S, mu, T, uses=M["uses"].get(metric), samples=SAMPLES,
                                      memo=memo_p)
                if pooled is None:
                    continue
                # the agent's own records mixed with everyone's at h / (h + K), the model's (2026-12-07; before,
                # mixed here by hand)
                agent = agent_samples(s, metric, a, pooled, i, past, S, mu, T, None, memo_p, K,
                                      uses=M["uses"].get(metric), samples=SAMPLES)
                who = "admitted" if e >= floor else "excluded"
                for kind, f in (("pooled", pooled), ("agent", agent)):
                    known[(who, kind)].append((y, q(f, 0.5), q(f, 0.8)))
        score = lambda rs: (f"{st.median(error(y, f) for y, f, _ in rs):.0%} "
                            f"({st.mean(beyond(y, f8) for y, _, f8 in rs):.2f}, n {len(rs)})") if rs else "-"
        lines.append(f"  floor {floor}: contract for holders at or above it: pooled {score(contract['pooled'])} | "
                     f"floored {score(contract['floored'])}")
        lines.append(f"    steps, admitted: pooled {score(known[('admitted', 'pooled')])} | agent "
                     f"{score(known[('admitted', 'agent')])}; excluded: pooled {score(known[('excluded', 'pooled')])} "
                     f"| agent {score(known[('excluded', 'agent')])}")
    text = "\n".join(lines)
    print(text)
    (results(dataset) / "floors-known.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    run(sys.argv[1])
