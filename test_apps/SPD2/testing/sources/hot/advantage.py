"""Self-selection as comparative advantage (2026-12-30, data/hot/testing-ideas.md, From EVIDENCE.md). None of the
projects enforces random task selection (enforceRandomTaskSelection), so every volunteer chose their task. Do they
pick the tasks where their own record is strongest?

A pick is a task's first lock for the step, by the volunteer who took it (the trace's wait record names them). The
tasks open then: for mapping, the project's tasks not yet locked for mapping; for validation, those mapped and not yet
locked for validation (importers.import_hot.read_tasks). Each open task's advantage for the picker: the log of the
forecast of the metric in the picker's context (business step_forecast with the agent, their records weighted against
everyone's) over everyone's, both leave-one-out medians. The picked task's place among the open ones by it (0 the
most to the picker's advantage, 0.5 where it plays no part), mean with a 95% interval, by step. Up to PICKS picks,
evenly spaced, and OTHERS open tasks each, at random. Tasks differ mostly by area, so the advantage is the volunteer's
own fit to a task's size, as the model reads it.

   py -m testing.sources.hot.advantage hot [metric]     writes data/hot/prospectingclaude/advantage-<metric>.txt
                                                        (metric work by default, the hours locked)"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
from business.analysis.forecasting import percentile
from importers.import_hot import read_tasks
from simulation import results
from simulation.progress import Progress

DATASET = "hot"
PICKS, OTHERS = 1500, 15


def place(own, others):
    below = sum(o < own for o in others) + 0.5 * sum(o == own for o in others)
    return below / len(others)


def main(metric="work"):
    M = business.load_model(DATASET)
    tasks = read_tasks()
    picker = {(r.project, r.step): min(r.agents) for r in M["trace"] if r.metric == "wait" and r.agents}
    rng = random.Random(0)
    picks = []                                           # (step, task, picker, [open tasks])
    for s in ("map", "validate"):
        by = defaultdict(list)
        for i, t in tasks.items():
            if i in M["selections"]:
                by[t["project"]].append(i)
        for p, ids in by.items():
            for i in ids:
                v = tasks[i]["steps"][s]
                if (i, s) not in picker:
                    continue
                t = v["first"]
                opened = [o for o in ids if o != i and tasks[o]["steps"][s]["first"] > t
                          and (s == "map" or tasks[o]["steps"][s]["ready"] <= t)]
                if opened:
                    picks.append((s, i, picker[(i, s)], opened))
    picks = picks[::max(1, len(picks) // PICKS)][:PICKS]
    memo, cache = {}, {}

    def median(i, s, agent=None):
        if (i, s, agent) not in cache:
            f = business.step_forecast(M, i, s, metric, agent=agent, memo=memo)
            cache[(i, s, agent)] = percentile(f, 0.5) if f else None
        return cache[(i, s, agent)]
    bar = Progress(f"{DATASET} advantage {metric}", len(picks))
    found = defaultdict(list)
    # (2026-12-30, after the first run: mappers picked tasks long for them, 0.60) the same picks placed by what else
    # may order them: the task's size as everyone's forecast reads it (0 the shortest) and its number in the project
    # (0 the lowest), as a volunteer working down the grid would take them
    other = {"size": defaultdict(list), "number": defaultdict(list)}
    number = lambda o: int(o.rsplit("-", 1)[1]) if o.rsplit("-", 1)[-1].isdigit() else 0
    for s, i, a, opened in picks:
        bar.step()
        adv, size = {}, {}
        for o in [i] + rng.sample(opened, min(OTHERS, len(opened))):
            own, every = median(o, s, a), median(o, s)
            if own and every and own > 0 and every > 0:
                adv[o], size[o] = math.log(own / every), every
        if i in adv and len(adv) > 1:
            found[s].append(place(adv[i], [v for o, v in adv.items() if o != i]))
            other["size"][s].append(place(size[i], [v for o, v in size.items() if o != i]))
            other["number"][s].append(place(number(i), [number(o) for o in adv if o != i]))
    lines = []
    say = lambda x="": (print(x, flush=True), lines.append(x))
    say(f"hot {metric}: the picked task's place among those open by the picker's advantage (0 most to their "
        f"advantage, 0.5 where it plays no part), mean with its 95% interval; {len(picks)} picks read")
    for s in ("map", "validate"):
        v = found.get(s, [])
        if len(v) < 30:
            say(f"  {s}: {len(v)}, too few")
            continue
        m, half = st.mean(v), 1.96 * st.stdev(v) / math.sqrt(len(v))
        say(f"  {s}: {m:.2f} ({m - half:.2f} to {m + half:.2f}; n {len(v)})")
        for name, by in other.items():
            w = by[s]
            m, half = st.mean(w), 1.96 * st.stdev(w) / math.sqrt(len(w))
            say(f"    by {'the task size, 0 the shortest' if name == 'size' else 'the task number, 0 the lowest'}: "
                f"{m:.2f} ({m - half:.2f} to {m + half:.2f})")
    (results(DATASET) / f"advantage-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
