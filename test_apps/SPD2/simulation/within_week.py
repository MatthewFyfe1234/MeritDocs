"""Attribution within the week and like cases, in every source with real dates and named agents (2026-12-05; the
general form of simulation.moodle.integrators). Where a pool of agents shares a job's work week by week, which of them
took a case within one week and one kind of case comes nearer chance than across the whole record: a stand-in for
random assignment, not a substitute for it (agents may still lean towards some cases).

For each job, each of its project steps done by one agent, its log ratio to the model's forecast of it, leave-one-out
(simulation.agent_view expected; 2026-12-07, before, the record's own value), less the median of its cell, the ISO
week of its first record and the case's categorical descriptors, of those the metric uses (simulation.evaluation
.like); cells with 2 or more steps and 2 or more agents:

   share         the share of the ratios' variation lying between agents, against the same with the agents shuffled
                 within cells, SHUFFLES times: how often a shuffle reaches it
   persistence   the agents with HALF or more records in each half of the dates, ranked by their median ratio in each
                 half: the rank correlation, against the same shuffled within cells
   spread        the agents' median ratios, as times their cells' median: quartiles across agents

   py -m simulation.within_week <dataset>|all     writes the dataset's section of data/prospectingclaude/within-week.txt"""

import math
import random
import statistics as st
import sys
from datetime import datetime

import business
from simulation import across, evaluation
from simulation.agent_view import expected, units
from simulation.moodle.integrators import HALF, SHUFFLES, persisting, reached, scores
from simulation.progress import Progress

# the sources with real dates and agents across projects (MIMIC's dates are shifted by patient; DSLIB IT's agents are
# within one project; DSLIB construction names none)
RUNS = {"levy": "hours", "moodle": "work", "etp": "turnaround", "hot": "work", "lade": "minutes", "msha": "hours",
        "sf-buildings": "days", "bpic2012": "work", "scales": "duration", "wahis": "days"}


def run(dataset, metric, say):
    M = business.load_model(dataset)
    G = M["G"]
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    key = {i: evaluation.like(sel, kinds, evaluation.case_mix(M, metric)) for i, sel in M["selections"].items()}
    dated = []
    for p, s, a, t, v in units(M, metric):
        try:
            dated.append((p, s, a, t, datetime.fromisoformat(t[:19]).strftime("%G-%V"), v))
        except ValueError:
            continue
    exp = expected(M, metric, [(p, s) for p, s, *_ in dated], f"{dataset} expected")
    rng = random.Random(0)
    say(f"{dataset} {metric}, within the week and like cases, against the model's forecast: share of variation "
        f"between agents "
        f"(shuffles reaching it); persistence across halves (shuffled); the agents' medians as times their cells', "
        f"quartiles")
    for job, info in sorted(G.jobs.items()):
        cell = {}
        for p, s, a, t, week, v in dated:
            if G.steps[s].job == job and (p, s) in exp:
                cell.setdefault((week, key[p]), []).append((t, a, math.log(v / exp[(p, s)])))
        resid = []
        for v in cell.values():
            if len(v) >= 2 and len({a for _, a, _ in v}) >= 2:
                m = st.median(y for _, _, y in v)
                resid.append([(t, a, y - m) for t, a, y in v])
        flat = [x for v in resid for x in v]
        if len(flat) < 100:
            say(f"  {info.name}: {len(flat)} steps in usable cells, too few")
            continue
        share, persist, meds = scores(flat)
        reach, placebo = 0, []
        bar = Progress(f"{dataset} {info.name}, shuffles", SHUFFLES)
        for _ in range(SHUFFLES):
            bar.step()
            shuffled = []
            for v in resid:
                agents = [a for _, a, _ in v]
                rng.shuffle(agents)
                shuffled += [(t, b, y) for (t, _, y), b in zip(v, agents)]
            s, p, _ = scores(shuffled)
            reach += s >= share
            if p is not None and not math.isnan(p):
                placebo.append(p)
        qs = st.quantiles(meds, n=4) if len(meds) >= 4 else None
        say(f"  {info.name}: {len(flat)} steps in {len(resid)} cells, {len({a for _, a, _ in flat})} agents; share "
            f"between agents {share:.3f} (shuffles reaching it {reach} of {SHUFFLES}); persistence "
            + (f"{persist:+.2f} on {persisting(flat)} agents" + (f" (shuffled {st.mean(placebo):+.2f}; "
                                                                f"{reached(persist, placebo)})" if placebo else "")
               if persist is not None and not math.isnan(persist) else "too few agents")
            + (f"; agents' medians {math.exp(qs[0]):.2f}-{math.exp(qs[2]):.2f} times their cells'" if qs else ""))


def main(which):
    for dataset, metric in RUNS.items():
        if which in ("all", dataset):
            with across("within-week.txt", dataset, list(RUNS)):
                try:
                    run(dataset, metric, lambda s="": print(s, flush=True))
                except Exception as e:
                    print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
