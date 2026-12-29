"""Firm size, and how many firms a project is split among, against the work's time and effort (2026-12-18). Slopes fitted
together with the levels named (testing.agents.learning slope), the residuals against the model's forecast
(simulation.outcomes), so the work itself is out first; each for a doubling, with its 95% interval.

   size          an agent's projects begun in the year (DAYS) before this one, its size as the record shows it: across
                 agents, the step's level in the year and difficulty band held (testing.agents.hard_cases HARD); and
                 within the agent, its own level at the step held too, so busier or grown against itself. Read from a
                 year into the record, as before it the count is cut short
   firms         the agents a project's work is split among (FIRMS' datasets, where one project has several), the steps
                 they share held at their number, and the year and difficulty band, the client, and each firm's own
                 level at the step, as where fewer firms share a project they are oftener the biggest: each step's
                 residual, in days and in the other metric, those recorded with one span for several steps left out
                 (testing.agents.step_specific alike), as a firm doing several gives each its whole span, which reads as
                 fewer firms being slower. The project's whole span is not read: more firms give more
                 dates, so the last is later by counting alone

   speed held    (2026-12-22, after Moodle's busier developers read quicker within themselves, the one such result)
                 within the agent again, its own speed in the DAYS before held as well, in fifths (the mean of its
                 residuals on the projects begun then): a quick spell may bring more work, and a quick spell lasts, so
                 busy would read quick by itself. A slope still there with the speed held is not that; one gone is
                 not shown to be size

   age           years since an agent's first project in the record, agents first seen AGED years into it, across
                 agents, the step's level in the year and band held (within an agent its age moves with the year);
                 then its size held as well, by its doubling

Firm size is the work in the record, not its payroll or its work elsewhere; firm age is its age in the record.

   clustered     (2026-12-22, after a review: planted among agents with their real levels and yearly spells,
                 testing.planted.hardening_planted clustered, a slope reads with nothing planted far oftener than its
                 interval allows, in the courts in 30% of worlds) the size and age readings above, each against NULL
                 worlds of the same residuals dealt with each agent's level and yearly spells kept but no longer falling
                 when it was large or old (simulation.outcomes clustered): the interval the real slope ± 1.96 of the
                 worlds' spread, and p the share of worlds as far from zero. A reading counts where p is 0.05 or below.

   py -m testing.agents.firm_size <dataset>|all [clustered]     writes the dataset's section of
                                                            data/prospectingclaude/firm-size.txt"""

import bisect
import math
import random
import statistics as st
import sys
from datetime import datetime

import numpy as np

from simulation import across
from testing.agents.hard_cases import HARD
from testing.agents.learning import apart, clipped, slope
from simulation.outcomes import MEASURED, MIN, at_step, clustered, described, first, load, residuals
from simulation.progress import Progress
from testing.agents.step_specific import alike

NULL = 200

DAYS, AGED = 365, 2
SIZE = ("washington", "sf-buildings", "taipei", "scales", "msha", "hot", "moodle",     # the last 2026-12-22
        "cincinnati-fleet", "llm-training")                                          # 2026-12-23
FIRMS = {"washington": ("labour hours", "bid")}          # the other metric, and the client's step
change = lambda b: f"{math.exp(b) - 1:+.1%}"
told = lambda got: f"{change(got[0])} ({change(got[1])} to {change(got[2])})"


def measured(res, time):
    """([(size, age or None, read for size)] for each residual, the record's first year): size the log2 of one more
       than the agent's projects begun in the DAYS before, read from the year after the first; age the log2 of one
       more than the years since its first project, for agents first seen AGED years or more into the record, so an
       older agent's start is not cut short by the record's (2026-12-18)."""
    day = {p: datetime.fromisoformat(t[:10]).toordinal() for p, t in time.items()}
    begun = {}                                           # agent: the days its projects began, in order
    for p, _, who, _ in res:
        begun.setdefault(who, {})[p] = day[p]
    begun = {who: sorted(v.values()) for who, v in begun.items()}
    years = [time[p][:4] for p in {x[0] for x in res}]
    common = max(map(years.count, set(years)))
    start = min(int(y) for y in set(years) if years.count(y) >= common / 10)    # a few strays dated before it aside
    before = lambda who, d: bisect.bisect_left(begun[who], d) - bisect.bisect_left(begun[who], d - DAYS)
    origin = datetime(start + AGED, 1, 1).toordinal()
    return [(math.log2(before(who, day[p]) + 1),
             math.log2((day[p] - begun[who][0]) / 365.25 + 1) if begun[who][0] >= origin else None,
             int(time[p][:4]) > start) for p, s, who, e in res], start


def speed(res, time):
    """For each residual, the mean of its agent's residuals on projects begun in the DAYS before its own, None where
       there were none."""
    day = {p: datetime.fromisoformat(t[:10]).toordinal() for p, t in time.items()}
    by = {}
    for p, _, who, e in res:
        by.setdefault(who, []).append((day[p], e))
    sums = {}
    for who, v in by.items():
        v.sort()
        total = [0.0]
        for _, e in v:
            total.append(total[-1] + e)
        sums[who] = ([d for d, _ in v], total)
    out = []
    for p, _, who, _ in res:
        days, total = sums[who]
        a, b = bisect.bisect_left(days, day[p] - DAYS), bisect.bisect_left(days, day[p])
        out.append((total[b] - total[a]) / (b - a) if b > a else None)
    return out


def size(dataset, say, M, res, group, time):
    ms, start = measured(res, time)
    recent = speed(res, time)
    rows = [(who, (who, s), (s, group(p)), m[0], e, r) for (p, s, who, e), m, r in zip(res, ms, recent) if m[2]]
    count = {}
    for r in rows:
        count[r[1]] = count.get(r[1], 0) + 1
    metric = MEASURED[dataset]["metric"]
    if len(rows) >= 100:
        who, _, cell, x, y, _ = zip(*rows)
        say(f"  size, across agents ({len(rows)} steps, {len(set(who))} agents, a median {2 ** st.median(x) - 1:.0f} "
            f"projects in the year before): {metric} {told(slope(x, y, who, cell))} for each doubling")
    rows = [r for r in rows if count[r[1]] >= MIN]
    if len({r[0] for r in rows}) >= 10:
        who, own, cell, x, y, _ = zip(*rows)
        say(f"  size, within the agent ({len(rows)} steps, {len(set(who))} agents with {MIN}+ at a step): {metric} "
            f"{told(slope(x, y, who, own, cell))} for each doubling")
    rows = [r for r in rows if r[5] is not None]
    if len({r[0] for r in rows}) >= 10:
        who, own, cell, x, y, sp = zip(*rows)
        cuts = st.quantiles(sp, n=5)
        fifth = [bisect.bisect(cuts, v) for v in sp]
        say(f"  size, within the agent, its speed in the year before held ({len(rows)} steps, {len(set(who))} "
            f"agents): {metric} {told(slope(x, y, who, own, cell, fifth))} for each doubling")
    # age: years since the agent's first project in the record, agents first seen AGED years or more into it
    rows = [(who, (s, group(p)), m[1], e) for (p, s, who, e), m in zip(res, ms) if m[1] is not None]
    if len({r[0] for r in rows}) >= 10:
        who, cell, x, y = zip(*rows)
        say(f"  age, across agents ({len(rows)} steps, {len(set(who))} agents first seen from {start + AGED}, a median "
            f"{2 ** st.median(x) - 1:.1f} years old): {metric} {told(slope(x, y, who, cell))} for each doubling of "
            f"years plus one")
        # the size held too, by its doubling (2026-12-18): an older firm is often a bigger one
        held = [round(m[0]) for m in ms if m[1] is not None]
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


def against_clustered(dataset, say):
    """The size and age readings against clustered null worlds (see "clustered" above)."""
    M = load(dataset)
    time = first(M)
    name, cuts = HARD[dataset]
    group = lambda p: (time[p][:4], sum((described(M, p, name) or 0) >= c for c in cuts))
    res = [x for x in residuals(M, dataset) if x[0] in time]
    ms, start = measured(res, time)
    recent = speed(res, time)
    count = {}
    for (p, s, who, _), m in zip(res, ms):
        if m[2]:
            count[(who, s)] = count.get((who, s), 0) + 1
    reads = {}                                           # name: (rows' indices, x, the groupings bar the speed's)
    k = [i for i, m in enumerate(ms) if m[2]]
    reads["size, across agents"] = (k, [(res[i][1], group(res[i][0])) for i in k])
    k = [i for i in k if count[(res[i][2], res[i][1])] >= MIN]
    if len({res[i][2] for i in k}) >= 10:
        reads["size, within the agent"] = (k, [(res[i][2], res[i][1]) for i in k],
                                           [(res[i][1], group(res[i][0])) for i in k])
        k = [i for i in k if recent[i] is not None]
        if len({res[i][2] for i in k}) >= 10:
            reads["size, within the agent, its speed held"] = (k, [(res[i][2], res[i][1]) for i in k],
                                                               [(res[i][1], group(res[i][0])) for i in k])
    k = [i for i, m in enumerate(ms) if m[1] is not None]
    if len({res[i][2] for i in k}) >= 10:
        reads["age, across agents"] = (k, [(res[i][1], group(res[i][0])) for i in k])
        reads["age, its size held"] = (k, [(res[i][1], group(res[i][0])) for i in k], [round(ms[i][0]) for i in k])
    x_of = lambda r, i: ms[i][1] if r.startswith("age") else ms[i][0]
    fixed = {r: (k, g, apart([x_of(r, i) for i in k], *g)) for r, (k, *g) in reads.items() if "speed" not in r}

    def point(ys):
        out = {}
        for r, (k, g, a) in fixed.items():
            b = apart(clipped([ys[i] for i in k]), *g)
            out[r] = float(np.dot(a, b) / np.dot(a, a))
        if "size, within the agent, its speed held" in reads:
            k, *g = reads["size, within the agent, its speed held"]
            sp = [e for e in speed([(p, s, who, y) for (p, s, who, _), y in zip(res, ys)], time)]
            sp = [sp[i] for i in k]
            cuts5 = st.quantiles(sp, n=5)
            g = [*g, [bisect.bisect(cuts5, v) for v in sp]]
            a = apart([ms[i][0] for i in k], *g)
            out["size, within the agent, its speed held"] = float(np.dot(a, apart(clipped([ys[i] for i in k]), *g))
                                                                  / np.dot(a, a))
        return out

    real = point([e for *_, e in res])
    say(f"{dataset}: against the forecast, the year and the {name} band held; each reading against {NULL} worlds with "
        f"each agent's level and yearly spells kept, no longer falling when it was large or old")
    bar = Progress(f"{dataset} worlds", NULL)
    null = {r: [] for r in real}
    for w in range(NULL):
        bar.step()
        ys = clustered([s for _, s, _, _ in res], [who for _, _, who, _ in res], [e for *_, e in res],
                       random.Random(f"{dataset} firm_size null {w}"), [time[p][:4] for p, *_ in res])
        for r, v in point(ys).items():
            null[r].append(v)
    metric = MEASURED[dataset]["metric"]
    for r, b in real.items():
        sd = st.pstdev(null[r])
        p = (1 + sum(abs(v) >= abs(b) for v in null[r])) / (1 + NULL)
        say(f"  {r}: {metric} {told((b, b - 1.96 * sd, b + 1.96 * sd))} for each doubling, p {p:.3f}"
            f"{'' if p <= 0.05 else ', does not count'}")


def main(which, *how):
    if which not in ("all", *SIZE):
        sys.exit(f"firm_size: {which} is not one of {', '.join(SIZE)}")
    kept = "clustered" in how
    for dataset in SIZE:
        if which in ("all", dataset):
            with across("firm-size.txt", f"{dataset} clustered" if kept else dataset, list(SIZE)):
                (against_clustered if kept else run)(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
