"""A later finding as a forecast, as the work runs (2026-12-30, data/nyc-trees/testing-ideas.md and data/cincinnati-
fleet/testing-ideas.md, From EVIDENCE.md: A later finding as a forecast). A 1-or-0 outcome recorded at a step (a defect
found at a later inspection, a comeback repair), and how long the step ran: does the chance of the outcome move as the
step runs past points in its forecast?

Each step with both, its time against the model's forecast median of the time metric (simulation.agent_view readings,
leave-one-out). At each check, CHECKS of the median elapsed, the steps still running then: the chance from the other
steps of the same step id still running at the same share of their own median (leave-one-out), its Brier score
against the step id's rate over all its others, the chance at the start. A step that ends sooner leaves the later
checks, so the chance read at a check is the one known by then.

   py -m testing.forecasting.outcome_chance <dataset> <outcome metric> <time metric>
                                   writes data/<dataset>/prospectingclaude/outcome-chance-<outcome>.txt
   e.g. nyc-trees "defect found" days; cincinnati-fleet comeback days"""

import statistics as st
import sys
from collections import Counter, defaultdict

import business
from simulation import results
from simulation.agent_view import readings

CHECKS = (0.5, 1.0, 2.0)
LEAST = 30


def main(dataset, outcome, metric):
    M = business.load_model(dataset)
    y, t = {}, defaultdict(float)
    for r in M["trace"]:
        if r.metric == outcome and isinstance(r.value, (int, float)):
            y[(r.project, r.step)] = int(r.value > 0)
        elif r.metric == metric and isinstance(r.value, (int, float)):
            t[(r.project, r.step)] += r.value
    keys = sorted(k for k in y if k in t)
    f = readings(M, metric, keys, (0.5,), f"{dataset} {metric} for {outcome}")
    rows = [(s, t[(p, s)] / f[(p, s)][0], y[(p, s)]) for p, s in keys if (p, s) in f and f[(p, s)][0] > 0]
    n, k = Counter(s for s, _, _ in rows), Counter()
    for s, _, o in rows:
        k[s] += o
    lines = []
    say = lambda x="": (print(x, flush=True), lines.append(x))
    say(f"{dataset}: {len(rows)} steps with {outcome} and {metric}; the outcome's share {st.mean(o for *_, o in rows):.3f}")
    # (2026-12-30, after nyc-trees' defect read no better as the work ran) whether the outcome goes with the time at
    # all: its share by quarter of the step's time over its forecast
    xs = sorted(x for _, x, _ in rows)
    cuts = [xs[len(xs) * q // 4] for q in (1, 2, 3)]
    quarter = lambda x: sum(x >= c for c in cuts)
    by = defaultdict(list)
    for _, x, o in rows:
        by[quarter(x)].append(o)
    say("  the outcome's share by quarter of the time over its forecast, quickest first: "
        + ", ".join(f"{st.mean(by[q]):.3f} ({len(by[q])})" for q in range(4) if by[q])
        + f"; the quarters' cuts {', '.join(f'{c:.2f}' for c in cuts)}")
    for c in CHECKS:
        live = [(s, o) for s, x, o in rows if x > c]
        ln, lk = Counter(s for s, _ in live), Counter()
        for s, o in live:
            lk[s] += o
        scored = [((lk[s] - o) / (ln[s] - 1), (k[s] - o) / (n[s] - 1), o) for s, o in live if ln[s] > LEAST]
        if not scored:
            say(f"  past {c} of the median: too few")
            continue
        now = st.mean((p - o) ** 2 for p, _, o in scored)
        start = st.mean((q - o) ** 2 for _, q, o in scored)
        say(f"  past {c} of the median ({len(scored)} still running, the outcome's share "
            f"{st.mean(o for *_, o in scored):.3f}): Brier, the chance then {now:.4f} | at the start {start:.4f}")
    name = outcome.replace(" ", "-")
    (results(dataset) / f"outcome-chance-{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
