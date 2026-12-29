"""Self-selection on real data: HOT's volunteers choose their own tasks. Does who chooses what follow their experience,
and do the choices pay off?

From the tasks as the importer reads them (importers.import_hot.read_tasks), each step's chooser is the volunteer who
first locked it, and their experience the number of tasks of that step they had first locked before, across the
projects. Three questions:

1. Do experienced volunteers choose larger tasks? Each task's area as a share of its project's median area, by the
   chooser's experience.
2. Does a mapper's experience predict their work being invalidated? The share of mapped tasks invalidated, by the
   mapper's experience.
3. Does the validator who chose a task work faster than the others validating in the same project that day? Each
   validator's speed is their median hours locked on their other validations (the task itself left out); the chooser
   against the median of the others active that day.

Usage:
    py -m testing.sources.hot.selection          writes data/hot/prospectingclaude/selection.txt
"""

import statistics as st
from collections import defaultdict

from importers.import_hot import read_tasks
from simulation import results

OUT = results("hot") / "selection.txt"
BANDS = [(0, 1), (1, 5), (5, 20), (20, 100), (100, 10 ** 9)]


def band(n):
    lo, hi = next(b for b in BANDS if b[0] <= n < b[1])
    return f"{lo}-{hi - 1 if hi < 10 ** 9 else '+'}"


def main():
    tasks = read_tasks()
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    events = []                                          # (time, step, task, chooser)
    for i, t in tasks.items():
        for s, v in t["steps"].items():
            events.append((v["first"], s, i, next(iter(v["work"]))))
    events.sort()
    seen, experience = defaultdict(int), {}
    for when, s, i, who in events:
        experience[(i, s)] = seen[(who, s)]
        seen[(who, s)] += 1
    median_area = {p: st.median(t["area"] for t in tasks.values() if t["project"] == p)
                   for p in {t["project"] for t in tasks.values()}}

    say("1. Task area chosen (share of its project's median area), by the chooser's past tasks of the step")
    for s in ("map", "validate"):
        by = defaultdict(list)
        for i, t in tasks.items():
            by[band(experience[(i, s)])].append(t["area"] / median_area[t["project"]])
        say(f"  {s}: " + " | ".join(f"{b}: {st.median(v):.2f} (n {len(v)})" for b, v in
                                    sorted(by.items(), key=lambda kv: int(kv[0].split('-')[0]))))

    say("\n2. Mapped tasks invalidated, by the mapper's past mapped tasks")
    by = defaultdict(list)
    for i, t in tasks.items():
        by[band(experience[(i, "map")])].append(t["steps"]["validate"]["outcome"] == "INVALIDATED")
    say("  " + " | ".join(f"{b}: {sum(v) / len(v):.0%} (n {len(v)})" for b, v in
                          sorted(by.items(), key=lambda kv: int(kv[0].split('-')[0]))))

    say("\n3. The validator who chose the task against the others validating in the project that day:")
    hours = defaultdict(dict)                            # validator: {task: hours locked}
    for i, t in tasks.items():
        v = t["steps"]["validate"]
        who = next(iter(v["work"]))
        hours[who][i] = sum(v["work"].values())
    active = defaultdict(set)                            # (project, day): validators
    for i, t in tasks.items():
        v = t["steps"]["validate"]
        active[(t["project"], v["first"][:10])].add(next(iter(v["work"])))
    faster = compared = 0
    ratios = []
    for i, t in tasks.items():
        v = t["steps"]["validate"]
        who = next(iter(v["work"]))
        speed = lambda a: st.median([h for k, h in hours[a].items() if k != i] or [None]) if len(hours[a]) > 1 else None
        mine = speed(who)
        others = [x for a in active[(t["project"], v["first"][:10])] - {who} if (x := speed(a)) is not None]
        if mine is None or not others:
            continue
        compared += 1
        faster += mine < st.median(others)
        if st.median(others) > 0:
            ratios.append(mine / st.median(others))
    say(f"  {compared} validations with others active that day: the chooser faster than the others' median in "
        f"{faster / compared:.0%}; their hours as a share of the others', median {st.median(ratios):.2f}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
