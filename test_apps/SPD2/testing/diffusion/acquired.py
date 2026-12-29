"""Harm that develops in care (2026-12-26, for the SNN paper's opening: data/mimic-iv-hospital/SNN.md 29 to 32).
The harm is read from the records the build already holds (SOURCES: simulation.fluids kidney, the stay's peak
creatinine 1.5 times its value at arrival or 0.3 mg/dL above it), and every rate is set against the rate expected
among like cases (simulation.outcomes expected_outcome: the dataset's case type and size band, with its held factors).
Each reading is an association the records show, not a cause.

   risk     each exposure (SOURCES' exposure, a categorical metric's value) given to LEAST or more projects, its
            harm rate less the expected, with a bootstrap interval. Pass mark, fixed before its first run (SNN.md
            29): SOURCES' watched exposures' excesses above zero, their intervals above zero, and above the median
            exposure's.
   cost     the stay's own measure (the dataset's metric, its records summed) and its bad outcome, harmed against
            not, each less the expected. Pass mark (SNN.md 30): the harmed a median DAYS or more longer, its
            interval above zero, and their outcome excess above zero.
   units    each unit (SOURCES' unit) with LEAST or more projects, its harm rate less the expected; the spread of
            the units' excesses against SHUFFLES shuffles of the units among those projects. Pass mark (SNN.md 31):
            above 95% of the shuffles.
   years    each unit's excess by band (SOURCES' band), the units with PAIRED or more in both bands of a consecutive
            pair; the rank correlation of one band's excess with the next's, pooled. Pass mark (SNN.md 32): +0.3 or
            more over 2 or more pairs.

   py -m testing.diffusion.acquired <dataset> risk|cost|units|years     writes the dataset's section of
                                                                 data/prospectingclaude/acquired.txt"""

import random
import statistics as st
import sys
from collections import Counter

from simulation import across
from simulation.fluids import kidney
from testing.forecasting.lineage import spread_against_shuffles
from simulation.outcomes import OUTCOMES, expected_outcome, load, outcome
from simulation.scoring import interval, median, spearman

# for each dataset: the harm, the exposure's metric and the exposures watched, the unit's metric, the band's
# descriptor, and what the stay's own measure is called
SOURCES = {"mimic-iv-hospital": {"harm": "a kidney injury", "exposure": "first antibiotic",
                                 "watched": ("Vancomycin", "Piperacillin"), "unit": "ICU unit",
                                 "band": "year band", "measure": "days"}}
LEAST, SHUFFLES, PAIRED, DAYS = 50, 1000, 20, 1


def harmed(M, dataset):
    """{project: 1 where the records show the harm, else 0}."""
    return kidney(M, dataset)


def excess(M, dataset, got, by):
    """{group: (its mean less the mean expected among like cases, its projects' excesses)}, over the projects got
       covers that by names a group for."""
    expected = expected_outcome(M, dataset, got)
    out = {}
    for p, y in got.items():
        if (g := by.get(p)) is not None:
            out.setdefault(g, []).append(y - expected[p])
    return out


def valued(M, metric):
    """{project: its records' values of the metric, summed}: the stay's own measure, which accumulates by step."""
    out = {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            out[r.project] = out.get(r.project, 0) + r.value
    return out


def shares(rows):
    """A list of 0/1 excesses as a share, with its 95% interval."""
    return st.fmean(rows), interval(rows, st.fmean)


def risk(M, c, dataset, say):
    got = harmed(M, dataset)
    by = {r.project: r.value for r in M["trace"] if r.metric == c["exposure"] and r.project in got}
    rows = excess(M, dataset, got, by)
    say(f"{sum(got.values())} of {len(got)} with {c['harm']} ({st.fmean(got.values()):.1%}); by {c['exposure']}, the "
        f"share with it less the share expected among like cases (95% interval), for {LEAST} or more:")
    kept = {}
    for name, rs in sorted(rows.items(), key=lambda kv: -len(kv[1])):
        if len(rs) >= LEAST:
            share, span = shares(rs)
            kept[name] = (share, span)
            say(f"  {name} ({len(rs)}): {share:+.1%} ({span[0]:+.1%} to {span[1]:+.1%})")
    middle = median([v[0] for v in kept.values()])
    say(f"the median of the {len(kept)} read: {'-' if middle is None else f'{middle:+.1%}'}")
    held = [kept[w][0] > 0 and kept[w][1][0] > 0 and kept[w][0] > middle for w in c["watched"] if w in kept]
    say(f"pass mark {' and '.join(c['watched'])} above zero, their intervals above zero, and above the median: "
        f"{'not readable' if len(held) < len(c['watched']) else 'passed' if all(held) else 'not passed'}")


def cost(M, c, dataset, say):
    got = harmed(M, dataset)
    stay = valued(M, OUTCOMES[dataset]["metric"])
    bad = outcome(M, dataset)
    say(f"{sum(got.values())} of {len(got)} with {c['harm']}; each less its like cases' expectation, harmed against "
        f"not")
    found = {}
    for label, values, take, fmt in ((f"the stay's {c['measure']}", stay, median, "{:+.2f}"),
                                     ("the bad outcome", bad, st.fmean, "{:+.1%}")):
        shared = {p: v for p, v in values.items() if p in got}
        expected = expected_outcome(M, dataset, shared)
        split = {}
        for p, v in shared.items():
            split.setdefault(got[p], []).append(v - expected[p])
        if len(split) < 2:
            say(f"  {label}: all on one side, not readable")
            continue
        a, b = split[1], split[0]
        span = interval(a, take)
        found[label] = (take(a), span)
        say(f"  {label}: harmed {fmt.format(take(a))} ({fmt.format(span[0])} to {fmt.format(span[1])}, n {len(a)}), "
            f"not harmed {fmt.format(take(b))} (n {len(b)})")
    long = found.get(f"the stay's {c['measure']}")
    worse = found.get("the bad outcome")
    held = long and worse and long[0] >= DAYS and long[1][0] > 0 and worse[0] > 0
    say(f"pass mark the harmed a median {DAYS} {c['measure']} or more longer, its interval above zero, and their "
        f"outcome excess above zero: {'not readable' if len(found) < 2 else 'passed' if held else 'not passed'}")


def units(M, c, dataset, say):
    got = harmed(M, dataset)
    by = {r.project: r.value for r in M["trace"] if r.metric == c["unit"] and r.project in got}
    rows = excess(M, dataset, got, by)
    say(f"{len(by)} projects with a {c['unit']}; each unit's share with {c['harm']} less the expected, for {LEAST} "
        f"or more:")
    kept = {u: rs for u, rs in rows.items() if len(rs) >= LEAST}
    for u, rs in sorted(kept.items(), key=lambda kv: -st.fmean(kv[1])):
        share, span = shares(rs)
        say(f"  {u} ({len(rs)}): {share:+.1%} ({span[0]:+.1%} to {span[1]:+.1%})")
    if len(kept) < 2:
        say("pass mark: not readable")
        return
    pool = [(u, v) for u, rs in kept.items() for v in rs]
    found, beat, _, typical = spread_against_shuffles(pool, random.Random(0))
    say(f"the {len(kept)} units' excesses spread {found:.3f}, above {beat:.0%} of {SHUFFLES} shuffles of the units "
        f"among their projects, whose median spread is {typical:.3f}")
    say(f"pass mark above 95% of the shuffles: {'passed' if beat > 0.95 else 'not passed'}")


def years(M, c, dataset, say):
    from simulation.outcomes import described
    got = harmed(M, dataset)
    unit = {r.project: r.value for r in M["trace"] if r.metric == c["unit"] and r.project in got}
    band = {p: described(M, p, c["band"]) for p in got}
    rows = excess(M, dataset, got, {p: (unit[p], band[p]) for p in unit if band.get(p)})
    bands = sorted({b for _, b in rows})
    say(f"each unit's excess by {c['band']}, the units with {PAIRED} or more in both bands of a pair:")
    pairs, pooled = 0, []
    for a, b in zip(bands, bands[1:]):
        both = sorted({u for u, _ in rows if (u, a) in rows and (u, b) in rows
                       and len(rows[(u, a)]) >= PAIRED and len(rows[(u, b)]) >= PAIRED})
        if len(both) < 3:
            say(f"  {a} to {b}: {len(both)} units in both, too few")
            continue
        found = [(st.fmean(rows[(u, a)]), st.fmean(rows[(u, b)])) for u in both]
        rho = spearman(*zip(*found))
        pairs += 1
        pooled += found
        say(f"  {a} to {b}: {len(found)} units, {'-' if rho is None else f'{rho:+.2f}'}; "
            + ", ".join(f"{x:+.0%} then {y:+.0%}" for x, y in found))
    rho = spearman(*zip(*pooled)) if len(pooled) >= 3 else None
    say(f"pooled over {pairs} pairs, {len(pooled)} unit-pairs: {'-' if rho is None else f'{rho:+.2f}'}")
    say(f"pass mark +0.3 or more over 2 or more pairs: "
        f"{'not readable' if pairs < 2 or rho is None else 'passed' if rho >= 0.3 else 'not passed'}")


MODES = {"risk": risk, "cost": cost, "units": units, "years": years}


def main(dataset, mode):
    if dataset not in SOURCES or mode not in MODES:
        sys.exit(f"acquired: one of {', '.join(SOURCES)}, then {' or '.join(MODES)}")
    M = load(dataset)
    with across("acquired.txt", f"{dataset} {mode}", [f"{d} {k}" for d in SOURCES for k in MODES]):
        MODES[mode](M, SOURCES[dataset], dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
