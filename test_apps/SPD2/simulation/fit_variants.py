"""A limited trial of changes to the step forecast (2026-11-29), each a switch in simulation.fit_trials, the model's
forecast replaced by that one for each arm:

   widen    WIDEN: a fit's residuals scaled by sqrt(n / (n - p)), so a fit on few points has a wider spread; the
            whole-project baseline widened alike (evaluation.baseline's widen), as decided in NOTES
   shrink   SHRINK_K = 20: a step's matching past projects, h, mixed with all the step's past projects at h / (h + 20),
            as the categorical metrics are; with none matching, the step's past projects alone, so the step still
            has a forecast
   both     the two together
   fallback STEP_FALLBACK: where no past project matches, the step's past projects alone; matched steps unchanged
   ratio    RATIO_FALLBACK: where too few points fix the fit, the step scaled by one input's ratio, not resampled
            unscaled
   robust   ROBUST: the fit reweighted against outliers (Huber)
   recency  RECENCY: past projects weighted by their age at the project's filing, a half-life of two fold blocks
   year     YEAR: the filing date, in years, one more numerical input to each step's fit, a trend over time; run
            with its placebo, the filing dates shuffled across projects
   ridge    RIDGE = 1: each input's coefficient shrunk towards none in units of its spread, as dslib_it/combined.py
   bagging  BAG = 50: the fit refitted on 50 resamples of the points, as dslib_it/combined.py (2026-12-01: these two
            beyond the DSLIB sources)

   py -m simulation.fit_variants <dataset> <set> [kind=categorical|numerical]     set fallback, ratio, robust, recency,
                                                     ridge or bagging, each against the model as it is; writes
                                                     fit-<set>[-<kind>].txt; with kind, both arms reading only the
                                                     descriptors of that kind; with bounded (2026-12-08), every arm
                                                     with the steps running at each fold's start counted at least as
                                                     long as they had run (simulation.running_bound), -bounded.txt

Each dataset's main evaluation, contexts off, at its usual settings; every arm scored on the projects every arm's
model and the baseline forecast, with how many the model forecast in each arm. Typical error, ratio error (over and
under alike) and the share over at r 0.8.

   py -m simulation.fit_variants <dataset>      writes data/<dataset>/prospectingclaude/fit-variants.txt"""

import contextlib
import random
import sys

import business
import preparation
from simulation import evaluation, fit_trials, results
from simulation.descriptors import of_kind
from simulation.hooks import model
from simulation.scoring import error, median, ratio_error

RUNS = {"bpic2012": ("turnaround", 300), "wahis": ("days", 300), "msha": ("hours", 300), "levy": ("hours", None),
        "pharma": ("hours", None), "dslib-it": ("duration", None), "moodle": ("turnaround", 200),
        "scales": ("duration", 300), "sf-buildings": ("days", 300), "hot": ("work", None), "lade": ("minutes", 500),
        "dslib-construction": ("cost", None), "etp": ("turnaround", None),
        "mimic-iv-hospital": ("duration", None), "taipei": ("days", 300)}
ARMS = ("as is", "widen", "shrink", "both")


def half_life(dataset):
    """Two of the dataset's fold blocks, in days; a year where it has no folds in time."""
    f = preparation.settings(dataset).get("folds", {})
    if f.get("kind") != "time":
        return 365
    return 2 * f["days"] if f.get("days") else 2 * 30.4 * f.get("months", 6)


@contextlib.contextmanager
def arm(name, dataset):
    base = evaluation.baseline
    widen, shrink = name in ("widen", "both"), name in ("shrink", "both")
    switches = {"WIDEN": widen, "SHRINK_K": 20 if shrink else None, "STEP_FALLBACK": name == "fallback",
                "RATIO_FALLBACK": name == "ratio", "ROBUST": name == "robust",
                "RIDGE": 1.0 if name == "ridge" else None, "BAG": 50 if name == "bagging" else None}
    if name == "recency":
        switches["RECENCY"] = {"times": preparation.filed(business.load_model(dataset)), "half": half_life(dataset)}
    if name in ("year", "year-placebo"):
        times = preparation.filed(business.load_model(dataset))
        if name == "year-placebo":                       # the filing dates shuffled across projects: a trend counts
            ids, dates = sorted(times), list(times.values())     # only if it beats the year read at random
            random.Random(0).shuffle(dates)
            times = dict(zip(ids, dates))
        switches["YEAR"] = {"times": times}
    if widen:
        evaluation.baseline = lambda info, others, kinds, *a, **kw: base(info, others, kinds, *a, **{**kw, "widen": True})
    try:
        with fit_trials.trial(**switches):
            yield
    finally:
        evaluation.baseline = base


def main(dataset, arms="main", *rest):
    metric, per_fold = RUNS[dataset]
    # kind=categorical|numerical (2026-12-05): every arm reading only the descriptors of that kind
    # (simulation.descriptors.of_kind), as the descriptors' runs do, so a variant is tried where the kind gains
    kind = next((a.split("=", 1)[1] for a in rest if a.startswith("kind=")), None)
    # bounded (2026-12-08): every arm with the steps running at each fold's start in its past at least as long as they
    # had run (simulation.running_bound), so a variant is tried with the test window's missing long steps counted
    bounded = "bounded" in rest
    from simulation.running_bound import bounded as bounding
    runs, stepped = {}, {}
    # year (2026-12-08): its placebo, the filing dates shuffled, run beside it
    for name in ARMS if arms == "main" else ("as is", "year", "year-placebo") if arms == "year" else ("as is", arms):
        print(f"{dataset}: arm {name}", file=sys.stderr, flush=True)
        reading = model(uses=of_kind(metric, kind)) if kind else contextlib.nullcontext()
        with arm(name, dataset), reading, bounding(dataset) if bounded else contextlib.nullcontext():
            e = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)
        runs[name] = {p["project"]: p for p in e["projects"]}
        if "every_step" in e:                            # scored by step (evaluation.by_steps, 2026-12-02)
            stepped[name] = e["every_step"]
    if stepped:
        pct = lambda x: "-" if x is None else "miss" if x == float("inf") else f"{100 * x:.0f}%"
        lines = [f"{dataset} {metric}, contexts off, scored by step (every recorded step against the plain median):",
                 f"  {'arm':8} {'typical m / plain':>18}  {'ratio m / plain':>16}  {'over r 0.8':>10}  closer / further"]
        for name, a in stepped.items():
            p = a["paired"]
            lines.append(f"  {name:8} {pct(a['typical']['model']):>8} / {pct(a['typical']['baseline']):<7}  "
                         f"{pct(a['ratio']['model']):>6} / {pct(a['ratio']['baseline']):<7}  "
                         f"{a['summary'][0.8]['model']:>10.2f}  {p['closer']} / {p['further']}, p {p['p']:.3f}")
        text = "\n".join(lines)
        print(text, flush=True)
        name = (("fit-variants" if arms == "main" else f"fit-{arms}") + (f"-{kind}" if kind else "")
                + ("-bounded" if bounded else "") + ".txt")
        (results(dataset) / name).write_text(text + "\n", encoding="utf-8")
        return
    has = lambda p, kind: p[kind].get(0.5) is not None
    based = any(has(p, "baseline") for ps in runs.values() for p in ps.values())   # DSLIB IT has none: the model alone
    if "models" in rest:                                 # models (2026-12-08): scored on the projects every arm's
        based = False                                    # model forecast, the baseline's own gaps not narrowing them
    common = sorted(set.intersection(*({q for q, p in ps.items() if has(p, "model") and (has(p, "baseline") or not based)}
                                       for ps in runs.values())), key=str)
    pct = lambda x: "-" if x is None else "miss" if x == float("inf") else f"{100 * x:.0f}%"
    lines = [f"{dataset} {metric}, contexts off, on the {len(common)} projects every arm's model and baseline forecast "
             f"(of {len(next(iter(runs.values())))} tested):",
             f"  {'arm':8} {'forecast':>8}  {'typical m / b':>13}  {'ratio m / b':>13}  {'over r 0.8 m / b':>16}"]
    for name, ps in runs.items():
        n = sum(has(p, "model") for p in ps.values())
        row = []
        for side in ("model", "baseline"):
            pairs = [(ps[q]["actual"], ps[q][side]) for q in common if has(ps[q], side)]
            row.append((median([error(a, f[0.5]) for a, f in pairs]), median([ratio_error(a, f[0.5]) for a, f in pairs]),
                        sum(a > f[0.8] for a, f in pairs) / len(pairs) if pairs else None))
        (mt, mr, mo), (bt, br, bo) = row
        two = lambda x: "-" if x is None else f"{x:.2f}"
        lines.append(f"  {name:8} {n:>8}  {pct(mt):>5} / {pct(bt):<5}  {pct(mr):>5} / {pct(br):<5}  "
                     f"{two(mo):>7} / {two(bo):<5}")
    text = "\n".join(lines)
    print(text, flush=True)
    name = (("fit-variants" if arms == "main" else f"fit-{arms}") + (f"-{kind}" if kind else "")
            + ("-bounded" if bounded else "") + ("-models" if "models" in rest else "") + ".txt")
    (results(dataset) / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
