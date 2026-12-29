"""A practice's spread planted across a dataset's real agents (2026-12-22): whether the trace gives back its curve and
its order, as the hospital's restrictive transfusion was read (testing.diffusion.transfusion), where no source holds a spread
with a known answer. The agents and their work as recorded: each agent's projects, dated by their first record, agents
with MIN or more. ADOPT of them take the practice up, each at a date on a logistic curve over the record (half adopted
at MIDDLE of it, its slope STEEP), the larger agents (by projects) first, with noise (ORDER, the share of the order the
size sets). From its date each adopter's work records the practice on RECORDED of its projects, as records name a
method on some forms and not others.

Read as the real test reads it: an agent's date of adoption is its first project recording the practice.

   curve      the share of the agents working in each of PERIODS periods who have adopted by then, read against
              planted, the largest gap in points
   order      the read dates against the planted, a rank correlation over the adopters read
   size       the read dates against the agents' size, against the planted dates' own (the order's cause recovered)
   missed     adopters never read, having no project recorded with the practice

Over WORLDS worlds of each RECORDED. Pass mark, fixed before the first run: recorded on every project, the curve within
5 points and the order +0.9 or more; at a fifth, reported as found.

   py -m testing.planted.spread_planted <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/spread-planted.txt"""

import math
import random
import statistics as st
import sys
from datetime import datetime

from simulation import across
from simulation.outcomes import first, load
from simulation.progress import Progress
from simulation.scoring import spearman

MIN, WORLDS, PERIODS = 10, 40, 10
ADOPT, MIDDLE, STEEP, ORDER = 0.6, 0.5, 10.0, 0.5
RECORDED = (1.0, 0.5, 0.2)
DATASETS = ("washington", "scales", "hot")


def work(M):
    """{agent: the days its projects began, in order}."""
    time = first(M)
    day = {p: datetime.fromisoformat(t[:10]).toordinal() for p, t in time.items()}
    by = {}
    for r in M["trace"]:
        if r.agents and r.project in day:
            for a in r.agents:
                by.setdefault(a, set()).add((day[r.project], r.project))
    return {a: sorted(v) for a, v in by.items() if len(v) >= MIN}


def logistic_day(u, start, end):
    """The day by which a share u of adopters have adopted, on the curve."""
    u = min(max(u, 1e-6), 1 - 1e-6)
    return start + (end - start) * (MIDDLE + math.log(u / (1 - u)) / STEEP)


def curve(dates, active, cuts):
    """[the share adopted among the agents working in each period], dates {agent: day adopted}."""
    out = []
    for lo, hi in zip(cuts, cuts[1:]):
        on = [a for a, ds in active.items() if any(lo <= d < hi for d in ds)]
        out.append(sum(a in dates and dates[a] < hi for a in on) / len(on) if on else None)
    return out


def run(dataset, say):
    M = load(dataset)
    agents = work(M)
    names = sorted(agents)
    days = {a: [d for d, _ in v] for a, v in agents.items()}
    start, end = min(min(v) for v in days.values()), max(max(v) for v in days.values())
    cuts = [start + (end - start) * k / PERIODS for k in range(PERIODS)] + [end + 1]
    size = {a: len(agents[a]) for a in names}
    say(f"{dataset}: {len(names)} agents with {MIN}+ projects, {sum(size.values())} projects; {ADOPT:.0%} adopting on "
        f"a logistic curve, half by {MIDDLE:.0%} of the record, the larger first ({ORDER:.0%} of the order); {WORLDS} "
        f"worlds each")
    bar = Progress(f"{dataset} worlds", len(RECORDED) * WORLDS)
    told = {}
    for share in RECORDED:
        gaps, orders, sizes, truths, missed = [], [], [], [], []
        for w in range(WORLDS):
            bar.step()
            rng = random.Random(f"{dataset} {share} {w}")
            adopters = rng.sample(names, round(ADOPT * len(names)))
            rank = {a: k for k, a in enumerate(sorted(adopters, key=lambda a: -size[a]))}
            noise = sorted(adopters, key=lambda a: ORDER * rank[a] / len(adopters) + (1 - ORDER) * rng.random())
            planted = {a: logistic_day((k + 0.5) / len(noise), start, end) for k, a in enumerate(noise)}
            read = {}
            for a, at in planted.items():
                hit = next((d for d in days[a] if d >= at and rng.random() < share), None)
                if hit is not None:
                    read[a] = hit
            gaps.append(max((abs(x - y) for x, y in zip(curve(planted, days, cuts), curve(read, days, cuts))
                             if x is not None), default=0.0))
            both = sorted(read)
            if len(both) >= 5:
                orders.append(spearman([planted[a] for a in both], [read[a] for a in both]))
                sizes.append(spearman([-size[a] for a in both], [read[a] for a in both]))
                truths.append(spearman([-size[a] for a in both], [planted[a] for a in both]))
            missed.append(1 - len(read) / len(planted))
        told[share] = (st.fmean(gaps), st.fmean(orders) if orders else None)
        say(f"  recorded on {share:.0%} of its projects: the curve's largest gap {100 * st.fmean(gaps):.1f} points "
            f"(worst {100 * max(gaps):.1f}); order {st.fmean(orders):+.2f}; size against the read dates "
            f"{st.fmean(sizes):+.2f}, against the planted {st.fmean(truths):+.2f}; adopters missed "
            f"{100 * st.fmean(missed):.0f}%")
    gap, order = told[1.0]
    ok = gap <= 0.05 and order is not None and order >= 0.9
    say(f"  pass mark (recorded on every project: the curve within 5 points, the order +0.9 or more): "
        f"{'passed' if ok else 'not passed'}")


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"spread_planted: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("spread-planted.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
