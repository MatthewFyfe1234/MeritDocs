"""Whether step records catch a decline sooner than project totals (2026-12-20), for SNN's immune system, where a record
well outside its forecast is the foreign body: a slow decline planted at one step of real records, and watched for both
ways.

Each step's log ratio to the model's forecast (simulation.outcomes residuals, every project step, centred by step),
dealt afresh within the step so nothing real drifts, read in order of when the step ended; and each project's, the sum of
its steps' values over the sum of their forecasts, when its last step ended. The first BEFORE of the dates is what is
normal. The rest is looked at LOOKS times: a watch raises an alarm where the mean of the records since three looks ago
is further above normal, in standard errors, than its limit, each look less its own average over NULLS worlds with no
decline and in its own spread there, as the mix of projects changes over the dates with nothing declining. Each watch's
limit is set alike, on NULLS more such worlds, so that it raises a false alarm in 5% of them over the whole watch: the
steps' over every step together, so watching many steps is paid for.

Then, over WORLDS worlds for each step holding SHARE or more of the total, that step's values rise steadily from the end
of what is normal to D more (in log) at the last date: how often each watch catches it, how far through the watch, and
how often the first step to raise an alarm is the one declining.

"real" is the same watch on the records as they are: which steps raise an alarm, the drifts the sources hold.

Rolling (2026-12-22, after every step of Taipei, the trees, the mines and Mapping raised an alarm on the records as they
are, so a fixed normal flags any drift): normal is instead the records of the ROLL looks before each look's records (at
least LEAST / 2, reaching further back where fewer), so the watch asks whether a step has turned worse lately rather
than whether it differs from its start. The same planted declines and the same 5% of false alarms on dealt worlds. Pass
mark, fixed before its first run: on the records as they are, fewer than half the steps alarm in at least three of the
four sources where every step did; and the 65% decline still caught by the steps in 50% of worlds or more at half the
steps tried or more.

Started (2026-12-22, after rolling left the same early alarms, which came before a rolling normal could differ): the
records read in order of when the step began, each kept only where it ended within FOLLOW of the steps' durations
of its start (the share FOLLOW of them), and none begun later than that before the record's last end, so every record
had the same time to end and the quick of work begun near either edge is not read first or last alone. The same
planted declines and false alarms; its pass mark, fixed before its first run, as rolling's.

Clustered (2026-12-22, after a review: dealt one by one, an agent's records no longer move together, so the worlds with
no decline are calmer than the records and a planted decline stands out more than it would; the flaw that took fault
tracing from 78-98% to 0-34%): each agent's level at a step dealt among the step's agents, its departure from it in each
quarter shuffled among its own quarters there, and what is left among the step's records (simulation.outcomes
clustered); a record with no one agent is its own group. Normal and the order as in the plain way. Pass mark, fixed
before its first run: the 65% decline still caught by the steps in 80% of worlds or more at three quarters or more of
the steps where the plain way caught it so, and the steps still ahead of the totals at most of those.

   py -m testing.forecasting.decline <dataset>|all [rolling|started|clustered]     writes the dataset's section of
                                                                data/prospectingclaude/decline.txt, the second way
                                                                under "<dataset> <way>\""""

import bisect
import math
import random
import statistics as st
import sys
from datetime import datetime

import preparation
from simulation import across
from simulation.dated import centred
from testing.agents.group_rating import DATASETS
from simulation.outcomes import PAPERWORK, clustered, load, residuals
from simulation.agent_view import expected, units
from simulation.progress import Progress

NULLS, WORLDS, BEFORE, LOOKS, SHARE, LEAST, RATE, ROLL, FOLLOW = 200, 60, 0.4, 24, 0.05, 100, 0.05, 6, 0.9
WAYS = ("rolling", "started", "clustered")
QUARTER = 91                                             # days, a group's spells in the clustered way
DECLINES = (0.2, 0.5)


class Watch:
    """One stream of records in order of time: what is normal, and how far each look is above it; normal the records
       before the start, or, rolling, those of the ROLL looks before each look's own."""

    def __init__(self, times, start, looks, rolling=False):
        edges = [bisect.bisect_right(times, t) for t in looks]
        self.n = bisect.bisect_right(times, start)
        self.spans = [(max(self.n, edges[k - 3] if k >= 3 else self.n), e) for k, e in enumerate(edges)]
        self.normals = [(0, self.n)] * len(edges)
        if rolling:
            back = lambda k, a: min(edges[k - 3 - ROLL] if k - 3 - ROLL >= 0 else 0, max(0, a - LEAST // 2))
            self.normals = [(back(k, a), a) for k, (a, _) in enumerate(self.spans)]
        self.on = self.n >= LEAST // 2

    def above(self, xs):
        """The standard errors above normal at each look, None where under 10 records are new."""
        total, squares, out = [0.0], [0.0], []
        for x in xs:
            total.append(total[-1] + x)
            squares.append(squares[-1] + x * x)
        for (a, b), (lo, hi) in zip(self.spans, self.normals):
            n, m = b - a, hi - lo
            if n < 10 or m < 10:
                out.append(None)
                continue
            mean = (total[hi] - total[lo]) / m
            sd = math.sqrt(max(0.0, (squares[hi] - squares[lo]) / m - mean * mean)) or 1.0
            out.append(((total[b] - total[a]) / n - mean) / (sd * math.sqrt(1 / n + 1 / m)))
        return out


def first_over(zs, limit):
    return next((k for k, z in enumerate(zs) if z is not None and z > limit), None)


def run(dataset, say, way=None):
    rolling = way == "rolling"
    metric, M = DATASETS[dataset], load(dataset)
    paper = PAPERWORK.get(dataset, ())
    work = [u for u in units(M, metric, field=None) if u[1] not in paper]
    ends = preparation.step_times(M)
    fore = expected(M, metric, [(p, s) for p, s, *_ in work], f"{dataset} {metric}")
    raw = [(p, s, None, str(ends[p, s][1]), math.log(v / fore[p, s])) for p, s, _, _, v in work
           if fore.get((p, s), 0) > 0 and (p, s) in ends]
    if way == "started":
        day = lambda t: datetime.fromisoformat(str(t)[:10]).toordinal()
        took = {(p, s): day(ends[p, s][1]) - day(ends[p, s][0]) for p, s, *_ in raw}
        follow = sorted(took.values())[int(FOLLOW * (len(took) - 1))]
        last = max(day(ends[k][1]) for k in took)
        raw = [(p, s, None, str(ends[p, s][0]), e) for p, s, _, _, e in raw
               if took[p, s] <= follow and day(ends[p, s][0]) <= last - follow]
    count = {}
    for r in raw:
        count[r[1]] = count.get(r[1], 0) + 1
    raw = sorted((r for r in centred(raw) if count[r[1]] >= LEAST), key=lambda r: (r[3], r[:2]))
    if not raw:
        say(f"{dataset}: no step with {LEAST} records")
        return
    times = [r[3] for r in raw]
    start = times[int(BEFORE * len(times))]
    rest = times[int(BEFORE * len(times)):]
    looks = [rest[min(len(rest) - 1, (k + 1) * len(rest) // LOOKS)] for k in range(LOOKS)]
    place = {}                                           # step: its records, as places in raw
    for k, r in enumerate(raw):
        place.setdefault(r[1], []).append(k)
    watches = {s: w for s, ks in place.items() if (w := Watch([times[k] for k in ks], start, looks, rolling)).on}
    of = {}
    for k, r in enumerate(raw):
        of.setdefault(r[0], []).append(k)
    size = [fore[r[:2]] for r in raw]
    projects = sorted(of.values(), key=lambda ks: times[ks[-1]])
    whole = Watch([times[ks[-1]] for ks in projects], start, looks, rolling)
    share = {s: sum(size[k] for k in ks) / sum(size) for s, ks in place.items()}
    position = [k / len(raw) for k in range(len(raw))]

    def read(xs):
        """({step: its looks}, the projects' looks), the records' values given."""
        value = [f * math.exp(x) for f, x in zip(size, xs)]
        totals = [math.log(sum(value[k] for k in ks) / sum(size[k] for k in ks)) for ks in projects]
        return {s: w.above([xs[k] for k in place[s]]) for s, w in watches.items()}, whole.above(totals)

    if way == "clustered":
        doer = {(p, s): who for p, s, who, *_ in units(M, metric)}     # the one agent of each project step
        day = lambda t: datetime.fromisoformat(str(t)[:10]).toordinal()
        groups = [doer.get(r[:2], r[:2]) for r in raw]
        spells = [day(r[3]) // QUARTER for r in raw]

    def dealt(seed):
        rng, xs = random.Random(seed), [0.0] * len(raw)
        if way == "clustered":
            return clustered([r[1] for r in raw], groups, [r[4] for r in raw], rng, spells)
        for s, ks in place.items():
            v = [raw[k][4] for k in ks]
            rng.shuffle(v)
            for k, x in zip(ks, v):
                xs[k] = x
        return xs

    top = lambda zs: max((z for z in zs if z is not None), default=-math.inf)
    tested = sorted((s for s in watches if share[s] >= SHARE), key=lambda s: -share[s])
    bar = Progress(f"{dataset} worlds", 2 * NULLS + len(tested) * len(DECLINES) * WORLDS)
    seen = {}                                            # (step, None the projects, look): its readings, none declining
    for n in range(NULLS):
        bar.step()
        steps, total = read(dealt(f"usual {n}"))
        for s, zs in (*steps.items(), (None, total)):
            for k, z in enumerate(zs):
                if z is not None:
                    seen.setdefault((s, k), []).append(z)
    usual = {at: (st.fmean(v), st.pstdev(v) or 1.0) for at, v in seen.items()}

    def judged(xs):
        """read, each look against its usual."""
        steps, total = read(xs)
        less = lambda s, zs: [None if z is None else (z - usual[s, k][0]) / usual[s, k][1] for k, z in enumerate(zs)]
        return {s: less(s, zs) for s, zs in steps.items()}, less(None, total)

    high = [[], []]
    for n in range(NULLS):
        bar.step()
        steps, total = judged(dealt(f"null {n}"))
        high[0].append(max(map(top, steps.values())))
        high[1].append(top(total))
    limit = [sorted(v)[math.ceil((1 - RATE) * NULLS) - 1] for v in high]
    say(f"{dataset} {metric}{f', normal the {ROLL} looks before' if rolling else ''}"
        f"{f', by when begun, each with {follow} days to end' if way == 'started' else ''}"
        f"{', each agent dealt with its level and quarterly spells kept' if way == 'clustered' else ''}: "
        f"{len(raw)} records at "
        f"{len(watches)} steps, {len(projects)} projects; an alarm at "
        f"{limit[0]:.1f} standard errors for the steps together, {limit[1]:.1f} for the projects")
    for most in DECLINES:
        say(f"  a decline to {math.exp(most) - 1:.0%} longer by the last date")
        for s in tested:
            caught, named = [[], []], []
            for w in range(WORLDS):
                bar.step()
                xs = dealt(f"{s} {w}")
                for k in place[s]:
                    xs[k] += most * max(0.0, (position[k] - BEFORE) / (1 - BEFORE))
                steps, total = judged(xs)
                first = {t: at for t, zs in steps.items() if (at := first_over(zs, limit[0])) is not None}
                caught[0].append(min(first.values(), default=None))
                caught[1].append(first_over(total, limit[1]))
                if first:
                    named.append(first.get(s) == min(first.values()))
            cell = lambda v: (f"{sum(x is not None for x in v) / len(v):.0%}" + (
                f", {(st.median(x for x in v if x is not None) + 1) / LOOKS:.0%} through" if any(
                    x is not None for x in v) else ""))
            say(f"    {s} ({share[s]:.0%} of the total): the steps catch it in {cell(caught[0])}, "
                f"{f'the right step first in {st.fmean(named):.0%}' if named else 'none named'}; the projects in "
                f"{cell(caught[1])}")
    steps, total = judged([r[4] for r in raw])
    real = {s: at for s, zs in steps.items() if (at := first_over(zs, limit[0])) is not None}
    at = first_over(total, limit[1])
    say(f"  real: {len(real)} of {len(watches)} steps raise an alarm"
        + (": " + ", ".join(f"{s} ({share[s]:.0%}) {(k + 1) / LOOKS:.0%} through" for s, k in
                            sorted(real.items(), key=lambda x: x[1])[:8]) if real else "")
        + f"; the projects {'none' if at is None else f'{(at + 1) / LOOKS:.0%} through'}")


def main(which, way=None):
    if which not in ("all", *DATASETS):
        sys.exit(f"decline: {which} is not one of {', '.join(DATASETS)}")
    if which == "mimic-iv-hospital":
        sys.exit("decline: the hospital's dates are shifted, so nothing can be watched over them")
    for dataset in DATASETS:
        if dataset != "mimic-iv-hospital" and which in ("all", dataset):
            with across("decline.txt", f"{dataset} {way}" if way else dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True), way)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] not in WAYS:
        sys.exit(f"decline: {sys.argv[2]} is not one of {', '.join(WAYS)}")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
