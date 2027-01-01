"""Leave one group out (2026-12-29): whether the model carries over to a group it has never seen, a new firm, method
   or recipe, forecast from the records the others left. The projects of the evaluation with every descriptor
   (descriptors-on-<metric>.json, the dataset's usual metric and projects a fold, simulation.descriptors RUNS) split
   by a categorical descriptor's value (node.descriptor, a project with several instances of the node left out); each
   fold's past cut, for each group, to the projects outside it, model and baseline alike, so neither has any record
   of the group; the descriptor let go where its value has no past (hooks.descriptor_fallback). Groups of LEAST or
   more projects tested, the rest left out. Against the ordinary run on the same projects: each run's ratio error,
   model and baseline, and the projects the model is closer on than the baseline, with the sign test.

   Pass mark, fixed before its first run: with its group unseen the model is still closer than the baseline on more
   projects, sign test p 0.05 or below, in each source and grouping run. Expected, also before the run: passed where
   the ordinary run's gain is clear, the gain smaller than in the ordinary run.

   A score (2026-12-29, the LLM sources' benchmarks): with metric=<m>, that metric, read in its points as
   testing.forecasting.points reads it, the ratio breaking near zero; pass mark as above.

   By agent (2026-12-30, UGI's owners, before a descriptor): agent:<step>[,<step>...] in place of node.descriptor,
   the group each project's one agent at whichever of those steps it has.

   py -m testing.evaluation.group_out <dataset> <node.descriptor>|agent:<steps> [metric=<m>]     saves group-out-<node.descriptor>-<metric>.json
                                    and writes the section "<dataset> <node.descriptor>" of
                                    data/prospectingclaude/group-out.txt"""

import contextlib
import dataclasses
import json
import math
import sys
from collections import defaultdict

import business
import preparation
from simulation import across, results
from simulation.descriptors import RUNS, named
from simulation.hooks import descriptor_fallback
from simulation.prospecting import evaluate
from simulation.scoring import median, ratio_error, sign_test

LEAST = 30


@contextlib.contextmanager
def groups_out(of, tested):
    """Each fold split by group: its tested projects of each group (among tested) forecast from the past without
       that group's projects."""
    original = preparation.folds

    def folds(M, given):
        out = []
        for f in original(M, given):
            mine = defaultdict(list)
            for i in f.tested:
                if i in tested and i in of:
                    mine[of[i]].append(i)
            for g, ids in mine.items():
                out.append(dataclasses.replace(f, name=f"{f.name} {g}", tested=ids,
                                               past=[r for r in f.past if of.get(r.project) != g],
                                               closed={p for p in f.closed if of.get(p) != g}))
        return out
    preparation.folds = folds
    try:
        yield
    finally:
        preparation.folds = original


POINTS = False                                           # a score read in its points (main's metric=)


def ok(v):
    return isinstance(v, (int, float)) and (POINTS or v > 0)


def scored(e):
    """{project: (actual, model, baseline)}, both forecast, all above zero (any, for a score)."""
    return {p["project"]: (p["actual"], p["model"]["0.5"], p["baseline"]["0.5"]) for p in e["projects"]
            if ok(p.get("actual")) and ok((p.get("model") or {}).get("0.5"))
            and ok((p.get("baseline") or {}).get("0.5"))}


def miss(a, f):
    return abs(a - f) if POINTS else abs(math.log(a / f))


def err(rows, k):
    """The median error of column k (1 the model, 2 the baseline), shown: in points, or as the ratio error."""
    if POINTS:
        return f"{median([abs(r[0] - r[k]) for r in rows]):.2f} points"
    return f"{100 * median([ratio_error(r[0], r[k]) for r in rows]):.0f}%"


def line(label, rows):
    closer = sum(miss(a, m) < miss(a, b) for a, m, b in rows)
    further = sum(miss(a, m) > miss(a, b) for a, m, b in rows)
    p = sign_test(closer, further)
    print(f"  {label}: model {err(rows, 1)}, baseline {err(rows, 2)}; the model closer on {closer}, further on "
          f"{further}, p {p:.3f}")
    return closer, further, p


def main(dataset, key, *args):
    global POINTS
    score = next((named(dataset, a.split("=", 1)[1]) for a in args if a.startswith("metric=")), None)
    POINTS = score is not None
    metric = score or next(m for d, m, _ in RUNS if d == dataset)
    steps = key.split(":", 1)[1].split(",") if key.startswith("agent:") else None
    key = key if steps else named(dataset, key)
    node, field = key.split(".", 1) if not steps else (None, None)
    on = f"descriptors-on-{metric}.json"
    with across("group-out.txt", f"{dataset} {key}", [d for d, *_ in RUNS]):
        path = results(dataset) / on
        if not path.is_file():
            print(f"{dataset}: {on} not saved")
            return
        ordinary = scored(json.loads(path.read_text(encoding="utf-8")))
        M = business.load_model(dataset)
        of = {}
        if steps:
            from simulation.outcomes import at_step
            for step in steps:
                of.update(at_step(M, step))
        for i, sel in M["selections"].items() if not steps else ():
            mine = [x.values.get(field) for x in sel.instances.values() if x.node == node]
            if len(mine) == 1 and mine[0] is not None:
                of[i] = str(mine[0])
        sizes = defaultdict(int)
        for i in ordinary:
            if i in of:
                sizes[of[i]] += 1
        kept = {g for g, n in sizes.items() if n >= LEAST}
        tested = {i for i in ordinary if of.get(i) in kept}
        print(f"{dataset} {metric}, {key}: {len(kept)} groups of {LEAST} or more among the {len(ordinary)} projects "
              f"of {on}, {len(tested)} projects; each forecast with its group's records out of the past", flush=True)
        if len(kept) < 2:
            print("  too few groups")
            return
        label = f"group-out-{key.replace(' ', '-').replace(':', '-').replace(',', '-')}-{metric}"
        with groups_out(of, tested), (descriptor_fallback((node, field)) if node else contextlib.nullcontext()):
            evaluate(dataset, label, metric, None, contexts=False)
        # read back as saved: in memory the ranks are numbers, in the file text, as in the ordinary run
        out = scored(json.loads((results(dataset) / f"{label}.json").read_text(encoding="utf-8")))
        if not set(out) & set(ordinary):
            print("  no project forecast by both runs")
            return
        both = sorted(set(out) & set(ordinary))
        print(f"\n{dataset} {metric}, {key}, on the {len(both)} projects both runs forecast:")
        line("ordinary", [ordinary[i] for i in both])
        closer, further, p = line("its group unseen", [out[i] for i in both])
        print("  by group, its group unseen, n: ratio error model / baseline (ordinary model)")
        for g in sorted(kept, key=lambda g: -sizes[g]):
            ids = [i for i in both if of[i] == g]
            if ids:
                mine = [out[i] for i in ids]
                print(f"    {g}, {len(ids)}: {err(mine, 1)} / {err(mine, 2)} ({err([ordinary[i] for i in ids], 1)})")
        print(f"  pass mark the model closer on more, p 0.05 or below, its group unseen: "
              f"{'passed' if closer > further and p <= 0.05 else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
