"""Techniques spreading on the hub (2026-12-31, a review; data/llm/llm-training/SNN.md 129; after 104, which the
leaderboard's merges left unreadable): source/hub-stats/models.parquet's tags, each technique's share of the owners
active in a month (making a model that month) whose models that month carry its tag, month by month from its first
tagged model. Whether each spreads as an S-curve: a logistic in time, its ceiling free, fitted to the monthly shares
against a straight line, by AIC (least squares, n log(SSE / n) + 2 parameters); and whether it has levelled, the
last six months' mean share within a fifth of the fitted ceiling.

Techniques with 1,000 or more tagged models: preference tuning (dpo, orpo, grpo), the training tools (unsloth,
axolotl, trl, peft, qlora), merging (mergekit), quantised formats (gguf, gptq, awq, exl2) and the stripped
(abliterated, uncensored).

Pass mark, fixed before its run: the logistic ahead of the line by 10 or more in AIC on two thirds of the techniques
or more.

   py -m testing.forecasting.hub_techniques     writes data/llm/llm-training/prospectingclaude/hub-techniques.txt
   py -m testing.forecasting.hub_techniques replace     an old technique's leavers taking up its successor (SNN.md
                                                        131; replace), writes hub-techniques-replace.txt
   py -m testing.forecasting.hub_techniques replace_fair     against those staying with the old, with a placebo
                                                        (SNN.md 133), writes hub-techniques-replace_fair.txt"""

import math
import sys

import numpy as np
import polars as pl

from testing.forecasting.hub_agents import HUB

TAGS = ("dpo", "orpo", "grpo", "unsloth", "axolotl", "trl", "peft", "qlora", "mergekit", "gguf", "gptq", "awq",
        "exl2", "abliterated", "uncensored")
LEAST, LEVEL, TAIL = 1000, 0.2, 6


def fit_logistic(t, y):
    """(top, mid, rate, SSE) by least squares: the midpoint and rate over a grid (midpoints from 60 months before
       to 60 after, by half months; rates 0.01 to 5 a month), the ceiling, linear given them, solved exactly within
       0 and 1."""
    best = None
    for rate in np.geomspace(0.01, 5, 80):
        for mid in np.arange(t.min() - 60, t.max() + 60.5, 0.5):
            g = 1 / (1 + np.exp(-rate * (t - mid)))
            top = min(1.0, max(0.0, float(g @ y) / float(g @ g)))
            sse = float(((top * g - y) ** 2).sum())
            if best is None or sse < best[3]:
                best = (top, mid, rate, sse)
    return best


def main():
    f = pl.scan_parquet(HUB).select(["author", "tags", pl.col("createdAt").dt.truncate("1mo").alias("month")])
    active = f.group_by("month").agg(pl.col("author").n_unique().alias("owners")).collect().sort("month")
    months = {m: i for i, m in enumerate(active["month"])}
    owners = dict(zip(active["month"], active["owners"]))
    # one tag at a time, not every model's tags exploded at once (2026-12-31: that held over the suite's 2.5 GB)
    tagged = pl.concat([f.filter(pl.col("tags").list.contains(tag)).group_by("month").agg([
        pl.col("author").n_unique().alias("users"), pl.len().alias("models")]).with_columns(
        pl.lit(tag).alias("tags")).collect(streaming=True) for tag in TAGS])
    print(f"the hub's months {active['month'].min():%Y-%m} to {active['month'].max():%Y-%m}; each technique's share "
          f"of the owners active in a month whose models that month carry its tag")
    ahead = read = 0
    for tag in TAGS:
        t = tagged.filter(pl.col("tags") == tag).sort("month")
        if t["models"].sum() < LEAST:
            print(f"  {tag}: {t['models'].sum()} models, too few")
            continue
        first = t["month"].min()
        ms = [m for m in months if m >= first][:-1]                 # the last month left out, not yet whole
        users = dict(zip(t["month"], t["users"]))
        x = np.array([months[m] for m in ms], dtype=float)
        y = np.array([users.get(m, 0) / owners[m] for m in ms])
        if len(x) < 8:
            print(f"  {tag}: {len(x)} months, too few")
            continue
        n = len(x)
        a, b = np.polyfit(x, y, 1)
        sse_line = float(((a * x + b - y) ** 2).sum())
        top, mid, rate, sse_log = fit_logistic(x, y)
        aic = lambda sse, k: n * math.log(max(sse, 1e-12) / n) + 2 * k
        gain = aic(sse_line, 2) - aic(sse_log, 3)
        level = abs(y[-TAIL:].mean() - top) <= LEVEL * top
        peak = int(y.argmax())
        read += 1
        ahead += gain >= 10
        print(f"  {tag} ({t['models'].sum()} models, {n} months from {first:%Y-%m}): share now "
              f"{y[-TAIL:].mean():.2%} (peak {y.max():.2%} in {ms[peak]:%Y-%m}); logistic ceiling {top:.2%}, "
              f"midpoint {ms[0].year + (ms[0].month - 1 + mid - x[0]) / 12:.1f}; AIC the line less the logistic "
              f"{gain:+.1f}; {'levelled' if level else 'not levelled'}"
              + ("; falling from its peak" if y[-TAIL:].mean() < 0.7 * y.max() else ""))
    print(f"pass mark the logistic ahead by 10 or more on two thirds or more: "
          f"{'passed' if read and ahead >= 2 * read / 3 else 'not passed'} ({ahead} of {read})")


PAIRS = (("gptq", "gguf"), ("awq", "gguf"), ("exl2", "gguf"), ("dpo", "grpo"), ("orpo", "grpo"))
PLACEBO = {"gguf": "dpo", "grpo": "awq"}                  # an unrelated technique in place of the successor (fair)
AHEAD, SHUFFLES = 3, 200


def replace(fair=False):
    """Replacement (2026-12-31, SNN.md 131): for each old technique and its successor, the owner-months not yet using
       the successor, within cells of the month and the models made before (powers of two): those in the month of
       their last use of the old against those who never used it (owners still using it, or gone from it earlier,
       left out); the share first using the successor within AHEAD months after, the leavers' less the rest's,
       weighted by the leavers in each cell; its p against SHUFFLES worlds with the leavers dealt among each cell.
       Pass mark, fixed before its run: above zero, p 0.05 or below, on 3 or more of the 5 pairs.
       fair (2026-12-31, a review; SNN.md 133): against owners using the old that month who use it again later, the
       same circle, not those who never used it; and a placebo, the same leavers taking up an unrelated technique
       (PLACEBO). Pass mark, fixed before its run: above the stayers, p 0.05 or below, and the placebo's lift under
       half the real's, on 3 or more of the 5."""
    tags = sorted({t for p in PAIRS for t in p} | set(PLACEBO.values()))
    # each tag's owner-months read on their own and joined (2026-12-31: every tag's column at once held over 2.5 GB)
    f = pl.scan_parquet(HUB)
    month = pl.col("createdAt").dt.truncate("1mo").alias("month")
    om = f.select(["author", month]).group_by(["author", "month"]).agg(pl.len().alias("made")).collect(streaming=True)
    for t in tags:
        used = f.filter(pl.col("tags").list.contains(t)).select(["author", month]).unique().with_columns(
            pl.lit(True).alias(t)).collect(streaming=True)
        om = om.join(used, on=["author", "month"], how="left").with_columns(pl.col(t).fill_null(False))
    om = om.sort(["author", "month"])
    om = om.with_columns([(pl.col("made").cum_sum().over("author") - pl.col("made")).alias("before"),
                          (pl.col("month").dt.year() * 12 + pl.col("month").dt.month()).alias("m")]).with_columns(
        (pl.col("before") + 1).log(2).floor().cast(pl.Int32).alias("bin"))
    print(f"{om.height} owner-months on the hub; leavers of the old technique in their last month against owners "
          f"who never used it, the successor first used within {AHEAD} months after")
    rng = np.random.default_rng(0)

    def lift_of(old, new, fair):
        """(the lift, its p, leavers, those taking it up, the rest's share), or None where too few."""
        last = om.filter(pl.col(old)).group_by("author").agg(pl.col("m").max().alias("last"))
        first = om.filter(pl.col(new)).group_by("author").agg(pl.col("m").min().alias("first"))
        d = om.join(last, on="author", how="left").join(first, on="author", how="left").filter(
            pl.col("first").is_null() | (pl.col("first") > pl.col("m"))).with_columns([
            (pl.col("last") == pl.col("m")).fill_null(False).alias("now"),
            (pl.col("first").is_not_null() & (pl.col("first") <= pl.col("m") + AHEAD)).alias("y")])
        # the comparison: owners who never used the old (replace); with fair, owners using it that month who use it
        # again later, the same circle (SNN.md 133)
        d = d.filter(pl.col("now") | ((pl.col(old) & (pl.col("last") > pl.col("m"))) if fair
                                      else pl.col("last").is_null()))
        cells = d.group_by(["m", "bin"]).agg([pl.len().alias("N"), pl.col("y").sum().alias("A"),
                                              pl.col("now").sum().alias("n"),
                                              (pl.col("now") & pl.col("y")).sum().alias("k")]).filter(
            (pl.col("n") > 0) & (pl.col("n") < pl.col("N")))
        N, A, n, k = (cells[c].to_numpy().astype(np.int64) for c in ("N", "A", "n", "k"))
        if n.sum() < 20:
            return None
        lift = lambda k: float((n * (k / n - (A - k) / (N - n))).sum() / n.sum())
        real = lift(k)
        dealt = rng.hypergeometric(A, N - A, n, size=(SHUFFLES, len(N)))
        p = (sum(lift(row) >= real for row in dealt) + 1) / (SHUFFLES + 1)
        return real, p, int(n.sum()), int(k.sum()), (A - k).sum() / max((N - n).sum(), 1)

    passed = 0
    for old, new in PAIRS:
        got = lift_of(old, new, fair)
        if got is None:
            print(f"  {old} to {new}: too few leavers")
            continue
        real, p, n, k, rest = got
        line = (f"  {old} to {new}: {n} leavers, {k} taking up {new} within {AHEAD} months ({k / n:.1%}), against "
                f"{rest:.2%} of the {'stayers' if fair else 'others'}; within cells {real * 100:+.2f} points, p {p:.3f}")
        ok = real > 0 and p <= 0.05
        if fair:                                         # the placebo: the same leavers taking up an unrelated one
            other = PLACEBO[new]
            fake = lift_of(old, other, fair)
            if fake is None:
                line += f"; the placebo {other} too few"
                ok = False
            else:
                line += f"; the placebo, taking up {other}, {fake[0] * 100:+.2f} points, p {fake[1]:.3f}"
                ok = ok and fake[0] < real / 2
        passed += ok
        print(line)
    if fair:
        print(f"pass mark above the stayers, p 0.05 or below, the placebo under half of it, on 3 or more of 5: "
              f"{'passed' if passed >= 3 else 'not passed'} ({passed})")
    else:
        print(f"pass mark above zero, p 0.05 or below, on 3 or more of 5: {'passed' if passed >= 3 else 'not passed'} "
              f"({passed})")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    mode = sys.argv[1] if sys.argv[1:] else "curves"
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main() if mode == "curves" else replace(fair=mode == "replace_fair")
    (results("llm-training") / ("hub-techniques.txt" if mode == "curves" else f"hub-techniques-{mode}.txt")).write_text(
        out.getvalue(), encoding="utf-8")
