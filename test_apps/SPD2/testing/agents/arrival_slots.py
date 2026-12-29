"""As-if random assignment of agents: projects arriving in the same slot (weekday and a third of the day, which survive
MIMIC-IV's shifted dates) get whoever is on duty. Each project step one agent did alone, its residual against the
model's forecast (simulation.outcomes residuals) less the mean of its step's in its arrival slot (the project's first
record); each agent's effect, the median of these, in each random half of the projects, agents with MIN or more in
each. The rank correlation between halves, beside the same without the slots (testing.agents.effects_hold's), and how
closely the agents' effects within slots follow their effects without.

   py -m testing.agents.arrival_slots <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/arrival-slots.txt"""

import statistics as st
import sys
from datetime import datetime

from simulation import across
from simulation.outcomes import MIN, OUTCOMES, half, load, residuals
from simulation.scoring import shown, spearman


def slot(t):
    d = datetime.fromisoformat(t)
    return d.weekday(), d.hour // 8


def held(rows):
    """{agent: (first half's median, second's)} for agents with MIN or more in each, and the rank correlation."""
    by = {}
    for p, who, e in rows:
        by.setdefault(who, ([], []))[0 if half(p) else 1].append(e)
    both = {a: (st.median(v[0]), st.median(v[1])) for a, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
    rho = spearman([v[0] for v in both.values()], [v[1] for v in both.values()]) if len(both) >= 10 else None
    return both, rho


def run(dataset, say):
    M = load(dataset)
    first = {}
    for r in M["trace"]:
        if r.time and r.project in M["selections"]:
            t = str(r.time)
            if r.project not in first or t < first[r.project]:
                first[r.project] = t
    res = [(p, s, who, e) for p, s, who, e in residuals(M, dataset) if p in first]
    cell = {}
    for p, s, _, e in res:
        cell.setdefault((s, slot(first[p])), []).append(e)
    mean = {k: sum(v) / len(v) for k, v in cell.items()}
    raw, rho_raw = held([(p, who, e) for p, _, who, e in res])
    adj, rho_adj = held([(p, who, e - mean[(s, slot(first[p]))]) for p, s, who, e in res])
    common = [a for a in raw if a in adj]
    follow = spearman([sum(raw[a]) for a in common], [sum(adj[a]) for a in common]) if len(common) >= 10 else None
    say(f"{dataset} {OUTCOMES[dataset]['metric']}: {len(res)} project steps, 21 arrival slots (weekday, third of the "
        f"day); agents with {MIN}+ in each half: rank correlation between halves without slots {shown(rho_raw)} "
        f"({len(raw)}), within slots {shown(rho_adj)} ({len(adj)}); effects within slots against without "
        f"{shown(follow)}")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("arrival-slots.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
