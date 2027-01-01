"""Slices (2026-12-29): whether the model's gain over the baseline in the main evaluation holds across groups of
   projects, or rests on a few. The saved main evaluation (evaluation-<metric>.json, the dataset's usual metric,
   simulation.descriptors RUNS) split by each attribute of a project's selection: a categorical descriptor's value, a
   numerical one's half (below its median or not), and whether the selection takes each node. A project whose node
   has several instances is left out of that node's attributes. Each group of LEAST or more projects forecast by both:
   the ratio error of each (median), the projects each is closer on and the sign test. Per attribute, whether its
   groups' gains differ beyond chance: the spread of the groups' mean gain in |log(actual / forecast)| against
   SHUFFLES shuffles of the groups among the projects. And the attributes in pairs, the cells of LEAST or more.

   Pass mark, fixed before its first run: where the model is closer than the baseline overall, it loses (the
   baseline closer on more projects, sign test p 0.01 or below) in no group of a single attribute. Reported beside:
   the cells of two attributes where it loses, and the attributes whose groups differ in gain with p below 0.05.
   Expected, also before the run: passed in most sources, with losses where a group's like cases are few.

   A score (2026-12-29, the LLM sources' benchmarks): with metric=<m>, the saved run with every descriptor
   (descriptors-on-<m>.json) read in the score's points, |actual - forecast|, as testing.forecasting.points reads it,
   the ratio breaking near zero. Pass mark as above, fixed before its run. Expected: passed, the gains uneven by
   method and, on UGI, by the safeguards flag (SNN.md 45). With a score, also the model's error less the baseline's
   over every project, its median and 95% interval (SNN.md 63, the pass mark on UGI's W/10 in MARK_63).

   py -m testing.checks.slices <dataset> [metric=<m>]     writes the section "<dataset>[ <m>]" of
                                    data/prospectingclaude/slices.txt"""

import math
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

import business
from simulation import Outdated, across, saved_runs
from simulation.descriptors import RUNS, named
from simulation.scoring import interval, median, ratio_error, sign_test

LEAST, SHUFFLES, P_LOSS, P_SPREAD = 30, 200, 0.01, 0.05
MARK_63 = {("ugi", "W/10"): True}                        # data/llm/llm-training/SNN.md 63, fixed before its run
SEVERAL = object()                                       # a node with several instances: no single value


def attributes(M, ids):
    """{project: {attribute: value}} for the projects given."""
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    nodes = [n for n in M["T"].nodes if n != M["T"].root]
    raw = {}
    for i in ids:
        sel = M["selections"].get(i)
        if sel is None:
            continue
        count = Counter(x.node for x in sel.instances.values())
        out = {f"takes {n}": "yes" if count[n] else "no" for n in nodes}
        for x in sel.instances.values():
            for k, v in x.values.items():
                if (x.node, k) in kinds and v is not None:
                    out[f"{x.node}.{k}"] = SEVERAL if count[x.node] > 1 else (kinds[(x.node, k)], v)
        raw[i] = out
    numbers = defaultdict(list)
    for vals in raw.values():
        for k, v in vals.items():
            if isinstance(v, tuple) and v[0] == "numerical" and isinstance(v[1], (int, float)):
                numbers[k].append(v[1])
    cut = {k: median(vs) for k, vs in numbers.items()}
    out = {}
    for i, vals in raw.items():
        mine = {}
        for k, v in vals.items():
            if v is SEVERAL:
                continue
            if isinstance(v, tuple):
                kind, v = v
                if kind == "numerical":
                    if not isinstance(v, (int, float)):
                        continue
                    v = f"below {cut[k]:g}" if v < cut[k] else f"{cut[k]:g} or more"
            mine[k] = str(v)
        out[i] = mine
    return out


def group(rows):
    """(n, model's ratio error, baseline's, closer, further, sign p) over rows (actual, model, baseline)."""
    closer = sum(miss(a, m) < miss(a, b) for a, m, b in rows)
    further = sum(miss(a, m) > miss(a, b) for a, m, b in rows)
    err = (lambda a, f: abs(a - f)) if POINTS else ratio_error
    return (len(rows), median([err(a, m) for a, m, _ in rows]), median([err(a, b) for a, _, b in rows]),
            closer, further, sign_test(closer, further))


POINTS = False                                           # a score read in its points (main's metric=)


def miss(a, f):
    """How far a forecast is from the actual: in points for a score, else |log(actual / forecast)|."""
    return abs(a - f) if POINTS else abs(math.log(a / f))


def shown(x):
    return f"{x:.2f}" if POINTS else f"{100 * x:.0f}%"


def loses(g):
    return g[4] > g[3] and g[5] <= P_LOSS


def spread_p(labels, gains, rng):
    """The spread (variance, weighted) of the groups' mean gain, and its p against shuffles of the labels."""
    codes = np.unique(labels, return_inverse=True)[1]
    sizes = np.bincount(codes)

    def spread(c):
        means = np.bincount(c, weights=gains) / sizes
        return float(np.sum(sizes * (means - gains.mean()) ** 2))
    seen = spread(codes)
    beyond = sum(spread(rng.permutation(codes)) >= seen for _ in range(SHUFFLES))
    return seen, (beyond + 1) / (SHUFFLES + 1)


def main(dataset, *args):
    global POINTS
    score = next((named(dataset, a.split("=", 1)[1]) for a in args if a.startswith("metric=")), None)
    POINTS = score is not None
    metric = score or next(m for d, m, _ in RUNS if d == dataset)
    name = f"descriptors-on-{metric}.json" if POINTS else f"evaluation-{metric}.json"
    with across("slices.txt", dataset + (f" {metric}" if POINTS else ""), [d for d, *_ in RUNS]):
        try:
            e = saved_runs(dataset, [name])[name]
        except (Outdated, FileNotFoundError, KeyError) as x:
            print(f"{dataset}: {name} not read, {x}")
            return
        ok = (lambda v: isinstance(v, (int, float))) if POINTS else (lambda v: isinstance(v, (int, float)) and v > 0)
        rows = {p["project"]: (p["actual"], p["model"]["0.5"], p["baseline"]["0.5"]) for p in e["projects"]
                if ok(p.get("actual")) and ok((p.get("model") or {}).get("0.5"))
                and ok((p.get("baseline") or {}).get("0.5"))}
        M = business.load_model(dataset)
        A = attributes(M, rows)
        if len(rows) < LEAST:
            print(f"{dataset} {metric}: {len(rows)} projects forecast by both in {name}, too few (a run scored by "
                  f"step has no whole project's baseline)")
            return
        whole = group(list(rows.values()))
        ahead = whole[1] < whole[2]
        unit = "points" if POINTS else "ratio error"
        print(f"{dataset} {metric}: {whole[0]} projects forecast by both in {name}; {unit} model "
              f"{shown(whole[1])}, baseline {shown(whole[2])}, closer {whole[3]}, further {whole[4]}, p "
              f"{whole[5]:.3f}")
        if POINTS:                                       # SNN.md 63: the model less the baseline, project by project
            less = lambda rs: median([abs(a - m) - abs(a - b) for a, m, b in rs])
            every = list(rows.values())
            low, high = interval(every, less) or (float("nan"),) * 2
            mark = MARK_63.get((dataset, metric))
            print(f"  the model's error less the baseline's, project by project: {less(every):+.2f} points "
                  f"({low:+.2f} to {high:+.2f}, 95% over the projects)"
                  + (f"; pass mark (SNN.md 63) below zero, the interval too: "
                     f"{'passed' if high < 0 else 'not passed'}" if mark else ""))
        keys = sorted({k for vals in A.values() for k in vals})
        rng, readable, lost, differ = np.random.default_rng(0), {}, [], []
        print(f"  by one attribute, the groups of {LEAST} or more: n, {unit} model / baseline, closer / further, "
              f"p; the attribute's spread of gains against {SHUFFLES} shuffles")
        for done, k in enumerate(keys, 1):
            groups = defaultdict(list)
            for i, vals in A.items():
                if k in vals:
                    groups[vals[k]].append(i)
            groups = {v: ps for v, ps in groups.items() if len(ps) >= LEAST}
            if len(groups) < 2:
                continue
            readable[k] = groups
            ids = [i for ps in groups.values() for i in ps]
            labels = np.array([A[i][k] for i in ids])
            gains = np.array([miss(rows[i][0], rows[i][2]) - miss(rows[i][0], rows[i][1]) for i in ids])
            seen, p = spread_p(labels, gains, rng)
            if p < P_SPREAD:
                differ.append(k)
            print(f"    {k} (groups differ p {p:.3f}):", flush=True)
            for v, ps in sorted(groups.items(), key=lambda t: -len(t[1])):
                g = group([rows[i] for i in ps])
                mark = "  LOSES" if loses(g) else ""
                if loses(g):
                    lost.append(f"{k} = {v}")
                print(f"      {v}: {g[0]}, {shown(g[1])} / {shown(g[2])}, {g[3]} / {g[4]}, p {g[5]:.3f}{mark}")
            if done % 10 == 0:
                print(f"  ({done} of {len(keys)} attributes read)", file=sys.stderr, flush=True)
        cells, cell_lost = 0, []
        for k1, k2 in combinations(sorted(readable), 2):
            together = defaultdict(list)
            for i, vals in A.items():
                if k1 in vals and k2 in vals:
                    together[(vals[k1], vals[k2])].append(i)
            for (v1, v2), ps in together.items():
                if len(ps) >= LEAST:
                    cells += 1
                    g = group([rows[i] for i in ps])
                    if loses(g):
                        cell_lost.append(f"{k1} = {v1} and {k2} = {v2}: {g[0]}, {shown(g[1])} / "
                                         f"{shown(g[2])}, {g[3]} / {g[4]}, p {g[5]:.3f}")
        print(f"  by two attributes: {cells} cells of {LEAST} or more, the model losing in {len(cell_lost)}")
        for line in cell_lost:
            print(f"    {line}")
        print(f"  {len(readable)} attributes readable; groups differing in gain (p below {P_SPREAD}): "
              + (", ".join(differ) if differ else "none") + f" (by chance about {P_SPREAD * len(readable):.1f})")
        if not ahead:
            print("  pass mark: not read, the model not closer than the baseline overall")
        else:
            print(f"  pass mark the model losing in no group of one attribute: "
                  + ("passed" if not lost else f"not passed, losing in {', '.join(lost)}"))


if __name__ == "__main__":
    main(*sys.argv[1:])
