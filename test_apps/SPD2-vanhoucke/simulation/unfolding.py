"""Forecasting during progress: after each step a project has done, in the order it did them, the amount still
to come forecast three ways and scored against what came.

   model      the steps still to do, each forecast as at the start (business.offer's step samples), summed
   adjusted   the same, scaled by the project's own record so far: the median ratio of its done steps' actual
              values to their forecasts, as earned value scales the rest of a project by its performance so far
   baseline   the whole project's forecast (see evaluation.baseline), from the matching projects whose value
              reached at least what this one has spent so far, less what it has spent: what the whole-project
              view can use mid-course, the amount spent, not which steps are done
   dependent  with "dependent": each step still to do forecast as depending on the amount elapsed when it starts
              (a metric "elapsed" added to every record, the project's amount before the step), read at the amount
              spent for the next step and at that plus the forecast medians before it for the later ones: the
              steps using the time spent, step by step

The amount still to come is the project's recorded value less that of its done steps, summed: right for a metric
totalled over the steps, such as cost, and for time where the steps run one after another; so a project whose steps
overlapped (their recorded values summing to more than its whole) is left out, and the count printed. Checkpoints
are by how many steps are done; the last step is never a checkpoint, nothing being left after it.

   py -m simulation.unfolding <dataset> <metric> [projects] [dependent] [paired]
       writes data/<dataset>/unfolding-<metric>[-dependent][-paired].txt; projects: at most this many tested, evenly
       spaced; paired: at each checkpoint, how often the model's median is closer to the actual than the baseline's,
       with a sign test"""

import dataclasses
import random
import statistics as st
import sys

import business
from simulation import results
import preparation
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.structure.derivation import derive
from simulation.evaluation import baseline, whole
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, error, sign_test

SAMPLES = 1000


def summed(lists, rng):
    """Samples of a sum of independent quantities, each given by its samples."""
    return [sum(rng.choice(xs) for xs in lists) for _ in range(SAMPLES)]


def with_elapsed(trace, order, values, metric):
    """The trace with a record of "elapsed" at each step of each project in order: the project's amount of the
       metric over its steps before this one."""
    first = {}
    for r in trace:
        if r.metric == metric and (r.project, r.step) not in first:
            first[(r.project, r.step)] = r
    added = []
    for i, steps in order.items():
        so_far = 0.0
        for s in steps:
            if (i, s) in first:
                added.append(dataclasses.replace(first[(i, s)], metric="elapsed", value=so_far))
            so_far += values[i][s]
    return list(trace) + added


def unfolding(dataset_id, metric, limit=None, dependent=False):
    """[(checkpoint, actual remaining, {forecast: samples}, project)] over the projects tested."""
    M = business.load_model(dataset_id)
    given = preparation.settings(dataset_id)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    done, order, values = {}, {}, {}
    own_records = records_by_project(M["trace"])
    for i in preparation.projects(M, given):
        rs = own_records.get(i, [])
        d = business.delivered({**M, "trace": rs}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) \
                and metric in d.value and all(metric in v for v in d.recorded.values()):
            done[i], values[i] = d.value[metric], {s: v[metric] for s, v in d.recorded.items()}
            first = {}
            for r in rs:
                if r.time:
                    first[r.step] = min(first.get(r.step, r.time), r.time)
            order[i] = sorted(values[i], key=lambda s: (first.get(s, ""), s))
    # the time still to come is the whole less the steps done, right only where they ran one after another: a
    # project whose steps overlapped (their sum beyond the whole, as the mines' abatement and assessment running
    # side by side) is left out, its still to come not that subtraction
    overlapped = {i for i in done if sum(values[i].values()) > done[i] * 1.001 + 1e-9}
    for i in overlapped:
        del done[i]
    print(f"{dataset_id} {metric}: {len(overlapped)} projects whose steps overlapped left out, {len(done)} kept",
          flush=True)
    folds = [f for f in preparation.folds(M, given) if any(i in done for i in f.tested)]
    tested = [(f, i) for f in folds for i in f.tested if i in done]
    if limit and len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    rng, out = random.Random(0), []
    augmented = {}                                       # each fold's past with "elapsed" added, once
    memo, bar = Memo(), Progress(f"{dataset_id} {metric}", len(tested))
    for n, (fold, i) in enumerate(tested):
        bar.step()
        past = {**M, "trace": fold.past}
        if dependent and id(fold) not in augmented:
            augmented[id(fold)] = with_elapsed(fold.past, order, values, metric)
        offered = business.offer(past, M["selections"], i, 0.5, memo=memo.of(fold.past))
        own = {s: offered.step_samples.get(s, {}).get(metric) for s in order[i]}
        if any(v is None for v in own.values()):
            continue
        uses = M["uses"].get(metric)                      # what the dataset says influences the metric, for every arm
        others = [(whole(M["selections"][p], uses), done[p]) for p in sorted(fold.closed) if p in done]  # sorted: see evaluation
        whole_samples = baseline(whole(M["selections"][i], uses), others, kinds)
        for k in range(1, len(order[i])):
            spent = sum(values[i][s] for s in order[i][:k])
            actual = done[i] - spent
            rest = summed([own[s] for s in order[i][k:]], rng)
            ratios = [values[i][s] / percentile(own[s], 0.5) for s in order[i][:k] if percentile(own[s], 0.5) > 0]
            scale = st.median(ratios) if ratios else 1.0
            reached = [x - spent for x in whole_samples or [] if x >= spent]
            forecasts = {"model": rest, "adjusted": [x * scale for x in rest], "baseline": reached or None}
            if dependent:
                at, parts = spent, []
                for s in order[i][k:]:
                    f = distribution(s, metric, i, augmented[id(fold)], M["selections"], M["mu"], M["T"],
                                     uses=None if uses is None else set(uses) | {(DEPENDS, "elapsed")},
                                     depends="elapsed", at=at)
                    if not f:
                        f = own[s]                       # no past record of the step with elapsed: as at the start
                    parts.append(f)
                    at += percentile(f, 0.5)
                forecasts["dependent"] = summed(parts, rng)
            out.append((k, actual, forecasts, i))
    return out


def report(dataset_id, metric, rows, dependent=False, paired=False, tag=""):
    """Each arm scored on the checkpoints every arm present forecast, so no arm gains by leaving out the hard ones.
       tag: added to the file's name, for a run tested another way (simulation.unfolding_others)."""
    lines = [f"{dataset_id} {metric}: the amount still to come after k steps done, typical error (median |actual -",
             "forecast| / forecast at r 0.5) and share over the forecast at r 0.8 (nominal 0.20); n checkpoints."]
    for k in sorted({row[0] for row in rows}):
        part = [(a, f) for kk, a, f, *_ in rows if kk == k]
        arms = [n for n in ("model", "adjusted", "dependent", "baseline") if any(f.get(n) for _, f in part)]
        part = [(a, f) for a, f in part if all(f.get(n) for n in arms)]
        cells = []
        for name in ("model", "adjusted", "dependent", "baseline"):
            scored = [(a, percentile(f[name], 0.5), percentile(f[name], 0.8)) for a, f in part if f.get(name)]
            err = [error(a, m) for a, m, _ in scored]                     # 0 or less a miss
            over = sum(beyond(a, m8) for a, _, m8 in scored) / len(scored) if scored else None
            cells.append(f"{name} {st.median(err):.0%} ({over:.2f})" if err else f"{name} -")
        lines.append(f"  after {k} done (n {len(part)}): " + " | ".join(cells))
        if paired:
            both = [(abs(a - percentile(f["model"], 0.5)), abs(a - percentile(f["baseline"], 0.5)))
                    for a, f in part if f.get("model") and f.get("baseline")]
            wins, losses = sum(m < b for m, b in both), sum(m > b for m, b in both)
            lines.append(f"      paired: the model's median closer in {wins}, the baseline's in {losses}, "
                         f"tied {len(both) - wins - losses}; sign test p {sign_test(wins, losses):.3g}")
    text = "\n".join(lines)
    print(text)
    name = f"unfolding-{metric}{'-dependent' if dependent else ''}{'-paired' if paired else ''}{tag}.txt"
    (results(dataset_id) / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    dataset, metric = sys.argv[1], sys.argv[2]
    limit = next((int(a) for a in sys.argv[3:] if a.isdigit()), None)
    dependent, paired = "dependent" in sys.argv[3:], "paired" in sys.argv[3:]
    report(dataset, metric, unfolding(dataset, metric, limit, dependent=dependent), dependent, paired)
