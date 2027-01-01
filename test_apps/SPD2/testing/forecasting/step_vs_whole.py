"""Where the model trails its own baseline (2026-12-23, a review): at a single step the model's forecast and the
   whole-project baseline read the same descriptors and should nearly agree, yet on the scores the model is well
   behind. Reads a saved run (descriptors-on-<metric>.json), no forecast; on the models both forecast, the median
   error in points of each, split by what might part them: the method, whether a base carries the score, how many
   bases, the model's size band; and the share of models where the two forecasts differ by more than 5 points.

   py -m testing.forecasting.step_vs_whole <dataset> <metric> [<run>]     writes its section of
                                    data/prospectingclaude/step-vs-whole.txt; run another saved one,
                                    descriptors-<run>-<metric>.json (backoff5, say), than on
   py -m testing.forecasting.step_vs_whole <dataset> <metric> copy [carried|scrambled|fitted|gated|gated_datasets|pooled|pooled_fit|shrunk]
                                    against copying the bases' score (copied), with the score carried from the bases
                                    (carry), the links broken, the bases' score weighted by a fitted b, or the copy
                                    where the model is forecast to stay on its bases and the model's forecast where to
                                    move (gated; gated_datasets, its like children first by the datasets named)"""

import sys

import preparation
from simulation import Outdated, across, results, saved_runs
from simulation.descriptors import named
from simulation.outcomes import cut, described, load
from simulation.scoring import interval, median

METHODS = ("finetuning", "merge", "scratch", "continued", "foundation")     # llm-training's and ugi's
# SNN.md 60's pass mark, fixed before its run, by score: (the rival it must also be level with, the bound on the
# interval's upper end, the pooled less the copy); level with a rival, the upper end below POOLED_LEVEL
POOLED = {"BBH": (None, 0.5), "MMLU-PRO": (None, 0.5), "MATH Lvl 5": (None, 0.5), "NatInt": (None, 0.5),
          "IFEval": (None, 0.0), "W/10": ("model", 0.0)}
POOLED_LEVEL = 0.25
# SNN.md 61's, fixed before its run: shrunk towards the model's change, the interval's upper end below POOLED_BOTH
# less the copy and less the model alike, on each of POOLED's scores
POOLED_BOTH = 0.5


def run(dataset, metric, which="on"):
    name = f"descriptors-{which}-{metric}.json"
    try:
        saved = saved_runs(dataset, [name])[name]
    except (Outdated, KeyError, OSError) as e:
        print(f"{dataset} {metric}: {name} not read, {e}")
        return
    M = load(dataset)
    both = [p for p in saved["projects"] if isinstance(p["actual"], (int, float))
            and p["model"].get("0.5") is not None and p["baseline"].get("0.5") is not None]
    print(f"{dataset} {metric}: {len(both)} models both forecast; the median error in points, model | baseline")

    def kind(p):
        inst = list(M["selections"][p].instances.values())
        bases = [i for i in inst if i.node == "base"]
        return {"method": next((i.node for i in inst if i.node in METHODS), "none"),
                "base scored": "yes" if any(i.values.get(metric) is not None for i in bases) else "no",
                "bases": str(min(len(bases), 2)) + ("+" if len(bases) >= 2 else ""),
                "size band": str(cut(described(M, p, "model.parameters"), (3, 8, 14, 33, 70)))}

    kinds = {p["project"]: kind(p["project"]) for p in both}
    err = lambda ps, side: median([abs(p["actual"] - p[side]["0.5"]) for p in ps])
    apart = sum(abs(p["model"]["0.5"] - p["baseline"]["0.5"]) > 5 for p in both)
    print(f"  all: {err(both, 'model'):.2f} | {err(both, 'baseline'):.2f}; the two more than 5 points apart on "
          f"{apart} ({apart / max(1, len(both)):.0%})")
    for by in ("method", "base scored", "bases", "size band"):
        groups = {}
        for p in both:
            groups.setdefault(kinds[p["project"]][by], []).append(p)
        print(f"  by {by}: " + "; ".join(f"{k} {err(v, 'model'):.2f} | {err(v, 'baseline'):.2f} (n {len(v)})"
                                         for k, v in sorted(groups.items())))


def carry(dataset, M, metric, base, tested):
    """{model: the forecast's median} with the bases' score carried (2026-12-23, a review): the score as the bases'
       arriving at the method and the step forecasting only the change. Each past model's record the change, its score
       less its bases' mean (the models whose bases all carry it; the rest's records left out), forecast by the model
       from the fold's past with every descriptor the score reads but the bases' score, backing off as the dataset
       sets; the bases' mean added back. Not the master's: the change is tried here before the master is changed.
       Each model's score forecast at the step recording it, the method's (2026-12-29; before, Leaderboard
       evaluation's for all)."""
    import dataclasses
    from business.analysis.forecasting import distribution
    at = {r.project: r.step for r in M["trace"] if r.metric == metric}
    uses = set(M["uses"].get(metric) or ()) - {("base", metric)}
    out = {}
    for fold in preparation.folds(M, preparation.settings(dataset)):
        want = [i for i in fold.tested if i in tested]
        if not want:
            continue
        past = [dataclasses.replace(r, value=r.value - base[r.project]) if r.metric == metric else r
                for r in fold.past if r.metric != metric or (r.project in base and isinstance(r.value, (int, float)))]
        memo = {}
        for i in want:
            if i not in at:
                continue
            f = distribution(at[i], metric, i, past, M["selections"], M["mu"], M["T"], uses=uses, memo=memo)
            if f:
                out[i] = median(f) + base[i]
    print(f"  carried: {len(out)} of {len(tested)} forecast", flush=True)
    return out


FIT_LEAST = 20
MOVE, LIKE = 2, 5                                        # points from the bases' mean that count as moving; the
#                                                          fewest past like children a gate reads, else every past one


def gate(dataset, M, metric, of, tested, by_datasets=False):
    """{model: whether forecast to move} (2026-12-29, SNN.md 48): a model forecast to move more than MOVE points from
       its bases' mean where half or more of the fold's past children made the same way (method and tag, as the copy
       and shift's) and alike in the safeguards flag moved so, LIKE or more of them, else every past child; known
       before the score, as the like cases are the model's own past. With by_datasets (SNN.md 53), the like children
       first those naming any dataset it names (lineage's SOURCES' datasets, materials at the method's steps), LIKE or
       more, else as above."""
    kind = lambda i: (of[i][1], described(M, i, "model.safeguards removed"))
    named = {}
    if by_datasets:
        from testing.forecasting.lineage import SOURCES
        steps, prefix = SOURCES[dataset]["datasets"]
        for r in M["trace"]:
            if r.materials and r.step in steps:
                named.setdefault(r.project, set()).update(m for m in r.materials if m.startswith(prefix))
    out = {}
    for fold in preparation.folds(M, preparation.settings(dataset)):
        moved, by_named = {}, {}
        for r in fold.past:
            if r.metric == metric and r.project in of and isinstance(r.value, (int, float)):
                m = abs(r.value - of[r.project][0]) > MOVE
                moved.setdefault(kind(r.project), []).append(m)
                for d in named.get(r.project, ()):
                    by_named.setdefault(d, []).append(m)
        every = [m for v in moved.values() for m in v]
        for i in fold.tested:
            if i in of and i in tested:
                alike = [m for d in named.get(i, ()) for m in by_named.get(d, ())]
                use = alike if len(alike) >= LIKE else \
                    moved.get(kind(i), []) if len(moved.get(kind(i), [])) >= LIKE else every
                if use:
                    out[i] = sum(use) / len(use) >= 0.5
    return out


def copied(dataset, metric, which="on", with_change=False, scramble=False, fit_weight=False, gated=False,
           pooled=False):
    """Against copying the material (2026-12-23, a review): the rival "the model scores what its bases scored", their
       mean, on the models the saved run forecast whose bases all carry the score; the model's median error in points
       less the copy's, with its 95% interval resampling the models, and the same of the model reading the bases' score
       alone (descriptors only=<metric>, where saved). The tougher rival, the copy and shift: the copy plus the median
       shift of the children made the same way (method and tag) before, in the model's own fold. Split by what is
       known before the score (the method, a fine-tune's tag, the precision, the weights' type as uploaded) and, as
       asked, by how far the model's score ended from its bases' (2 points or less, more), a split by the outcome,
       where the copy fails by construction. Pass mark, fixed before the first run: the model below the copy and
       below the copy and shift, each interval below zero, on BBH, MMLU-PRO and MATH Lvl 5. With carried, the score
       carried from the bases (carry); pass mark, fixed before its first run: carried below the copy, the interval
       below zero, on BBH, MMLU-PRO and MATH Lvl 5. With scrambled (2026-12-23, a review), the links broken: each
       model's copy dealt afresh among the models of its size band (the bands as run's), its median error against the
       real copy's; pass mark, fixed before its first run (SNN.md 13): twice or more. With fitted (2026-12-28), SNN's
       form: the bases' score an input weighted by a fitted b (the fitted dict above), its r 0.8 from the fit's
       residuals; pass mark, fixed before its first run (SNN.md 37): the fitted below the copy, the interval below
       zero, on each of BBH, MMLU-PRO and MATH Lvl 5. With pooled (2026-12-29, SNN.md 60), the run with the change
       pooled (descriptors fit=pooled, business.implementation.fitting.pooled) against the copy, the copy and shift,
       the model and the plain baseline, and its share over r 0.8; the pass mark is SNN.md 60's, by score (POOLED).
       With pooled_fit (2026-12-29, SNN.md 61), the same of the run shrunk towards the model's change (descriptors
       fit=pooled:towards=fit); its pass mark POOLED_BOTH's. With shrunk (2026-12-29, SNN.md 62), the same of the run
       with the change fitted, each weight shrunk (descriptors fit=shrunk); its pass mark POOLED_BOTH's."""
    runs = {"model": f"descriptors-{which}-{metric}.json",
            "bases alone": f"descriptors-only-{metric.replace(' ', '-')}-{metric}.json"}
    if pooled:
        run = {"fit": "pooled-towards-fit", "shrunk": "shrunk"}.get(pooled, "pooled")
        runs["pooled"] = f"descriptors-fit-{run}-{metric}.json"
    saved = {}
    for k, name in runs.items():
        try:
            saved[k] = {p["project"]: p for p in saved_runs(dataset, [name])[name]["projects"]
                        if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None}
        except (Outdated, KeyError, OSError) as e:
            print(f"{dataset} {metric}: {name} not read, {e}")
    if "model" not in saved:
        return
    M = load(dataset)

    def made(i):                                         # (the bases' mean, the method with a fine-tune's tag)
        inst = list(M["selections"][i].instances.values())
        scores = [x.values.get(metric) for x in inst if x.node == "base"]
        if not scores or any(not isinstance(v, (int, float)) for v in scores):
            return None
        tag = next((x.values.get("tagged") for x in inst if x.node == "finetuning"), None)
        return sum(scores) / len(scores), next((x.node for x in inst if x.node in METHODS), "none") + (
            f" {tag}" if tag else "")
    of = {i: m for i in M["selections"] if (m := made(i))}
    scrambled = {}                                       # each model's copy dealt afresh within its size band
    if scramble:
        import random
        rng, bands = random.Random(0), {}
        for i in sorted(of):
            bands.setdefault(cut(described(M, i, "model.parameters"), (3, 8, 14, 33, 70)), []).append(i)
        for ids in bands.values():
            dealt = [of[i][0] for i in ids]
            rng.shuffle(dealt)
            scrambled.update(zip(ids, dealt))
    # the shift rival: the copy plus the median shift of the children made the same way before, in the model's own fold
    shift = {}
    for fold in preparation.folds(M, preparation.settings(dataset)):
        moved = {}
        for r in fold.past:
            if r.metric == metric and r.project in of and isinstance(r.value, (int, float)):
                moved.setdefault(of[r.project][1], []).append(r.value - of[r.project][0])
        for i in fold.tested:
            if i in of and len(moved.get(of[i][1], ())) >= 5:
                shift[i] = median(moved[of[i][1]])
    carried = carry(dataset, M, metric, {i: c for i, (c, _) in of.items()},
                    {i for i in saved["model"] if i in of}) if with_change else {}
    # the bases' score weighted (2026-12-28, SNN.md 37): score = a + b x, x the bases' mean, a and b least squares over
    # the fold's past children made the same way (FIT_LEAST or more, else every past child), the weight b fitted
    fitted = {}
    if fit_weight:
        from testing.forecasting.small_runs import weighted
        for fold in preparation.folds(M, preparation.settings(dataset)):
            pts = {}
            for r in fold.past:
                if r.metric == metric and r.project in of and isinstance(r.value, (int, float)):
                    pts[r.project] = (of[r.project][0], r.value)
            every = list(pts.values())
            for i in fold.tested:
                if i not in of or i not in saved["model"]:
                    continue
                same = [v for p, v in pts.items() if of[p][1] == of[i][1]]
                use = same if len(same) >= FIT_LEAST else every
                if len(use) >= FIT_LEAST:
                    fitted[i] = weighted(use, of[i][0])
    rows = {}
    for i, p in saved["model"].items():
        if i not in of:
            continue
        copy, method = of[i]
        rows[i] = {"actual": p["actual"], "copy": copy, "model": p["model"]["0.5"],
                   "copy and shift": copy + shift[i] if i in shift else None, "carried": carried.get(i),
                   "fitted": fitted[i][0] if i in fitted else None, "fitted 0.8": fitted[i][1] if i in fitted else None,
                   "model 0.8": p["model"].get("0.8"),
                   "pooled": saved.get("pooled", {}).get(i, {}).get("model", {}).get("0.5"),
                   "pooled 0.8": saved.get("pooled", {}).get(i, {}).get("model", {}).get("0.8"),
                   "baseline": (p.get("baseline") or {}).get("0.5"),
                   "bases alone": saved.get("bases alone", {}).get(i, {}).get("model", {}).get("0.5"),
                   "method": method, "precision": described(M, i, "model.precision") or "none",
                   "weight type": described(M, i, "publication.weight type") or "none",
                   "moved": "more than 2 points" if abs(p["actual"] - copy) > 2 else "2 points or less"}
    print(f"{dataset} {metric}: {len(rows)} models forecast whose bases all carry the score; the median error in "
          f"points, and less the copy's (95% over the models); the copy and shift the copy plus the median shift of "
          f"the children made the same way in the fold's past, 5 or more")

    def less(side, rival="copy"):
        def gap(rs):
            rs = [r for r in rs if r[side] is not None and r[rival] is not None]
            return median([abs(r["actual"] - r[side]) for r in rs]) - median([abs(r["actual"] - r[rival]) for r in rs]) \
                if rs else None
        return gap

    def line(label, rs):
        cells = [f"copy {median([abs(r['actual'] - r['copy']) for r in rs]):.2f}"]
        for side, rival in (("copy and shift", "copy"), ("model", "copy"), ("model", "copy and shift"),
                            ("bases alone", "copy"), ("carried", "copy"), ("fitted", "copy"),
                            ("fitted", "copy and shift"), ("fitted", "model")):
            got = [r for r in rs if r[side] is not None and r[rival] is not None]
            if len(got) >= 10:
                low, high = interval(got, less(side, rival), draws=1000) or (float("nan"),) * 2
                cells.append(f"{side} {median([abs(r['actual'] - r[side]) for r in got]):.2f}, less {rival} "
                             f"{less(side, rival)(got):+.2f} ({low:+.2f} to {high:+.2f}, n {len(got)})")
        print(f"  {label} (n {len(rs)}): " + "; ".join(cells))
    every = list(rows.values())
    if pooled:
        rs = [r for r in every if r["pooled"] is not None]
        if len(rs) < 10:
            print(f"  pooled: {len(rs)} models forecast, too few")
            return
        print(f"  pooled {median([abs(r['actual'] - r['pooled']) for r in rs]):.2f} points (n {len(rs)}), each rival's "
              f"error less the pooled's rival-wise, the difference pooled less rival (95% over the models):")
        gaps = {}
        for rival in ("copy", "copy and shift", "model", "baseline"):
            got = [r for r in rs if r[rival] is not None]
            if len(got) >= 10:
                low, high = interval(got, less("pooled", rival), draws=1000) or (float("nan"),) * 2
                gaps[rival] = (less("pooled", rival)(got), low, high)
                print(f"    {rival} {median([abs(r['actual'] - r[rival]) for r in got]):.2f}: pooled less it "
                      f"{gaps[rival][0]:+.2f} ({low:+.2f} to {high:+.2f}, n {len(got)})")
        over = [r for r in rs if r["pooled 0.8"] is not None]
        share = sum(r["actual"] > r["pooled 0.8"] for r in over) / len(over) if over else None
        print(f"  pooled over its r 0.8: {share:.2f} (nominal 0.20; mark 0.15 to 0.25)" if share is not None else
              "  pooled over its r 0.8: none read")
        for by in ("method", "moved"):
            for k in sorted({r[by] for r in rs}):
                g = [r for r in rs if r[by] == k]
                if len(g) >= 10:
                    print(f"    {by} {k} (n {len(g)}): pooled {median([abs(r['actual'] - r['pooled']) for r in g]):.2f}, "
                          f"copy {median([abs(r['actual'] - r['copy']) for r in g]):.2f}, "
                          f"model {median([abs(r['actual'] - r['model']) for r in g]):.2f}")
        mark = POOLED.get(metric)
        if mark and pooled in ("fit", "shrunk"):
            ok = all(r in gaps and gaps[r][2] < POOLED_BOTH for r in ("copy", "model"))
            print(f"  pass mark (SNN.md {61 if pooled == 'fit' else 62}) the interval less the copy and less the model below {POOLED_BOTH:+.2f}: "
                  f"{'passed' if ok else 'not passed'}")
        elif mark and "copy" in gaps:
            rival, bound = mark
            ok = gaps["copy"][2] < bound and (rival is None or (rival in gaps and gaps[rival][2] < POOLED_LEVEL))
            print(f"  pass mark (SNN.md 60) the interval less the copy below {bound:+.2f}"
                  + (f" and less the {rival} below {POOLED_LEVEL:+.2f}" if rival else "")
                  + f": {'passed' if ok else 'not passed'}")
        return
    if scramble:
        real = median([abs(r["actual"] - r["copy"]) for r in every])
        broken = median([abs(r["actual"] - scrambled[i]) for i, r in rows.items()])
        print(f"  the links broken (each copy from a random model's bases in its size band): copy {real:.2f}, "
              f"scrambled {broken:.2f}, {broken / real if real else float('inf'):.1f} times; pass mark twice or "
              f"more: {'passed' if broken >= 2 * real else 'not passed'}")
        return
    if gated:
        calls = gate(dataset, M, metric, of, set(rows), by_datasets=gated == "gated_datasets")
        rs = [dict(r, gated=r["model"] if calls[i] else r["copy"], move=calls[i]) for i, r in rows.items() if i in calls]
        moves = [abs(r["actual"] - r["copy"]) > MOVE for r in rs]
        right = sum(r["move"] == m for r, m in zip(rs, moves)) / max(1, len(rs))
        print(f"  whether each moves more than {MOVE} points from its bases, forecast from the like children before "
              f"it (n {len(rs)}): {sum(moves) / max(1, len(rs)):.2f} moved, {sum(r['move'] for r in rs)} forecast to; "
              f"the call right in {right:.2f}, the commoner outcome alone {max(moves.count(True), moves.count(False)) / max(1, len(rs)):.2f}")
        ok = True
        for rival in ("copy", "model"):
            low, high = interval(rs, less("gated", rival), draws=1000) or (float("nan"),) * 2
            ok &= high < 0
            print(f"  gated {median([abs(r['actual'] - r['gated']) for r in rs]):.2f}, less {rival} "
                  f"{less('gated', rival)(rs):+.2f} ({low:+.2f} to {high:+.2f})")
        print(f"  pass mark the gated below the copy and the model, each interval below zero: "
              f"{'passed' if ok else 'not passed'}")
        return
    line("all", every)
    if fit_weight:
        for side in ("fitted", "model"):
            rs = [r for r in every if r[side] is not None and r[side + " 0.8"] is not None]
            if rs:
                print(f"  {side} over its r 0.8: {sum(r['actual'] > r[side + ' 0.8'] for r in rs) / len(rs):.2f} "
                      f"(n {len(rs)}, nominal 0.20)")
        rs = [r for r in every if r["fitted"] is not None]
        low, high = interval(rs, less("fitted"), draws=1000) or (float("nan"),) * 2
        print(f"  pass mark the fitted below the copy, the interval below zero: "
              f"{'passed' if high < 0 else 'not passed'} ({low:+.2f} to {high:+.2f})")
    for by in ("method", "precision", "weight type", "moved"):
        groups = {}
        for r in every:
            groups.setdefault(r[by], []).append(r)
        for k, rs in sorted(groups.items()):
            if len(rs) >= 10:
                line(f"{by} {k}", rs)


def main(dataset, metric, which="on", how=None):
    if which == "copy":
        which, how = "on", "copy" if how is None else how
    change, scramble, fit_weight = how == "carried", how == "scrambled", how == "fitted"
    gated = how if how in ("gated", "gated_datasets") else False
    pooled = {"pooled_fit": "fit", "shrunk": "shrunk"}.get(how, how == "pooled")
    metric = named(dataset, metric)
    with across("step-vs-whole.txt", f"{dataset} {metric}" + ("" if which == "on" else f" {which}")
                + (" copy" if how else "") + (" carried" if change else "") + (" scrambled" if scramble else "")
                + (" fitted" if fit_weight else "") + (f" {gated}" if gated else "") + (" shrunk" if pooled == "shrunk" else " pooled" if pooled else "")
                + (" towards fit" if pooled == "fit" else ""),
                [dataset]):
        if how:
            copied(dataset, metric, which, change, scramble, fit_weight, gated, pooled)
        else:
            run(dataset, metric, which)


if __name__ == "__main__":
    main(*sys.argv[1:])
