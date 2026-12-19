"""Firm size, and how many firms a project is split among, against the work's time and effort (2026-12-18). Slopes fitted
together with the levels named (simulation.learning slope), the residuals against the model's forecast
(simulation.outcomes), so the work itself is out first; each for a doubling, with its 95% interval.

   size          an agent's projects begun in the year (DAYS) before this one, its size as the record shows it: across
                 agents, the step's level in the year and difficulty band held (simulation.hard_cases HARD); and
                 within the agent, its own level at the step held too, so busier or grown against itself. Read from a
                 year into the record, as before it the count is cut short
   firms         the agents a project's work is split among (FIRMS' datasets, where one project has several), the steps
                 they share held at their number, and the year and difficulty band, the client, and each firm's own
                 level at the step, as where fewer firms share a project they are oftener the biggest: each step's
                 residual, in days and in the other metric, those recorded with one span for several steps left out
                 (simulation.step_specific alike), as a firm doing several gives each its whole span, which reads as
                 fewer firms being slower. The project's whole span is not read: more firms give more
                 dates, so the last is later by counting alone

   age           years since an agent's first project in the record, agents first seen AGED years into it, across
                 agents, the step's level in the year and band held (within an agent its age moves with the year);
                 then its size held as well, by its doubling

Firm size is the work in the record, not its payroll or its work elsewhere; firm age is its age in the record.

   py -m simulation.firm_size <dataset>|all     writes the dataset's section of data/prospectingclaude/firm-size.txt"""

import bisect
import math
import statistics as st
import sys
from datetime import datetime

from simulation import across
from simulation.hard_cases import HARD
from simulation.learning import slope
from simulation.outcomes import MEASURED, MIN, at_step, described, first, load, residuals
from simulation.step_specific import alike

DAYS, AGED = 365, 2
SIZE = ("washington", "sf-buildings", "taipei", "scales")
FIRMS = {"washington": ("labour hours", "bid")}          # the other metric, and the client's step
change = lambda b: f"{math.exp(b) - 1:+.1%}"
told = lambda got: f"{change(got[0])} ({change(got[1])} to {change(got[2])})"


def size(dataset, say, M, res, group, time):
    day = {p: datetime.fromisoformat(t[:10]).toordinal() for p, t in time.items()}
    begun = {}                                           # agent: the days its projects began, in order
    for p, _, who, _ in res:
        begun.setdefault(who, {})[p] = day[p]
    begun = {who: sorted(v.values()) for who, v in begun.items()}
    years = [time[p][:4] for p in {x[0] for x in res}]
    common = max(map(years.count, set(years)))
    start = min(int(y) for y in set(years) if years.count(y) >= common / 10)    # a few strays dated before it aside
    before = lambda who, d: bisect.bisect_left(begun[who], d) - bisect.bisect_left(begun[who], d - DAYS)
    rows = [(who, (who, s), (s, group(p)), math.log2(before(who, day[p]) + 1), e) for p, s, who, e in res
            if int(time[p][:4]) > start]
    count = {}
    for r in rows:
        count[r[1]] = count.get(r[1], 0) + 1
    metric = MEASURED[dataset]["metric"]
    if len(rows) >= 100:
        who, _, cell, x, y = zip(*rows)
        say(f"  size, across agents ({len(rows)} steps, {len(set(who))} agents, a median {2 ** st.median(x) - 1:.0f} "
            f"projects in the year before): {metric} {told(slope(x, y, who, cell))} for each doubling")
    rows = [r for r in rows if count[r[1]] >= MIN]
    if len({r[0] for r in rows}) >= 10:
        who, own, cell, x, y = zip(*rows)
        say(f"  size, within the agent ({len(rows)} steps, {len(set(who))} agents with {MIN}+ at a step): {metric} "
            f"{told(slope(x, y, who, own, cell))} for each doubling")
    # age: years since the agent's first project in the record, agents first seen AGED years or more into it, so an
    # older agent's start is not cut short by the record's (2026-12-18)
    seen = {who: begun[who][0] for who in begun}
    origin = datetime(start + AGED, 1, 1).toordinal()
    rows = [(who, (s, group(p)), math.log2((day[p] - seen[who]) / 365.25 + 1), e) for p, s, who, e in res
            if seen[who] >= origin]
    if len({r[0] for r in rows}) >= 10:
        who, cell, x, y = zip(*rows)
        say(f"  age, across agents ({len(rows)} steps, {len(set(who))} agents first seen from {start + AGED}, a median "
            f"{2 ** st.median(x) - 1:.1f} years old): {metric} {told(slope(x, y, who, cell))} for each doubling of "
            f"years plus one")
        # the size held too, by its doubling (2026-12-18): an older firm is often a bigger one
        held = [round(math.log2(before(w, day[p]) + 1)) for p, s, w, e in res if seen[w] >= origin]
        say(f"  age, its size held: {metric} {told(slope(x, y, who, cell, held))} for each doubling of years plus one")


def firms(dataset, say, M, res, group, time):
    second, step = FIRMS[dataset]
    client = at_step(M, step)
    for metric, rs in ((MEASURED[dataset]["metric"], res),
                       (second, residuals(M, dataset, f"{dataset} {second}", metric=second))):
        by = {}
        for p, s, who, e in rs:
            by.setdefault(p, []).append((s, who, e))
        by = {p: v for p, v in sorted(by.items()) if len(v) >= 2 and p in client and p in time}
        same = alike(M, metric)                          # the firms counted on every step, the residuals read on the rest
        rows = [(client[p], (who, s), len(v), (s, group(p)), math.log2(len({x[1] for x in v})), e)
                for p, v in by.items() for s, who, e in v if (p, s) not in same]
        of, own, steps, cell, x, y = zip(*rows)
        # resampled by client, whose projects are alike
        say(f"  firms a project ({len(by)} projects of two steps or more, {len(set(of))} clients, a median "
            f"{st.median(len({x[1] for x in v}) for v in by.values()):.0f} firms on "
            f"{st.median(map(len, by.values())):.0f} steps; {len(rows)} steps read, {len(same)} left out, one span for "
            f"several): {metric} a step "
            f"{told(slope(x, y, of, own, steps, cell, of))} for each doubling")


def run(dataset, say):
    M = load(dataset)
    time = first(M)
    name, cuts = HARD[dataset]
    group = lambda p: (time[p][:4], sum((described(M, p, name) or 0) >= c for c in cuts))
    res = [x for x in residuals(M, dataset) if x[0] in time]
    say(f"{dataset}: against the forecast, the year and the {name} band held; 95% intervals")
    size(dataset, say, M, res, group, time)
    if dataset in FIRMS:
        firms(dataset, say, M, res, group, time)


def main(which):
    if which not in ("all", *SIZE):
        sys.exit(f"firm_size: {which} is not one of {', '.join(SIZE)}")
    for dataset in SIZE:
        if which in ("all", dataset):
            with across("firm-size.txt", dataset, list(SIZE)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
