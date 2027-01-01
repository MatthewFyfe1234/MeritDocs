"""Ranking siblings (2026-12-29, SNN.md 46): whether the model orders the children of the same bases as their scores
   fall, which copying the bases cannot, as it gives every sibling the same score. Siblings: projects whose bases (the
   base node's descriptor naming the base's project, testing.forecasting.lineage's SOURCES) are the same set, 2 or
   more of them forecast in the saved run with every descriptor. A pair whose scores differ is in the right order
   where the forecast at r 0.5 orders it as the scores do, a half where the forecast ties; the share right against
   0.5, the copy's, with its 95% interval over the sets of siblings resampled. And what choosing by the forecast is
   worth (SNN.md 52): in each set, the score of the sibling the forecast ranks first (the mean of those tied first)
   less the set's mean, what a choice at random gets; the mean over the sets, with its 95% interval. Reads the saved
   run, no forecast rerun.

   py -m testing.forecasting.siblings <dataset> <metric> [<run>]     the run descriptors-<run>-<metric>.json, "on" (every
                                    descriptor) by default (SNN.md 51, less-model.safeguards_removed); writes the
                                    section "<dataset> <metric>[ <run>]" of data/prospectingclaude/siblings.txt"""

import sys
from itertools import combinations

import business
from simulation import Outdated, across, saved_runs
from simulation.descriptors import named
from simulation.scoring import interval
from testing.forecasting.lineage import SOURCES

LEAST = 10                                               # sets of siblings, the fewest read


def bases(M, c):
    """{project: frozenset of its bases' ids}, the projects with any."""
    node, field = c["base"]
    out = {}
    for i, sel in M["selections"].items():
        found = frozenset(x.values.get(field) for x in sel.instances.values()
                          if x.node == node and x.values.get(field))
        if found:
            out[i] = found
    return out


def counted(sets):
    """(pairs in the right order, a tie a half; pairs whose scores differ; of them tied in the forecast), over the
       sets, each [(actual, forecast)]."""
    right = total = tied = 0
    for rows in sets:
        for (a, fa), (b, fb) in combinations(rows, 2):
            if a == b:
                continue
            total += 1
            tied += fa == fb
            right += 1 if (fa - fb) * (a - b) > 0 else 0.5 if fa == fb else 0
    return right, total, tied


def share(sets):
    right, total, _ = counted(sets)
    return right / total if total else None


def gained(sets):
    """The mean over the sets of the first-ranked sibling's score less the set's mean."""
    out = []
    for rows in sets:
        best = max(f for _, f in rows)
        first = [a for a, f in rows if f == best]
        out.append(sum(first) / len(first) - sum(a for a, _ in rows) / len(rows))
    return sum(out) / len(out) if out else None


def main(dataset, metric, run="on"):
    metric = named(dataset, metric)
    name = f"descriptors-{run.replace('_', '-').replace(' ', '-')}-{metric}.json"
    with across("siblings.txt", f"{dataset} {metric}" + ("" if run == "on" else f" {run}"), [dataset]):
        try:
            run = saved_runs(dataset, [name])[name]
        except Outdated as e:
            print(f"{dataset} {metric}: {name} not scored, {e}")
            return
        of = bases(business.load_model(dataset), SOURCES[dataset])
        groups = {}
        for p in run["projects"]:
            if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None and p["project"] in of:
                groups.setdefault(of[p["project"]], []).append((p["actual"], p["model"]["0.5"]))
        sets = [g for g in groups.values() if len(g) >= 2]
        right, total, tied = counted(sets)
        print(f"{dataset} {metric}: siblings, the children of the same bases, in {name}; "
              f"{len(sets)} sets, {sum(map(len, sets))} models, {total} pairs whose scores differ, {tied} of them "
              f"tied in the forecast")
        if len(sets) < LEAST or not total:
            print(f"  too few (under {LEAST} sets)")
            return
        lo, hi = interval(sets, share)
        print(f"  in the right order {right / total:.2f} ({lo:.2f} to {hi:.2f}); the copy 0.50, every sibling alike; "
              f"pass mark above 0.5, its interval above: {'passed' if lo > 0.5 else 'not passed'}")
        low, high = interval(sets, gained)
        print(f"  choosing the sibling the forecast ranks first: {gained(sets):+.2f} points on the set's mean, a choice "
              f"at random ({low:+.2f} to {high:+.2f}); pass mark above zero, its interval above: "
              f"{'passed' if low > 0 else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
