"""Knowledge kept beyond those who learnt it (2026-12-18): whether work slows where a firm has left the record. A leaver
is an agent with MIN project steps or more whose last project begins a year or more before the record ends and a year
or more after its first. At its most worked step, the other agents' residuals (simulation.outcomes) on projects of its
clients (LEAVERS: the agent of the client's step; in Taipei the designer, in the courts the judge) in the year after it left less the year before, and the same over
the step's other clients, the difference of the two (each a median). The same for agents who stay, at a date drawn
from their own projects' middle half, as the placebo. The leavers' mean against the stayers', with the 95% interval
of the difference over the agents resampled. Above zero: the clients' work slowed beyond the others' once the agent
had gone. Then the leavers split at the median of their own effect at the step before leaving, each half against the
stayers. A firm leaving the record may have stopped public work, merged or been renamed.

   py -m testing.agents.leavers <dataset>|all     writes the dataset's section of data/prospectingclaude/leavers.txt"""

import random
import statistics as st
import sys
from datetime import datetime

from simulation import across
from simulation.outcomes import MIN, at_step, first, load, residuals
from simulation.scoring import interval

YEAR, FEW = 365, 5
LEAVERS = {"washington": "bid",                          # the agency
           "taipei": "apply",                            # the designer: a contractor leaving its designers (2026-12-18)
           "scales": "close",                            # the judge: an attorney leaving the judges it appeared before
           # (2026-12-22) the inspecting office: an operator or other leaving the offices that inspected its mines; the
           # integrator: a developer or reviewer leaving the integrators who took its work
           "msha": "inspect", "moodle": "integrate",
           # (2026-12-22, a second source for Moodle's lead) the validator: a mapper leaving the validators who checked
           # its tasks
           "hot": "validate"}


def change(rows, day, clients, at, step, gone):
    """The other agents' residuals at the step on the clients' projects in the year after less the year before, less
       the same on the other clients'; None where a side has fewer than FEW. rows {step: [(project, step, agent,
       residual, client)]}."""
    sides = {}
    for p, s, who, e, c in rows.get(step, ()):
        if who != gone and abs(day[p] - at) <= YEAR:
            sides.setdefault((c in clients, day[p] > at), []).append(e)
    if any(len(sides.get(k, ())) < FEW for k in ((True, True), (True, False), (False, True), (False, False))):
        return None
    mid = {k: st.median(v) for k, v in sides.items()}
    return (mid[(True, True)] - mid[(True, False)]) - (mid[(False, True)] - mid[(False, False)])


def prepared(M, dataset):
    """(rows [(project, step, agent, residual, client)], {project: its first day}, the last day)."""
    client, time = at_step(M, LEAVERS[dataset]), first(M)
    day = {p: datetime.fromisoformat(t[:10]).toordinal() for p, t in time.items()}
    rows = [(p, s, who, e, client[p]) for p, s, who, e in residuals(M, dataset) if p in day and p in client]
    return rows, day, max(day[p] for p, *_ in rows)


def agents(rows, day, end):
    """[(agent, whether it left, its most worked step, the date read, its clients by then)], agents with MIN or more
       steps; a stayer read at a date drawn from its projects' middle half."""
    by = {}
    for p, s, who, e, c in rows:
        by.setdefault(who, []).append((day[p], s, c))
    rng, out = random.Random(0), []
    for who, xs in sorted(by.items()):
        if len(xs) < MIN:
            continue
        xs.sort()
        start, last = xs[0][0], xs[-1][0]
        left = last <= end - YEAR and last - start >= YEAR
        steps = [s for _, s, _ in xs]
        step = max(set(steps), key=steps.count)
        at = last if left else xs[rng.randrange(len(xs) // 4, 3 * len(xs) // 4)][0]
        out.append((who, left, step, at, {c for d, _, c in xs if d <= at}))
    return out


def reading(rows, day, chosen):
    """({left: [the change read]}, {index among the leavers read: its own effect at the step before it left})."""
    at_steps = {}
    for x in rows:
        at_steps.setdefault(x[1], []).append(x)
    read, own = {True: [], False: []}, {}
    for who, left, step, at, clients in chosen:
        got = change(at_steps, day, clients, at, step, who)
        if got is not None:
            read[left].append(got)
            if left:                                     # its own effect at the step before it left (2026-12-18)
                own[len(read[True]) - 1] = st.median(e for p, s, w, e, _ in at_steps[step] if w == who and day[p] <= at)
    return read, own


def gap(cs):
    """The leavers' mean change less the stayers', cs [(left, change)]."""
    mean = lambda v: sum(v) / len(v) if v else None
    a, b = mean([x for k, x in cs if k]), mean([x for k, x in cs if not k])
    return None if a is None or b is None else a - b


def run(dataset, say):
    M = load(dataset)
    rows, day, end = prepared(M, dataset)
    read, own = reading(rows, day, agents(rows, day, end))
    if min(map(len, read.values())) < 10:
        say(f"{dataset}: {len(read[True])} leavers and {len(read[False])} stayers read, too few")
        return
    mean = lambda v: sum(v) / len(v) if v else None
    cases = [(k, x) for k, v in read.items() for x in v]
    low, high = interval(cases, gap)
    say(f"{dataset}: {len(read[True])} agents leaving the record, {len(read[False])} staying; at the step each worked "
        f"most, its clients' other work the year after less the year before, less the other clients' (log)")
    say(f"  leavers {st.mean(read[True]):+.3f}, stayers at a date of their own {st.mean(read[False]):+.3f}; the "
        f"difference {gap(cases):+.3f} (95% {low:+.3f} to {high:+.3f})")
    # split by the leaver's own effect before it left (2026-12-18): slow firms leaving would speed their clients up,
    # knowledge lost only shows where a quick one leaves
    mid = st.median(own.values())
    for label, keep in (("quicker", lambda e: e <= mid), ("slower", lambda e: e > mid)):
        part = [(True, read[True][k]) for k, e in own.items() if keep(e)] + [(False, x) for x in read[False]]
        lo, hi = interval(part, gap)
        say(f"  the {label} half of leavers by their own effect before leaving ({sum(k for k, _ in part)}, median "
            f"{st.median(e for e in own.values() if keep(e)):+.2f}): {mean([x for k, x in part if k]):+.3f}, less "
            f"stayers {gap(part):+.3f} (95% {lo:+.3f} to {hi:+.3f})")


def main(which):
    if which not in ("all", *LEAVERS):
        sys.exit(f"leavers: {which} is not one of {', '.join(LEAVERS)}")
    for dataset in LEAVERS:
        if which in ("all", dataset):
            with across("leavers.txt", dataset, list(LEAVERS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
