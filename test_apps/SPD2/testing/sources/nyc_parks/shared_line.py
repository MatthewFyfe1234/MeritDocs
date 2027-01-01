"""A contract across projects (2026-12-30, data/nyc-parks/testing-ideas.md, A contract across projects). One budget line
(fmsid) is shared by several projects of the tracker, one roofing line over 27 parks: a job held across several
projects, where the model takes a contract as a job within one. Do the projects of one line run together, over or
under their forecasts alike?

Each project's phase against the model's forecast of it (simulation.agent_view expected, leave-one-out, its log
ratio), at each phase with a line shared by two or more projects among those forecast. The share of the ratios'
variance lying between lines (one less the mean variance within a line over the variance of all), against the same
with the projects shuffled among the lines, within their borough so a line is not read as its borough, SHUFFLES
times: the share of shuffles at or above it is the p. Where the lines' projects run together, the share is above the
shuffles'.

   py -m testing.sources.nyc_parks.shared_line nyc-parks [metric]
                                writes data/nyc-parks/prospectingclaude/shared-line-<metric>.txt (metric days by default)"""

import csv
import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
from importers.import_nyc_parks import PROJECTS
from simulation import results
from simulation.agent_view import expected, units

DATASET = "nyc-parks"
SHUFFLES = 1000


def lines_of():
    """{project: fmsid}, the tracker's budget line for each project (its rows share it)."""
    out = {}
    for r in csv.DictReader(open(PROJECTS, encoding="utf-8")):
        if r.get("fmsid"):
            out.setdefault(r["trackerid"], r["fmsid"])
    return out


def between(values, groups):
    """The share of the values' variance lying between groups: 1 less the mean within-group variance (weighted by
       each group's degrees of freedom) over the variance of all."""
    total = st.pvariance(values)
    if not total:
        return 0.0
    by = defaultdict(list)
    for v, g in zip(values, groups):
        by[g].append(v)
    within = sum(st.pvariance(v) * len(v) for v in by.values() if len(v) > 1) / len(values)
    return 1 - within / total


def borough_of(M, i):
    v = next(x.values for x in M["selections"][i].instances.values() if x.node == "project")
    return v.get("borough")


def context():
    """The budget line as a context (2026-12-30, after the lines' projects ran together at design, p 0.023, and start,
       p 0.028). Each project phase on a line shared by two or more of the tracker's projects labelled by its line,
       known when the project is budgeted; the others unlabelled. With the fallback (simulation.contexting explore),
       each phase drawing on its line's earlier projects at the phase, against a run without context made alongside."""
    from simulation.contexting import explore
    from simulation.prospecting import evaluate
    M = business.load_model(DATASET)
    line = lines_of()
    count = defaultdict(int)
    for i in M["selections"]:
        if i in line:
            count[line[i]] += 1
    label = {(i, s): line[i] for i in M["selections"] if i in line and count[line[i]] >= 2
             for s in ("design", "procure", "start", "construct")}
    print(f"{DATASET}: {len(label) // 4} projects on {len({v for v in label.values()})} shared lines", flush=True)
    evaluate(DATASET, "evaluation-days-line-none", "days", None, contexts=False)
    explore(DATASET, "days", "days", None, "evaluation-days-line-none.json", [], labels={"line": label})


def main(metric="days"):
    if metric == "context":
        return context()
    M = business.load_model(DATASET)
    line = lines_of()
    done = {(i, s): v for i, s, _, _, v in units(M, metric, field=None)}
    shared = defaultdict(set)
    for i, s in done:
        if i in line:
            shared[(s, line[i])].add(i)
    keys = sorted((i, s) for (s, _), ps in shared.items() if len(ps) >= 2 for i in ps)
    print(f"{DATASET} {metric}: {len(keys)} project phases on a shared line", file=sys.stderr, flush=True)
    f = expected(M, metric, keys, f"{DATASET} expected {metric}")
    out = []
    say = lambda s="": (print(s, flush=True), out.append(s))
    say(f"{DATASET} {metric}: the share of each phase's log ratio to its forecast lying between budget lines "
        f"(fmsid), against the projects shuffled among the lines within their borough ({SHUFFLES} times)")
    rng = random.Random(0)
    for s in sorted({s for _, s in keys}):
        rows = [(i, math.log(done[(i, s)] / f[(i, s)])) for i, t in keys if t == s and (f.get((i, s)) or 0) > 0]
        groups = defaultdict(list)
        for i, _ in rows:
            groups[line[i]].append(i)
        rows = [(i, v) for i, v in rows if len(groups[line[i]]) >= 2]
        n_lines = len({line[i] for i, _ in rows})
        if n_lines < 5:
            say(f"  {s}: {n_lines} lines with two or more projects forecast, too few")
            continue
        values, real = [v for _, v in rows], [line[i] for i, _ in rows]
        found = between(values, real)
        boroughs = defaultdict(list)
        for k, (i, _) in enumerate(rows):
            boroughs[borough_of(M, i)].append(k)
        above = 0
        for _ in range(SHUFFLES):
            fake = list(real)
            for ks in boroughs.values():
                drawn = [real[k] for k in ks]
                rng.shuffle(drawn)
                for k, g in zip(ks, drawn):
                    fake[k] = g
            above += between(values, fake) >= found
        say(f"  {s} ({len(rows)} projects on {n_lines} lines): between lines {found:.2f}, p {above / SHUFFLES:.3f}; "
            f"median ratio to forecast {math.exp(st.median(values)):.2f}")
    (results(DATASET) / f"shared-line-{metric}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
