"""Bounds a test's size, reports its progress, and keeps what its projects share, so a long run is shorter and
   can be judged as it goes.

   CAP                 at most this many projects tested in one run, evenly spaced over all the folds'
                       projects in order
   Progress            a bar on stderr at each tenth of the way, and at least once a minute: done of total,
                       minutes so far and to go
   note                a line on stderr naming what a test does next, where no bar counts it
   (and once a minute with nothing else shown, a line saying what was shown last and how long ago, so a test
    working past its last bar is never silent; 2026-12-16)
   Memo                the forecasts' working on one past (see business.analysis.forecasting.points), kept
                       while the folds share that past, as every fold of the others does
   records_by_project  the trace's records by project, read once, so a project's delivery reads only its
                       own"""

import sys
import threading
import time

CAP = 500
QUIET = 60                                               # seconds without a line before one is shown
_last = {"at": time.time(), "line": "", "since": time.time()}    # the last line shown, when, and when its work began
_lock = threading.Lock()


def _say(line, began=None):
    with _lock:
        print(line, file=sys.stderr, flush=True)
        _last.update(at=time.time(), line=line, since=began or time.time())
    _watch()


def note(text):
    """What the test does next, where no bar counts it."""
    _say(f"... {text}")


def _watch():
    """Once started, a line whenever QUIET seconds pass with nothing shown: what was shown last, and the minutes since
       its work began."""
    if getattr(_watch, "on", False):
        return
    _watch.on = True

    def loop():
        while True:
            time.sleep(5)
            with _lock:
                quiet = time.time() - _last["at"] >= QUIET
                line, since = _last["line"], _last["since"]
            if quiet and line:
                shown = line.split("] ", 1)[-1] if line.startswith("[") else line.lstrip(". ")
                with _lock:
                    print(f"... still working, {(time.time() - since) / 60:.0f} min since: {shown[:90]}",
                          file=sys.stderr, flush=True)
                    _last["at"] = time.time()
    threading.Thread(target=loop, daemon=True).start()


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
        tenth = self.total and self.done * 10 // self.total > self.shown
        if tenth or time.time() - _last["at"] >= QUIET:  # each tenth, and at least once a minute
            self.shown = self.done * 10 // self.total if self.total else 10
            self.show()

    def show(self):
        tenths = self.done * 10 // self.total if self.total else 10
        minutes = (time.time() - self.start) / 60
        left = f", about {minutes * (self.total - self.done) / self.done:.0f} min to go" if self.done else ""
        done = "; the bar's work done, the test goes on" if self.total and self.done >= self.total else ""
        _say(f"[{'#' * tenths}{'-' * (10 - tenths)}] {self.label}: {self.done} of {self.total} projects, "
             f"{minutes:.0f} min{left}{done}", None if done else self.start)
