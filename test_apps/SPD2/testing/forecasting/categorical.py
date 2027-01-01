"""A categorical metric forecast through the model (business.analysis.forecasting.distribution): at each step, the
   share of each value among the matching past projects' records, the categorical descriptors separating them, on the
   dataset's folds. Scored for one value at a time, its forecast share against whether the project's record took it:
   the Brier score against the base rate (the value's share at the step in the past, no descriptors), and calibration,
   the projects binned by forecast share, each bin's forecast against the share that took the value.

   py -m testing.forecasting.categorical <dataset> <metric> <step:value,...> [uses=<descriptor>,...]
                                [all=<node.descriptor>:<value>]     writes the dataset's section (with the options
                                                                    named) of data/prospectingclaude/categorical.txt
   uses (2026-12-23, a review): the metric read by those descriptors in place of the dataset's; all: scored too on the
   projects where every instance of the node has the value (the hub's new removals, every base unflagged). Spaces as
   underscores (simulation.descriptors named).

   A numerical metric holding a few values is scored the same way, the value read as a number (2026-12-30,
   data/moodle/testing-ideas.md, Repeated work: Rework): Moodle's failed, 1 where the review or test sent the work
   back, its likelihood forecast at each check (moodle failed peer-review:1,test:1). The model's samples of such a
   metric run between its values, so the chance of 1 is their mean, held within 0 and 1, not their count of 1."""

import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import DrawnOn, distribution, recorded_value
from simulation import across
from simulation.descriptors import named
from simulation.progress import Memo, Progress, plan, records_by_project

BINS = (0, 0.1, 0.2, 0.3, 0.5, 1.01)


def every(M, i, key, value):
    """Whether project i has an instance of key's node and every one of them has the value."""
    node, name = key.split(".", 1)
    got = [x.values.get(name) for x in M["selections"][i].instances.values() if x.node == node]
    return bool(got) and all(v == value for v in got)


def run(dataset, metric, targets, say, uses=None, subset=None):
    M = business.load_model(dataset)
    S, mu, T = M["selections"], M["mu"], M["T"]
    numerical = M["G"].metrics[metric].kind == "numerical"   # a 0 or 1 recorded as a number, such as Moodle's failed
    if numerical:
        targets = {s: float(v) for s, v in targets.items()}
    # the forecast's share of the value: its samples' count of it, or for a 0 or 1 recorded as a number, whose
    # samples run between, their mean held within 0 and 1 (the chance of 1)
    share = (lambda xs, v: min(1.0, max(0.0, st.mean(xs))) if v == 1 else 1 - min(1.0, max(0.0, st.mean(xs)))) \
        if numerical else (lambda xs, v: xs.count(v) / len(xs))
    uses = uses if uses is not None else M["uses"].get(metric)
    own = records_by_project(M["trace"])
    actual = {(i, s): recorded_value(rs, s, i, metric) for i, rs in own.items() for s in {r.step for r in rs}
              if any(r.metric == metric and r.step == s for r in rs)}
    given = preparation.settings(dataset)
    planned = plan(preparation.folds(M, given), lambda i: any((i, s) in actual for s in targets))
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    rows = {s: [] for s in targets}                      # (forecast share, base rate, took the value)
    memo = Memo()
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        past = {s: [r.value for r in fold.past if r.metric == metric and r.step == s] for s in targets}
        held = {}                                        # each project's own values in the past, (project, step)
        for r in fold.past:
            if r.metric == metric and r.step in targets:
                held.setdefault((r.project, r.step), []).append(r.value)
        for i in chosen:
            bar.step()
            for s, value in targets.items():
                if (i, s) not in actual or not past[s]:
                    continue
                samples = distribution(s, metric, i, fold.past, S, mu, T, uses=uses, memo=shared)
                if samples is None:
                    continue
                # the base rate without the project's own value, which the leave-one-out folds' past holds
                others = list(past[s])
                for v in held.get((i, s), []):
                    others.remove(v)
                if not others:
                    continue
                rows[s].append((share(samples, value), others.count(value) / len(others),
                                actual[(i, s)] == value, subset is None or every(M, i, *subset)))
    drawn = lambda u: next((x for x in (u if isinstance(u, tuple) else (u,)) if isinstance(x, DrawnOn)), None)
    label = lambda u: (f"{drawn(u).metric} drawn from {drawn(u).step}" if drawn(u)   # P(s), 2026-12-29: ("", DrawnOn)
                       else ".".join(u) if isinstance(u, tuple) else u)
    say(f"{dataset} {metric}, at most {sum(len(c) for _, c in planned)} projects"
        + ("" if uses is None else f", reading {', '.join(sorted(label(u) for u in uses)) or 'nothing'}"))
    for s, value in targets.items():
        r = rows[s]
        if not r:
            say(f"  {s}, {value}: no forecast")
            continue
        brier = lambda k, rs=r: st.mean((x[k] - x[2]) ** 2 for x in rs)
        model, base = brier(0), brier(1)
        say(f"  {s}, {value} ({len(r)} forecast, {st.mean(x[2] for x in r):.0%} took it): Brier model {model:.3f}, "
            f"base rate {base:.3f}, skill {1 - model / base:+.2f}")
        part = [x for x in r if x[3]]
        if subset is not None and part:
            m, b = brier(0, part), brier(1, part)
            say(f"    where every {subset[0]} is {subset[1]} ({len(part)}, {st.mean(x[2] for x in part):.1%} took "
                f"it): Brier model {m:.3f}, base rate {b:.3f}, skill {1 - m / b if b else float('nan'):+.2f}")
        cells = []
        for lo, hi in zip(BINS, BINS[1:]):
            b = [x for x in r if lo <= x[0] < hi]
            if b:
                cells.append(f"{lo:.1f}-{min(hi, 1):.1f}: forecast {st.mean(x[0] for x in b):.2f}, "
                             f"took {st.mean(x[2] for x in b):.2f} (n {len(b)})")
        say("    calibration: " + " | ".join(cells))


def main(dataset, metric, targets, *how):
    metric = named(dataset, metric)
    targets = dict(t.split(":", 1) for t in targets.split(","))
    given = {h.split("=", 1)[0]: h.split("=", 1)[1] for h in how if "=" in h}
    # a descriptor as the model's uses hold it, (node, name); a bare node as itself
    uses = frozenset(tuple(n.split(".", 1)) if "." in n else n for n in
                     (named(dataset, u) for u in given["uses"].split(","))) if "uses" in given else None
    subset = tuple(named(dataset, x) for x in given["all"].split(":", 1)) if "all" in given else None
    section = dataset if not how else f"{dataset} {metric} {' '.join(how)}"
    with across("categorical.txt", section, [dataset]):
        run(dataset, metric, targets, lambda s="": print(s, flush=True), uses, subset)


if __name__ == "__main__":
    main(*sys.argv[1:])
