"""How many records a new method needs before its risk limits hold (2026-12-20), for SNN's growing network: what an insurer
asks before taking on a method with little behind it.

A step forecast from n of its own records alone (simulation.few_records), each n of NS, read at r 0.8, the limit exceeded
in 0.20 of projects if it holds:

   model         the model's forecast with its descriptors; where none of the n match the project it gives none
   plain         the n records as they are, no descriptors
   allowing      the same read further out for the few there are, at rank 0.8 (n + 1) of the n, so it holds whatever
                 the spread if the dates do not move on; past the largest record where that rank is beyond it (n under
                 4), so no limit can be given. From 5 records it is the plain one, whose percentile already reads
                 that rank

Over the steps of a source: the share of projects with a forecast, the share over the limit with its 95% interval over the
steps, and the typical ratio error; on later projects, then on others of the same dates.

With running, the steps still running at the cut are counted too, at least as long as they had run, and only later
projects read: whether limits missed there are the dates moving on or the past lacking its slowest. Where the metric is
the elapsed one, so not Moodle's work.

With metric=<m>, another metric's steps, paperwork or not (2026-12-23: the hub's Merging and Fine-tuning, in days).

   py -m testing.forecasting.new_method <dataset>|all [running|metric=<m>]     writes the dataset's section of
                                                                      data/prospectingclaude/new-method.txt"""

import math
import statistics as st
import sys

from business.analysis.forecasting import distribution, percentile
from simulation import across
from simulation.few_records import NS, RUNS, draws
from simulation.progress import Progress
from simulation.scoring import interval, over, ratio

WAYS = ("model", "plain", "allowing")


def run(dataset, say, running=False, chosen=None):
    metric = chosen or RUNS[dataset]
    got, asked, steps = {}, {}, set()                    # (later, n, way): step: [(actual, median, limit)]
    for view, s, n, later, trace, known, tests, _ in draws(dataset, lambda k: Progress(f"{dataset} draws", k), running,
                                                           chosen):
        if running and not later:
            continue
        M, memo, v = view.M, {}, sorted(known)
        steps.add(s)
        rank = math.ceil(0.8 * (n + 1))
        plain = (st.median(v), percentile(v, 0.8))
        allowing = (plain[0], v[rank - 1]) if rank <= n else None
        for p, actual in tests:
            f = distribution(s, metric, p, trace, M["selections"], M["mu"], M["T"], uses=M["uses"].get(metric),
                             samples=1001, memo=memo)
            for way, x in (("model", f and (percentile(f, 0.5), percentile(f, 0.8))), ("plain", plain),
                           ("allowing", allowing)):
                asked[later, n, way] = asked.get((later, n, way), 0) + 1
                if x and x[0] > 0:
                    got.setdefault((later, n, way), {}).setdefault(s, []).append((actual, *x))
    say(f"{dataset} {metric}: {len(steps)} steps, each as if new: {', '.join(sorted(steps))}")
    for later in (True,) if running else (True, False):
        say(f"  read on {'later projects' if later else 'others of the same dates'}")
        for n in NS:
            cells = []
            for way in WAYS:
                by = got.get((later, n, way))
                if not by:
                    cells.append(f"{way} none")
                    continue
                flat = lambda cs: [x for c in cs for x in c]
                share = lambda cs: over([(a, limit) for a, _, limit in flat(cs)])
                cs = list(by.values())
                low, high = interval(cs, share, draws=500)
                cells.append(f"{way} {len(flat(cs)) / asked[later, n, way]:.0%} forecast, {share(cs):.2f} over "
                             f"({low:.2f} to {high:.2f}), {ratio([(a, m) for a, m, _ in flat(cs)]):.0%} off")
            say(f"    {n} records: " + "; ".join(cells))


def main(which, how=None, chosen=None):
    if how and how.startswith("metric="):
        how, chosen = None, how.split("=", 1)[1].replace("_", " ")
    runs = [d for d in RUNS if not how or d != "moodle"]
    if which not in ("all", *runs) or how not in (None, "running"):
        sys.exit(f"new_method: {which} is not one of {', '.join(runs)}, or {how} is not running")
    for dataset in runs:
        if which in ("all", dataset):
            with across("new-method.txt", (f"{dataset} running" if how else dataset) + (f" {chosen}" if chosen else ""),
                        [k for d in RUNS for k in (d, f"{d} running")]):
                run(dataset, lambda s="": print(s, flush=True), bool(how), chosen)


if __name__ == "__main__":
    main(*sys.argv[1:3])
