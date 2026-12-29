"""HOT's Tasking Manager: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting hot-...)."""


def contention():
    """Contention under self-selection (2026-12-05): a task locked for mapping by two or more mappers before it was
       mapped (one let it go, another took it), against one mapper, from the Tasking Manager's history
       (importers.import_hot.passes). Within like tasks (the same project, the area within a doubling): the mapping's
       hours locked, as a ratio to the cell's median, and the share invalidated at validation; the sign test over
       cells. A lock let go may be a mapper stopping for the day and another finishing, not a contest."""
    import math
    import statistics as st
    from importers.import_hot import read_tasks
    from simulation.scoring import sign_test
    tasks = read_tasks()
    cells = {}
    for t in tasks.values():
        m, v = t["steps"]["map"], t["steps"]["validate"]
        hours = sum(m["work"].values())
        if hours <= 0:
            continue
        k = (t["project"], int(math.log2(max(t["area"], 1e-6))))
        cells.setdefault(k, []).append((len(m["work"]) > 1, math.log(hours), v["outcome"] == "INVALIDATED"))
    rows, diffs, inval = [], [], []
    for v in cells.values():
        med = st.median(y for _, y, _ in v)
        rows += [(c, y - med, bad) for c, y, bad in v]
        a, b = [y for c, y, _ in v if c], [y for c, y, _ in v if not c]
        if len(a) >= 3 and len(b) >= 3:
            diffs.append(st.median(a) - st.median(b))
            inval.append(st.mean(bad for c, _, bad in v if c) - st.mean(bad for c, _, bad in v if not c))
    for label, flag in (("2+ mappers", True), ("one mapper", False)):
        xs = [x for x in rows if x[0] == flag]
        print(f"  {label} (n {len(xs)}): hours {math.exp(st.median(y for _, y, _ in xs)):.2f} times like tasks', "
              f"invalidated {st.mean(b for *_, b in xs):.0%}")
    if diffs:
        w, l = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        print(f"  within like tasks ({len(diffs)} cells with 3+ each way): 2+ mappers / one {math.exp(st.median(diffs)):.2f} "
              f"times, quicker in {w}, slower in {l} (p {sign_test(w, l):.3f}); invalidated {st.mean(inval):+.0%} points")
    # before the contest (2026-12-05): the first mapper's hours before letting the task go, against a single mapper's
    # whole job on like tasks. Already longer than a whole job, the task was hard before anyone else took it
    first = {}
    for t in tasks.values():
        m = t["steps"]["map"]
        if not m["work"] or sum(m["work"].values()) <= 0:
            continue
        k = (t["project"], int(math.log2(max(t["area"], 1e-6))))
        held = next(iter(m["work"].values()))            # the first locker's, in the order the locks came
        if held > 0:
            first.setdefault(k, ([], []))[0 if len(m["work"]) > 1 else 1].append(math.log(held))
    diffs = [st.median(a) - st.median(b) for a, b in first.values() if len(a) >= 3 and len(b) >= 3]
    a_all = [y for a, _ in first.values() for y in a]
    b_all = [y for _, b in first.values() for y in b]
    print(f"  before the contest: the first mapper's hours before letting go {math.exp(st.median(a_all)):.2f} (n {len(a_all)}) "
          f"against a single mapper's whole job {math.exp(st.median(b_all)):.2f} (n {len(b_all)})")
    if diffs:
        w, l = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        print(f"  before the contest, within like tasks ({len(diffs)} cells): first mapper's hours / a single mapper's "
              f"whole job {math.exp(st.median(diffs)):.2f} times, shorter in {w}, longer in {l} (p {sign_test(w, l):.3f})")


def contexts():
    """The agent's day as context (simulation.contexting)."""
    from simulation.contexting import explore
    explore("hot", "work", "hours", None, "evaluation-work.json", ["agentday"])


def teams():
    """Mappers on a task (testing.agents.teams)."""
    from testing.agents.teams import main
    main("hot", "work", None, elapsed="turnaround", design="by design", size=("task", "area"))
