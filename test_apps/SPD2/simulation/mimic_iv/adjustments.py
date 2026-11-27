"""Forecasts the adjustment of an ICU infusion's rate at each decision after its first, and relates the decision to
its outcome, the next lab: heparin by PTT, insulin by glucose.

At each later decision (see decisions) the state is the previous rate, the latest lab before the decision and
the patient's weight. The forecast is of the ratio of the new rate to the previous one, the median of the training
decisions most like it (KEYS), and so of the new rate; it is scored against keeping the previous rate. Whether the
rate changes at all is scored by the Brier score against the base rate.

The outcome is the next value of the lab within WINDOW of the decision, in range or not (RANGE). Decisions are
compared within each band of the lab before them: those within 10% of the forecast rate, and those above or below it.
An association only: a clinician departs from the usual for reasons the record may not hold.

Usage:
    py -m simulation.mimic_iv.adjustments   writes data/mimic-iv/prospectingclaude/adjustments.txt
"""

from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.decisions import MIN, icu_decisions, state
from simulation.mimic_iv.source import patients, timed_labs

OUT = results("mimic-iv") / "adjustments.txt"
DRUGS = {"heparin infusion start": ("ptt", (60, 100), timedelta(hours=12)),
         "insulin infusion start": ("glucose", (70, 180), timedelta(hours=4))}
KEYS = [["lab band", "previous band", "weight band"], ["lab band", "previous band"], ["lab band"], []]
CHANGED = 0.05                                   # a rate changed: by more than 5% of the previous


def forecast_ratio(train, test, target="ratio"):
    test = test.with_columns(pl.lit(None, pl.Float64).alias("f"))
    for keys in reversed(KEYS):
        if not keys:
            test = test.with_columns(pl.coalesce(pl.lit(train[target].median()), "f").alias("f"))
            continue
        med = (train.group_by(keys).agg(pl.col(target).median().alias("m"), pl.len().alias("n"))
               .filter(pl.col("n") >= MIN).drop("n"))
        test = test.join(med, on=keys, how="left", join_nulls=True).with_columns(
            pl.coalesce("m", "f").alias("f")).drop("m")
    return test


def share(train, test, flag):
    test = test.with_columns(pl.lit(None, pl.Float64).alias("p"))
    for keys in reversed(KEYS):
        if not keys:
            test = test.with_columns(pl.coalesce(pl.lit(train[flag].cast(pl.Float64).mean()), "p").alias("p"))
            continue
        m = (train.group_by(keys).agg(pl.col(flag).cast(pl.Float64).mean().alias("m"), pl.len().alias("n"))
             .filter(pl.col("n") >= MIN).drop("n"))
        test = test.join(m, on=keys, how="left", join_nulls=True).with_columns(pl.coalesce("m", "p").alias("p")).drop("m")
    return test


def typical(t, actual, f):
    ok = t.filter(pl.col(f) > 0)
    return ((ok[actual] - ok[f]).abs() / ok[f]).median()


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    labs, who = timed_labs(), patients()
    d = state(icu_decisions().filter(pl.col("decision").is_in(list(DRUGS))), labs, who)
    for name, (lab, (low, high), window) in DRUGS.items():
        x = (d.filter((pl.col("decision") == name) & pl.col("previous").is_not_null() & pl.col("value").is_not_null())
             .with_columns((pl.col("dose") / pl.col("previous")).alias("ratio"))
             .with_columns(((pl.col("ratio").log() .abs()) > CHANGED).alias("changed")))
        nxt = (labs.filter(pl.col("lab") == lab).select("hadm_id", pl.col("time").alias("next time"),
                                                         pl.col("value").alias("next")).sort("next time"))
        x = (x.sort("time").join_asof(nxt, left_on="time", right_on="next time", by="hadm_id", strategy="forward",
                                      tolerance=window)
             .with_columns(pl.when(pl.col("next").is_null()).then(None)
                           .otherwise((pl.col("next") >= low) & (pl.col("next") <= high)).alias("in range")))
        train, test = x.filter(pl.col("train")), x.filter(~pl.col("train"))
        say(f"== {name.replace(' start', '')}, adjusted by {lab}: {test.height} decisions tested, "
            f"{test['changed'].mean():.0%} of them a change")
        t = forecast_ratio(train, test).with_columns((pl.col("previous") * pl.col("f")).alias("forecast"))
        say(f"  new rate, typical error: forecast {typical(t, 'dose', 'forecast'):.0%}, keep the previous "
            f"{typical(t, 'dose', 'previous'):.0%}")
        ch = t.filter(pl.col("changed"))
        say(f"  where the rate changed ({ch.height}): forecast {typical(ch, 'dose', 'forecast'):.0%}, "
            f"keep the previous {typical(ch, 'dose', 'previous'):.0%}; direction right "
            f"{((ch['f'] - 1).sign() == (ch['ratio'] - 1).sign()).mean():.0%}")
        s = share(train, test, "changed")
        model = ((s["p"] - s["changed"].cast(pl.Float64)) ** 2).mean()
        base_rate = train["changed"].cast(pl.Float64).mean()
        base = ((base_rate - s["changed"].cast(pl.Float64)) ** 2).mean()
        say(f"  whether it changes: Brier {model:.3f} against {base:.3f}, skill {1 - model / base:.2f}")

        o = t.filter(pl.col("in range").is_not_null()).with_columns(
            pl.when((pl.col("dose") / pl.col("forecast") - 1).abs() <= 0.1).then(pl.lit("as forecast"))
            .when(pl.col("dose") > pl.col("forecast")).then(pl.lit("above")).otherwise(pl.lit("below"))
            .alias("decided"))
        say(f"  next {lab} in range ({low}-{high}) within {int(window.total_seconds() // 3600)} h: "
            f"{o['in range'].mean():.0%} of {o.height}")
        say(f"  {'lab band before':>16}  {'as forecast':>18}  {'above':>18}  {'below':>18}")
        bands = o.group_by("lab band").len().filter(pl.col("len") >= 300).sort("lab band")["lab band"].to_list()
        for b in bands:
            cells = []
            for k in ["as forecast", "above", "below"]:
                c = o.filter((pl.col("lab band") == b) & (pl.col("decided") == k))
                cells.append(f"{c['in range'].mean():5.0%} (n {c.height:5})" if c.height >= 30 else f"{'-':>18}")
            say(f"  {b:16.0f}  " + "  ".join(f"{c:>18}" for c in cells))
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
