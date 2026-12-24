"""A past project replayed from its records, as it was: who executed each step and what was recorded there,
   against its forecast at r. Nothing is written. The forecast is fitted on the past of the project's fold
   (see preparation), as the evaluation's is, and the experience shown before the replay is that past's:
   where the dates are real, the records dated before its block began; where the data does not order the
   projects in time, as MIMIC's date-shifted stays do not, every other project's. A step the dataset gives a
   context is forecast in it once ready, from when its records say it became ready; the contracts, taken
   before, keep their forecasts.

   A contract binds one agent: each job's holder is the agent recorded on most of its steps, the earliest
   where several tie. Every other agent its steps' records name worked on them too, and comes on with the
   holder, so a step recorded with several agents keeps them all."""

import business
import preparation
from business.analysis.forecasting import CONTEXTS
from simulation.simulator.builder import change
from simulation.simulator.events import emit


def shown(y):
    """A value as the log shows it: a number to two places, a category as it is (2026-12-23, the speedrun's
       accepted)."""
    return round(y, 2) if isinstance(y, (int, float)) else y


def replay(dataset_id, i, r):
    """Project i as a run for the page to play back: its process, offer and events, each job's holder,
       {job: agent}, every agent recorded at each step, {step: [agent]}, everyone who worked on each job,
       holder first, {job: [agent]}, its delivery, every step executed, each agent's experience without
       it, and the context each step was forecast in, {step: value}."""
    M = business.load_model(dataset_id)
    G = M["G"]
    tree = business.read(business.dataset_dir(dataset_id) / "selections.json")[i]
    past = {**M, "trace": preparation.fold_of(M, preparation.settings(dataset_id), i).past}
    process, offered, log = change(past, tree, i, r, heading="replayed")
    delivered = business.delivered(M, i)

    time = next(iter(delivered.arrived), None)               # a path metric, by which the steps start
    start = delivered.arrived[time] if time else {}
    executed = sorted(delivered.recorded, key=lambda s: (start.get(s, 0), s))
    agents_at = {}                                           # every agent the step's records name
    for rec in M["trace"]:
        if rec.project == i and rec.agents:
            agents_at.setdefault(rec.step, set()).update(rec.agents)
    agents_at = {s: sorted(a) for s, a in agents_at.items()}

    ready = {}                                               # when each step became ready
    for rec in M["trace"]:
        if rec.project == i and rec.time is not None:
            ready[rec.step] = min(ready.get(rec.step, rec.time), rec.time)
    contexts = {s: CONTEXTS[name](ready[s]) for s, name in M["contexts"].items()
                if s in ready and s in process.steps} if offered else {}
    if contexts:
        within = business.offer(past, M["selections"], i, r, ready=ready)
        for s in contexts:
            offered.forecasts[s] = within.forecasts[s]

    steps_of, first = {}, {}                                 # each job's agents: steps recorded on, when first
    for k, s in enumerate(executed):
        for a in agents_at.get(s, []):
            steps_of.setdefault(G.steps[s].job, {}).setdefault(a, 0)
            steps_of[G.steps[s].job][a] += 1
            first.setdefault((G.steps[s].job, a), k)
    taken, crew = {}, {}
    for j, counts in steps_of.items():
        crew[j] = sorted(counts, key=lambda a: (-counts[a], first[(j, a)], a))
        taken[j] = crew[j][0]
        emit(log, "taken", [j, taken[j]], agent=M["agents"][taken[j]].name, job=G.jobs[j].name)
    for s in executed:
        if s in contexts:
            emit(log, "in context", [s], step=G.steps[s].name, value=contexts[s])
        for m, y in delivered.recorded[s].items():
            forecast = offered.forecasts[s].get(m) if offered else None
            emit(log, "recorded", [s], step=G.steps[s].name, metric=m, actual=shown(y),
                 forecast="no" if forecast is None else shown(forecast))
    for m, y in delivered.value.items():
        forecast = offered.value.get(m) if offered else None
        emit(log, "delivered", [], project=i, metric=m, actual=shown(y),
             forecast="no" if forecast is None else shown(forecast))

    return process, offered, taken, agents_at, crew, delivered, executed, log, business.experience(past), contexts
