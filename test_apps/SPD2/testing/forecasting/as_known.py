"""Forecasting as the selection grows (2026-12-09). With each project's selection as known at filing the model fell far
behind the baseline wherever projects grow in the work (simulation.at_filing): it forecasts the steps of the
selection it is given, and at filing a loan or an inspection holds mostly its first part. SPD's answer is extension:
a part added re-derives the process and the forecast is re-issued. Here both arms forecast at each checkpoint from
the selection as known then, the extension the model would make, against the baseline at the same moments.

Checkpoints as simulation.unfolding's: after k steps done, in the order the project did them, from k = 0 (at
filing); the amount still to come scored against what came. At each, the selection as known when the k-th step ended
(at filing for k = 0): the instances whose steps had begun by then (simulation.at_filing.known_by).

   model as known  the steps of that selection not yet done, each forecast as business.offer gives it, summed as the
                   model accumulates them; nothing known left, a forecast of nothing
   model as ended  the same from the selection as it ended (the during-progress test's model), for comparison
   baseline        the whole project's forecast (evaluation.baseline) from past projects matched as they were after
                   the same number of steps, their final values, those at or beyond what this one has spent, less it

The one rule for running steps (simulation.running_bound, capped at 0.9) applies in both arms with cap: the model's
past through running_bound.bounded; the baseline's class adds each project running at the fold's start, read as
known then, its value drawn from the finished projects' values at or beyond its age (testing.forecasting.baseline_bound).
Projects whose steps overlapped are left out (the amount still to come is the whole less the steps done).

Each arm's typical error and share over at r 0.8 on the checkpoints all three forecast, and whose median is closer,
model as known against the baseline and against the model as ended, with a sign test.

   py -m testing.forecasting.as_known <dataset> <metric> [limit] [cap]     writes data/<dataset>/prospectingclaude/
                                                                   as-known-<metric>[-cap].txt"""

import contextlib
import json
import random
import statistics as st
import sys
from bisect import bisect_left
from datetime import datetime

import business
import preparation
from business import DATA
from business.analysis.forecasting import percentile
from business.structure.derivation import derive
from simulation import results
from simulation.at_filing import known_by
from simulation.evaluation import baseline, whole
from simulation.progress import Memo, Progress, records_by_project
from simulation.running_bound import bounded, capped, cutoff
from simulation.scoring import beyond, error, sign_test
from simulation.unfolding import summed

CAP = 0.9                                                # the rule's cap (simulation.running_bound.CAP)


def main(dataset, metric, limit=None, *options):
    limit = int(limit) if limit else None
    cap = CAP if "cap" in options else None
    with bounded(dataset) if cap else contextlib.nullcontext(), capped(cap):
        rows = run(dataset, metric, limit, cap)
    report(dataset, metric, rows, cap)


def run(dataset, metric, limit, cap):
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    trees = json.loads((business.dataset_dir(dataset) / "selections.json").read_text(encoding="utf-8"))
    tree = lambda i: trees.get(i, trees.get(str(i)))
    times = preparation.step_times(M)
    uses = M["uses"].get(metric)
    done, order, values = {}, {}, {}
    own = records_by_project(M["trace"])
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) \
                and metric in d.value and all(metric in v for v in d.recorded.values()):
            done[i], values[i] = d.value[metric], {s: v[metric] for s, v in d.recorded.items()}
            order[i] = sorted(values[i], key=lambda s: (times.get((i, s), (datetime.max,))[0], s))
    overlapped = {i for i in done if sum(values[i].values()) > done[i] * 1.001 + 1e-9}
    for i in overlapped:
        del done[i]
    print(f"{dataset} {metric}: {len(overlapped)} projects whose steps overlapped left out, {len(done)} kept",
          file=sys.stderr, flush=True)

    def moment(i, k):                                    # when the k-th step ended; filing for k = 0; untimed, the end
        if k == 0:
            return min((times[(i, s)][0] for s in order[i] if (i, s) in times), default=datetime.max)
        return times.get((i, order[i][k - 1]), (None, datetime.max))[1]

    states = {}

    def state(p, k):                                     # p's selection as known after k steps (or all it did)
        k = min(k, len(order[p]))
        if (p, k) not in states:
            t = tree(p)
            states[(p, k)] = whole(M["selections"][p] if t is None else
                                   known_by(M, t, p, moment(p, k), times), uses)
        return states[(p, k)]

    filed = preparation.filed(M)
    per = M["records"]["hours per unit"]
    folds = [f for f in preparation.folds(M, given) if any(i in done for i in f.tested)]
    tested = [(f, i) for f in folds for i in f.tested if i in done and tree(i) is not None]
    if limit and len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    rng, rows, memo = random.Random(0), [], Memo()
    running = {}                                         # each fold's running projects for the baseline, once
    bar = Progress(f"{dataset} {metric} as known", len(tested))
    for fold, i in tested:
        bar.step()
        past = {**M, "trace": fold.past}
        closed = [p for p in sorted(fold.closed) if p in done and p != i]
        if cap and fold.name not in running:             # the rule in the baseline's class (testing.forecasting.baseline_bound)
            a = datetime.combine(cutoff(fold.name, given), datetime.min.time())
            ended = sorted(done[p] for p in closed)
            added = []
            for q in sorted(done):
                if q in fold.closed or q in fold.tested or q not in filed or filed[q] >= a.date():
                    continue
                low = (a - datetime.combine(filed[q], datetime.min.time())).total_seconds() / 3600 / per
                if ended and low > ended[min(len(ended) - 1, int(cap * len(ended)))]:
                    continue                             # open longer than the cap: a backlog, left out
                longer = ended[bisect_left(ended, low):]
                t = tree(q)
                info = whole(M["selections"][q] if t is None else known_by(M, t, q, a, times), uses)
                added.append((info, rng.choice(longer) if longer else low))
            running[fold.name] = added
        ended_offer = business.offer(past, M["selections"], i, 0.5, memo=memo.of(fold.past))
        for k in range(len(order[i])):
            spent = sum(values[i][s] for s in order[i][:k])
            actual = done[i] - spent
            gone = set(order[i][:k])
            S = known_by(M, tree(i), i, moment(i, k), times)
            offered = business.offer(past, {**M["selections"], i: S}, i, 0.5, memo=memo.of(fold.past))
            rest = [s for s in derive(S, M["mu"], M["G"]).steps if s not in gone]
            parts = [offered.step_samples.get(s, {}).get(metric) for s in rest]
            whole_parts = [ended_offer.step_samples.get(s, {}).get(metric) for s in order[i][k:]]
            if any(x is None for x in parts) or any(x is None for x in whole_parts):
                continue
            known = summed(parts, rng) if parts else [0.0]
            as_ended = summed(whole_parts, rng)
            others = [(state(p, k), done[p]) for p in closed] + running.get(fold.name, [])
            samples = baseline(state(i, k), others, kinds)
            if not samples:
                continue
            reached = [x - spent for x in samples if x >= spent] or [0.0]
            rows.append((k, actual, *(  (percentile(f, 0.5), percentile(f, 0.8)) for f in (known, as_ended, reached))))
    return rows


def report(dataset, metric, rows, cap):
    lines = [f"{dataset} {metric}: the amount still to come after k steps done, each arm from the selection as known "
             f"then{', the rule (capped) in both arms' if cap else ''}; typical error (over at r 0.8)"]
    names = ("model as known", "model as ended", "baseline")
    for k in sorted({r[0] for r in rows}):
        at = [r for r in rows if r[0] == k]
        if len(at) < 5:
            continue
        cells = [f"{name} {st.median(error(r[1], r[2 + n][0]) for r in at):.0%} "
                 f"({sum(beyond(r[1], r[2 + n][1]) for r in at) / len(at):.2f})" for n, name in enumerate(names)]

        def versus(x, y):
            w = sum(abs(r[1] - r[2 + x][0]) < abs(r[1] - r[2 + y][0]) for r in at)
            l = sum(abs(r[1] - r[2 + x][0]) > abs(r[1] - r[2 + y][0]) for r in at)
            return f"closer in {w}, further in {l}, p {sign_test(w, l):.3g}"
        lines.append(f"  after {k} done (n {len(at)}): " + " | ".join(cells) + f"; model as known against the "
                     f"baseline {versus(0, 2)}; against as ended {versus(0, 1)}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / f"as-known-{metric}{'-cap' if cap else ''}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
