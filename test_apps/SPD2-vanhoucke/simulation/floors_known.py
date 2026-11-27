"""Floors on experience, two checks, where an agent's experience at each step can be counted: HOT's volunteers, from
their first Tasking Manager task (their fetched histories), and the machine shop's workers, from their earlier reports
at the step within the export (so from the export's first day, mid-career). The floors are thresholds we set (FLOORS),
not ones the sources record. The dates split in half by each project's first record; the first half is the past.

   contract   each second-half job held by an agent at or above the floor, its contract forecast (business.offer,
              read at r 0.5 and r 0.8) from the past records of agents at or above the floor at the time (floored),
              against everyone's (pooled): does forecasting from the eligible agents' records fit what they then do?
   known      each second-half step done by one agent, scored for those at or above the floor (admitted) and below it
              (excluded) against two forecasts of the step: everyone's past records (pooled), and those mixed with the
              agent's own, their share h / (h + K) for h past records of the agent at the step (agent): does the
              floor's advantage remain once the forecast knows the agent?

   Typical error at r 0.5 and the share over r 0.8 (nominal 0.20).

   py -m simulation.floors_known hot|levy      writes data/<dataset>/prospectingclaude/floors-known.txt"""

import bisect
import random
import statistics as st
import sys

import business
from business.analysis.forecasting import distribution, recorded_value
from business.structure.derivation import derive
from simulation import results
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error

K, SAMPLES, CAP = 20, 2000, 300
FLOORS = {"hot": (10, 50), "levy": (20, 100)}
METRIC = {"hot": "work", "levy": "hours"}


def hot_exposure(M):
    """exposure(agent, step, time): tasks of the kind done before, from the volunteer's history."""
    from importers.common import numbered
    from importers.import_hot import read_tasks
    from simulation.hot_exposure import histories
    tasks = read_tasks()
    who = numbered((u for t in tasks.values() for s in t["steps"].values() for u in s["work"]), "v")
    name = {v: k for k, v in who.items()}
    hist = histories()

    def exposure(a, s, t):
        h = hist.get(name.get(a))
        return None if h is None else bisect.bisect_left(h["mapped" if s == "map" else "validated"], t)
    return exposure


def within_exposure(M):
    """exposure(agent, step, time): the agent's earlier records at the step in the trace."""
    seen = {}
    for r in M["trace"]:
        if r.agents and r.time:
            for a in r.agents:
                seen.setdefault((a, r.step), set()).add((r.project, r.time))
    times = {k: sorted(t for _, t in v) for k, v in seen.items()}
    return lambda a, s, t: bisect.bisect_left(times.get((a, s), []), t)


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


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
    rng = random.Random(0)
    lines = [f"{dataset} {metric}, floors on experience ({'from the first task' if dataset == 'hot' else 'from the export'}"
             f"'s first day); typical error (share over r 0.8, nominal 0.20)"]
    by_agent = {}
    for r in past:
        if r.metric == metric and r.agents and len(r.agents) == 1:
            by_agent.setdefault((next(iter(r.agents)), r.step), []).append(r)
    for floor in FLOORS[dataset]:
        eligible = lambda r: r.agents and len(r.agents) == 1 and (exposure(next(iter(r.agents)), r.step, r.time) or 0) >= floor
        floored_past = [r for r in past if r.metric != metric or eligible(r)]
        bar = Progress(f"{dataset} floor {floor}", len(later))
        contract = {"pooled": [], "floored": []}
        known = {(who, kind): [] for who in ("admitted", "excluded") for kind in ("pooled", "agent")}
        memo_p, memo_f = {}, {}
        for i in later:
            bar.step()
            steps = derive(S[i], mu, G).steps
            offers = {(kind, r): business.offer({**M, "trace": tr}, S, i, r, memo=mm)
                      for kind, tr, mm in (("pooled", past, memo_p), ("floored", floored_past, memo_f))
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
                mine = by_agent.get((a, s), [])
                alone = distribution(s, metric, i, mine, S, mu, T, uses=M["uses"].get(metric), samples=SAMPLES) \
                    if mine else None
                h = len({r.project for r in mine})
                agent = pooled if alone is None else [rng.choice(alone) if rng.random() < h / (h + K)
                                                      else rng.choice(pooled) for _ in range(SAMPLES)]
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
