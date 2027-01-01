"""A checkpoint's continuous measure against its accuracy (2026-12-29, data/llm/datadecide/SNN.md 16; data/llm/CLAIMS.md
23): DataDecide's evaluations record, beside each benchmark's accuracy (OLMES's primary metric, the score the trace
carries), the probability the model gave the correct answer (correct_prob_per_char, and normalised over the choices,
norm_correct_prob_per_char). Whether a finer record of the product part way tells the end better: at 10%, 25% and 50%
of training, the 25 recipes of one size ranked by each measure (the mean over seeds), against their final accuracy
(the mean over seeds at the last step); the rank correlation of each, by benchmark and size, and the continuous
measure's less the accuracy's, paired over the cells, its median and 95% interval.

Pass mark, fixed before its run (SNN.md 16): at 10%, correct_prob_per_char's correlation above the accuracy's, its
interval above zero.

   py -m testing.sources.datadecide.proxies     writes data/llm/datadecide/prospectingclaude/proxies.txt"""

import json
import sys
from collections import defaultdict

import polars as pl

from business import DATA
from simulation.progress import Progress
from simulation.scoring import interval, median, spearman

SOURCE = DATA / "llm" / "llm-training" / "source" / "datadecide" / "macro_avg.parquet"
MEASURES = ("primary_metric", "correct_prob_per_char", "norm_correct_prob_per_char")
SHARES = (0.10, 0.25, 0.50)


def main():
    d = pl.read_parquet(SOURCE).filter(pl.col("metrics").is_not_null())
    print(f"{d.height} evaluations")
    at = defaultdict(list)                               # (params, task, data, step): [{measure: value} per seed]
    last = {}
    bar = Progress("evaluations", d.height)
    for r in d.iter_rows(named=True):
        bar.step()
        m = json.loads(r["metrics"])
        if any(not isinstance(m.get(k), (int, float)) for k in MEASURES):
            continue
        at[(r["params"], r["task"], r["data"], r["step"])].append(m)
        key = (r["params"], r["data"])
        last[key] = max(last.get(key, 0), r["step"])
    steps = defaultdict(set)
    for p, t, data, s in at:
        steps[(p, data)].add(s)
    mean = lambda ms, k: sum(x[k] for x in ms) / len(ms)
    cells = defaultdict(dict)                            # (share, measure): {(params, task): rho}
    for p, t in sorted({(p, t) for p, t, _, _ in at}):
        recipes = sorted({data for pp, tt, data, _ in at if (pp, tt) == (p, t)})
        final = {data: mean(at[(p, t, data, last[(p, data)])], "primary_metric") for data in recipes
                 if (p, t, data, last[(p, data)]) in at}
        for share in SHARES:
            early = {}
            for data in final:
                near = [s for s in steps[(p, data)] if 0 < s <= share * last[(p, data)]]
                if near and (p, t, data, max(near)) in at:
                    early[data] = at[(p, t, data, max(near))]
            names = sorted(early)
            if len(names) < 10:
                continue
            for k in MEASURES:
                rho = spearman([mean(early[n], k) for n in names], [final[n] for n in names])
                if rho is not None:
                    cells[(share, k)][(p, t)] = rho
    passed = False
    for share in SHARES:
        acc = cells[(share, "primary_metric")]
        print(f"at {share:.0%} of training, {len(acc)} cells (size by benchmark), median rank correlation with the "
              f"final accuracy: accuracy {median(list(acc.values())):+.2f}")
        for k in MEASURES[1:]:
            both = [c for c in acc if c in cells[(share, k)]]
            diffs = [cells[(share, k)][c] - acc[c] for c in both]
            ci = interval(diffs, median)
            above = ci is not None and ci[0] > 0
            passed |= above and share == SHARES[0] and k == "correct_prob_per_char"
            print(f"  {k} {median([cells[(share, k)][c] for c in both]):+.2f}; less the accuracy's {median(diffs):+.2f} "
                  f"({ci[0]:+.2f} to {ci[1]:+.2f}); above in {sum(x > 0 for x in diffs)} of {len(diffs)}")
        for k in MEASURES[1:]:
            by = defaultdict(list)
            for (p, t), r in cells[(share, k)].items():
                if (p, t) in acc:
                    by[p].append(r - acc[(p, t)])
            print(f"    {k} less the accuracy's by size: " + "; ".join(
                f"{p} {median(v):+.2f}" for p, v in sorted(by.items(), key=lambda x: float(x[0][:-1]) *
                                                              (1000 if x[0].endswith("B") else 1))))
    print(f"pass mark at 10%, correct_prob_per_char above, its interval above zero: "
          f"{'passed' if passed else 'not passed'}")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
    (results("datadecide") / "proxies.txt").write_text(out.getvalue(), encoding="utf-8")
