"""Forecasts the response to a dose of a material at the point it is given: the rise in haemoglobin after red cells,
and in potassium after potassium chloride, in the ICU.

Each order given (inputevents) is a decision: its amount, the patient's weight, sex, age and case type, and the lab
before it (its last value within BEFORE). The response is the lab's first value in the window AFTER, less the value
before; an order followed by another of the same material before that value is left out, its response not its own.
The response is forecast per unit given (a unit of red cells, 10 mEq of potassium) as the median of the training
orders most like it (KEYS), times the units, and scored by the median absolute error in the lab's own units, against
the textbook rule and the plain median per unit. Orders are split by patient, half to train, half to test.

Usage:
    py -m simulation.mimic_iv.responses     writes data/mimic-iv/prospectingclaude/responses.txt
"""

from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.source import orders, patients, timed_labs

OUT = results("mimic-iv") / "responses.txt"
MIN = 20
BEFORE = timedelta(hours=12)
AFTER = (timedelta(hours=1), timedelta(hours=12))

# (name, d_items label, amount unit, amount per unit, lab, textbook rise per unit, lab band width, other lab)
MATERIALS = [("red cells", "Packed Red Blood Cells", "mL", 300.0, "haemoglobin", 1.0, 1.0, "platelets"),
             ("potassium chloride", "Potassium Chloride", "mEq", 10.0, "potassium", 0.1, 0.3, "creatinine")]
KEYS = [["case type", "lab band", "units", "weight band", "gender", "other band"],
        ["lab band", "units", "weight band", "gender"], ["lab band", "units"], ["lab band"], []]


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    labs, who = timed_labs(), patients()
    for name, label, unit, per, lab, rule, width, other in MATERIALS:
        o = orders(label, unit).with_columns((pl.col("amount") / per).round(0).alias("units")).filter(
            pl.col("units") >= 1).sort("time")
        values = labs.filter(pl.col("lab") == lab).select("hadm_id", pl.col("time").alias("t"), "value").sort("t")
        o = o.join_asof(values.rename({"t": "before time", "value": "before"}), left_on="time",
                        right_on="before time", by="hadm_id", strategy="backward", tolerance=BEFORE)
        o = (o.with_columns((pl.col("time") + AFTER[0]).alias("from")).sort("from")
             .join_asof(values.rename({"t": "after time", "value": "after"}), left_on="from", right_on="after time",
                        by="hadm_id", strategy="forward", tolerance=AFTER[1] - AFTER[0]))
        nxt = o.sort("time").with_columns(pl.col("time").shift(-1).over("hadm_id").alias("next order"))
        o = nxt.filter(pl.col("before").is_not_null() & pl.col("after").is_not_null()
                       & (pl.col("next order").is_null() | (pl.col("next order") > pl.col("after time"))))
        oth = labs.filter(pl.col("lab") == other).select("hadm_id", pl.col("time").alias("ot"),
                                                          pl.col("value").alias("other")).sort("ot")
        o = o.sort("time").join_asof(oth, left_on="time", right_on="ot", by="hadm_id", strategy="backward",
                                     tolerance=timedelta(hours=48))
        o = (o.join(who, on="hadm_id").with_columns(
            (pl.col("after") - pl.col("before")).alias("rise"),
            ((pl.col("after") - pl.col("before")) / pl.col("units")).alias("per unit"),
            (pl.col("before") // width * width).alias("lab band"), (pl.col("weight") // 15 * 15).alias("weight band"),
            pl.col("other").qcut([0.25, 0.5, 0.75], allow_duplicates=True).cast(pl.Utf8).alias("other band"),
            (pl.col("subject_id") % 2 == 0).alias("train")))
        train, test = o.filter(pl.col("train")), o.filter(~pl.col("train"))
        t = test.with_columns(pl.lit(None, pl.Float64).alias("f"))
        for keys in reversed(KEYS):
            if not keys:
                t = t.with_columns(pl.coalesce(pl.lit(train["per unit"].median()), "f").alias("f"))
                continue
            m = (train.group_by(keys).agg(pl.col("per unit").median().alias("m"), pl.len().alias("n"))
                 .filter(pl.col("n") >= MIN).drop("n"))
            t = t.join(m, on=keys, how="left", join_nulls=True).with_columns(pl.coalesce("m", "f").alias("f")).drop("m")
        err = lambda f: (t["rise"] - f).abs().median()
        plain = train["per unit"].median()
        say(f"== {name}: {t.height} orders tested, {lab} before and after; median rise {t['rise'].median():+.2f} "
            f"(per unit {t['per unit'].median():+.2f}, textbook {rule:+.2f})")
        say(f"  error in the rise ({lab} units): forecast {err(t['f'] * t['units']):.2f}, textbook "
            f"{err(rule * t['units']):.2f}, plain per unit {err(plain * t['units']):.2f}, no rise {err(0 * t['units']):.2f}")
        # the forecast as the guideline: where the rise came out far from it, by how far the lab before was from range
        by = (t.with_columns((pl.col("f") * pl.col("units")).alias("expected"))
              .group_by("lab band").agg(pl.len().alias("n"), pl.col("rise").median().alias("rise"),
                                        pl.col("expected").median().alias("expected"))
              .filter(pl.col("n") >= 100).sort("lab band"))
        say(f"  by {lab} before: band, n, median rise, median forecast")
        for row in by.iter_rows(named=True):
            say(f"    {row['lab band']:6.1f}  {row['n']:6}  {row['rise']:+.2f}  {row['expected']:+.2f}")
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
