"""Where the model trails its own baseline (2026-12-23, a review): at a single step the model's forecast and the
   whole-project baseline read the same descriptors and should nearly agree, yet on the scores the model is well
   behind. Reads a saved run (descriptors-on-<metric>.json), no forecast; on the models both forecast, the median
   error in points of each, split by what might part them: the method, whether a base carries the score, how many
   bases, the model's size band; and the share of models where the two forecasts differ by more than 5 points.

   py -m simulation.step_vs_whole <dataset> <metric> [<run>]     writes its section of
                                    data/prospectingclaude/step-vs-whole.txt; run another saved one,
                                    descriptors-<run>-<metric>.json (backoff5, say), than on
   py -m simulation.step_vs_whole <dataset> <metric> copy     against copying the bases' score (copied)"""

import sys

import preparation
from simulation import Outdated, across, results, saved_runs
from simulation.descriptors import named
from simulation.outcomes import cut, described, load
from simulation.scoring import interval, median

METHODS = ("finetuning", "merge", "scratch", "continued")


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


def copied(dataset, metric, which="on"):
    """Against copying the material (2026-12-23, a review): the rival "the model scores what its bases scored", their
       mean, on the models the saved run forecast whose bases all carry the score; the model's median error in points
       less the copy's, with its 95% interval resampling the models, and the same of the model reading the bases' score
       alone (descriptors only=<metric>, where saved). The tougher rival, the copy and shift: the copy plus the median
       shift of the children made the same way (method and tag) before, in the model's own fold. Split by what is
       known before the score (the method, a fine-tune's tag, the precision, the weights' type as uploaded) and, as
       asked, by how far the model's score ended from its bases' (2 points or less, more), a split by the outcome,
       where the copy fails by construction. Pass mark, fixed before the first run: the model below the copy and
       below the copy and shift, each interval below zero, on BBH, MMLU-PRO and MATH Lvl 5."""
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
    rows = {}
    for i, p in saved["model"].items():
        if i not in of:
            continue
        copy, method = of[i]
        rows[i] = {"actual": p["actual"], "copy": copy, "model": p["model"]["0.5"],
                   "copy and shift": copy + shift[i] if i in shift else None,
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
                            ("bases alone", "copy")):
            got = [r for r in rs if r[side] is not None and r[rival] is not None]
            if len(got) >= 10:
                low, high = interval(got, less(side, rival), draws=1000) or (float("nan"),) * 2
                cells.append(f"{side} {median([abs(r['actual'] - r[side]) for r in got]):.2f}, less {rival} "
                             f"{less(side, rival)(got):+.2f} ({low:+.2f} to {high:+.2f}, n {len(got)})")
        print(f"  {label} (n {len(rs)}): " + "; ".join(cells))
    every = list(rows.values())
    line("all", every)
    for by in ("method", "precision", "weight type", "moved"):
        groups = {}
        for r in every:
            groups.setdefault(r[by], []).append(r)
        for k, rs in sorted(groups.items()):
            if len(rs) >= 10:
                line(f"{by} {k}", rs)


def main(dataset, metric, which="on", how=None):
    if which == "copy":
        which, how = "on", "copy"
    metric = named(dataset, metric)
    with across("step-vs-whole.txt", f"{dataset} {metric}" + ("" if which == "on" else f" {which}")
                + (" copy" if how else ""), [dataset]):
        (copied if how else run)(dataset, metric, which)


if __name__ == "__main__":
    main(*sys.argv[1:])
