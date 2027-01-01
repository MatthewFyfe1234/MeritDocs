"""The leaderboard's evaluation (data/llm/lb-evaluation): its contexts, run through simulation.prospecting
(py -m simulation.prospecting lbeval-<function>), each against the run with no context on the projects both forecast,
the paired difference in each project's error (simulation.scoring.error) with its 95% interval (SNN.md 5 to 8).

   tools    the harness's transformers version and the GPUs, each the step's context, against none and against the
            calendar month, as versions follow time (SNN.md 5, 6)
   hour     the hour the job started, against two placebos and none (SNN.md 7)
   load     how many other requests were waiting when one joined the queue, in thirds (SNN.md 8)"""

import business
from simulation import results, saved_runs
from simulation.contexting import explore, first_records
from simulation.prospecting import contexted, evaluate
from simulation.scoring import error, interval, median

DATASET = "lb-evaluation"
METRIC = "minutes"
PLAIN = "evaluation-minutes-plain"


def paired(runs, against):
    """Each run's per-project error less against's, on the projects both forecast: the median and its interval."""
    found = saved_runs(DATASET, [f"{f}.json" for f in (*runs, against)])
    own = lambda f: {p["project"]: error(p["actual"], p["model"]["0.5"]) for p in found[f"{f}.json"]["projects"]
                     if isinstance(p["actual"], (int, float)) and p["model"]["0.5"] is not None}
    base = own(against)
    print(f"\npaired against {against}: the median of each project's error less its own, 95% interval")
    for f in runs:
        mine = own(f)
        d = [mine[i] - base[i] for i in mine if i in base and mine[i] < float("inf") and base[i] < float("inf")]
        ci = interval(d, median)
        print(f"  {f}: {median(d):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f}), n {len(d)}; below with its interval: "
              f"{'yes' if ci[1] < 0 else 'no'}")


def tools():
    M = business.load_model(DATASET)
    first = first_records(M, METRIC)
    pick = lambda r, harness: next((t for t in sorted(r.tools or ()) if t.startswith("transformers") == harness),
                                   "none")
    built = {"harness": {k: pick(r, True) for k, r in first.items()},
             "gpus": {k: pick(r, False) for k, r in first.items()},
             "calendar month": {k: str(r.time)[:7] for k, r in first.items()}}
    evaluate(DATASET, PLAIN, METRIC, None, contexts=False)
    explore(DATASET, METRIC, None, None, f"{PLAIN}.json", [], labels=built)
    paired([f"evaluation-{METRIC}-{n}" for n in built], PLAIN)
    paired([f"evaluation-{METRIC}-harness"], f"evaluation-{METRIC}-calendar month")


def hour():
    contexted(DATASET, "evaluation-minutes", METRIC, "hour", 24)
    paired([f"evaluation-minutes-{k}" for k in ("hour", "placebo0", "placebo1")], "evaluation-minutes-none")


def failures():
    """Failures kept (2026-12-30, data/llm/testing-ideas.md, From EVIDENCE.md: Failures kept): the share of requests
       that failed in each two months (the dataset's folds' length), by the evaluation's record time, so a share
       moving over time shows before failure is forecast as a metric. Also by whether the model failed before."""
    from collections import Counter
    M = business.load_model(DATASET)
    n, bad = Counter(), Counter()
    before = Counter()
    for r in M["trace"]:
        if r.step == "evaluation" and r.metric == "failed":
            t = str(r.time)
            k = f"{t[:4]}-{(int(t[5:7]) - 1) // 2 * 2 + 1:02d}"
            n[k] += 1
            bad[k] += r.value == "yes"
            fb = next((x.values.get("failed before") for x in M["selections"][r.project].instances.values()
                       if x.node == "model"), None)
            before[(fb, r.value)] += 1
    print(f"{DATASET}: requests failed, by two months from the month named: {sum(bad.values())} of {sum(n.values())}")
    for k in sorted(n):
        print(f"  {k}: {bad[k] / n[k]:.0%} of {n[k]}")
    for fb in sorted({f for f, _ in before}, key=str):
        m = before[(fb, "yes")] + before[(fb, "no")]
        print(f"  failed before {fb}: {before[(fb, 'yes')] / m:.0%} of {m}")


def load():
    """On tools' plain run, so listed after it behind a wait."""
    explore(DATASET, METRIC, None, None, f"{PLAIN}.json", ["load"])
    paired([f"evaluation-{METRIC}-load"], PLAIN)
