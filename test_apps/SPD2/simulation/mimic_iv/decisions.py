"""Forecasts a drug's dose at the point it is decided, as a case unfolds, and compares it with what was prescribed:
the forecast as a guideline, seen or unseen.

A decision is an ICU infusion started (its starting rate) or a ward order (its dose). What is known then: the case
type, age, sex and weight, the latest value of the lab the drug is dosed by, taken before the decision (within
LOOKBACK), and, from the second decision on, the dose decided before it in the same admission. The dose is forecast as
the median of the training decisions most like it (the finest stratum with MIN of them, see KEYS) and scored by its
typical error, the median of |prescribed - forecast| / forecast, against three guidelines: the plain median dose, the
median dose per kilogram times the weight, and the previous dose (for decisions after the first). Decisions are split
by patient, half to train, half to test.

Usage:
    py -m simulation.mimic_iv.decisions     writes data/mimic-iv/prospectingclaude/decisions.txt
"""

from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.source import patients, read, timed_labs

OUT = results("mimic-iv") / "decisions.txt"
MIN = 20
LOOKBACK = timedelta(hours=48)

# ICU infusions: (name, d_items label, rate unit, lab, lab band width)
ICU = [("norepinephrine start", "Norepinephrine", "mcg/kg/min", "lactate", 1),
       ("propofol start", "Propofol", "mcg/kg/min", "lactate", 1),
       ("insulin infusion start", "Insulin - Regular", "units/hour", "glucose", 50),
       ("heparin infusion start", "Heparin Sodium", "units/hour", "ptt", 15),
       ("furosemide infusion start", "Furosemide (Lasix)", "mg/hour", "creatinine", 0.5)]
# A rate no infusion runs at, left out as a record's error (2026-11-30): heparin at 29 of some 7,000 adjustments
# recorded at 5,000 to 192,000 units an hour, where an infusion runs at about 1,000; those few flattened every fit on
# the rate before (heparin-check.txt). The others from dose-scan.txt, each set well above the highest dose given in
# practice, so only the impossible goes: propofol to about 200 mcg/kg/min in anaesthesia (records to 135,794);
# norepinephrine to about 3 in refractory shock (to 359); an insulin infusion rarely beyond 50 units an hour even in
# severe resistance (to 3,013); furosemide's infusion to about 160 mg an hour (to 3,000)
CEILING = {"Heparin Sodium": 5000, "Propofol": 300, "Norepinephrine": 5, "Insulin - Regular": 150,
           "Furosemide (Lasix)": 250}
# Ward orders: (name, prescriptions drug, unit, lab, lab band width)
WARD = [("vancomycin order", "Vancomycin", "mg", "creatinine", 0.5), ("warfarin order", "Warfarin", "mg", "inr", 0.5),
        ("potassium chloride order", "Potassium Chloride", "mEq", "potassium", 0.3),
        ("furosemide order", "Furosemide", "mg", "creatinine", 0.5),
        ("enoxaparin order", "Enoxaparin Sodium", "mg", "creatinine", 0.5),
        ("insulin order", "Insulin", "UNIT", "glucose", 50)]

KEYS = [["case type", "lab band", "previous band", "weight band", "age band", "gender"],
        ["lab band", "previous band", "weight band", "age band"], ["lab band", "previous band", "weight band"],
        ["lab band", "weight band"], ["lab band"], []]


def icu_decisions():
    """Each ICU infusion's start: its rate, time and the patient's weight."""
    items = read("icu/d_items", ["itemid", "label"])
    ev = read("icu/inputevents", ["stay_id", "hadm_id", "caregiver_id", "itemid", "starttime", "rate", "rateuom",
                                  "patientweight", "orderid"])
    out = []
    for name, label, unit, lab, width in ICU:
        ids = items.filter(pl.col("label") == label)["itemid"].to_list()
        e = (ev.filter(pl.col("itemid").is_in(ids) & (pl.col("rateuom") == unit) & (pl.col("rate") > 0)
                       & (pl.col("rate") <= CEILING.get(label, float("inf"))))
             .sort("starttime").group_by("orderid").first()          # an order's first rate: where it was started
             .select("hadm_id", pl.col("starttime").str.to_datetime().alias("time"), pl.col("rate").alias("dose"),
                     pl.col("patientweight").alias("weight"), "caregiver_id")
             .with_columns(pl.lit(name).alias("decision"), pl.lit(lab).alias("lab"),
                           pl.lit(float(width)).alias("width")))
        out.append(e)
    return pl.concat(out)


def ward_decisions():
    """Each ward order's dose, time and the patient's latest recorded weight before it."""
    rx = read("hosp/prescriptions", ["subject_id", "hadm_id", "drug", "starttime", "dose_val_rx", "dose_unit_rx"])
    omr = (read("hosp/omr", ["subject_id", "chartdate", "result_name", "result_value"])
           .filter(pl.col("result_name") == "Weight (Lbs)")
           .select("subject_id", pl.col("chartdate").str.to_datetime().alias("time"),
                   (pl.col("result_value").cast(pl.Float64, strict=False) * 0.45359237).alias("weight"))
           .drop_nulls().sort("time"))
    out = []
    for name, drug, unit, lab, width in WARD:
        e = (rx.filter((pl.col("drug") == drug) & (pl.col("dose_unit_rx") == unit) & pl.col("starttime").is_not_null())
             .select("subject_id", "hadm_id", pl.col("starttime").str.to_datetime().alias("time"),
                     pl.col("dose_val_rx").cast(pl.Float64, strict=False).alias("dose"))
             .filter(pl.col("dose") > 0).sort("time")
             .join_asof(omr, on="time", by="subject_id", strategy="backward")
             .drop("subject_id")
             .with_columns(pl.lit(name).alias("decision"), pl.lit(lab).alias("lab"),
                           pl.lit(float(width)).alias("width")))
        out.append(e)
    return pl.concat(out, how="diagonal")


def state(decisions, labs, who):
    """Each decision with its patient's details, the latest value of its lab before it, and its previous dose."""
    d = decisions.drop_nulls(["hadm_id", "time", "dose"]).with_columns(pl.col("hadm_id").cast(pl.Int64))
    out = []
    for lab in d["lab"].unique().to_list():
        part = d.filter(pl.col("lab") == lab).sort("time")
        values = (labs.filter(pl.col("lab") == lab).select("hadm_id", pl.col("time").alias("lab time"), "value")
                  .sort("lab time"))
        part = part.join_asof(values, left_on="time", right_on="lab time", by="hadm_id", strategy="backward",
                              tolerance=LOOKBACK)
        out.append(part)
    d = (pl.concat(out).join(who, on="hadm_id")
         .sort("time").with_columns(pl.col("dose").shift(1).over(["hadm_id", "decision"]).alias("previous")))
    return d.with_columns(
        (pl.col("value") // pl.col("width") * pl.col("width")).alias("lab band"),
        (pl.col("weight") // 15 * 15).alias("weight band"), (pl.col("age") // 10 * 10).alias("age band"),
        pl.when(pl.col("previous").is_null()).then(None)
        .otherwise((pl.col("previous").log(2)).round(0)).alias("previous band"),
        (pl.col("subject_id") % 2 == 0).alias("train"))


def forecast(train, test):
    test = test.with_columns(pl.lit(None, pl.Float64).alias("forecast"))
    for keys in reversed(KEYS):
        med = (train.group_by(keys).agg(pl.col("dose").median().alias("m"), pl.len().alias("n"))
               .filter(pl.col("n") >= MIN).drop("n")) if keys else None
        if med is None:
            test = test.with_columns(pl.coalesce(pl.lit(train["dose"].median()), "forecast").alias("forecast"))
        else:
            test = (test.join(med, on=keys, how="left", join_nulls=True)
                    .with_columns(pl.coalesce("m", "forecast").alias("forecast")).drop("m"))
    per_kg = train.filter(pl.col("weight") > 0).select((pl.col("dose") / pl.col("weight")).median()).item()
    return test.with_columns(pl.lit(train["dose"].median()).alias("plain"),
                             (pl.col("weight") * per_kg).alias("per kg"))


def typical(t, f):
    ok = t.filter(pl.col(f) > 0)
    return None if ok.height == 0 else ((ok["dose"] - ok[f]).abs() / ok[f]).median()


def within(t, f, share=0.1):
    ok = t.filter(pl.col(f) > 0)
    return None if ok.height == 0 else ((ok["dose"] - ok[f]).abs() / ok[f] <= share).mean()


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    labs, who = timed_labs(), patients()
    d = state(pl.concat([icu_decisions(), ward_decisions()], how="diagonal"), labs, who)
    say("Typical error of the dose forecast at the decision, against the prescribed dose; in brackets, the share")
    say("within 10% of it. First: the first decision of its kind in the admission; later: each after it.")
    say()
    p = lambda x: "   -  " if x is None else f"{x:5.0%} "
    for name in [n for n, *_ in ICU + WARD]:
        x = d.filter(pl.col("decision") == name)
        for which, part in [("first", x.filter(pl.col("previous").is_null())),
                            ("later", x.filter(pl.col("previous").is_not_null()))]:
            train, test = part.filter(pl.col("train")), part.filter(~pl.col("train"))
            if train.height < MIN or test.height < MIN:
                continue
            t = forecast(train, test)
            lab_known = t["value"].is_not_null().mean()
            prev = f" previous {p(typical(t, 'previous'))}({p(within(t, 'previous'))})" if which == "later" else ""
            say(f"{name:<27} {which:<5} n {t.height:7}  lab known {lab_known:4.0%}  model {p(typical(t, 'forecast'))}"
                f"({p(within(t, 'forecast'))})  plain {p(typical(t, 'plain'))}  per kg {p(typical(t, 'per kg'))}{prev}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
