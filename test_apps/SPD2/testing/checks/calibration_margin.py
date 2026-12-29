"""Calibration's margin for chance, allowing for projects sharing a past (added 2026-11-28). The share over the
forecast at r 0.8 is judged against a margin that treats projects as independent (evaluation.scores' slack, two
binomial standard errors); but a forward block's projects are forecast from one past, so their misses go together.
From each saved evaluation: the share over, the binomial margin, and a 95% interval from resampling whole folds
(1,000 draws), so a block that runs long counts once, not once a project. Leave-one-out folds hold one project each,
so there the two agree. And the model less the baseline, in typical error (points) and mean pinball score, with its
95% interval from resampling folds likewise, against proper-scores.txt's, which resamples projects.

   py -m testing.checks.calibration_margin      writes data/prospectingclaude/calibration-margin.txt"""

import json
import math
import random
from collections import defaultdict

from business import DATA
from simulation import results
from simulation.scoring import beyond

R = 0.8
FILES = {"moodle": "evaluation-turnaround.json", "bpic2012": "evaluation-turnaround.json",
         "scales": "evaluation-duration.json", "sf-buildings": "evaluation-days.json", "msha": "evaluation-days.json",
         "wahis": "evaluation-days.json", "hot": "evaluation-work.json", "lade": "evaluation-minutes.json",
         "pharma": "evaluation-hours.json", "levy": "evaluation-hours.json",
         "dslib-it": "evaluation-duration.json", "dslib-construction": "evaluation-cost.json",
         "washington": "evaluation-days.json", "nyc-parks": "evaluation-days-nocontext.json"}


CONTEXTS_ON = {"moodle", "sf-buildings", "lade", "washington"}     # whose evaluation-<metric>.json has contexts on


def contexts_off(dataset, name):
    """The run with contexts off where one is saved (descriptors-on-<metric>.json, as proper_scores reads it), else
       the named run (2026-12-05): a whole-project forecast reading later steps' contexts from when they became ready
       carries hindsight, and for Moodle, the permits and LaDe evaluation-<metric>.json has contexts on."""
    from simulation import results
    off = name.replace("evaluation-", "descriptors-on-")
    return off if (results(dataset) / off).is_file() else name


def interval(by_fold, rng, draws=1000):
    """The 95% interval of the share over from resampling the folds, each a list of 0/1."""
    folds = list(by_fold.values())
    shares = []
    for _ in range(draws):
        picked = [rng.choice(folds) for _ in folds]
        n = sum(len(f) for f in picked)
        shares.append(sum(sum(f) for f in picked) / n if n else 0)
    shares.sort()
    return shares[int(0.025 * draws)], shares[int(0.975 * draws)]


def differences(scored, key, rng, draws=1000):
    """The model less the baseline in typical error and in mean pinball (over r 0.5, 0.8, 0.9), each with the 95%
       interval from resampling whole folds: {name: (difference, low, high)}."""
    import statistics as st
    from simulation.scoring import error, pinball
    by_fold = defaultdict(list)
    for p in scored:
        by_fold[p["fold"]].append(p)
    folds = list(by_fold.values())

    def measure(projects):
        typ = lambda arm: st.median(error(p["actual"], key(p[arm], 0.5)) for p in projects)
        pin = lambda arm: st.mean(s for p in projects for r in (0.5, 0.8, 0.9)
                                  for s in [pinball(p["actual"], key(p[arm], r), r)] if s is not None)
        return typ("model") - typ("baseline"), pin("model") - pin("baseline")

    whole = measure(scored)
    draws_ = []
    for _ in range(draws):
        picked = [p for _ in folds for p in rng.choice(folds)]
        try:
            draws_.append(measure(picked))
        except (ValueError, st.StatisticsError):
            continue
    out = {}
    for k, name in enumerate(("typical", "pinball")):
        xs = sorted(d[k] for d in draws_ if math.isfinite(d[k]))
        out[name] = (whole[k], xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs))]) if xs else (whole[k], None, None)
    return out


def main():
    lines = [f"Over the forecast at r {R} (nominal {1 - R:.2f}), the model and the baseline on the projects both "
             f"forecast: the share, the binomial margin (independent projects), and the 95% interval resampling folds"]
    rng = random.Random(0)
    for dataset, name in FILES.items():
        if dataset in CONTEXTS_ON:
            name = contexts_off(dataset, name)
        path = results(dataset) / name
        if not path.exists():
            lines.append(f"  {dataset}: no {name}")
            continue
        e = json.loads(path.read_text(encoding="utf-8"))
        key = lambda d, r: d.get(str(r), d.get(r))
        both = [p for p in e["projects"] if key(p["model"], 0.5) is not None and key(p["baseline"], 0.5) is not None]
        scored = both or [p for p in e["projects"] if key(p["model"], 0.5) is not None]
        cells = []
        for arm in ("model", "baseline"):
            judged = [p for p in scored if key(p[arm], R) is not None]
            if not judged:
                continue
            by_fold = defaultdict(list)
            for p in judged:
                by_fold[p["fold"]].append(int(beyond(p["actual"], key(p[arm], R))))
            share = sum(sum(v) for v in by_fold.values()) / len(judged)
            margin = 2 * math.sqrt(R * (1 - R) / len(judged))
            lo, hi = interval(by_fold, rng)
            cells.append(f"{arm} {share:.2f} (binomial {1 - R - margin:.2f}-{1 - R + margin:.2f}; folds {lo:.2f}-{hi:.2f})")
        lines.append(f"  {dataset} ({len(scored)} projects, {len({p['fold'] for p in scored})} folds): " + " | ".join(cells))
        if both:
            d = differences(both, key, rng)
            fmt = lambda v, pts: "-" if v is None else (f"{100 * v:+.0f}" if pts else f"{v:+.3f}")
            lines.append("    model less baseline, 95% resampling folds: " + " | ".join(
                f"{name} {fmt(x, name == 'typical')} ({fmt(lo, name == 'typical')} to {fmt(hi, name == 'typical')})"
                for name, (x, lo, hi) in d.items()))
    text = "\n".join(lines)
    print(text)
    (results(None) / "calibration-margin.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
