"""Schedule risk analysis against the model's spread (2026-12-30, data/dslib-it/testing-ideas.md, Methods compared:
Schedule risk analysis). Each workbook's Risk Analysis sheet gives an activity's optimistic, most probable and
pessimistic duration as shares of its planned one (ProTrack's standard symmetric profile, 80 / 100 / 120, on all 533
activities read): the Discussion's schedule risk analysis, the plan drawn through its profiles, is a rival for the spread the model
reads at r.

For each project step with its activities' planned hours (the baseline schedule, as importers.import_dslib reads it):

   SRA     RUNS draws, each activity's planned hours times a triangular draw from its profile (fixed where it has
           none), summed over the step's activities, read at r 0.5 and 0.8
   model   the model's forecast of the step (simulation.agent_view readings, leave-one-out: every other project's
           records)

scored on the step's recorded hours (simulation.agent_view units, the activities' actual hours summed): the typical
error at r 0.5 (a forecast of 0 or less a miss), the share over r 0.8 (nominal 0.20) and the median width, r 0.8 over
r 0.5; over every step and over the steps whose actuals differ from the plan (testing.sources.dslib_it.prospecting
plan reads the copied ones apart).

   py -m testing.sources.dslib_it.schedule_risk dslib-it     writes data/dslib-it/prospectingclaude/schedule-risk.txt"""

import random
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_dslib as D
from importers.xlsx import workbook
from simulation import results
from simulation.agent_view import readings, units
from simulation.progress import Progress
from simulation.scoring import beyond, error

DATASET = "dslib-it"
RUNS = 2000


def profiles(path):
    """{activity id, as text: (optimistic, most probable, pessimistic) as shares of the planned duration}, from the
       workbook's Risk Analysis sheet, the activities with a profile."""
    _, rows = workbook(path)
    out = {}
    for r in rows("Risk Analysis")[2:]:
        try:
            out[str(r[0])] = tuple(float(r[k]) / 100 for k in (4, 5, 6))
        except (IndexError, TypeError, ValueError):
            continue
    return out


def drawn():
    """{(project, step): (SRA draws, planned hours, copied)}: each step's activities drawn through their profiles."""
    out, rng = {}, random.Random(0)
    paths = [p for p in sorted(D.SOURCE.glob("*.xlsx")) if p.stem.split(" ")[0] in D.PROJECTS]
    bar = Progress(f"{DATASET} risk profiles drawn", len(paths))
    for path in paths:
        bar.step()
        project, prof = path.stem.split(" ")[0], profiles(path)
        acts = defaultdict(list)
        for a in D.read_project(path):
            if a["milestone"] or a["name"] in D.EXCLUDED or a["start"] is None:
                continue
            acts[D.slug(a["name"])].append((a["planned hours"] or 0.0, prof.get(str(a["id"])), a["hours"]))
        for step, xs in acts.items():
            runs = [sum(h * (rng.triangular(p[0], p[2], p[1]) if p else 1.0) for h, p, _ in xs) for _ in range(RUNS)]
            copied = all(abs(h - y) < 0.01 for h, _, y in xs)
            out[(project, step)] = (sorted(runs), sum(h for h, _, _ in xs), copied)
    return out


def main(*_):
    M = business.load_model(DATASET)
    actual = {(p, s): v for p, s, _, _, v in units(M, "duration", field=None)}
    sra = drawn()
    keys = sorted(k for k in actual if k in sra)
    model = readings(M, "duration", keys, (0.5, 0.8), f"{DATASET} expected duration")
    at = lambda runs, r: runs[min(len(runs) - 1, int(r * len(runs)))]
    rows = [(actual[k], (at(sra[k][0], 0.5), at(sra[k][0], 0.8)), model[k], sra[k][2]) for k in keys if k in model]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    with_profile = sum(1 for k in keys if sra[k][1] > 0)
    say(f"dslib-it: {len(keys)} project steps with planned activities ({with_profile} with planned hours), {len(rows)} "
        f"with the model's forecast; typical error at r 0.5, over at r 0.8 (nominal 0.20), median width r 0.8 / r 0.5")
    for label, keep in (("every step", lambda x: True), ("actuals differing from the plan", lambda x: not x[3])):
        part = [x for x in rows if keep(x)]
        if len(part) < 10:
            say(f"  {label}: {len(part)}, too few")
            continue
        cells = []
        for name, n in (("SRA", 1), ("model", 2)):
            err = st.median(error(x[0], x[n][0]) for x in part)
            over = sum(beyond(x[0], x[n][1]) for x in part) / len(part)
            width = st.median(x[n][1] / x[n][0] for x in part if x[n][0] > 0)
            cells.append(f"{name} {err:.0%}, over {over:.2f}, width {width:.2f}")
        closer = sum(abs(x[0] - x[2][0]) < abs(x[0] - x[1][0]) for x in part)
        say(f"  {label} (n {len(part)}): " + " | ".join(cells) + f"; the model closer on {closer} of {len(part)}")
    (results(DATASET) / "schedule-risk.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
