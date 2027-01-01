"""The plan refined by the records as they came (2026-12-30, for SNN's learning: a forecast set by hand at first and
adjusted from the records; testing.forecasting.wrong_start tries it with estimates set at 0.5, 1 and 2 times the true
typical, here with the source's own plans). Each step with a plan and a record (testing.forecasting.plan_steps
plan_values, testing.forecasting.copied_left_out RUNS), its project held out in its fold (preparation.folds), and
forecast from the fold's past (business.step_forecast) where the past has the step:

   plan          the plan as it is
   records       the forecast's median from the past alone, the plan where the past gives none
   refined, k    the two mixed in logs at the records' weight n / (n + k), n the past projects recorded at the step

each's typical ratio error (simulation.scoring ratio), over all and by n, the records the past held then, and over
the steps whose record is more than COPIED off the plan (the rest may copy it). Where the
refined beats both, a plan is worth starting from and the records worth taking over from it; the n at which records
alone catch up is how long the plan carries the forecast.

   py -m testing.forecasting.plan_refined <dataset> [limit]     writes data/<dataset>/prospectingclaude/plan-refined.txt
                                                                (limit, default 3000, the steps tested, evenly spaced)"""

import math
import sys
from collections import defaultdict

import business
import preparation
from business.analysis.forecasting import percentile
from simulation import results
from simulation.agent_view import units
from simulation.progress import Memo, Progress
from simulation.scoring import ratio
from testing.forecasting.copied_left_out import RUNS
from testing.forecasting.plan_steps import plan_values

KS = (5, 20, 100)
BANDS = ((0, 9), (10, 49), (50, 199), (200, 10 ** 9))
COPIED = 0.01                                            # (2026-12-30, after the first run: the plan won where the
                                                         # record copies it) the steps further off the plan, apart


def main(dataset, limit=3000):
    limit = int(limit)
    metric, planned = RUNS[dataset]
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    value = {(i, s): v for i, s, _, _, v in units(M, metric, field=None) if isinstance(v, (int, float)) and v > 0}
    plans = plan_values(M, planned, value)
    tested = [(f, (i, s)) for f in preparation.folds(M, given) for i in f.tested for s in
              sorted(s for (j, s) in plans if j == i)]
    if len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    got = defaultdict(list)                              # (way, band): [(actual, forecast)]
    memo, seen = Memo(), {}
    bar = Progress(f"{dataset} plan refined", len(tested))
    for fold, (i, s) in tested:
        bar.step()
        if id(fold.past) not in seen:                    # the past projects recorded at each step
            at = defaultdict(set)
            for r in fold.past:
                if r.metric == metric:
                    at[r.step].add(r.project)
            seen[id(fold.past)] = at
        n = len(seen[id(fold.past)][s] - {i})
        band = next(b for b in BANDS if b[0] <= n <= b[1])
        x = business.step_forecast(M, i, s, metric, fold.past, memo=memo.of(fold.past))
        f = percentile(x, 0.5) if x else None
        f = f if f and f > 0 else None
        p, y = plans[(i, s)], value[(i, s)]
        rows = {"plan": p, "records": f or p}
        for k in KS:
            w = n / (n + k) if f else 0.0
            rows[f"refined, k {k}"] = math.exp((1 - w) * math.log(p) + w * math.log(f or p))
        for way, est in rows.items():
            for b in (band, "all") + (("off",) if abs(y / p - 1) > COPIED else ()):
                got[(way, b)].append((y, est))
    ways = ["plan", "records"] + [f"refined, k {k}" for k in KS]
    lines = [f"{dataset} {metric}: {len(got.get(('plan', 'all'), []))} steps with a plan ({planned if isinstance(planned, str) else ', '.join(planned)}), "
             "forecast from their fold's past; typical ratio error by the past projects recorded at the step"]
    for b in ["all"] + list(BANDS) + ["off"]:
        pairs = got.get(("plan", b))
        if not pairs or len(pairs) < 20:
            continue
        name = "all" if b == "all" else f"off the plan by more than {COPIED:.0%}" if b == "off" else \
            f"{b[0]} to {b[1]}" if b[1] < 10 ** 9 else f"{b[0]} or more"
        lines.append(f"  {name} (n {len(pairs)}): " + " | ".join(f"{w} {ratio(got[(w, b)]):.0%}" for w in ways))
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "plan-refined.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
