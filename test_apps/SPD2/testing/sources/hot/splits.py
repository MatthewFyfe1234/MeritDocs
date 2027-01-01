"""Extension by splitting (2026-12-30, data/hot/testing-ideas.md, Extension by splitting). A task found too large is
split into smaller ones during execution: the selection extended, its instances multiplied, and a contract offered
again on each part. The parts are tasks of their own in the trace, each with its area, so the model forecasts them as
it does any task; whether those forecasts hold as well as on tasks never split.

A part is a task whose history holds a SPLIT state change (the Tasking Manager copies the parent's history into each
part); split at the start where no mapping lock comes before the split, during the work where one does, and of those
after an invalidation where the last state change before the split invalidated the work: rework, the task split to be
mapped again (a review, 2026-12-30), read apart from a split during the first mapping. A part split during the work
carries its parent's earlier locks in its own history, and so in its hours: read apart.

Each task's mapping against the model's forecast of it (simulation.agent_view readings, leave-one-out, at r 0.5 and
0.8, the area read as the model reads it): the median ratio of actual to forecast and the share over r 0.8 (nominal
0.20), for parts split at the start, during the work, after an invalidation, and tasks never split; and within each project with
10 or more of both, parts less tasks never split, over at r 0.8, weighted by the parts. The parts split during the work
also less the hours locked for mapping before the split, the parent's (2026-12-30). A part split after an
invalidation is not rescored so: its copied history holds the parent's whole first pass, mapped and validated, which
the importer takes as the part's (importers.import_hot passes), so none of the part's own mapping is in the trace.

   py -m testing.sources.hot.splits hot [metric]     writes data/hot/prospectingclaude/splits-<metric>.txt
                                                     (metric work by default, the hours locked)"""

import json
import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers.import_hot import SOURCE, held
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "hot"
STEP = "map"


def parts(copied=None):
    """{task: "at the start" | "after an invalidation" | "during the work"}, the parts of split tasks, from the
       projects' activity; copied, if given, filled {task: the hours locked for mapping before the split}."""
    print("reading the projects' activity", file=sys.stderr, flush=True)
    out = {}
    for path in SOURCE.glob("*.json"):
        if not path.stem.isdigit():
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        project, history = str(d["project"]["projectId"]), defaultdict(list)
        for h in d["activity"]:
            history[h["taskId"]].append(h)
        for task, hs in history.items():
            hs.sort(key=lambda h: h["actionDate"])
            split = next((k for k, h in enumerate(hs) if h["action"] == "STATE_CHANGE" and h["actionText"] == "SPLIT"),
                         None)
            if split is not None:
                begun = any(h["action"] == "LOCKED_FOR_MAPPING" for h in hs[:split])
                states = [h["actionText"] for h in hs[:split] if h["action"] == "STATE_CHANGE"]
                out[f"{project}-{task}"] = ("at the start" if not begun else "after an invalidation"
                                            if states and states[-1] == "INVALIDATED" else "during the work")
                if copied is not None:
                    copied[f"{project}-{task}"] = sum(held(h["actionText"]) for h in hs[:split]
                                                      if h["action"] == "LOCKED_FOR_MAPPING" and h["actionText"])
    return out


def main(metric="work"):
    M = business.load_model(DATASET)
    copied = {}
    kind = parts(copied)
    value = {}
    for r in M["trace"]:
        if r.step == STEP and r.metric == metric and isinstance(r.value, (int, float)):
            value[r.project] = value.get(r.project, 0) + r.value
    keys = [(i, STEP) for i in sorted(value) if value[i] > 0]
    f = readings(M, metric, keys, (0.5, 0.8), f"{DATASET} {STEP} {metric}")
    project = {i: next(x.values for x in S.instances.values() if x.node == "task")["project"]
               for i, S in M["selections"].items()}
    rows = [(i, kind.get(i, "never split"), value[i], *f[(i, STEP)]) for i, _ in keys if (i, STEP) in f]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"hot {metric} at mapping, against the model's forecast: {len(rows)} tasks with a forecast")
    for label in ("at the start", "during the work", "after an invalidation", "never split"):
        v = [x for x in rows if x[1] == label]
        if len(v) < 20:
            say(f"  {label}: {len(v)}, too few")
            continue
        logs = [math.log(y / m) for _, _, y, m, _ in v if y > 0 and m > 0]
        ratio = math.exp(st.median(logs)) if logs else float("nan")
        over = sum(beyond(y, h) for *_, y, _, h in v) / len(v)
        say(f"  {label} ({len(v)}): median actual / forecast {ratio:.2f}, over at r 0.8 {over:.2f}")
    if metric == "work":                                 # the hours locked before the split taken out
        v = [(y - copied.get(i, 0), m, h) for i, k, y, m, h in rows if k == "during the work" and y - copied.get(i, 0) > 0]
        if len(v) >= 20:
            say(f"  during the work, less the hours locked before the split ({len(v)}): median actual / forecast "
                f"{math.exp(st.median(math.log(y / m) for y, m, _ in v if m > 0)):.2f}, over at r 0.8 "
                f"{sum(beyond(y, h) for y, _, h in v) / len(v):.2f}")
    cells = defaultdict(lambda: ([], []))
    for i, k, y, _, h in rows:
        if k != "after an invalidation":                 # rework, read on its own above
            cells[project.get(i)][k != "never split"].append(beyond(y, h))
    used = [(p, a, b) for p, (a, b) in cells.items() if len(a) >= 10 and len(b) >= 10]
    w = sum(len(b) for _, _, b in used)
    diff = sum(len(b) * (st.mean(b) - st.mean(a)) for _, a, b in used) / w if w else None
    say(f"  within projects ({len(used)} with 10+ of each, {w} parts, those after an invalidation left out): over at "
        f"r 0.8, parts less tasks never split, "
        f"{'-' if diff is None else f'{diff:+.3f}'}")
    (results(DATASET) / f"splits-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
