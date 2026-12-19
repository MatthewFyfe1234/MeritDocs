"""Bounds a test's size, reports its progress, and keeps what its projects share, so a long run is shorter and
   can be judged as it goes.

   CAP                 at most this many projects tested in one run, evenly spaced over all the folds'
                       projects in order
   Progress            a bar on stderr at each tenth of the way: done of total, minutes so far and to go
   Memo                the forecasts' working on one past (see business.analysis.forecasting.points), kept
                       while the folds share that past, as every fold of the others does
   records_by_project  the trace's records by project, read once, so a project's delivery reads only its
                       own"""

import sys
import time

CAP = 500


def plan(folds, eligible, per_fold=None, cap=CAP, offset=0):
    """[(fold, [project])]: each fold's tested projects that are eligible, at most per_fold of them, and at
       most cap over all, evenly spaced. With offset (2026-12-05; before, a shift of the cap's spacing, which below
       twice the cap retested many of the same projects and below the cap all of them), a replication on others:
       the projects the plan without offset tests are set aside, and as many tested from the eligible rest, evenly
       spaced (shifted by the offset, so offsets 1 and 2 differ where the rest allows), fewer where fewer remain;
       the counts printed, so a replication on few new projects is seen as such."""
    def pick(fs, avoid=frozenset()):
        out = []
        for k, fold in enumerate(fs):
            c = [i for i in fold.tested if eligible(i) and (k, i) not in avoid]
            if per_fold and len(c) > per_fold:
                c = [c[(j * len(c) // per_fold + (offset if avoid else 0)) % len(c)] for j in range(per_fold)]
            out.append((fold, c))
        pairs = [(k, i) for k, (_, c) in enumerate(out) for i in c]
        if cap and len(pairs) > cap:                     # evenly spaced over all the folds' projects together
            kept = {pairs[(j * len(pairs) // cap + (offset if avoid else 0)) % len(pairs)] for j in range(cap)}
            out = [(fold, [i for i in c if (k, i) in kept]) for k, (fold, c) in enumerate(out)]
        return out

    folds = list(folds)
    base = pick(folds)
    if not offset:
        return base
    first = frozenset((k, i) for k, (_, c) in enumerate(base) for i in c)
    every = sum(1 for fold in folds for i in fold.tested if eligible(i))
    other = pick(folds, first)
    n = sum(len(c) for _, c in other)
    print(f"replication (offset {offset}): {every} projects eligible, {len(first)} in the main run, {n} others "
          f"tested, none in both" + (" (fewer than the main run: the rest of the pool)" if n < len(first) else ""),
          flush=True)
    return other


class Memo:
    """.of(past): the working kept for this past, new when the past changes."""

    def __init__(self):
        self.past, self.memo = None, None

    def of(self, past):
        if past is not self.past:
            self.past, self.memo = past, {}
        return self.memo


def records_by_project(trace):
    out = {}
    for r in trace:
        out.setdefault(r.project, []).append(r)
    return out


class Progress:
    """Progress(label, total); .step() after each project."""

    def __init__(self, label, total):
        self.label, self.total, self.done, self.start, self.shown = label, total, 0, time.time(), 0
        self.show()

    def step(self):
        self.done += 1
        if self.total and self.done * 10 // self.total > self.shown:
            self.shown = self.done * 10 // self.total
            self.show()

    def show(self):
        tenths = self.done * 10 // self.total if self.total else 10
        minutes = (time.time() - self.start) / 60
        left = f", about {minutes * (self.total - self.done) / self.done:.0f} min to go" if self.done else ""
        print(f"[{'#' * tenths}{'-' * (10 - tenths)}] {self.label}: {self.done} of {self.total} projects, "
              f"{minutes:.0f} min{left}", file=sys.stderr, flush=True)
