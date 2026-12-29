"""Forecasting during progress: after each step a project has done, in the order it did them, the amount still
to come forecast three ways and scored against what came.

   model      the steps still to do, each forecast as at the start (business.offer's step samples), their total as
              the model accumulates it (business.analysis.accumulation.total, X_m over the steps still to do)
   adjusted   a comparator, not the model: the same, scaled by the project's own record so far, the median ratio of
              its done steps' actual values to their forecasts, as earned value scales the rest of a project by its
              performance so far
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

   py -m simulation.unfolding <dataset> <metric> [projects] [dependent] [paired] [merge=<step>:<into>] [remaining]
       [timeleft: only the checkpoints with something still to come, -timeleft]
       writes data/<dataset>/unfolding-<metric>[-dependent][-paired].txt; projects: at most this many tested, evenly
       spaced; paired: at each checkpoint, how often the model's median is closer to the actual than the baseline's,
       with a sign test"""

import dataclasses
import random
import statistics as st
import sys
from array import array

import business
from simulation import ran, results
import preparation
from business.analysis.accumulation import total
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.structure.derivation import derive
from simulation.evaluation import baseline, whole
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, checked, error, sign_test

SAMPLES = 1000


def summed(lists, rng=None):
    """The model's total over a set of steps, X_m(S), each step given by its samples, summed sample by sample
       (business.analysis.accumulation.total; 2026-12-07, before, resampled here). rng is no longer read."""
    return total(dict(enumerate(lists)), range(len(lists)))


def at_periods(M, metric, rows):
    """The model and the reference class pooled over a dataset's tracking periods (2026-12-02; the checklist's
       Against earned value row): rows, [(project, period, final, model median, model at r 0.8, spent so far)] from
       a periods test (testing.sources.dslib_it, dslib_construction). The reference class at each, the steps completed
       rows' baseline: the whole project's forecast (evaluation.baseline) from the other projects' final values,
       leave-one-out, its samples at or beyond what is spent so far (none beyond: what is spent). Typical error both
       ways, / actual as the periods tables give it, / forecast as the other tests do; over at r 0.8; n; and the
       project-periods where each is closer, with the sign test. Lines to print."""
    own = records_by_project(M["trace"])
    done = {i: d.value[metric] for i in M["selections"]
            for d in [business.delivered({**M, "trace": own.get(i, [])}, i)] if metric in d.value}
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    uses = M["uses"].get(metric)
    info = {p: whole(M["selections"][p], uses) for p in done}
    samples = {}
    bar = Progress(f"reference class at the periods", len(rows))
    every, scored = [], []
    for p, period, final, m5, m8, spent in rows:
        bar.step()
        if p not in samples:
            samples[p] = baseline(info[p], [(info[q], done[q]) for q in sorted(done) if q != p], kinds) or [] \
                if p in info else []
        reached = [x for x in samples[p] if x >= spent] or ([spent] if samples[p] else [])
        every.append((final, m5, m8))
        if reached:
            scored.append((final, m5, m8, percentile(reached, 0.5), percentile(reached, 0.8)))

    def line(name, xs, k):
        return (f"  {name:16} typical error / actual {st.median(abs(x[0] - x[k]) / x[0] for x in xs):.1%}, "
                f"/ forecast {st.median(error(x[0], x[k]) for x in xs):.1%}; over at r 0.8 "
                f"{sum(beyond(x[0], x[k + 1]) for x in xs) / len(xs):.2f}")
    out = [f"\npooled over every tracking period ({len(every)} project-periods):", line("model", every, 1)]
    if not scored:
        return out + ["  reference class  none: the whole-project forecast matches no other project here"]
    closer = sum(abs(x[0] - x[1]) < abs(x[0] - x[3]) for x in scored)
    further = sum(abs(x[0] - x[1]) > abs(x[0] - x[3]) for x in scored)
    return out + [f"  on the {len(scored)} the reference class forecasts (the whole project from the other projects' "
                  f"final costs, at or beyond the cost so far):", line("model", scored, 1),
                  line("reference class", scored, 3),
                  f"  the model closer in {closer}, the reference class in {further}, sign test p "
                  f"{sign_test(closer, further):.3f}"]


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


TIME_POINTS = (0.25, 0.5, 1.0)                           # by time: checkpoints as shares of the median project's span
ARMS = ("model", "adjusted", "dependent", "baseline", "remaining")
LEFT_OUT = {}                                            # the last run's counts, for the report


def unfolding(dataset_id, metric, limit=None, dependent=False, merge=None, by_time=False, start=False,
              remaining=False, keep=None, finished_rows=None, finished_most=100):
    """[(checkpoint, actual remaining, {forecast: samples}, project, detail)] over the projects tested, detail the
       done steps' (actual, forecast median), the steps still to do's samples, in order, and when the project's first
       step began and its last ended. merge: (step, into),
       the step's value and forecast added to the one it follows, so no checkpoint falls between them (MIMIC's
       discharge, a couple of hours from the order to leaving, into the ward). by_time: the checkpoints not after k
       steps done but at a time after the project's first step began, the same for every project, each of
       TIME_POINTS times the median project's span (first start to last end, preparation.step_times): the steps
       ended by then done, the rest to do, the amount still to come the steps to do summed (their work, where steps
       overlap, not the time left); so projects whose steps overlap stay in, and no baseline is given. The
       checkpoint's label is the share. start: a checkpoint 0 too, before any step is done (testing.forecasting.correlated).
       remaining (2026-11-28): a fourth arm, the remaining steps forecast whole, the baseline knowing what the model
       knows of what is left: the past finished projects that ran every step still to do, matched and scaled on the
       same descriptors (evaluation.baseline), their values at those steps summed; so a lead of the steps over it is
       the forecasting, not the knowing which steps remain. keep (2026-11-28): the checkpoints returned, all where
       None; every one still forecast, so the draws, and the rows kept, are as they would be, but the others' samples
       not held (MIMIC's 1,500 stays at every checkpoint ran to gigabytes for testing.forecasting.correlated, which reads
       checkpoint 0 alone). finished_rows (2026-12-17): a list to fill, for each fold tested, with the checkpoints of at
       most finished_most of the projects finished before it, evenly spaced, each forecast from the fold's past
       without its own records: (fold, checkpoint, project, actual remaining, forecast median, the done steps'
       (actual, forecast median)); what testing.forecasting.own_record fits on. Each row's detail then names its fold."""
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
            if merge and merge[0] in values[i] and merge[1] in values[i]:
                values[i][merge[1]] += values[i].pop(merge[0])
                order[i].remove(merge[0])
    # the time still to come is the whole less the steps done, right only where they ran one after another: a
    # project whose steps overlapped (their sum beyond the whole, as the mines' abatement and assessment running
    # side by side) is left out, its still to come not that subtraction
    times = preparation.step_times(M)
    started = {i: min((times[(i, s)][0] for s in order[i] if (i, s) in times), default=None) for i in done}
    finished = {i: max((times[(i, s)][1] for s in order[i] if (i, s) in times), default=None) for i in done}
    if by_time:                                          # overlap kept; a project needs every step timed
        untimed = {i for i in done if any((i, s) not in times for s in order[i])}
        for i in untimed:
            del done[i]
        spans = sorted(max(times[(i, s)][1] for s in order[i]) - started[i] for i in done)
        span = spans[len(spans) // 2] if spans else None
        print(f"{dataset_id} {metric}: {len(untimed)} projects with a step untimed left out, {len(done)} kept; "
              f"median span {span}", flush=True)
    else:
        overlapped = {i for i in done if sum(values[i].values()) > done[i] * 1.001 + 1e-9}
        for i in overlapped:
            del done[i]
        print(f"{dataset_id} {metric}: {len(overlapped)} projects whose steps overlapped left out, {len(done)} kept",
              flush=True)
        LEFT_OUT["overlapping"] = len(overlapped)
        LEFT_OUT["kept"] = len(done)
    folds = [f for f in preparation.folds(M, given) if any(i in done for i in f.tested)]
    tested = [(f, i) for f in folds for i in f.tested if i in done]
    if limit and len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    rng, out = random.Random(0), []
    augmented = {}                                       # each past with "elapsed" added, once (by the past, not the
                                                         # fold, 2026-11-28: leave-one-out folds share one)
    uses = M["uses"].get(metric)                         # what the dataset says influences the metric, for every arm
    wholes = {}                                          # each project's information as a whole, read once

    def whole_of(p):
        if p not in wholes:
            wholes[p] = whole(M["selections"][p], uses)
        return wholes[p]

    def steps_by(i, share):
        """Project i's steps ended by a share of the median span, and those to do."""
        at = started[i] + span * share
        ended = sorted((s for s in order[i] if times[(i, s)][1] <= at), key=lambda s: times[(i, s)][1])
        return ended, [s for s in order[i] if s not in ended]

    chosen = {}                                          # {fold: its finished projects to forecast too}
    if finished_rows is not None:
        for fold in {id(f): f for f, _ in tested}.values():
            whole_by_then = [p for p in sorted(fold.closed) if p in done]
            n = min(len(whole_by_then), finished_most)
            chosen[fold.name] = [whole_by_then[j * len(whole_by_then) // n] for j in range(n)]
    memo, bar = Memo(), Progress(f"{dataset_id} {metric}", len(tested) + sum(map(len, chosen.values())))
    for n, (fold, i) in enumerate(tested):
        bar.step()
        past = {**M, "trace": fold.past}
        for p in chosen.pop(fold.name, ()):              # once a fold, before its first project
            bar.step()
            f = business.offer(past, M["selections"], p, 0.5, memo=memo.of(fold.past)).step_samples
            f = {s: f.get(s, {}).get(metric) for s in order[p]}
            if any(v is None for v in f.values()):
                continue
            for k, (gone, left) in ({x: steps_by(p, x) for x in TIME_POINTS} if by_time else
                                    {x: (order[p][:x], order[p][x:]) for x in range(1, len(order[p]))}).items():
                if gone and left:
                    finished_rows.append((fold.name, k, p, sum(values[p][s] for s in left),
                                          percentile(total(f, left), 0.5),
                                          [(values[p][s], percentile(f[s], 0.5)) for s in gone]))
        if dependent and id(fold.past) not in augmented:
            augmented[id(fold.past)] = with_elapsed(fold.past, order, values, metric)
        offered = business.offer(past, M["selections"], i, 0.5, memo=memo.of(fold.past))
        own = {s: offered.step_samples.get(s, {}).get(metric) for s in order[i]}
        if any(v is None for v in own.values()):
            continue
        if merge and merge[1] in own and merge[0] in offered.step_samples:    # the merged step's forecast added
            folded = offered.step_samples[merge[0]].get(metric)
            if folded:
                own[merge[1]] = summed([own[merge[1]], folded], rng)
        if by_time:
            for share in TIME_POINTS:
                ended, to_do = steps_by(i, share)
                if not ended or not to_do:
                    continue
                detail = {"done": [(values[i][s], percentile(own[s], 0.5)) for s in ended],
                          "rest": [own[s] for s in to_do], "start": started[i], "end": finished[i], "fold": fold.name}
                out.append((share, sum(values[i][s] for s in to_do), {"model": summed([own[s] for s in to_do], rng)},
                            i, detail))
            continue
        others = [(whole_of(p), done[p]) for p in sorted(fold.closed) if p in done]  # sorted: see evaluation
        whole_samples, held = baseline(whole_of(i), others, kinds), None
        for k in range(0 if start else 1, len(order[i])):
            spent = sum(values[i][s] for s in order[i][:k])
            actual = done[i] - spent
            rest = summed([own[s] for s in order[i][k:]], rng)
            ratios = [values[i][s] / percentile(own[s], 0.5) for s in order[i][:k] if percentile(own[s], 0.5) > 0]
            scale = st.median(ratios) if ratios else 1.0
            # the whole-project forecast given the amount spent: its samples beyond what is spent; where none is beyond
            # (the project already longer than any its past gave), a forecast of nothing still to come, a miss, not a
            # checkpoint dropped (2026-11-28; before, dropped for every arm, which left out the baseline's worst)
            reached = [x - spent for x in whole_samples or [] if x >= spent]
            if whole_samples and not reached:
                reached = [0.0]
                LEFT_OUT["baseline exhausted"] = LEFT_OUT.get("baseline exhausted", 0) + 1
            forecasts = {"model": rest, "adjusted": [x * scale for x in rest], "baseline": reached or None}
            if remaining:
                left = set(order[i][k:])
                pool = [(whole_of(p), sum(values[p][s] for s in left))
                        for p in sorted(fold.closed) if p in done and p != i and left <= set(values[p])]
                forecasts["remaining"] = baseline(whole_of(i), pool, kinds) if pool else None
            if dependent:
                at, parts = spent, []
                for s in order[i][k:]:
                    f = distribution(s, metric, i, augmented[id(fold.past)], M["selections"], M["mu"], M["T"],
                                     uses=None if uses is None else set(uses) | {(DEPENDS, "elapsed")},
                                     depends="elapsed", at=at)
                    if not f:
                        f = own[s]                       # no past record of the step with elapsed: as at the start
                    parts.append(f)
                    at += percentile(f, 0.5)
                forecasts["dependent"] = summed(parts, rng)
            # the draws kept as plain numbers, a quarter of a list's memory: 10,000 for every arm at every checkpoint
            forecasts = {arm: array("d", f) if f else f for arm, f in forecasts.items()}
            held = held or {s: array("d", v) for s, v in own.items()}
            detail = {"done": [(values[i][s], percentile(own[s], 0.5)) for s in order[i][:k]],
                      "rest": [held[s] for s in order[i][k:]],
                      "start": started[i], "end": finished[i], "fold": fold.name,    # for testing.forecasting.own_record
                      "actuals": [values[i][s] for s in order[i][k:]],               # and testing.forecasting.correlated
                      "steps": list(order[i][k:])}
            if keep is None or k in keep:
                out.append((k, actual, forecasts, i, detail))
    return out


def report(dataset_id, metric, rows, dependent=False, paired=False, tag="", timeleft=False):
    if timeleft:                                         # 2026-12-05: only checkpoints with something still to come;
        rows = [row for row in rows if row[1] > 0]       # a step left taking nothing is won by a forecast of 0
    """Each arm scored on the checkpoints every arm present forecast, so no arm gains by leaving out the hard ones.
       tag: added to the file's name, for a run tested another way (testing.forecasting.unfolding_others)."""
    lines = [ran(),
             f"{dataset_id} {metric}: the amount still to come after k steps done, typical error (median |actual -",
             "forecast| / forecast at r 0.5) and share over the forecast at r 0.8 (nominal 0.20); n checkpoints.",
             f"  left out: {LEFT_OUT.get('overlapping', 0)} projects whose steps overlapped ({LEFT_OUT.get('kept', 0)} "
             f"kept); the whole-project forecast exhausted (no sample beyond the amount spent, scored as nothing still "
             f"to come, a miss) at {LEFT_OUT.get('baseline exhausted', 0)} checkpoints"]
    before, checks, last = None, [], {}                  # checks: scores that look broken, listed at the end
    for k in sorted({row[0] for row in rows}):
        part = [(a, f) for kk, a, f, *_ in rows if kk == k]
        arms = [n for n in ARMS if any(f.get(n) for _, f in part)]
        part = [(a, f) for a, f in part if all(f.get(n) for n in arms)]
        cells = []
        for name in ARMS:
            scored = [(a, percentile(f[name], 0.5), percentile(f[name], 0.8)) for a, f in part if f.get(name)]
            err = [error(a, m) for a, m, _ in scored]                     # 0 or less a miss
            over = sum(beyond(a, m8) for a, _, m8 in scored) / len(scored) if scored else None
            cells.append(f"{name} {st.median(err):.0%} ({over:.2f})" if err else f"{name} -")
            if err:
                checks.append(checked(f"{name} after {k}", st.median(err), over, err_before=last.get(name)))
                last[name] = st.median(err)
        lines.append(f"  after {k} done (n {len(part)}): " + " | ".join(cells))
        # in the metric's own units (2026-12-05): where a step still to do takes nothing at its median (most
        # revisions), the forecast is rightly 0 and a share of it cannot score it
        units = [f"{name} {st.median(abs(a - percentile(f[name], 0.5)) for a, f in part):.2f}"
                 for name in ARMS if part and all(f.get(name) for _, f in part)]
        if units:
            lines.append(f"      typical error in {metric}: " + " | ".join(units))
        checks.append(checked(f"after {k}", n=len(part), before=before))
        before = len(part)
        if paired:
            both = [(abs(a - percentile(f["model"], 0.5)), abs(a - percentile(f["baseline"], 0.5)))
                    for a, f in part if f.get("model") and f.get("baseline")]
            wins, losses = sum(m < b for m, b in both), sum(m > b for m, b in both)
            lines.append(f"      paired: the model's median closer in {wins}, the baseline's in {losses}, "
                         f"tied {len(both) - wins - losses}; sign test p {sign_test(wins, losses):.3g}")
            both = [(abs(a - percentile(f["model"], 0.5)), abs(a - percentile(f["remaining"], 0.5)))
                    for a, f in part if f.get("model") and f.get("remaining")]
            if both:
                wins, losses = sum(m < b for m, b in both), sum(m > b for m, b in both)
                lines.append(f"      paired, the remaining steps whole: the model's median closer in {wins}, theirs in "
                             f"{losses}; sign test p {sign_test(wins, losses):.3g}")
    if any(checks):
        lines += ["  Checks (scores that may be broken rather than poor; look before writing up):"] + [c for c in checks if c]
    text = "\n".join(lines)
    print(text)
    name = f"unfolding-{metric}{'-dependent' if dependent else ''}{'-paired' if paired else ''}{tag}.txt"
    (results(dataset_id) / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    dataset, metric = sys.argv[1], sys.argv[2]
    limit = next((int(a) for a in sys.argv[3:] if a.isdigit()), None)
    dependent, paired = "dependent" in sys.argv[3:], "paired" in sys.argv[3:]
    merge = next((tuple(a[6:].split(":")) for a in sys.argv[3:] if a.startswith("merge=")), None)
    remaining = "remaining" in sys.argv[3:]
    timeleft = "timeleft" in sys.argv[3:]
    bounded = "bounded" in sys.argv[3:]                  # the steps running at each fold's start in its past, at least
    import contextlib                                    # as long as they had run (simulation.running_bound, 2026-12-08)
    from simulation.running_bound import bounded as bound
    with bound(dataset) if bounded else contextlib.nullcontext():
        found = unfolding(dataset, metric, limit, dependent=dependent, merge=merge, remaining=remaining)
    report(dataset, metric, found, dependent, paired, tag=(f"-merged-{merge[0]}" if merge else "")
           + ("-remaining" if remaining else "") + ("-timeleft" if timeleft else "") + ("-bounded" if bounded else ""),
           timeleft=timeleft)
