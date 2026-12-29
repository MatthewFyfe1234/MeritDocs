"""Verification against the number of parties (2026-12-18), for TBP's verification cost: whether the time of a project's
checks grows with the pairs of its parties (p squared) or with the parties alone (p). Each dataset's checking steps
(CHECKS), each step's days against the parties the project brings, both on log scales, fitted together with the levels
named (testing.agents.learning slope), with its 95% interval resampled by the cluster named. A slope near 2 is checks
growing pair by pair, near 1 with each party, near 0 not at all.

   washington   Collect affidavits and Close against the firms on the project (the agents of its work steps), the
                contract amount's band (a doubling) and the year held, resampled by agency. Its affidavits go to one
                state record (L&I's), so this is the shared-record case, and the days are the wait for the last
                filing, not the effort of checking
   nyc-parks    Procure against the funders' kinds (FUNDERS: one source, or two or more), the funding's band and the
                year held, resampled by project. The funders are grouped in the source, so only one against two or
                more is read
   scales       Serve the defendant against the parties to the case (plaintiffs and defendants), the case type and
                the year held, resampled by judge

The time is each dataset's metric (MEASURED: days, the courts' duration in days). The days are elapsed, so a step's days hold waiting as well as checking; steps of 0 days are left out, as their log is
not read.

   py -m testing.trace.verification <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/verification.txt"""

import math
import statistics as st
import sys

from simulation import across
from testing.agents.learning import slope
from simulation.outcomes import MEASURED, PAPERWORK, at_step, described, first, load

FUNDERS = {"Mayoral": 1, "Elected officials": 1, "Mayoral and elected": 2, "With federal, state or private": 2}


def firms(M, dataset):
    """{project: the agents of its work steps}."""
    out = {}
    for r in M["trace"]:
        if r.agents and r.step not in PAPERWORK.get(dataset, ()):
            out.setdefault(r.project, set()).update(r.agents)
    return {p: len(v) for p, v in out.items()}


def band(x):
    return None if not isinstance(x, (int, float)) or x <= 0 else round(math.log2(x))


CHECKS = {
    "washington": {"steps": ("affidavits", "close"), "parties": firms, "party": "firms",
                   "held": lambda M, p: band(described(M, p, "contract amount")),
                   "by": lambda M: (lambda m: lambda p: m.get(p))(at_step(M, "bid")), "cluster": "agency"},
    "nyc-parks": {"steps": ("procure",), "party": "funders' kinds",
                  "parties": lambda M, d: {p: FUNDERS[v] for p in M["selections"]
                                           if (v := described(M, p, "funders")) in FUNDERS},
                  "held": lambda M, p: (band(described(M, p, "funding")), described(M, p, "borough")),
                  "by": lambda M: lambda p: p, "cluster": "project"},
    "scales": {"steps": ("serve",), "party": "parties",
               "parties": lambda M, d: {p: n for p in M["selections"]
                                        if (n := (described(M, p, "plaintiffs") or 0)
                                            + (described(M, p, "defendants") or 0)) >= 2},
               "held": lambda M, p: described(M, p, "case type"),
               "by": lambda M: (lambda m: lambda p: m.get(p))(at_step(M, "close")), "cluster": "judge"}}


def run(dataset, say):
    M = load(dataset)
    c = CHECKS[dataset]
    parties, time, by = c["parties"](M, dataset), first(M), c["by"](M)
    days = {}
    for r in M["trace"]:
        if r.metric == MEASURED[dataset]["metric"] and r.step in c["steps"] and isinstance(r.value, (int, float)):
            days[(r.project, r.step)] = days.get((r.project, r.step), 0) + r.value
    say(f"{dataset}: the days of each checking step against the {c['party']}, log on log, the year and its band held, "
        f"resampled by {c['cluster']}; 95% intervals")
    for step in c["steps"]:
        rows = [(by(p), math.log(parties[p]), math.log(v), time[p][:4], c["held"](M, p))
                for (p, s), v in sorted(days.items()) if s == step and v > 0 and p in parties and p in time
                and by(p) is not None and parties[p] >= 1]
        if len(rows) < 100:
            say(f"  {step}: {len(rows)} projects, too few")
            continue
        who, x, y, year, held = zip(*rows)
        b, lo, hi = slope(x, y, who, year, held)
        counts = sorted({round(math.exp(v)) for v in x})
        cut = [k for k in counts if sum(round(math.exp(v)) == k for v in x) >= 30][:6]
        medians = ", ".join(f"{k} {st.median(math.exp(yy) for xx, yy in zip(x, y) if round(math.exp(xx)) == k):.0f}"
                            for k in cut)
        say(f"  {step}: {len(rows)} projects, {len(set(who))} {c['cluster']}s, a median "
            f"{st.median(math.exp(v) for v in x):.0f} {c['party']}; slope {b:+.2f} ({lo:+.2f} to {hi:+.2f}); median "
            f"days by {c['party']}, unheld: {medians}")


def main(which):
    if which not in ("all", *CHECKS):
        sys.exit(f"verification: {which} is not one of {', '.join(CHECKS)}")
    for dataset in CHECKS:
        if which in ("all", dataset):
            with across("verification.txt", dataset, list(CHECKS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
