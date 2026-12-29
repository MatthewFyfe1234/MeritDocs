"""How a step's metric scales with the number of agents on it.

For each project and step with records naming agents: the team, its distinct agents; the effort, the step's metric
summed over its records; and, where each record is timed with its own duration, the elapsed time from the first
record's start to the last's end. How the agents worked is read from the records where they allow it:

   together   two agents' records overlap in time (a crew, or a team assigned in parallel)
   handover   each agent's records follow the last's (the work passed on)
   joint      one record names several agents
   by design  the source's work is passed on by design (a task locked by one volunteer at a time, a loan item worked
              by one member of staff at a time), its records not timed apart

Per step and kind: the median effort and elapsed time by team size (1, 2, 3, 4 or more), and the effort per agent;
within thirds of a size descriptor where one is given, so a bigger job taking more people does not pass for people
making the job bigger. An association: work that runs long collects people as well as needing them.

Where the team is set before the work starts (DSLIB IT, the schedule assigning employees to each activity), the
team as information known in advance: each step's effort forecast, leave-one-out, as the median effort per agent at
the step times the team, against the plain median effort at the step. Both comparators: a contract binds one agent,
so the model has no team to forecast from.

   testing.agents.teams.main(dataset, metric, unit, elapsed=None, kind=None, size=None, planned=False)"""

import statistics as st
from collections import defaultdict
from datetime import datetime, timedelta

import business

BANDS = ("1", "2", "3", "4+")


def band(n):
    return BANDS[min(n, 4) - 1]


def steps_of(M, metric, unit):
    """{(project, step): {agents, effort, intervals [(agent, start, end)], joint}}"""
    out = defaultdict(lambda: {"agents": set(), "effort": 0.0, "intervals": [], "joint": False})
    for r in M["trace"]:
        if r.metric != metric or not isinstance(r.value, (int, float)):
            continue
        k = out[(r.project, r.step)]
        k["effort"] += r.value
        if r.agents:
            k["agents"] |= set(r.agents)
            k["joint"] |= len(r.agents) > 1
            if r.time and unit:
                a = datetime.fromisoformat(str(r.time)[:19])
                k["intervals"].append((min(r.agents), a, a + timedelta(**{unit: r.value})))
    return {key: v for key, v in out.items() if v["agents"]}


def how(v, design):
    if len(v["agents"]) == 1:
        return "alone"
    if design:
        return design
    if v["joint"]:
        return "joint"
    iv = sorted(v["intervals"], key=lambda x: x[1])
    for x in range(len(iv)):
        for y in range(x + 1, len(iv)):
            if iv[y][1] >= iv[x][2]:
                break
            if iv[y][0] != iv[x][0]:
                return "together"
    return "handover"


def sized(M, size):
    """{project: third of the size descriptor (node, name)}, or {} with none given."""
    if not size:
        return {}
    node, name = size
    v = {i: sum(x.values.get(name) or 0 for x in sel.instances.values() if x.node == node)
         for i, sel in M["selections"].items()}
    cut = sorted(v.values())
    lo, hi = cut[len(cut) // 3], cut[2 * len(cut) // 3]
    return {i: "small" if x < lo else "middle" if x < hi else "large" for i, x in v.items()}


def main(dataset_id, metric, unit, elapsed=None, design=None, size=None, planned=False, least=10):
    """Prints the scaling by step, kind and team size; elapsed: a second metric holding the step's elapsed time
       where records are not timed apart; design: the kind every multi-agent step is, where the source fixes it."""
    M = business.load_model(dataset_id)
    S = steps_of(M, metric, unit)
    gone = {}
    if elapsed:
        for r in M["trace"]:
            if r.metric == elapsed and isinstance(r.value, (int, float)):
                gone[(r.project, r.step)] = gone.get((r.project, r.step), 0) + r.value
    else:
        for k, v in S.items():
            if v["intervals"]:
                gone[k] = (max(b for *_, b in v["intervals"]) - min(a for _, a, _ in v["intervals"])).total_seconds() \
                          / timedelta(**{unit: 1}).total_seconds()
    third = sized(M, size)
    kinds = {k: how(v, design) for k, v in S.items()}
    print(f"{dataset_id} {metric}: {len(S)} steps of a project with agents; by kind "
          f"{dict(sorted(defaultdict(int, {c: sum(1 for x in kinds.values() if x == c) for c in set(kinds.values())}).items()))}")
    med = lambda xs: f"{st.median(xs):.2f}" if xs else "-"
    for s in sorted({s for _, s in S}):
        rows = [(k, v) for k, v in S.items() if k[1] == s]
        multi = [k for k, _ in rows if kinds[k] != "alone"]
        if len(multi) < least:
            continue
        print(f"\n  {s}: {len(rows)}, with 2+ agents {len(multi)}")
        for group in (sorted(set(third.values())) if third else [None]):
            label = f" ({group} {size[1]})" if group else ""
            for kind in sorted({kinds[k] for k in multi}):
                cells = []
                for b in BANDS:
                    ks = [k for k, v in rows if band(len(v["agents"])) == b and (b == "1" or kinds[k] == kind)
                          and (group is None or third.get(k[0]) == group)]
                    if len(ks) < 5:
                        cells.append(f"{b}: -")
                        continue
                    eff = [S[k]["effort"] for k in ks]
                    per = [S[k]["effort"] / len(S[k]["agents"]) for k in ks]
                    el = [gone[k] for k in ks if k in gone]
                    cells.append(f"{b}: n {len(ks)} effort {med(eff)} per agent {med(per)} elapsed {med(el)}")
                print(f"    {kind}{label}: " + " | ".join(cells))
    if planned:
        print("\nThe team as known in advance: each step's effort, leave-one-out, as the median effort per agent at the "
              "step times the team, against the plain median effort at the step (typical error)")
        for s in sorted({s for _, s in S}):
            rows = [(k, v) for k, v in S.items() if k[1] == s]
            if len(rows) < 5:
                continue
            plain, team = [], []
            for k, v in rows:
                others = [w for j, w in rows if j != k]
                p = st.median(w["effort"] for w in others)
                t = st.median(w["effort"] / len(w["agents"]) for w in others) * len(v["agents"])
                if p > 0 and t > 0:
                    plain.append(abs(v["effort"] - p) / p)
                    team.append(abs(v["effort"] - t) / t)
            if plain:
                print(f"  {s} (n {len(plain)}, teams {sorted(len(v['agents']) for _, v in rows)}): "
                      f"plain {100 * st.median(plain):.0f}%, by team {100 * st.median(team):.0f}%")
