"""The kind of seed (2026-12-29, data/llm/datadecide/SNN.md 17; data/llm/CLAIMS.md 55): each DataDecide model is run on
three seeds, the default and two others (small aux 2 and 3; large aux 2 and 3 at 1B), the same three at a size across
the 25 recipes. At the end of training, each seed's score less its model's mean over the three; whether a seed's
deviation is shared across the recipes of a size, a condition of the run more than noise: the variance of the seeds'
mean deviations over the recipes, summed over sizes and benchmarks, against the same with the seeds shuffled within
each model, 1,000 times.

Pass mark, fixed before its run (SNN.md 17): above 95% of the shuffles.

   py -m testing.sources.datadecide.seeds     writes data/llm/datadecide/prospectingclaude/seeds.txt"""

import json
import random
import statistics as st
import sys
from collections import defaultdict

import polars as pl

from testing.sources.datadecide.proxies import SOURCE


def main():
    d = pl.read_parquet(SOURCE).filter(pl.col("metrics").is_not_null())
    last = d.group_by(["params", "data"]).agg(pl.col("step").max().alias("last"))
    d = d.join(last, on=["params", "data"]).filter(pl.col("step") == pl.col("last"))
    cells = defaultdict(dict)                            # (params, task, data): {seed: score}
    for p, data, task, seed, m in d.select(["params", "data", "task", "seed", "metrics"]).iter_rows():
        v = json.loads(m).get("primary_metric")
        if isinstance(v, (int, float)):
            cells[(p, task, data)][seed] = v
    cells = {k: v for k, v in cells.items() if len(v) == 3}
    groups = defaultdict(list)                           # (params, task): [[(seed, deviation)] per recipe]
    for (p, task, data), v in cells.items():
        mean = st.mean(v.values())
        groups[(p, task)].append([(s, x - mean) for s, x in sorted(v.items())])
    print(f"{len(cells)} models with three seeds at the end, {len(groups)} sizes by benchmark")

    def statistic(gs):
        total = 0.0
        for recipes in gs.values():
            by = defaultdict(list)
            for r in recipes:
                for s, x in r:
                    by[s].append(x)
            total += st.pvariance([st.mean(v) for v in by.values()])
        return total
    actual = statistic(groups)
    rng = random.Random(0)
    shuffled = []
    for _ in range(1000):
        g2 = {}
        for k, recipes in groups.items():
            out = []
            for r in recipes:
                seeds = [s for s, _ in r]
                rng.shuffle(seeds)
                out.append(list(zip(seeds, [x for _, x in r])))
            g2[k] = out
        shuffled.append(statistic(g2))
    above = sum(actual > s for s in shuffled) / len(shuffled)
    print(f"  the seeds' shared deviation {actual:.5f}, above {above:.1%} of 1,000 shuffles within models (median "
          f"{st.median(shuffled):.5f}, {actual / st.median(shuffled):.1f} times)")
    for p in sorted({p for p, _ in groups}, key=lambda x: float(x[:-1]) * (1000 if x.endswith("B") else 1)):
        one = {k: v for k, v in groups.items() if k[0] == p}
        by = defaultdict(list)
        for recipes in one.values():
            for r in recipes:
                for s, x in r:
                    by[s].append(x)
        print(f"    {p}: " + "; ".join(f"{s} {st.mean(v) * 100:+.2f} points" for s, v in sorted(by.items())))
    print(f"  pass mark above 95% of the shuffles: {'passed' if above >= 0.95 else 'not passed'}")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
    (results("datadecide") / "seeds.txt").write_text(out.getvalue(), encoding="utf-8")
