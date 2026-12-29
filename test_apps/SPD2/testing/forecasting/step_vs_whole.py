"""Where the model trails its own baseline (2026-12-23, a review): at a single step the model's forecast and the
   whole-project baseline read the same descriptors and should nearly agree, yet on the scores the model is well
   behind. Reads a saved run (descriptors-on-<metric>.json), no forecast; on the models both forecast, the median
   error in points of each, split by what might part them: the method, whether a base carries the score, how many
   bases, the model's size band; and the share of models where the two forecasts differ by more than 5 points.

   py -m testing.forecasting.step_vs_whole <dataset> <metric> [<run>]     writes its section of
                                    data/prospectingclaude/step-vs-whole.txt; run another saved one,
                                    descriptors-<run>-<metric>.json (backoff5, say), than on
   py -m testing.forecasting.step_vs_whole <dataset> <metric> copy [carried|scrambled|fitted]     against copying the bases'
                                    score (copied), with the score carried from the bases (carry), the links broken,
                                    or the bases' score weighted by a fitted b"""

import sys

import preparation
from simulation import Outdated, across, results, saved_runs
from simulation.descriptors import named
from simulation.outcomes import cut, described, load
from simulation.scoring import interval, median

METHODS = ("finetuning", "merge", "scratch", "continued", "foundation")     # llm-training's and ugi's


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


def copied(dataset, metric, which="on", with_change=False, scramble=False, fit_weight=False):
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
       zero, on each of BBH, MMLU-PRO and MATH Lvl 5."""
    runs = {"model": f"descriptors-{which}-{metric}.json",
            "bases alone": f"descriptors-only-{metric.replace(' ', '-')}-{metric}.json"}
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
    if scramble:
        real = median([abs(r["actual"] - r["copy"]) for r in every])
        broken = median([abs(r["actual"] - scrambled[i]) for i, r in rows.items()])
        print(f"  the links broken (each copy from a random model's bases in its size band): copy {real:.2f}, "
              f"scrambled {broken:.2f}, {broken / real if real else float('inf'):.1f} times; pass mark twice or "
              f"more: {'passed' if broken >= 2 * real else 'not passed'}")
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
    metric = named(dataset, metric)
    with across("step-vs-whole.txt", f"{dataset} {metric}" + ("" if which == "on" else f" {which}")
                + (" copy" if how else "") + (" carried" if change else "") + (" scrambled" if scramble else "")
                + (" fitted" if fit_weight else ""), [dataset]):
        if how:
            copied(dataset, metric, which, change, scramble, fit_weight)
        else:
            run(dataset, metric, which)


if __name__ == "__main__":
    main(*sys.argv[1:])
