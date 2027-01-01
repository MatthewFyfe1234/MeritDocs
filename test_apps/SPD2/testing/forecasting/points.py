"""Errors in points (2026-12-23): a score (a benchmark's) judged by how far the forecast is from it in the score's own
   units, not as a ratio, which breaks near zero (a MATH Lvl 5 of 2 forecast at 4 is 50% off, one of 40 forecast at
   44 10%). Reads saved whole-project runs, no forecast rerun; on the projects every run forecast:

   points        the median |actual - forecast| at r 0.5
   over 0.8      the share over the forecast at r 0.8
   difference    each run less the first, in points, with its 95% interval, the projects resampled (scoring.interval)

   py -m testing.forecasting.points <dataset> <metric> <run> <run> [...]     each run a saved descriptors run named by its
                                    label's middle ("on", "off", "less-base.IFEval": descriptors-<it>-<metric>.json);
                                    writes the section "<dataset> <metric>" of data/prospectingclaude/points.txt
   ... among=<node.descriptor>     only the projects every instance of whose node carries it (2026-12-29, SNN.md 54,
                                    55: the models the added descriptor reaches); the section "<dataset> <metric>
                                    among <node.descriptor>"; among=<node.descriptor>:<value> only those with that
                                    value on every instance (2026-12-29, SNN.md 112: the merges whose recipe differs)
   ... ratio                       a time's ratio error (scoring.ratio_error) in place of points (2026-12-29, matching
                                    too narrow: a group's descriptor never matched on, `descriptors less=`, against
                                    every descriptor, "on" first); the section "<dataset> <metric> ratio"
   ... took=<node>                 only the projects whose selection takes the node (2026-12-29, SNN.md 66: the
                                    merges, took=merge); the section "<dataset> <metric> took <node>"

   Matching too narrow (2026-12-29, after leave one group out, evaluation.group_out, where the errors fell with the
   group unseen): in Taipei (building.district), the fleet (visit.department), the courts (resolution.case type),
   the permits (permit.use) and Washington (project.agency category), every descriptor less that one against every
   descriptor, the baseline reading the same. Pass mark, fixed before its run: the run less the descriptor below on,
   its interval below zero, in 3 or more of the 5. Expected: not passed, the falls with the group unseen the smaller
   past's, not the matching's; passed would mean the like cases cut too narrowly in several sources. Run 2026-12-29:
   not passed, as expected, below with its interval in none of the five (EVIDENCE.md, A group the past has not
   seen)."""

import sys

import business
from simulation import Outdated, across, results, saved_runs
from simulation.descriptors import named
from simulation.scoring import beyond, interval, median, ratio_error


def carrying(dataset, key, value=None):
    """The projects with an instance of the node and the descriptor on every such instance, that value where given."""
    node, name = key.split(".", 1)
    out = set()
    for i, sel in business.load_model(dataset)["selections"].items():
        mine = [x for x in sel.instances.values() if x.node == node]
        if mine and all(x.values.get(name) is not None and (value is None or x.values.get(name) == value)
                        for x in mine):
            out.add(i)
    return out


def main(dataset, metric, *names):
    metric = named(dataset, metric)
    among = next((n.split("=", 1)[1] for n in names if n.startswith("among=")), None)
    among, _, value = (among or "").partition(":")
    among = named(dataset, among) if among else None
    if value:
        among += f":{value}"
    ratio = "ratio" in names
    took = next((n.split("=", 1)[1] for n in names if n.startswith("took=")), None)
    names = [n for n in names if not n.startswith(("among=", "took=")) and n != "ratio"]
    # as simulation.descriptors names them: the run's names with dashes for spaces, the metric as it is
    files = {n: f"descriptors-{n.replace('_', '-').replace(' ', '-')}-{metric}.json" for n in names}
    with across("points.txt", f"{dataset} {metric}" + (f" among {among}" if among else "")
                + (" ratio" if ratio else "") + (f" took {took}" if took else ""), [dataset]):
        runs = {}
        for n, f in files.items():
            if not (results(dataset) / f).is_file():
                print(f"{dataset} {metric}: {f} not saved")
                return
            try:
                runs[n] = {p["project"]: (p["actual"], p["model"]) for p in saved_runs(dataset, [f])[f]["projects"]
                           if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None
                           and p["model"].get("0.8") is not None}
            except Outdated as e:
                print(f"{dataset} {metric}: {f} not scored, {e}")
                return
        shared = sorted(set.intersection(*(set(r) for r in runs.values())))
        if among:
            shared = sorted(set(shared) & carrying(dataset, *among.split(":", 1)))
        if took:                                         # only the projects whose selection takes the node
            sel = business.load_model(dataset)["selections"]
            shared = [p for p in shared if any(x.node == took for x in sel[p].instances.values())]
        if ratio:                                        # a time: positive actuals and forecasts only
            shared = [p for p in shared if all(runs[n][p][0] > 0 and runs[n][p][1]["0.5"] > 0 for n in runs)]
        print(f"{dataset} {metric}, " + ("as ratio error" if ratio else "in points") + f": {len(shared)} projects "
              f"every run forecast" + (f", each carrying {among}" if among else "") + "; the median "
              + ("ratio error" if ratio else "|actual - forecast|") + " at r 0.5, the share over at r 0.8")
        if len(shared) < 10:
            print("  too few")
            return
        if ratio:
            err = lambda n, ps: median([ratio_error(runs[n][p][0], runs[n][p][1]["0.5"]) for p in ps])
            show = lambda x, sign="": f"{100 * x:{sign}.0f}%"
        else:
            err = lambda n, ps: median([abs(runs[n][p][0] - runs[n][p][1]["0.5"]) for p in ps])
            show = lambda x, sign="": f"{x:{sign}.2f} points"
        first = names[0]
        for n in names:
            over = sum(beyond(runs[n][p][0], runs[n][p][1]["0.8"]) for p in shared) / len(shared)
            line = f"  {n}: {show(err(n, shared))}, over {over:.2f}"
            if n != first:
                lo, hi = interval(shared, lambda ps: err(n, ps) - err(first, ps))
                line += (f"; less {first} {show(err(n, shared) - err(first, shared), '+')} ({show(lo, '+')} to "
                         f"{show(hi, '+')})" + (f", below with the interval: {'yes' if hi < 0 else 'no'}"
                                                 if ratio else ""))
            print(line)


if __name__ == "__main__":
    main(*sys.argv[1:])
