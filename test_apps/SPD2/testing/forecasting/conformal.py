"""The spread calibrated on earlier forecasts (2026-11-29), conformal style: in a forward evaluation, each project's
forecast at r taken as its median times exp(the r-quantile of log(actual / median)) over the projects forecast in
earlier folds and closed by its fold's start, so the share over the forecast at r is set by what happened before
rather than by the fit's residuals; left as it is where fewer than LEAST such projects are known. The model and the
baseline calibrated alike, each on its own past errors. Reads the saved evaluations (each project's actual, its
forecasts and its fold); forecasts nothing.

   py -m testing.forecasting.conformal         writes data/prospectingclaude/conformal.txt
   py -m testing.forecasting.conformal levy    the machine shop, leave-one-out, each order calibrated on the others' errors
                                      (jackknife); writes data/prospectingclaude/conformal-levy.txt"""

import json
import math
import sys

import business
import preparation
from simulation import results
from simulation.progress import Progress
from simulation.scoring import error, median, ratio_error

RUNS = [("bpic2012", "evaluation-turnaround.json"), ("wahis", "evaluation-days-nocontext.json"),
        ("msha", "evaluation-days.json"), ("msha", "evaluation-hours.json"),
        ("moodle", "evaluation-turnaround-nocontext.json"), ("scales", "evaluation-duration.json"),
        ("sf-buildings", "evaluation-days-nocontext.json"), ("hot", "evaluation-work.json"),
        ("lade", "evaluation-minutes-nocontext.json"), ("pharma", "evaluation-hours.json"),
        ("etp", "evaluation-turnaround.json"), ("washington", "descriptors-on-days.json"),   # contexts off
        ("nyc-parks", "evaluation-days-nocontext.json")]
RS = (0.5, 0.8, 0.9)
LEAST = 30


def quantile(v, r):
    return v[min(len(v) - 1, int(r * len(v)))]


def calibrated(dataset, saved):
    M = business.load_model(dataset)
    folds = preparation.folds(M, preparation.settings(dataset))
    order = {f.name: k for k, f in enumerate(folds)}
    closed = {f.name: f.closed for f in folds}
    e = json.loads((results(dataset) / saved).read_text(encoding="utf-8"))
    ps = [p for p in e["projects"] if p["fold"] in order]
    out = {}
    for kind in ("model", "baseline"):
        known = [p for p in ps if p[kind].get("0.5") is not None and p[kind]["0.5"] > 0 and p["actual"] > 0]
        for p in ps:
            if p[kind].get("0.5") is None:
                continue
            z = sorted(math.log(q["actual"] / q[kind]["0.5"]) for q in known
                       if order[q["fold"]] < order[p["fold"]] and q["project"] in closed[p["fold"]])
            if len(z) >= LEAST and p[kind]["0.5"] > 0:
                out[(p["project"], kind)] = {r: p[kind]["0.5"] * math.exp(quantile(z, r)) for r in RS}
            else:
                out[(p["project"], kind)] = {r: p[kind].get(str(r)) for r in RS}
    both = [p for p in ps if p["model"].get("0.5") is not None and p["baseline"].get("0.5") is not None]
    lines = [f"{dataset} {saved} ({len(both)} projects both forecast):"]
    for label, f in (("as is", lambda p, kind, r: p[kind][str(r)]), ("calibrated", lambda p, kind, r: out[(p["project"], kind)][r])):
        cells = []
        for kind in ("model", "baseline"):
            pairs = [(p["actual"], f(p, kind, 0.5), f(p, kind, 0.8), f(p, kind, 0.9)) for p in both]
            cells.append(f"{kind} typical {median([error(a, m) for a, m, _, _ in pairs]):.0%}, ratio "
                         f"{median([ratio_error(a, m) for a, m, _, _ in pairs]):.0%}, over at r 0.5 / 0.8 / 0.9 "
                         f"{sum(a > m for a, m, _, _ in pairs) / len(pairs):.2f} / "
                         f"{sum(a > q for a, _, q, _ in pairs) / len(pairs):.2f} / "
                         f"{sum(a > q for a, _, _, q in pairs) / len(pairs):.2f}")
        lines.append(f"  {label:10} " + "; ".join(cells))
    return lines


def jackknife(dataset, saved):
    """A leave-one-out evaluation calibrated alike: each project's forecast at r its median times exp(the r-quantile
       of log(actual / median)) over the other projects' forecasts, the model's and the baseline's each on its own."""
    e = json.loads((results(dataset) / saved).read_text(encoding="utf-8"))
    both = [p for p in e["projects"] if p["model"].get("0.5") is not None and p["baseline"].get("0.5") is not None]
    lines = [f"{dataset} {saved}, leave-one-out, calibrated on the other projects' errors ({len(both)} both forecast):"]
    for label in ("as is", "calibrated"):
        cells = []
        for kind in ("model", "baseline"):
            rows = []
            for p in both:
                f = p[kind]["0.5"]
                if label == "as is":
                    rows.append((p["actual"], f, p[kind]["0.8"], p[kind]["0.9"]))
                    continue
                z = sorted(math.log(q["actual"] / q[kind]["0.5"]) for q in both
                           if q is not p and q[kind]["0.5"] > 0 and q["actual"] > 0)
                rows.append((p["actual"], *(f * math.exp(quantile(z, r)) for r in RS)) if f > 0 else
                            (p["actual"], f, p[kind]["0.8"], p[kind]["0.9"]))
            cells.append(f"{kind} typical {median([error(a, m) for a, m, _, _ in rows]):.0%}, ratio "
                         f"{median([ratio_error(a, m) for a, m, _, _ in rows]):.0%}, over at r 0.5 / 0.8 / 0.9 "
                         f"{sum(a > m for a, m, _, _ in rows) / len(rows):.2f} / "
                         f"{sum(a > q for a, _, q, _ in rows) / len(rows):.2f} / "
                         f"{sum(a > q for a, _, _, q in rows) / len(rows):.2f}")
        lines.append(f"  {label:10} " + "; ".join(cells))
    return lines


def main(which="forward"):
    if which == "levy":
        lines = jackknife("levy", "evaluation-hours.json")
        print("\n".join(lines), flush=True)
        (results(None) / "conformal-levy.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return
    lines = [f"Forecasts calibrated on the errors of earlier folds' closed projects (at least {LEAST}), the model and "
             "the baseline alike:"]
    bar = Progress("conformal", len(RUNS))
    for dataset, saved in RUNS:
        bar.step()
        lines += calibrated(dataset, saved)
        print("\n".join(lines[-3:]), flush=True)
    (results(None) / "conformal.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:2])
