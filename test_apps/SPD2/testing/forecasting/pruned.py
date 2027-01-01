"""What the hub's pruning does to the trace (2026-12-30, a review; data/llm/llm-training/SNN.md 114, after 68 and 72:
models below their forecast are taken down from the hub more). The leaderboard keeps the scores of models since
removed, so the past can hold them or drop them. Each tested model's score at its step (its fold's tested projects,
preparation.folds, up to LIMIT evenly spaced, each project with a record of the hub's status), forecast
(business.step_forecast) from its fold's past whole and from that past less the records of the models no longer on the
hub, as a trace kept only of survivors would hold:

   calibration   the share of actual scores above each forecast's r 0.5 (nominal 0.50) and r 0.8 (0.20) and below its
                 r 0.2 (0.20), and the median of actual less forecast median, in points
   paired        the survivors' median less the whole past's, its median and the share above zero, by sign test

Pass mark, fixed before the run: on IFEval the survivors' forecast is optimistic beyond the whole past's: the share of
actual scores above its median lower by 0.05 or more, and its median above the whole past's on more cases than below,
sign test p 0.05 or below. The other five scores reported beside.

   py -m testing.forecasting.pruned <dataset> <metric> [limit]
                                    writes the section "<dataset> <metric>" of data/prospectingclaude/pruned.txt
                                    (limit, default 1500, the cases tested)"""

import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import percentile
from simulation import across
from simulation.progress import Memo, Progress
from simulation.scoring import sign_test

LIMIT = 1500
STATUS = "on the hub"                                    # the leaderboard's record of it, "yes" or "no"


def main(dataset, metric, limit=LIMIT):
    limit = int(limit)
    M = business.load_model(dataset)
    if metric not in M["G"].metrics:                     # MATH_Lvl_5 for MATH Lvl 5, as the suite's lines write it
        metric = metric.replace("_", " ")
    given = preparation.settings(dataset)
    status = {}
    for i, sel in M["selections"].items():
        for x in sel.instances.values():
            if STATUS in x.values:
                status[i] = x.values[STATUS]
    value = {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.project in status:
            value.setdefault((r.project, r.step), r.value)
    tested = [(f, k) for f in preparation.folds(M, given) for t in [set(f.tested)]
              for k in sorted(k for k in value if k[0] in t)]
    if len(tested) > limit:
        tested = [tested[k * len(tested) // limit] for k in range(limit)]
    with across("pruned.txt", f"{dataset} {metric}", [dataset]):
        memos, kept = (Memo(), Memo()), {}               # one a past, as a Memo holds one at a time
        rows = []                                        # (actual, whole past's (r 0.2, 0.5, 0.8), survivors', gone)
        bar = Progress(f"{dataset} {metric} pruned", len(tested))
        for fold, (i, s) in tested:
            bar.step()
            if id(fold.past) not in kept:
                kept[id(fold.past)] = [r for r in fold.past if status.get(r.project) != "no"]
            ways = []
            for memo, past in zip(memos, (fold.past, kept[id(fold.past)])):
                x = business.step_forecast(M, i, s, metric, past, memo=memo.of(past))
                ways.append(tuple(percentile(x, r) for r in (0.2, 0.5, 0.8)) if x else None)
            if all(ways):
                rows.append((value[(i, s)], ways[0], ways[1], status[i] == "no"))
        gone = sum(r[3] for r in rows)
        print(f"{dataset} {metric}: {len(rows)} models forecast from their fold's past, {gone} since gone from the "
              f"hub; the past whole against less the models gone")
        if len(rows) < 30:
            print("  too few")
            return
        for label, part in (("all", rows), ("still on the hub", [r for r in rows if not r[3]]),
                            ("since gone", [r for r in rows if r[3]])):
            if len(part) < 20:
                continue
            cells = []
            for name, k in (("whole past", 1), ("survivors", 2)):
                f = [r[k] for r in part]
                cells.append(f"{name}: above r 0.5 {st.mean(y > q[1] for y, q in zip((r[0] for r in part), f)):.2f}, "
                             f"above r 0.8 {st.mean(y > q[2] for y, q in zip((r[0] for r in part), f)):.2f}, "
                             f"below r 0.2 {st.mean(y < q[0] for y, q in zip((r[0] for r in part), f)):.2f}, "
                             f"actual less median {st.median(y - q[1] for y, q in zip((r[0] for r in part), f)):+.2f}")
            print(f"  {label} (n {len(part)}): " + " | ".join(cells))
        gaps = [r[2][1] - r[1][1] for r in rows]
        up, down = sum(g > 0 for g in gaps), sum(g < 0 for g in gaps)
        p = sign_test(up, down)
        print(f"  paired: the survivors' median less the whole past's, median {st.median(gaps):+.2f} points; higher on "
              f"{up}, lower on {down}, p {p:.3g}")
        drop = st.mean(r[0] > r[1][1] for r in rows) - st.mean(r[0] > r[2][1] for r in rows)
        if metric == "IFEval":
            ok = drop >= 0.05 and up > down and p <= 0.05
            print(f"  pass mark (IFEval): above the median lower by 0.05 or more ({drop:+.2f}), the survivors' median "
                  f"higher, p 0.05 or below: {'passed' if ok else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
