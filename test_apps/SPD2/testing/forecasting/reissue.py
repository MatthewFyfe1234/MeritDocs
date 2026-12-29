"""Contracts re-issued after extension: a job's contract offered from the selection known when the job began, against
the contract re-offered from the selection as it grew, both scored on what the job's steps came to. Where the
selection grows after a job has begun (a node added once its work started), the extension can touch the job (its
steps, an instance mapping to them, its inputs or outputs: business.project.extends), and the model re-issues its
contract.

For each project, leave-one-out (every other project's records), and each job it ran: the selection when the job
began, every instance whose steps' first record came before the job's first (and those with no steps, the
structure), and the full selection. Each offered (business.offer), the job's contract read at r 0.5 and 0.8. Reports
how often the grown selection touches the job; and where it does, the original and re-issued
contracts' typical error (|actual - forecast| / forecast at r 0.5) and share over at r 0.8.

DSLIB's selections are its baseline schedules, every activity planned before the work (PLANNED): there the selection
when a job began is the whole plan (2026-12-08).

The re-issued contract is offered from the final selection, nodes added after the job ended among them, so it knows
more than a re-issue during the job could: an upper bound on what re-issuing gains.

   py -m testing.forecasting.reissue <dataset of METRIC>      writes data/<dataset>/prospectingclaude/reissue.txt (at most CAP
                                                     projects, evenly spaced, where a source has more)"""

import json
import statistics as st
import sys

import business
from business import DATA
from business.project import extends
from business.structure.derivation import derive
from business.structure.specification import read_selection
from simulation import results
from testing.checks.derivations import flatten, partial
from simulation.progress import Progress
from simulation.scoring import beyond, error

METRIC = {"levy": "hours", "dslib-it": "cost", "dslib-construction": "cost",
          # the sources whose selections grow in execution (2026-12-05), at most CAP projects evenly spaced
          "msha": "days", "scales": "duration", "mimic-iv-hospital": "duration",
          "cincinnati-fleet": "days"}                    # a visit's orders opened as it goes (2026-12-23)
CAP = 500
# the sources whose selection is the baseline schedule, every activity planned before the work starts
# (importers.import_dslib, import_dslib_construction: each activity read from the schedule, its actuals from the last
# tracking period): the selection known when a job begins is the whole plan, so none grows (2026-12-08; before, read
# from the work begun, which counted the plan's later activities as an extension)
PLANNED = {"dslib-it", "dslib-construction"}


def main(dataset):
    metric = METRIC[dataset]
    M = business.load_model(dataset)
    G, mu = M["G"], M["mu"]
    trees = json.loads((business.dataset_dir(dataset) / "selections.json").read_text(encoding="utf-8"))
    job_of = {s: x.job for s, x in G.steps.items()}
    first, actual = {}, {}
    for r in M["trace"]:
        if r.time:
            k = (r.project, r.step)
            first[k] = min(first.get(k, str(r.time)), str(r.time))
        if r.metric == metric and isinstance(r.value, (int, float)):
            k = (r.project, job_of.get(r.step))
            actual[k] = actual.get(k, 0.0) + r.value
    rows, changed, jobs = [], 0, 0
    ids = sorted(M["selections"])
    if len(ids) > CAP:
        ids = [ids[k * len(ids) // CAP] for k in range(CAP)]
    alone, kept = all(x.depends is None for x in G.metrics.values()) and not M["floors"], {}
    bar = Progress(f"{dataset} re-issue", len(ids))
    for i in ids:
        S = M["selections"][i]
        bar.step()
        inst = flatten(trees[i])
        start = lambda x: min((first[(i, s)] for s in mu.steps.get(x["node"], ()) if (i, s) in first), default=None)
        full = derive(S, mu, G)
        # i's own records are left out by the forecast itself, so one memo serves every project; where a metric depends
        # on another, i's recorded value of it would be read, so there they are taken out here
        past = M if alone else {**M, "trace": [r for r in M["trace"] if r.project != i]}
        memo = kept if alone else {}
        whole = {r: business.offer(past, M["selections"], i, r, memo=memo).contracts for r in (0.5, 0.8)}
        for j in {job_of[s] for s in full.steps}:
            began = min((first[(i, s)] for s in full.steps if job_of[s] == j and (i, s) in first), default=None)
            if began is None or (i, j) not in actual:
                continue
            if dataset in PLANNED:                       # the baseline schedule's selection, known before the work
                S0 = S
            else:
                keep = {x["id"] for x, _ in inst if start(x) is None or start(x) <= began}
                S0 = read_selection(partial(trees[i], keep))
            jobs += 1
            if not extends(j, S0, S, mu, G):
                continue
            changed += 1
            then = {**M["selections"], i: S0}
            early = {r: business.offer(past, then, i, r, memo=memo).contracts for r in (0.5, 0.8)}
            f = lambda offers, r: (offers[r].get(j).forecasts.get(metric) if offers[r].get(j) else None)
            if None in (f(early, 0.5), f(early, 0.8), f(whole, 0.5), f(whole, 0.8)):
                continue
            rows.append((actual[(i, j)], f(early, 0.5), f(early, 0.8), f(whole, 0.5), f(whole, 0.8), j))
    lines = [f"{dataset} {metric}: {jobs} jobs begun; the selection grown after the job began touched the job in "
             f"{changed} ({changed / max(1, jobs):.0%})"]
    if rows:
        err = lambda k: st.median(error(a[0], a[k]) for a in rows)                 # 0 or less a miss
        over = lambda k: sum(beyond(a[0], a[k]) for a in rows) / len(rows)
        closer = sum(abs(a[0] - a[3]) < abs(a[0] - a[1]) for a in rows)
        lines.append(f"  where it changed ({len(rows)} forecast): the original contract {err(1):.0%}, over at r 0.8 "
                     f"{over(2):.2f}; re-issued {err(3):.0%}, over at r 0.8 {over(4):.2f}; re-issued closer in "
                     f"{closer} of {len(rows)}")
        by = {}
        for a in rows:
            by.setdefault(a[5], []).append(a)
        for j, rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
            lines.append(f"    job {j} ({len(rs)}): over at r 0.8, original "
                         f"{sum(beyond(a[0], a[2]) for a in rs) / len(rs):.2f}, re-issued "
                         f"{sum(beyond(a[0], a[4]) for a in rs) / len(rs):.2f}")
    text = "\n".join(lines)
    print(text)
    (results(dataset) / "reissue.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
