"""A dose's own effect, where the caregiver's habit rather than the patient sets it (MIMIC-IV, ICU).

The dose given follows the patient, so its link to the response mixes the dose's effect with the patient's state.
A caregiver who habitually gives more, to like patients, varies the dose for a reason of their own: their habit,
the mean dose they gave their other patients, stands in for the dose (an instrumental variable). For each material,
the first qualifying order per stay (as in responses_model), caregivers with at least MIN orders:

   naive     the change per unit of dose, fitted on the dose given and the level before (least squares)
   habit     the same through the habit: the dose fitted on the habit and the level before, then the change on the
             fitted dose and the level before (two-stage least squares)
   check     whether the habit follows the patient: its correlation with the level before; and how strongly it
             sets the dose (the first stage's F)

Intervals: 95%, from 500 resamples of caregivers.

Not checked: the care unit. A caregiver works mostly in one unit, and units differ in their patients and protocols,
so a habit may carry the unit's practice and its patients with it; the check on the level before covers the
patient's state at the order only. Read the habit's effect with that open.

   py -m simulation.mimic_iv.habit      writes data/mimic-iv/prospectingclaude/habit.txt"""

import random

import polars as pl

from business.analysis.forecasting import least_squares
from simulation import results
from simulation.mimic_iv.source import read
from simulation.mimic_iv.responses_model import MATERIALS, WINDOWS, levels

OUT = results("mimic-iv") / "habit.txt"
MIN, BOOT = 20, 500
WANTED = ("red cells", "magnesium sulfate", "potassium chloride", "calcium gluconate", "hydralazine")


def orders(label, unit):
    items = read("icu/d_items", ["itemid", "label"])
    ev = read("icu/inputevents", ["hadm_id", "caregiver_id", "itemid", "starttime", "orderid", "amount", "amountuom",
                                  "statusdescription"])
    ids = items.filter(pl.col("label") == label)["itemid"].to_list()
    e = ev.filter(pl.col("itemid").is_in(ids) & (pl.col("amountuom") == unit) & (pl.col("statusdescription") != "Rewritten"))
    return (e.sort("starttime").group_by("orderid")
            .agg(pl.col("hadm_id").first(), pl.col("caregiver_id").first(), pl.col("starttime").first(),
                 pl.col("amount").sum())
            .filter((pl.col("amount") > 0) & pl.col("caregiver_id").is_not_null())
            .select(pl.col("hadm_id").cast(pl.Int64), "caregiver_id",
                    pl.col("starttime").str.to_datetime().cast(pl.Datetime("us")).alias("time"), "amount"))


def cases(label, unit, per, level, kind, all_levels):
    before, start, end = WINDOWS[kind]
    o = orders(label, unit).with_columns((pl.col("amount") / per).alias("units")).filter(pl.col("units") >= 0.5)
    v = all_levels.filter(pl.col("name") == level).select("hadm_id", pl.col("time").alias("t"), "value").sort("t")
    o = o.sort("time").join_asof(v.rename({"t": "bt", "value": "before"}), left_on="time", right_on="bt",
                                 by="hadm_id", strategy="backward", tolerance=before)
    o = (o.with_columns((pl.col("time") + start).alias("from")).sort("from")
         .join_asof(v.rename({"t": "at", "value": "after"}), left_on="from", right_on="at", by="hadm_id",
                    strategy="forward", tolerance=end - start))
    o = o.sort("time").with_columns(pl.col("time").shift(-1).over("hadm_id").alias("next"))
    o = o.filter(pl.col("before").is_not_null() & pl.col("after").is_not_null()
                 & (pl.col("next").is_null() | (pl.col("next") > pl.col("at"))))
    o = o.group_by("hadm_id").agg(pl.all().sort_by("time").first())
    # the habit: the caregiver's mean dose over their other stays
    o = o.with_columns(pl.len().over("caregiver_id").alias("n"), pl.col("units").sum().over("caregiver_id").alias("sum"))
    o = o.filter(pl.col("n") >= MIN).with_columns(((pl.col("sum") - pl.col("units")) / (pl.col("n") - 1)).alias("habit"))
    return o.with_columns((pl.col("after") - pl.col("before")).alias("change"))


def fit(X, y):
    """Coefficients and residual sum of squares."""
    b = least_squares(X, y)
    return b, sum((v - sum(bk * xk for bk, xk in zip(b, row))) ** 2 for row, v in zip(X, y))


def estimates(rows):
    """rows: [(dose, before, habit, change)] -> naive, through the habit, first-stage F."""
    dose = [r[0] for r in rows]
    y = [r[3] for r in rows]
    naive = fit([[1, r[0], r[1]] for r in rows], y)[0][1]
    first = [[1, r[2], r[1]] for r in rows]
    g, rss = fit(first, dose)
    fitted = [sum(gk * xk for gk, xk in zip(g, row)) for row in first]
    iv = fit([[1, fd, r[1]] for fd, r in zip(fitted, rows)], y)[0][1]
    _, rss0 = fit([[1, r[1]] for r in rows], dose)
    return naive, iv, (rss0 - rss) / (rss / (len(rows) - 3))


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    all_levels = levels()
    rng = random.Random(0)
    for name, label, unit, per, level, kind, rule, *_ in MATERIALS:
        if name not in WANTED:
            continue
        d = cases(label, unit, per, level, kind, all_levels)
        by = {}
        for r in d.iter_rows(named=True):
            by.setdefault(r["caregiver_id"], []).append((r["units"], r["before"], r["habit"], r["change"]))
        rows = [x for v in by.values() for x in v]
        naive, iv, f = estimates(rows)
        who = list(by)
        boot = [estimates([x for _ in who for x in by[rng.choice(who)]])[:2] for _ in range(BOOT)]
        lo = [pct([b[k] for b in boot], 0.025) for k in (0, 1)]
        hi = [pct([b[k] for b in boot], 0.975) for k in (0, 1)]
        r = corr([x[2] for x in rows], [x[1] for x in rows])
        say(f"== {name}, the {level}: {d.height} stays, {len(who)} caregivers with {MIN}+; habit's spread (quartiles) "
            f"{d['habit'].quantile(0.25):.2f}-{d['habit'].quantile(0.75):.2f} units of {per:g} {unit}")
        say(f"  change per unit: naive {naive:+.3f} ({lo[0]:+.3f} to {hi[0]:+.3f}) | through the habit {iv:+.3f} "
            f"({lo[1]:+.3f} to {hi[1]:+.3f}) | textbook {rule:+.3f}")
        say(f"  check: the habit against the level before, r {r:+.2f}; the habit setting the dose, first-stage F {f:.0f}")
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
