"""The rater as the control's agent (2026-12-30, data/nyc-parks/testing-ideas.md, The rater as the control's agent). The
works' outcome, acceptable after, is the share of the park's inspections rated acceptable in the year after the
construction (importers.import_nyc_parks), its descriptor acceptable before the share in the year before. The
inspection is Control on the project's product, and its inspectors differ widely in how often they rate a park
unacceptable (4% to 27% among the busiest). Does the change from before to after follow the change in who inspected?

Each project with both shares, its inspections read again by the importer's rule (overall condition rated A or U, the
site open or partly closed): each inspector's strictness, the share they rate unacceptable over all their inspections
less the project's own parks; the strictness before and after, the mean over the inspections in each year. The rank
correlation of the change in the share acceptable with the change in strictness, against SHUFFLES shuffles of the
strictness changes among the projects (p, two-sided); and the share of the change's variance the strictness carries
(r squared). Where the outcome reads the raters, the correlation is below zero and the outcome wants the rater held.

   py -m testing.sources.nyc_parks.raters nyc-parks     writes data/nyc-parks/prospectingclaude/raters.txt
   py -m testing.sources.nyc_parks.raters nyc-parks context     the raters as a context (see context)"""

import csv
import random
import statistics as st
import sys
from collections import defaultdict
from datetime import date, timedelta

import business
from importers.import_nyc_parks import INSPECTIONS, PROJECTS, YEAR
from simulation import results
from simulation.scoring import spearman

DATASET = "nyc-parks"
SHUFFLES = 1000


def inspections():
    """[(park, day, acceptable, inspector)], the rated inspections by the importer's rule."""
    print("reading the inspections", file=sys.stderr, flush=True)
    out = []
    for x in csv.DictReader(open(INSPECTIONS, encoding="utf-8")):
        if x["overall_condition"] in ("A", "U") and x["date"] and x["inspector"] \
                and (not x["closed"] or x["closed"].startswith("Partial")):
            out.append((x["prop_id"].split("-")[0], x["date"][:10], x["overall_condition"] == "A", x["inspector"]))
    return out


def parks_of():
    """{project: {park}} from the tracker's rows."""
    out = defaultdict(set)
    for r in csv.DictReader(open(PROJECTS, encoding="utf-8")):
        if r["parkid"]:
            out[r["trackerid"]].add(r["parkid"])
    return out


def years(M):
    """{project: ((share acceptable, strictness) the year before, the same the year after)}."""
    construct = {r.project: (str(r.time)[:10], r.value) for r in M["trace"]
                 if r.step == "construct" and r.metric == "days" and r.time}
    has_after = {r.project for r in M["trace"] if r.metric == "acceptable after"}
    parks, rows = parks_of(), inspections()
    by_park = defaultdict(list)
    totals = defaultdict(lambda: [0, 0])                 # inspector -> [unacceptable, rated]
    on_park = defaultdict(lambda: [0, 0])                # (inspector, park) -> [unacceptable, rated]
    for park, day, ok, who in rows:
        by_park[park].append((day, ok, who))
        totals[who][0] += not ok
        totals[who][1] += 1
        on_park[(who, park)][0] += not ok
        on_park[(who, park)][1] += 1
    shift = lambda d, n: (date.fromisoformat(d) + timedelta(days=n)).isoformat()
    out = {}
    for p in sorted(has_after & set(construct)):
        start, days = construct[p]
        end = shift(start, int(round(days)))
        mine = parks.get(p, set())

        def strictness(who):                             # the inspector's share unacceptable, the project's parks out
            u, n = totals[who]
            for k in mine:
                u, n = u - on_park[(who, k)][0], n - on_park[(who, k)][1]
            return u / n if n >= 20 else None

        def year(a, b):
            got = [(ok, strictness(who)) for k in mine for d, ok, who in by_park.get(k, ()) if a < d <= b]
            got = [(ok, s) for ok, s in got if s is not None]
            return (sum(ok for ok, _ in got) / len(got), st.mean(s for _, s in got)) if got else None

        before, after = year(shift(start, -YEAR), shift(start, -1)), year(end, shift(end, YEAR))
        if before and after:
            out[p] = (before, after)
    return out


def context():
    """The raters as a context on acceptable after (2026-12-30, after the change in strictness went with the change in
       the share acceptable, -0.27, 6% of its variance). The mean strictness of the inspections in the year after,
       in thirds over the projects, read at construct, with the fallback (simulation.contexting explore), against a
       run without context made alongside. The raters are known only as they rate, so this holds the rater in the
       outcome rather than forecasting: how much of the outcome's error the raters carry. Writes the explore's
       output to the log."""
    from simulation.contexting import explore
    from simulation.prospecting import evaluate
    M = business.load_model(DATASET)
    after = {p: a[1] for p, (_, a) in years(M).items()}
    cuts = sorted(after.values())
    cuts = [cuts[len(cuts) // 3], cuts[2 * len(cuts) // 3]]
    third = {(p, "construct"): ("lenient", "middling", "strict")[sum(s > c for c in cuts)] for p, s in after.items()}
    print(f"{DATASET}: {len(third)} projects with the raters' strictness the year after, cut at "
          f"{cuts[0]:.3f} and {cuts[1]:.3f}", flush=True)
    evaluate(DATASET, "evaluation-acceptable-after-raters-none", "acceptable after", None, contexts=False)
    explore(DATASET, "acceptable after", "share", None, "evaluation-acceptable-after-raters-none.json", [],
            labels={"raters": third})


def main(test=None):
    if test == "context":
        return context()
    M = business.load_model(DATASET)
    changes = [(a[0] - b[0], a[1] - b[1]) for b, a in years(M).values()]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    if len(changes) < 20:
        say(f"{DATASET}: {len(changes)} projects with inspections rated before and after, too few")
    else:
        da, ds = [a for a, _ in changes], [s for _, s in changes]
        rho = spearman(da, ds)
        rng, beyond = random.Random(0), 0
        for _ in range(SHUFFLES):
            fake = list(ds)
            rng.shuffle(fake)
            beyond += abs(spearman(da, fake) or 0) >= abs(rho or 0)
        r = st.correlation(da, ds) if st.pstdev(da) and st.pstdev(ds) else 0.0
        say(f"{DATASET}: {len(changes)} projects with inspections rated before and after the works (inspectors with 20+ "
            "inspections elsewhere)")
        say(f"  the change in the share acceptable against the change in the inspectors' strictness: rank correlation "
            f"{rho:+.2f}, p {beyond / SHUFFLES:.3f}; the strictness carries {r * r:.0%} of the change's variance")
        say(f"  median change in the share acceptable {st.median(da):+.3f}; in strictness {st.median(ds):+.3f}")
    (results(DATASET) / "raters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
