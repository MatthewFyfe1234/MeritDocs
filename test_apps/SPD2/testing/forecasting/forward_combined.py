"""The fit's trials combined on a forward dataset (2026-11-29), arms declared before any was run, all reported:

   as is              the main evaluation, contexts off
   bound              running steps at least as long as they had run (simulation.running_bound)
   bound + fallback   and where no past project matches a step, the step's past projects alone (STEP_FALLBACK)

each also calibrated on earlier folds (testing.forecasting.conformal: a project's forecast at r its median times exp(the
r-quantile of log(actual / median)) over the projects forecast in earlier folds and closed by its fold's start), the
model and the baseline alike. Scored on the projects every arm's model and the baseline forecast; then the last arm
calibrated against the baseline calibrated and against the model as it is, project by project (ratio error, a
two-sided sign test).

   py -m testing.forecasting.forward_combined <dataset>      scales or sf-buildings; writes
                                                    data/<dataset>/prospectingclaude/forward-combined.txt"""

import contextlib
import math
import sys

import business
import preparation
from simulation import evaluation, fit_trials, results
from simulation.running_bound import RUNS, bounded
from simulation.scoring import error, fold_sign_test, median, ratio_error, sign_test, win

LEAST, RS = 30, (0.5, 0.8)
fallback = lambda: fit_trials.trial(STEP_FALLBACK=True)


def calibrate(ps, kind, order, closed):
    """{project: {r: forecast}} calibrated on earlier folds' closed projects; as it is below LEAST of them."""
    known = [p for p in ps.values() if p[kind].get(0.5) is not None and p[kind][0.5] > 0 and p["actual"] > 0]
    out = {}
    for q, p in ps.items():
        f = p[kind].get(0.5)
        if f is None:
            continue
        z = sorted(math.log(k["actual"] / k[kind][0.5]) for k in known
                   if order[k["fold"]] < order[p["fold"]] and k["project"] in closed[p["fold"]])
        if len(z) >= LEAST and f > 0:
            out[q] = {r: f * math.exp(z[min(len(z) - 1, int(r * len(z)))]) for r in RS}
        else:
            out[q] = {r: p[kind][r] for r in RS}
    return out


def main(dataset):
    metric, per_fold = RUNS[dataset]
    M = business.load_model(dataset)
    folds = preparation.folds(M, preparation.settings(dataset))
    order, closed = {f.name: k for k, f in enumerate(folds)}, {f.name: f.closed for f in folds}
    runs = {}
    for name in ("as is", "bound", "bound + fallback"):
        print(f"{dataset}: {name}", file=sys.stderr, flush=True)
        with contextlib.ExitStack() as stack:
            if name != "as is":
                stack.enter_context(bounded(dataset))
            if name == "bound + fallback":
                stack.enter_context(fallback())
            e = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False)
        runs[name] = {p["project"]: p for p in e["projects"]}
    has = lambda p, kind: p[kind].get(0.5) is not None
    common = sorted(set.intersection(*({q for q, p in ps.items() if has(p, "model") and has(p, "baseline")}
                                       for ps in runs.values())), key=str)
    forecasts = {}
    for name, ps in runs.items():
        for kind in ("model", "baseline"):
            forecasts[(name, kind, "as is")] = {q: {r: p[kind][r] for r in RS} for q, p in ps.items() if has(p, kind)}
            forecasts[(name, kind, "calibrated")] = calibrate(ps, kind, order, closed)
    actual = {q: runs["as is"][q]["actual"] for q in common}

    def score(f):
        return (median([error(actual[q], f[q][0.5]) for q in common]),
                median([ratio_error(actual[q], f[q][0.5]) for q in common]),
                sum(actual[q] > f[q][0.8] for q in common) / len(common))

    lines = [f"{dataset} {metric}, contexts off, on the {len(common)} projects every arm's model and the baseline "
             "forecast: typical error, ratio error, over at r 0.8"]
    for name in runs:
        for how in ("as is", "calibrated"):
            m, b = score(forecasts[(name, "model", how)]), score(forecasts[(name, "baseline", how)])
            lines.append(f"  {name + ', ' + how:30} model {m[0]:.0%}, {m[1]:.0%}, {m[2]:.2f}; baseline {b[0]:.0%}, "
                         f"{b[1]:.0%}, {b[2]:.2f}")
    best = forecasts[("bound + fallback", "model", "calibrated")]
    lines.append("bound + fallback, calibrated, project by project (ratio error):")
    for label, other in (("the baseline calibrated", forecasts[("as is", "baseline", "calibrated")]),
                         ("the baseline as it is", forecasts[("as is", "baseline", "as is")]),
                         ("the model as it is", forecasts[("as is", "model", "as is")])):
        signs = [(runs["as is"][q]["fold"], win(ratio_error(actual[q], best[q][0.5]),
                                                 ratio_error(actual[q], other[q][0.5]))) for q in common]
        w, l = sum(s > 0 for _, s in signs), sum(s < 0 for _, s in signs)
        lines.append(f"  against {label}: closer on {w}, further on {l}, sign test p {sign_test(w, l):.3f}, by fold p "
                     f"{fold_sign_test(signs):.3f} ({len({k for k, _ in signs})} folds)")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "forward-combined.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
