"""Whether work left waiting turns out harder than its descriptors say (2026-12-19), for TBP's separability: if agents pass
over work they can see is hard, the wait tells what the record leaves out.

On the sources recording a step's wait apart from its work (HOT, whose volunteers pick their own tasks; Moodle; the
loans, whose work a queue hands out, so the wait there should say less), each piece of work's log wait (hours plus one)
against its residual, the work over the model's forecast of it (simulation.dated). Both read within a cell (CELLS), so
what was slow alike is not read as hard: HOT's the step and mapping project, its tasks all ready together; Moodle's and
the loans' the step and the month the work began. Then again with the agent held too, as a slow agent may also take its work
late. The rank correlation, its 95% interval over the groups resampled, and the median residual of the shortest and
longest waiting quarters of the cells, as a factor.

A long wait may also mark a busy spell or low priority, which the cells hold only in part.

   py -m testing.agents.left_waiting <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/left-waiting.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.agent_view import units
from simulation.dated import centred, dated
from simulation.outcomes import root
from simulation.scoring import interval, shown, spearman

LEAST, ROUNDS = 5, 20
CELLS = {"hot": ("the mapping project", lambda M, p, t: root(M, p)["project"]),
         "moodle": ("the month", lambda M, p, t: t[:7]),
         "bpic2012": ("the month", lambda M, p, t: t[:7])}


def within(xs, *keys):
    """xs less their means in each grouping, the groupings taken in turn until all are near nothing."""
    xs = list(xs)
    for _ in range(ROUNDS if len(keys) > 1 else 1):
        for key in keys:
            by = {}
            for k, g in enumerate(key):
                by.setdefault(g, []).append(k)
            for ks in by.values():
                mean = sum(xs[k] for k in ks) / len(ks)
                for k in ks:
                    xs[k] -= mean
    return xs


def run(dataset, say):
    M, rows = dated(dataset)
    name, of = CELLS[dataset]
    wait = {(p, s): v for p, s, _, _, v in units(M, "wait", field=None)}
    recorded = {(r.project, r.step) for r in M["trace"] if r.metric == "wait"}
    zero = recorded - set(wait)                          # units keeps values above zero; a wait of none is a wait
    kept = [(p, s, who, math.log1p(wait.get((p, s), 0.0)), e, (s, of(M, p, t)))
            for p, s, who, t, e in centred(rows) if (p, s) in wait or (p, s) in zero]
    cells, whose = {}, {}
    for r in kept:
        cells[r[5]] = cells.get(r[5], 0) + 1
    kept = [r for r in kept if cells[r[5]] >= LEAST]
    for r in kept:
        whose[r[2]] = whose.get(r[2], 0) + 1
    say(f"{dataset}: {len(kept)} pieces of work with their wait, in {len({r[5] for r in kept})} cells of the step and "
        f"{name}, {len(whose)} agents; a median wait of {math.expm1(st.median(r[3] for r in kept)):.1f} hours")
    for label, rs, hold in (("within the cell", kept, False),
                            ("the agent held too", [r for r in kept if whose[r[2]] >= LEAST], True)):
        for step in [None, *sorted({r[1] for r in rs})]:
            some = [r for r in rs if step is None or r[1] == step]
            if len(some) < 100:
                continue
            keys = [[r[5] for r in some]] + ([[r[2] for r in some]] if hold else [])
            x, y = within([r[3] for r in some], *keys), within([r[4] for r in some], *keys)
            group = {}
            for k, r in enumerate(some):
                group.setdefault(r[5][1], []).append((x[k], y[k]))
            cases = list(group.values())
            span = interval(cases, lambda cs: spearman(*zip(*(v for c in cs for v in c))), draws=200) \
                if len(cases) >= 5 else None
            order = sorted(range(len(some)), key=lambda k: x[k])
            end = len(order) // 4
            low, high = (math.exp(st.median(y[k] for k in ks)) for ks in (order[:end], order[-end:]))
            say(f"  {label}, {step or 'every step'} ({len(some)}): rank correlation {shown(spearman(x, y))}"
                + (f" ({span[0]:+.2f} to {span[1]:+.2f}, {len(cases)} groups)" if span else "")
                + f"; the quarter waiting least {low:.2f} times its usual, the longest {high:.2f}")


def main(which):
    if which not in ("all", *CELLS):
        sys.exit(f"left_waiting: {which} is not one of {', '.join(CELLS)}")
    for dataset in CELLS:
        if which in ("all", dataset):
            with across("left-waiting.txt", dataset, list(CELLS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
