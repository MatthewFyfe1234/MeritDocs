"""Who integrates, apart from the issue (2026-12-05): attribution in Moodle, read within the week and like issues.
Each week a pool of about three integrators shares the integrations, close to evenly by issue, though leaning a little
by component; the testers likewise. So within one week and one kind of issue, which of them took an issue comes
nearer chance than across the whole record, a stand-in for random assignment (not a rota: none shows in the records).

Each project step of the job done by one agent, its work (hours) as a log ratio to the model's forecast of it,
leave-one-out (simulation.agent_view expected; 2026-12-07, before, the record's own work), less the median of its
cell, the ISO week of its first record and the issue's type, priority and components (and, coarser, the week, type
and priority); cells with 2 or more steps and 2 or more agents:

   share         the share of the ratios' variation lying between agents, against the same with the agents shuffled
                 within cells, SHUFFLES times: how often a shuffle reaches it
   persistence   the agents with HALF or more records in each half of the dates, ranked by their median ratio in each
                 half: the rank correlation, against the same shuffled within cells
   spread        the agents' median ratios, as times their cells' median: quartiles across agents

   py -m testing.sources.moodle.integrators       writes data/moodle/prospectingclaude/integrators.txt"""

import math
import random
import statistics as st
from datetime import datetime

import business
from simulation import results
from simulation.agent_view import expected, units
from simulation.progress import Progress
from simulation.scoring import spearman          # ties at the mean of their ranks (2026-12-05; a local one ranked them wrongly)

SHUFFLES, HALF = 200, 20
JOBS = {"IN": "Integrator", "TS": "Tester"}


def scores(recs):
    """recs: [(time, agent, residual)] -> (share between agents, persistence or None, agents' medians)."""
    by = {}
    for _, a, y in recs:
        by.setdefault(a, []).append(y)
    grand = st.mean(y for _, _, y in recs)
    total = sum((y - grand) ** 2 for _, _, y in recs)
    between = sum(len(v) * (st.mean(v) - grand) ** 2 for v in by.values())
    cut = sorted(t for t, _, _ in recs)[len(recs) // 2]
    halves = {}
    for t, a, y in recs:
        halves.setdefault(a, ([], []))[0 if t < cut else 1].append(y)
    kept = {a: (st.median(f), st.median(s)) for a, (f, s) in halves.items() if len(f) >= HALF and len(s) >= HALF}
    persist = spearman([v[0] for v in kept.values()], [v[1] for v in kept.values()]) if len(kept) >= 5 else None
    return between / total if total else 0.0, persist, [st.median(v) for v in by.values() if len(v) >= HALF]


def persisting(recs):
    """How many agents the persistence rests on: those with HALF or more records in each half (2026-12-05)."""
    cut = sorted(t for t, _, _ in recs)[len(recs) // 2]
    halves = {}
    for t, a, _ in recs:
        halves.setdefault(a, [0, 0])[0 if t < cut else 1] += 1
    return sum(1 for f, s in halves.values() if f >= HALF and s >= HALF)


def reached(persist, placebo):
    """The shuffles whose persistence reaches the agents' own, of those giving one: a p-value for persistence."""
    return f"{sum(p >= persist for p in placebo)} of {len(placebo)} shuffles as high"


def main():
    M = business.load_model("moodle")
    S, G = M["selections"], M["G"]
    issue = lambda i: next(x.values for x in S[i].instances.values() if x.node == "issue")
    comps = lambda i: tuple(sorted(str(x.values.get("component")) for x in S[i].instances.values()
                                   if x.node == "component"))
    lines = []
    say = lambda s: (print(s, flush=True), lines.append(s))
    rng = random.Random(0)
    say("Moodle work within the week and like issues: share of variation between agents (shuffles reaching it); "
        "persistence across halves (shuffled); the agents' medians as times their cells', quartiles")
    done = [u for u in units(M, "work") if u[3] and G.steps[u[1]].job in JOBS]
    exp = expected(M, "work", [(p, s) for p, s, *_ in done], "moodle integration and testing, the model's forecast")
    for job, name in JOBS.items():
        recs = [(p, s, a, t, y) for p, s, a, t, y in done if G.steps[s].job == job and (p, s) in exp]
        for grain in ("week, type, priority, components", "week, type, priority"):
            cell = {}
            for p, s, a, t, y in recs:
                v = issue(p)
                k = (datetime.fromisoformat(t[:19]).strftime("%G-%V"), v.get("type"), v.get("priority"))
                if grain.endswith("components"):
                    k += (comps(p),)
                cell.setdefault(k, []).append((t, a, math.log(y / exp[(p, s)])))
            cell = {k: v for k, v in cell.items() if len(v) >= 2 and len({a for _, a, _ in v}) >= 2}
            resid = []
            for k, v in cell.items():
                m = st.median(y for _, _, y in v)
                resid.append([(t, a, y - m) for t, a, y in v])
            flat = [x for v in resid for x in v]
            if len(flat) < 100:
                say(f"  {name}, by {grain}: {len(flat)} records in usable cells, too few")
                continue
            share, persist, meds = scores(flat)
            reach, placebo = 0, []
            bar = Progress(f"{name} by {grain}, shuffles", SHUFFLES)
            for _ in range(SHUFFLES):
                bar.step()
                shuffled = []
                for v in resid:
                    agents = [a for _, a, _ in v]
                    rng.shuffle(agents)
                    shuffled += [(t, b, y) for (t, _, y), b in zip(v, agents)]
                s, p, _ = scores(shuffled)
                reach += s >= share
                if p is not None:
                    placebo.append(p)
            qs = st.quantiles(meds, n=4) if len(meds) >= 4 else None
            say(f"  {name}, by {grain}: {len(flat)} records in {len(resid)} cells, {len({a for _, a, _ in flat})} agents; "
                f"share between agents {share:.3f} (shuffles reaching it {reach} of {SHUFFLES}); persistence "
                + (f"{persist:+.2f} on {persisting(flat)} agents" + (f" (shuffled {st.mean(placebo):+.2f}; "
                                                                    f"{reached(persist, placebo)})" if placebo else "")
                   if persist is not None else "too few agents")
                + (f"; agents' medians {math.exp(qs[0]):.2f}-{math.exp(qs[2]):.2f} times their cells'" if qs else ""))
    (results("moodle") / "integrators.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
