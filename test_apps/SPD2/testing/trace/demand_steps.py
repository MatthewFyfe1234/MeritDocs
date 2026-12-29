"""Whether the work under way forecasts which skills will be needed (2026-12-22), testing.trace.demand's question for any
source with dated steps, the steps standing for the skills and a project's first record for its award (Washington's
own test reads the awards and the intents filed, which only its importer holds). At the start of each quarter from the
third year of the record, for each step with EACH or more starts a quarter on average, the projects that will start it in
the quarter:

   the work under way   each project begun and without the step so far, at the chance that such a one starts it
                        within a quarter: by its age since its first record (quarters, to OLDEST), learnt from the
                        quarters already over, mixed with the step's at that age at h / (h + k); with the starts on
                        projects not yet begun taken as last year's same quarter's
   last quarter         as many as started in it
   last year            as many as in the same quarter a year before
   both                 last year's, times this year's last quarter over the same one a year before
   under way and last   (2026-12-22, after the work under way led in Washington and last quarter elsewhere) the two
   quarter              together, their geometric mean
   under way, corrected the work under way times last quarter's starts over what it forecast for last quarter, so a
                        step it reads too high or too low is put right by its latest miss

The average miss in log, each less last year's with its 95% interval over the quarters resampled, the last two less
last quarter's as well. No shortage is recorded anywhere, so this is the work to come and not whether anyone was short.

Pass mark, fixed before the first run: the work under way beats last year's, its interval below zero; reported as found.
For the last two, fixed before their first run: either beats last quarter's, its interval below zero, in three of the
four sources read or more.

   py -m testing.trace.demand_steps <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/demand-steps.txt"""

import math
import statistics as st
import sys

import preparation
from business.implementation.contexts import CONTEXT_K
from simulation import across
from simulation.outcomes import PAPERWORK, load
from simulation.progress import Progress
from simulation.scoring import interval

EACH, OLDEST, SKIP = 30, 12, 8                           # SKIP: the record's first quarters, read only as a past
WAYS = ("the work under way", "last quarter", "last year", "both", "under way and last quarter",
        "under way, corrected")
SOURCES = ("washington", "nyc-trees", "scales", "msha", "taipei", "sf-buildings",
           "cincinnati-fleet", "llm-training")                     # the last two 2026-12-23


def quarter(t):
    return t.year * 4 + (t.month - 1) // 3


def run(dataset, say):
    M = load(dataset)
    times = preparation.step_times(M)
    began, starts = {}, {}                               # project: its first quarter; (project, step): its quarter
    for (p, s), (a, _) in times.items():
        q = quarter(a)
        began[p] = min(began.get(p, q), q)
        if s not in PAPERWORK.get(dataset, ()):
            starts[p, s] = q
    first, last = min(began.values()), max(began.values())
    quarters = list(range(first, last + 1))
    count = {}
    for (p, s), q in starts.items():
        count[s, q] = count.get((s, q), 0) + 1
    reading = [q for q in quarters[SKIP:] if q - 5 >= first]
    steps = sorted({s for _, s in starts if sum(count.get((s, q), 0) for q in reading) >= EACH * len(reading)})
    fresh = {}                                           # (step, quarter): starts on projects begun within the quarter
    for (p, s), q in starts.items():
        if began[p] == q:
            fresh[s, q] = fresh.get((s, q), 0) + 1
    by_began = sorted((q, p) for p, q in began.items())
    seen, wide, got, hoped = {}, {}, {}, {}              # hoped: (step, quarter): the work under way's forecast
    bar = Progress(f"{dataset} quarters", len(quarters))
    for q in quarters:
        bar.step()
        here = []                                        # (step, age, whether it starts the step this quarter)
        for b, p in by_began:
            if b >= q:
                break
            age = q - b
            if age > OLDEST:
                continue
            for s in steps:
                at = starts.get((p, s))
                if at is None or at >= q:
                    here.append((s, age, at == q))
        hope = {s: float(fresh.get((s, q - 4), 0)) for s in steps}
        for s, age, _ in here:
            n, k = seen.get((s, age), (0, 0))
            m, j = wide.get(s, (0, 0))
            w = n / (n + CONTEXT_K)
            hope[s] += w * (k / n if n else 0.0) + (1 - w) * (j / m if m else 0.0)
        for s in steps:
            hoped[s, q] = hope[s]
        if q in reading:
            for s in steps:
                a, before, year, then = (count.get((s, q - k), 0) for k in (0, 1, 4, 5))
                if min(a, before, year, then) > 0 and hope[s] > 0 and hoped.get((s, q - 1), 0) > 0:
                    got.setdefault(q, {})[s] = (a, {"the work under way": hope[s], "last quarter": before,
                                                    "last year": year, "both": year * before / then,
                                                    "under way and last quarter": math.sqrt(hope[s] * before),
                                                    "under way, corrected": hope[s] * before / hoped[s, q - 1]})
        for s, age, came in here:                        # the quarter over, learnt from for the next
            n, k = seen.get((s, age), (0, 0))
            seen[s, age] = (n + 1, k + came)
            m, j = wide.get(s, (0, 0))
            wide[s] = (m + 1, j + came)
    cases = list(got.values())
    if len(cases) < 8 or not steps:
        say(f"{dataset}: {len(cases)} quarters with {len(steps)} steps of {EACH}+ starts a quarter, too few")
        return
    miss = lambda way, cs: st.fmean(abs(math.log(a / f[way])) for c in cs for a, f in c.values())
    say(f"{dataset}: {len(began)} projects, {len(steps)} steps of {EACH}+ starts a quarter, {len(cases)} quarters "
        f"read; the starts at each step forecast at each quarter's opening")
    found = None
    for way in WAYS:
        line = f"  {way}: an average miss of {math.exp(miss(way, cases)) - 1:.0%}"
        if way != "last year":
            less = lambda cs: miss(way, cs) - miss("last year", cs)
            lo, hi = interval(cases, less)
            line += f"; less last year's {less(cases):+.3f} in log ({lo:+.3f} to {hi:+.3f})"
            if way == WAYS[0]:
                found = hi < 0
        if way in WAYS[4:]:
            less = lambda cs: miss(way, cs) - miss("last quarter", cs)
            lo, hi = interval(cases, less)
            line += f"; less last quarter's {less(cases):+.3f} ({lo:+.3f} to {hi:+.3f})"
        say(line)
    for s in steps:
        mine = [{s: x[s]} for x in cases if s in x]
        if not mine:                                     # (2026-12-23) a step no quarter read forecasts
            say(f"    {s}: no quarter read")
            continue
        say(f"    {s} ({st.fmean(x[s][0] for x in mine):.0f} a quarter): " + ", ".join(
            f"{way} {math.exp(miss(way, mine)) - 1:.0%}" for way in WAYS))
    say(f"  pass mark (the work under way beats last year's, its interval below zero): "
        f"{'passed' if found else 'not passed'}")


def main(which):
    if which not in ("all", *SOURCES):
        sys.exit(f"demand_steps: {which} is not one of {', '.join(SOURCES)}")
    for dataset in SOURCES:
        if which in ("all", dataset):
            with across("demand-steps.txt", dataset, list(SOURCES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
