"""How a numerical descriptor reaches the fit (2026-12-23, a review): planted on a model's size, the forecast did not
   move (planted_score). For a few projects, each forecast once from every other project's records, it shows what the
   step's forecast read: the project's key (its categorical values, the numerical descriptors and nodes it is scaled
   by), its inputs, how many past points matched and whether they were merged across unbound descriptors, how many of
   them hold each numerical input at more than one value, the inputs the fit kept (fitting.independent), and whether
   the fit was solved or the matching values resampled. Read only: the model's own functions, watched as they run.

   folds: each project forecast from its fold's past (preparation.fold_of), as the evaluation forecasts it.

   copy: against copying the bases' score (copied).

   py -m testing.forecasting.numeric_trace <dataset> <metric> [n=<projects>] [folds|copy]
                                                                         writes its section of
                                                                         data/prospectingclaude/numeric-trace.txt"""

import dataclasses
import sys

from business.analysis import forecasting
from business.implementation.fitting import least_squares as fitting
from simulation import across
from simulation.descriptors import named
from simulation.outcomes import described, load
from simulation.scoring import median

N = 8
SPLIT = {"llm-training": {"minutes": ("model.accelerators", 512)}}   # the number projects are split by, half each side
DEFAULT = ("model.parameters", 14)


def watched(i, s, m, M, uses, trace=None):
    """distribution(s, m, i) on the whole trace, or the one given (i's own records left out by it), with what it
       read."""
    seen = {}
    matching, fit, whole = forecasting._matching, fitting._fit, fitting._whole

    def matching_seen(*a):
        out = matching(*a)
        seen["key"], seen["points"], seen["group"] = a[14], [t for t in out[0] if t[0] != i], out[2]
        return out

    def fit_seen(rows, ys):
        held = fit(rows, ys)
        seen["kept"], seen["n"] = list(held["kept"]), len(ys)
        return held

    def whole_seen(held, *a):
        out = whole(held, *a)
        seen["b"], seen["x"] = held.get("b"), list(a[0])
        return out
    forecasting._matching, fitting._fit, fitting._whole = matching_seen, fit_seen, whole_seen
    try:
        f = forecasting.distribution(s, m, i, trace or M["trace"], M["selections"], M["mu"], M["T"], uses=uses,
                                     combine=M.get("combine", {}).get(m))
    finally:
        forecasting._matching, fitting._fit, fitting._whole = matching, fit, whole
    seen["samples"] = f
    return seen


def run(dataset, metric, n, folds=False):
    M = load(dataset)
    if folds:                                            # each project forecast from its fold's past, as the evaluation
        import preparation
        given = preparation.settings(dataset)
        past = lambda p, t: [r for r in preparation.fold_of({**M, "trace": t}, given, p).past]
    else:
        past = lambda p, t: t
    uses = M["uses"].get(metric)
    by, at = SPLIT.get(dataset, {}).get(metric, DEFAULT)
    first = {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            first.setdefault(r.project, r.step)
    side = {True: [], False: []}
    for p in sorted(first):
        v = described(M, p, by)
        if v is not None:
            side[v >= at].append(p)
    hit = set(side[True])                                # planted as planted_score plants a number: +5, or +5%
    up = (lambda v: v * 1.05) if metric == "minutes" else (lambda v: v + 5)
    planted = [dataclasses.replace(r, value=up(r.value)) if r.metric == metric and r.project in hit
               and isinstance(r.value, (int, float)) else r for r in M["trace"]]
    print(f"{dataset} {metric}: {n // 2} projects with {by} {at} or more, {n - n // 2} below, evenly spaced in id order;"
          f" the forecast's median as recorded and with the {by} {at} or more planted "
          f"({'+5%' if metric == 'minutes' else '+5 points'})")
    for big, ps in ((True, side[True]), (False, side[False])):
        k = n // 2 if big else n - n // 2
        for p in [ps[j * len(ps) // k] for j in range(k)] if ps else []:
            seen = watched(p, first[p], metric, M, uses, past(p, M["trace"]))
            key = seen.get("key")
            if key is None:
                print(f"  {p}: no key read")
                continue
            group, numerical, counted = key
            names = [f"{a}.{b}" for a, b in numerical] + [str(x) for x in counted]
            points = seen["points"]
            varied = [len({px[c] for _, px, _ in points}) > 1 for c in range(len(names))]
            kept = seen.get("kept")
            merged = seen["group"] is not None and seen["group"][0][0] == "merged"
            solved = "resampled" if seen.get("b") is None else "solved " + ", ".join(
                f"{w:+.3g}" for w in seen["b"])
            print(f"  {p} ({by} {described(M, p, by)}), step {first[p]}: {len(group)} categorical values, "
                  f"{len(points)} past points matched{' (merged)' if merged else ''}")
            print("    inputs: " + (", ".join(f"{nm} {v:g}{'' if vr else ' (alike in all matched)'}" for nm, v, vr in
                                           zip(names, seen.get("x", []), varied)) or "none"))
            print(f"    the fit kept: {', '.join(names[c] for c in kept) if kept else 'none'} "
                  f"(on {seen.get('n', 0)} points); {solved}")
            again = watched(p, first[p], metric, M, uses, past(p, planted))
            mid = lambda f: f"{median(f):.4g}" if f else "none"
            print(f"    planted among the matched: {sum(q in hit for q, _, _ in points)} of {len(points)}; "
                  f"median {mid(seen['samples'])} as recorded, {mid(again['samples'])} planted")


def copied(dataset, metric, n):
    """Against copying the bases' score (2026-12-23, after step_vs_whole copy: the model reading the base's score alone
       trails the copy): n models whose bases all carry the score, evenly spaced in id order, each forecast from its
       fold's past reading the bases' score alone; the actual, the bases' mean, the forecast's median, the past points
       matched with their median child less base, and the fit's inputs and coefficients."""
    import preparation
    M = load(dataset)
    given = preparation.settings(dataset)
    first, base = {}, {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            first.setdefault(r.project, (r.step, r.value))
    for p in first:
        scores = [x.values.get(metric) for x in M["selections"][p].instances.values() if x.node == "base"]
        if scores and all(isinstance(v, (int, float)) for v in scores):
            base[p] = sum(scores) / len(scores)
    ps = sorted(base)
    print(f"{dataset} {metric}: {n} of the {len(ps)} models whose bases all carry the score, each from its fold's past, "
          f"reading the bases' score alone")
    errors = []
    for p in [ps[j * len(ps) // n] for j in range(n)]:
        step, actual = first[p]
        past = preparation.fold_of(M, given, p).past
        seen = watched(p, step, metric, M, {("base", metric)}, past)
        f = seen["samples"]
        if not f:
            print(f"  {p}: no forecast")
            continue
        points = seen.get("points", [])
        shift = [y - base[q] for q, _, y in points if q in base and isinstance(y, (int, float))]
        errors.append((abs(actual - median(f)), abs(actual - base[p])))
        print(f"  {p}: actual {actual:.2f}, bases {base[p]:.2f}, forecast {median(f):.2f} "
              f"(80% {sorted(f)[int(0.1 * len(f))]:.2f} to {sorted(f)[int(0.9 * len(f))]:.2f}); "
              f"{len(points)} past points matched{', median child less base ' + format(median(shift), '+.2f') if shift else ''}")
        print(f"    inputs {', '.join(f'{v:g}' for v in seen.get('x', [])) or 'none'}; kept "
              f"{seen.get('kept')} on {seen.get('n', 0)} points; "
              + ("resampled" if seen.get("b") is None else "solved " + ", ".join(f"{w:+.3g}" for w in seen["b"])))
    if errors:
        print(f"  median error, forecast {median([a for a, _ in errors]):.2f}, copy {median([b for _, b in errors]):.2f}")


def main(dataset, metric, *how):
    metric = named(dataset, metric)
    n = next((int(h.split("=", 1)[1]) for h in how if h.startswith("n=")), N)
    folds, copy = "folds" in how, "copy" in how
    with across("numeric-trace.txt", f"{dataset} {metric}" + (" folds" if folds else "") + (" copy" if copy else ""),
                [dataset]):
        copied(dataset, metric, n) if copy else run(dataset, metric, n, folds)


if __name__ == "__main__":
    main(*sys.argv[1:])
