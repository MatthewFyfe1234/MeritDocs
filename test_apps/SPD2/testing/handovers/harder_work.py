"""Whether a better giver hands on better work or only easier work (2026-12-20), the question testing.handovers.new_giver leaves
open: its change in a receiver's time when the giver changes, read again with what is recorded of the job held.

Held, for each job: every descriptor of its selection, and the time the earlier step took. What each adds to the later
step's residual is learnt within givers, each job against its giver's others, so a giver's own quality is not taken for
the job's (ridge, each fifth of the projects read from the other four). Then, over the same changes of giver:

   as it was      the slope of the change in the receiver's residual on the difference in the givers' ratings (the
                  model's, testing.handovers.new_giver changes)
   the job        the part of that slope that is the jobs' recorded difficulty
   left           the rest, the change in the residual with the job's part taken out, its rank correlation and the
                  share of SHUFFLES dealings of the givers' names as high (p)

The ratings are the model's forecasts, which already hold what it reads of the job; until 2026-12-28 they were made by
hand, and a fourth line, held, made them again on the residuals with the job's part out.

95% intervals over the receivers. What is not recorded of a job can still differ, so what is left is a ceiling on the
giver's own effect.

   py -m testing.handovers.harder_work <dataset>|all     writes the dataset's section of data/prospectingclaude/harder-work.txt"""

import math
import random
import sys

import numpy as np

from simulation import across, hashed
from simulation.agent_view import units
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from testing.handovers.new_giver import changes, dealt, rank
from simulation.scoring import interval, shown
from testing.trace.switching import slope

RUNS, LEAST, SHUFFLES, FOLDS, SEEN = ("moodle", "scales", "washington"), 3, 20, 5, 30   # SHUFFLES 100 before 2026-12-28


def features(M, projects, took):
    """The jobs' recorded features as a table, each column centred and scaled: descriptors (numerical in log, summed over
       the node's instances; each value of a categorical one seen SEEN times or more), and the earlier step's time."""
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    columns = {}
    for k, p in enumerate(projects):
        sums = {}
        for x in M["selections"][p].instances.values():
            for name, v in x.values.items():
                if v is None:
                    continue
                if kinds.get((x.node, name)) == "numerical" and isinstance(v, (int, float)):
                    sums[x.node, name] = sums.get((x.node, name), 0.0) + v
                else:
                    columns.setdefault((x.node, name, str(v)), {})[k] = 1.0
        for key, v in sums.items():
            columns.setdefault(key, {})[k] = math.copysign(math.log1p(abs(v)), v)
            columns.setdefault((*key, "given"), {})[k] = 1.0
        if took.get(p, 0) > 0:
            columns.setdefault(("took",), {})[k] = math.log(took[p])
            columns.setdefault(("took", "given"), {})[k] = 1.0
    X = []
    for at in columns.values():
        if len(at) >= SEEN:
            v = np.zeros(len(projects))
            v[list(at)] = list(at.values())
            if v.std() > 1e-9:
                X.append((v - v.mean()) / v.std())
    return np.array(X).T if X else np.zeros((len(projects), 0))


def job_part(X, e, givers, projects):
    """What each job's features add to its residual, learnt within givers on the other folds' projects."""
    fold = np.array([hashed(p, FOLDS) for p in projects])
    _, who = np.unique(givers, return_inverse=True)
    out = np.zeros(len(e))
    for f in range(FOLDS):
        on = fold != f
        n = np.maximum(np.bincount(who[on], minlength=who.max() + 1), 1)
        less = lambda v: v - (np.bincount(who[on], v, minlength=len(n)) / n)[who[on]]
        A, y = np.column_stack([less(X[on, c]) for c in range(X.shape[1])]), less(e[on])
        b = np.linalg.solve(A.T @ A + 10 * np.eye(A.shape[1]), A.T @ y)
        out[~on] = X[~on] @ b
    return out


def run(dataset, say):
    metric, memo = PAIRS[dataset][0], {}
    M, rows = dated(dataset, metric)
    took = {}
    for p, s, _, _, v in units(M, metric):
        took.setdefault(s, {})[p] = v
    say(f"{dataset}, {metric}: the change in a receiver's work when its giver changes, the job held")
    for (u, v), later in handed(dataset, centred(rows), M).items():
        projects, e = [p for _, p, *_ in later], np.array([x[4] for x in later])
        X = features(M, projects, took.get(u, {}))
        if not X.shape[1]:
            say(f"  {u} to {v}: nothing recorded of the job")
            continue
        rest = e - job_part(X, e, [x[2] for x in later], projects)
        # the same changes and the model's ratings, the change read as it was and with the job's part out
        both = changes(M, metric, v, later, memo, read=list(zip(e.tolist(), rest.tolist())),
                       label=f"{dataset} {u} to {v}, rated")[LEAST]
        if len(both) < 100 or len({r for r, _, _ in both}) < 10:
            say(f"  {u} to {v}: {len(both)} changes, too few")
            continue
        by = {}
        for r, d, (y, z) in both:
            by.setdefault(r, []).append((r, d, y, z))
        cases = list(by.values())

        def read(of):
            measure = lambda cs: of([x for c in cs for x in c])
            low, high = interval(cases, measure, draws=500)
            return f"{shown(measure(cases))} ({low:+.2f} to {high:+.2f})"
        chance = []
        for w in range(SHUFFLES):
            chance.append(rank(changes(M, metric, v, dealt(later, random.Random(w)), memo, read=rest.tolist(),
                                       label=f"{dataset} {u} to {v}, dealt afresh {w + 1} of {SHUFFLES}")[LEAST])
                          or 0.0)
        high = sum(r >= rank([(x[0], x[1], x[3]) for c in cases for x in c]) for r in chance)
        gain = 1 - float(np.var(rest)) / float(np.var(e))
        say(f"  {u} to {v}: {len(both)} changes, {len(cases)} receivers, {X.shape[1]} features of a job, which explain "
            f"{gain:.1%} of the residuals' variance")
        say(f"    slope as it was {read(lambda rs: slope([x[:3] for x in rs]))}")
        say(f"    the job {read(lambda rs: slope([(x[0], x[1], x[2] - x[3]) for x in rs]))}")
        say(f"    left {read(lambda rs: slope([(x[0], x[1], x[3]) for x in rs]))}, rank correlation "
            f"{read(lambda rs: rank([(x[0], x[1], x[3]) for x in rs]))}, p {(high + 1) / (SHUFFLES + 1):.3f}")


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"harder_work: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("harder-work.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
