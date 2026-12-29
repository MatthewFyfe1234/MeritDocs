"""The fit's trials chosen per domain (2026-11-29), as an implementation would choose them: each dataset's combination
set by what the domain has, fixed here before any was run, against the model as it is, every dataset reported.

   ratio      RATIO_FALLBACK, where few projects fix a step's fit
   plan       the plan mixed in at h / (h + 2) (testing.forecasting.plan_mix), where projects carry planned work
   bound      running steps at least as long as they had run (simulation.running_bound), long work forecast forward
              in an elapsed metric
   fallback   STEP_FALLBACK, where projects go unforecast
   calibrate  the spread calibrated on past errors, where the overrun at r 0.8 runs off nominal: on earlier folds
              (testing.forecasting.conformal) forward, on the other projects (jackknife) leave-one-out; the baseline
              calibrated alike, so the comparison stays fair

Scored on the projects both model arms and the baseline forecast; the combination against the model as it is and
against the baseline (calibrated where the model is), project by project on ratio error.

   py -m testing.forecasting.per_domain <dataset> [offset=<n>]
                                              writes data/<dataset>/prospectingclaude/per-domain.txt; with an
                                              offset (2026-12-21), on projects other than the evaluation's sample,
                                              which the trials behind the choices were seen on (progress.plan), to
                                              per-domain-offset<n>.txt"""

import contextlib
import math
import sys

import business
import preparation
from simulation import evaluation, fit_trials, hooks, results
from testing.forecasting.plan_mix import mix
from simulation.running_bound import bounded
from simulation.scoring import error, fold_sign_test, median, ratio_error, sign_test, win

CHOSEN = {  # dataset: (metric, per fold, techniques, the plan's descriptor)
    "dslib-it": ("duration", None, {"ratio", "plan", "fallback"}, "planned duration"),
    "dslib-construction": ("cost", None, {"ratio", "plan"}, "planned cost"),
    "scales": ("duration", 300, {"bound", "fallback", "calibrate"}, None),
    "sf-buildings": ("days", 300, {"bound", "fallback", "calibrate"}, None),
    "wahis": ("days", 300, {"bound", "fallback", "calibrate"}, None),
    "taipei": ("days", 300, {"bound", "fallback", "calibrate"}, None),
    "bpic2012": ("turnaround", 300, {"bound"}, None),
    "moodle": ("turnaround", 200, {"bound"}, None),
    "msha": ("days", 300, {"bound"}, None),
    "msha-hours": ("hours", 300, {"calibrate"}, None),
    "levy": ("hours", None, {"fallback"}, None),
    "pharma": ("hours", None, {"fallback"}, None),
    "hot": ("work", None, {"fallback", "calibrate"}, None),
    "etp": ("turnaround", None, {"bound", "calibrate"}, None),
    # 2026-12-01, by the same rule: no plan, leave-one-out (no running steps to bound), its spread at nominal (0.19
    # over at r 0.8), so only the fallback, as the machine shop's
    "mimic-iv-hospital": ("duration", None, {"fallback"}, None),    # the same, fixed before its first run
    # 2026-12-23, fixed before their first runs: the fleet as the permits, dated steps running; MLPerf's runs read
    # leave-one-out, so only the fallback
    "cincinnati-fleet": ("days", 300, {"bound", "fallback", "calibrate"}, None),
    "llm-training": ("minutes", None, {"fallback"}, None),
}
RS = (0.5, 0.8)
LEAST = 30


@contextlib.contextmanager
def combination(dataset, metric, chosen, planned):
    with contextlib.ExitStack() as stack:
        stack.enter_context(fit_trials.trial(RATIO_FALLBACK="ratio" in chosen, STEP_FALLBACK="fallback" in chosen))
        if "bound" in chosen:
            stack.enter_context(bounded(dataset))
        if "plan" in chosen:
            stack.enter_context(hooks.forecasting(mix(metric, planned, 2)))
        yield


def calibrated(ps, kind, dataset):
    """{project: {r: forecast}}: forward, on earlier folds' closed projects; leave-one-out, on the other projects."""
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    forward = given.get("folds", {}).get("kind") == "time"
    if forward:
        folds = preparation.folds(M, given)
        order, closed = {f.name: k for k, f in enumerate(folds)}, {f.name: f.closed for f in folds}
    known = [p for p in ps.values() if p[kind].get(0.5) is not None and p[kind][0.5] > 0 and p["actual"] > 0]
    out = {}
    for q, p in ps.items():
        f = p[kind].get(0.5)
        if f is None:
            continue
        if forward:
            z = [math.log(k["actual"] / k[kind][0.5]) for k in known
                 if k["fold"] in order and p["fold"] in order and order[k["fold"]] < order[p["fold"]]
                 and k["project"] in closed[p["fold"]]]
        else:
            z = [math.log(k["actual"] / k[kind][0.5]) for k in known if k is not p]
        z.sort()
        out[q] = ({r: f * math.exp(z[min(len(z) - 1, int(r * len(z)))]) for r in RS} if len(z) >= LEAST and f > 0
                  else {r: p[kind][r] for r in RS})
    return out


def main(name, *options):
    offset = next((int(o.split("=", 1)[1]) for o in options if o.startswith("offset=")), 0)
    evaluation.OFFSET = offset                           # projects other than those the choices were seen on
    metric, per_fold, chosen, planned = CHOSEN[name]
    dataset = "msha" if name == "msha-hours" else name
    runs = {}
    for arm in ("as is", "chosen"):
        print(f"{name}: {arm}", file=sys.stderr, flush=True)
        with combination(dataset, metric, chosen, planned) if arm == "chosen" else contextlib.nullcontext():
            e = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False,
                                      **({"cap": None} if dataset.startswith("dslib") else {}))
        runs[arm] = {p["project"]: p for p in e["projects"]}
    has = lambda p, kind: p[kind].get(0.5) is not None
    based = any(has(p, "baseline") for p in runs["as is"].values())
    common = sorted(set.intersection(*({q for q, p in ps.items() if has(p, "model") and (has(p, "baseline") or not based)}
                                       for ps in runs.values())), key=str)
    plain = lambda ps, kind: {q: {r: p[kind][r] for r in RS} for q, p in ps.items() if has(p, kind)}
    f = {"model as is": plain(runs["as is"], "model"),
         "chosen": calibrated(runs["chosen"], "model", dataset) if "calibrate" in chosen else plain(runs["chosen"], "model")}
    if based:
        f["baseline"] = calibrated(runs["as is"], "baseline", dataset) if "calibrate" in chosen else plain(runs["as is"], "baseline")
    actual = {q: runs["as is"][q]["actual"] for q in common}
    lines = [f"{name} {metric}, contexts off; chosen: {', '.join(sorted(chosen))}; on the {len(common)} projects both "
             f"model arms{' and the baseline' if based else ''} forecast (the model as it is forecast "
             f"{sum(has(p, 'model') for p in runs['as is'].values())}, chosen "
             f"{sum(has(p, 'model') for p in runs['chosen'].values())}, of {len(runs['as is'])}):"]
    for label, g in f.items():
        lines.append(f"  {label + (' (calibrated)' if label == 'baseline' and 'calibrate' in chosen else ''):24} "
                     f"typical {median([error(actual[q], g[q][0.5]) for q in common]):.0%}, ratio "
                     f"{median([ratio_error(actual[q], g[q][0.5]) for q in common]):.0%}, over at r 0.8 "
                     f"{sum(actual[q] > g[q][0.8] for q in common) / len(common):.2f}")
    for label in [k for k in f if k != "chosen"]:
        signs = [(runs["as is"][q]["fold"], win(ratio_error(actual[q], f["chosen"][q][0.5]),
                                                 ratio_error(actual[q], f[label][q][0.5]))) for q in common]
        w, l = sum(s > 0 for _, s in signs), sum(s < 0 for _, s in signs)
        lines.append(f"  chosen against {label}: closer on {w}, further on {l}, sign test p {sign_test(w, l):.3f}, "
                     f"by fold p {fold_sign_test(signs):.3f} ({len({k for k, _ in signs})} folds)")
    text = "\n".join(lines)
    print(text, flush=True)
    tag = f"-offset{offset}" if offset else ""
    (results(dataset) / (f"per-domain-hours{tag}.txt" if name == "msha-hours" else f"per-domain{tag}.txt")).write_text(
        text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
