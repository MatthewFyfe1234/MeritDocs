"""Explores what MIMIC-IV can forecast beyond time: drugs and fluids given in the ICU, doses ordered on the wards,
and outcomes, each screened as the evaluation scores forecasts.

A target is forecast from what is known when the case starts (its case type, age, sex, weight, admission type and
first care unit), as the median of the training cases most like it: those sharing every one of these, else the
coarsest set of them with at least MIN cases. Its typical error, the median of |actual - forecast| / forecast, is set
against two baselines: the median of its case type alone, and the plain median of all cases. A quantity used over a
stay is also forecast given the stay's duration, as its rate per hour times the hours, as a dependent metric would be.
Whether a drug is used at all is scored by the Brier score against the base rate. Cases are split by patient, half to
train, half to test.

The case type is the billing group (HCFA DRG) without its severity ("W MCC", "W CC"), which is coded at discharge
from complications; the group itself stands in for the specification a case starts with.

Usage:
    py -m simulation.mimic_iv.explore      writes data/mimic-iv/prospectingclaude/explore.txt
"""

import sys

import polars as pl

from simulation import results
from simulation.mimic_iv.source import CACHE, SEVERITY, SOURCE, read

OUT = results("mimic-iv") / "explore.txt"
MIN = 20                                         # training cases a stratum needs to forecast from

# ICU drugs and fluids, by their labels in d_items, each with the unit its amounts are summed in
ICU_ITEMS = {
    "norepinephrine": ("Norepinephrine", "mg"), "phenylephrine": ("Phenylephrine", "mg"),
    "vasopressin": ("Vasopressin", "units"), "propofol": ("Propofol", "mg"), "fentanyl": ("Fentanyl", "mg"),
    "midazolam": ("Midazolam (Versed)", "mg"), "dexmedetomidine": ("Dexmedetomidine (Precedex)", "mg"),
    "insulin": ("Insulin - Regular", "units"), "heparin": ("Heparin Sodium", "units"),
    "vancomycin": ("Vancomycin", "dose"), "furosemide": ("Furosemide (Lasix)", "mg"),
    "potassium chloride": ("Potassium Chloride", "mEq"), "magnesium sulfate": ("Magnesium Sulfate", "grams"),
    "red cells": ("Packed Red Blood Cells", "mL"), "albumin 5%": ("Albumin 5%", "mL"),
    "saline": ("NaCl 0.9%", "mL"), "lactated ringers": ("LR", "mL"),
}
# Ward drugs, by the name ordered in prescriptions: the median dose a day ordered, per admission
WARD_DRUGS = {"warfarin": "Warfarin", "insulin glargine": "Glargine", "furosemide (ward)": "Furosemide",
              "metoprolol": "Metoprolol Tartrate", "enoxaparin": "Enoxaparin Sodium"}


# Labs read at the start of a case, by their labels in d_labitems (blood): each admission's first value
LABS = {"creatinine": "Creatinine", "haemoglobin": "Hemoglobin", "inr": "INR(PT)", "glucose": "Glucose",
        "potassium": "Potassium", "lactate": "Lactate", "platelets": "Platelet Count"}


def first_labs():
    """Each admission's first value of each of LABS, streamed from labevents once and kept in CACHE."""
    path = CACHE / "first_labs.parquet"
    if path.is_file():
        return pl.read_parquet(path)
    import csv, gzip
    items = read("hosp/d_labitems", ["itemid", "label", "fluid"]).filter(pl.col("fluid") == "Blood")
    want = {str(i): name for name, label in LABS.items()
            for i in items.filter(pl.col("label") == label)["itemid"].to_list()}
    first = {}
    with gzip.open(SOURCE / "hosp/labevents.csv.gz", "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        h, item, t, v = (head.index(k) for k in ("hadm_id", "itemid", "charttime", "valuenum"))
        for row in r:
            name = want.get(row[item])
            if name and row[h] and row[v]:
                key = (row[h], name)
                if key not in first or row[t] < first[key][0]:
                    first[key] = (row[t], float(row[v]))
    long = pl.DataFrame([(int(k[0]), k[1], x[1]) for k, x in first.items()], schema=["hadm_id", "lab", "value"],
                        orient="row")
    long.write_parquet(CACHE / "first_labs_long.parquet")
    df = long.pivot(columns="lab", index="hadm_id", values="value")
    df.write_parquet(path)
    return df


def cases():
    """Each admission with what is known when it starts, its patient's half (train or test) and its outcomes."""
    adm = read("hosp/admissions", ["subject_id", "hadm_id", "admittime", "dischtime", "admission_type",
                                   "discharge_location", "hospital_expire_flag"])
    pat = read("hosp/patients", ["subject_id", "gender", "anchor_age", "anchor_year"])
    drg = (read("hosp/drgcodes", ["hadm_id", "drg_type", "description"]).filter(pl.col("drg_type") == "HCFA")
           .group_by("hadm_id").first()
           .with_columns(pl.col("description").str.replace(SEVERITY.pattern, "").alias("case type"))
           .select("hadm_id", "case type"))
    icu = (read("icu/icustays", ["hadm_id", "stay_id", "first_careunit", "intime", "outtime", "los"])
           .sort("intime").group_by("hadm_id").first())
    weight = (read("icu/inputevents", ["stay_id", "patientweight"]).group_by("stay_id")
              .agg(pl.col("patientweight").median().alias("weight")))
    c = (adm.join(pat, on="subject_id").join(drg, on="hadm_id").join(icu, on="hadm_id", how="left")
         .join(weight, on="stay_id", how="left")
         .with_columns(
             (pl.col("anchor_age") + pl.col("admittime").str.slice(0, 4).cast(pl.Int32) - pl.col("anchor_year"))
             .alias("age"),
             ((pl.col("dischtime").str.to_datetime() - pl.col("admittime").str.to_datetime())
              .dt.total_minutes() / 1440).alias("hospital days"),
             (pl.col("los") * 24).alias("icu hours"),
             (pl.col("subject_id") % 2 == 0).alias("train")))
    return c.with_columns((pl.col("age") // 10 * 10).alias("age band"),
                          (pl.col("weight") // 20 * 20).alias("weight band"))


# The strata a forecast is drawn from, finest first
KEYS = [["case type", "admission_type", "first_careunit", "gender", "age band", "weight band"],
        ["case type", "gender", "age band", "weight band"], ["case type", "age band"], ["case type"]]


def forecast(df, target):
    """Each test case's forecast of target, the median of its finest stratum with MIN training cases."""
    train, test = df.filter(pl.col("train")), df.filter(~pl.col("train"))
    test = test.with_columns(pl.lit(None, pl.Float64).alias("forecast"))
    for keys in reversed(KEYS):                  # coarsest first, each finer one overwriting where it can
        med = (train.group_by(keys).agg(pl.col(target).median().alias("m"), pl.len().alias("n"))
               .filter(pl.col("n") >= MIN).drop("n"))
        test = (test.join(med, on=keys, how="left")
                .with_columns(pl.coalesce("m", "forecast").alias("forecast")).drop("m"))
    by_type = train.group_by("case type").agg(pl.col(target).median().alias("type median"))
    return test.join(by_type, on="case type", how="left").with_columns(
        pl.lit(train[target].median()).alias("plain"))


def typical(test, actual, f):
    ok = test.filter(pl.col(f) > 0)
    return ((ok[actual] - ok[f]).abs() / ok[f]).median(), ok.height


def score(df, target, given=None):
    """The typical errors of the model, the case type's median and the plain median, for target; with given, a
       duration, also forecast as a rate per hour of it, times its actual hours."""
    df = df.filter(pl.col(target).is_not_null() & (pl.col(target) > 0))
    if df.filter(pl.col("train")).height < MIN:
        return None
    t = forecast(df, target)
    out = {"n": t.height, "model": typical(t, target, "forecast")[0], "type": typical(t, target, "type median")[0],
           "plain": typical(t, target, "plain")[0]}
    if given:
        rate = df.filter(pl.col(given) > 0).with_columns((pl.col(target) / pl.col(given)).alias("rate"))
        r = forecast(rate, "rate").with_columns((pl.col("forecast") * pl.col(given)).alias("given"),
                                                (pl.col("type median") * pl.col(given)).alias("type given"))
        out["given"] = typical(r, target, "given")[0]
        out["type given"] = typical(r, target, "type given")[0]
    return out


def brier(df, flag):
    """Whether flag holds, forecast as the share of its stratum, against the share overall: the Brier scores."""
    t = forecast(df.with_columns(pl.col(flag).cast(pl.Float64)), flag)
    model = ((t["forecast"] - t[flag]) ** 2).mean()
    base = ((t["plain"] - t[flag]) ** 2).mean()
    return {"n": t.height, "rate": t[flag].mean(), "brier": model, "base": base,
            "skill": 1 - model / base if base else 0.0}


def icu_totals(c):
    """Each ICU stay's total of each drug or fluid, in its unit, on the admission's first stay."""
    items = read("icu/d_items", ["itemid", "label"])
    events = read("icu/inputevents", ["stay_id", "itemid", "amount", "amountuom", "statusdescription"])
    for name, (label, unit) in ICU_ITEMS.items():
        ids = items.filter(pl.col("label") == label)["itemid"].to_list()
        total = (events.filter(pl.col("itemid").is_in(ids) & (pl.col("amountuom") == unit)
                               & (pl.col("statusdescription") != "Rewritten"))
                 .group_by("stay_id").agg(pl.col("amount").sum().alias(name)))
        c = c.join(total, on="stay_id", how="left")
    return c


# A stay's own steps and tools, from the ICU's procedure events: scans and cultures counted (steps the case grows),
# devices by whether used and for how long (the tools its steps draw on)
SCANS = {"CT scans": ["CT scan"], "X-rays": ["Chest X-Ray", "Portable Chest X-Ray", "X-ray", "Abdominal X-Ray"],
         "MRI scans": ["Magnetic Resonance Imaging"], "echos": ["Transthoracic Echo"], "ultrasounds": ["Ultrasound"],
         "cultures": ["Blood Cultured", "Urine Culture", "Sputum Culture", "Stool Culture", "Pan Culture"]}
DEVICES = {"arterial line": ["Arterial Line"], "central line": ["Multi Lumen", "PICC Line", "Cordis/Introducer"],
           "urinary catheter": ["Foley Catheter"], "ventilator": ["Invasive Ventilation"],
           "dialysis machine": ["Dialysis - CRRT"]}


def stay_steps(c):
    """Each ICU stay's count of each kind of scan and culture, and minutes of each device used."""
    items = read("icu/d_items", ["itemid", "label"])
    pe = read("icu/procedureevents", ["stay_id", "itemid", "value", "valueuom"])
    for name, labels in SCANS.items():
        ids = items.filter(pl.col("label").is_in(labels))["itemid"].to_list()
        c = c.join(pe.filter(pl.col("itemid").is_in(ids)).group_by("stay_id").agg(pl.len().cast(pl.Float64).alias(name)),
                   on="stay_id", how="left")
    for name, labels in DEVICES.items():
        ids = items.filter(pl.col("label").is_in(labels))["itemid"].to_list()
        mins = (pe.filter(pl.col("itemid").is_in(ids) & (pl.col("valueuom") == "min"))
                .group_by("stay_id").agg(pl.col("value").sum().alias(f"{name} hours") / 60))
        c = c.join(mins, on="stay_id", how="left")
    return c


def microbiology(c):
    """Each admission's blood cultures: whether any grew an organism, and, where Staphylococcus aureus grew,
       whether it resisted oxacillin (MRSA)."""
    m = read("hosp/microbiologyevents", ["hadm_id", "spec_type_desc", "org_name", "ab_name", "interpretation"])
    blood = m.filter((pl.col("spec_type_desc") == "BLOOD CULTURE") & pl.col("hadm_id").is_not_null())
    grew = blood.group_by("hadm_id").agg(pl.col("org_name").is_not_null().any().alias("blood culture grew"))
    staph = (blood.filter(pl.col("org_name") == "STAPH AUREUS COAG +").filter(pl.col("ab_name") == "OXACILLIN")
             .group_by("hadm_id").agg((pl.col("interpretation") == "R").any().alias("MRSA")))
    return c.join(grew, on="hadm_id", how="left").join(staph, on="hadm_id", how="left")


def ward_doses(c):
    """Each admission's median dose ordered of each ward drug, in its most common unit."""
    rx = read("hosp/prescriptions", ["hadm_id", "drug", "dose_val_rx", "dose_unit_rx"])
    for name, drug in WARD_DRUGS.items():
        d = rx.filter(pl.col("drug") == drug).with_columns(pl.col("dose_val_rx").cast(pl.Float64, strict=False))
        if d.height == 0:
            continue
        unit = d.group_by("dose_unit_rx").len().sort("len", descending=True)["dose_unit_rx"][0]
        d = (d.filter(pl.col("dose_unit_rx") == unit).group_by("hadm_id")
             .agg(pl.col("dose_val_rx").median().alias(name)))
        c = c.join(d, on="hadm_id", how="left")
    return c


# Drugs paired with the lab they are dosed by, in a case type ("" for all): (target, lab, band width, case type)
TARGETED = [("red cells", "haemoglobin", 1, "CORONARY BYPASS"), ("red cells", "haemoglobin", 1, "G.I. HEMORRHAGE"),
            ("vancomycin", "creatinine", 0.5, "SEPTICEMIA"), ("norepinephrine", "lactate", 1, "SEPTICEMIA"),
            ("insulin", "glucose", 50, ""), ("potassium chloride", "potassium", 0.3, ""),
            ("warfarin", "inr", 0.5, ""), ("furosemide", "creatinine", 0.5, "HEART FAILURE"),
            ("heparin", "platelets", 50, "")]


def targeted(c, say):
    """Each drug forecast from its case type, age, sex and weight, and then with its lab too: is the lab worth it?"""
    global KEYS
    base = KEYS
    labs = first_labs()
    c = c.join(labs, on="hadm_id", how="left")
    say("\n== drugs given the lab they are dosed by (typical error; n)")
    say("  target              lab            case type                  without lab  with lab  plain")
    for target, lab, width, kind in TARGETED:
        if target not in c.columns or lab not in c.columns:
            continue
        g = c.filter(pl.col("case type").str.starts_with(kind)) if kind else c
        g = g.filter(pl.col(lab).is_not_null()).with_columns((pl.col(lab) // width * width).alias("lab band"))
        KEYS = [["case type", "gender", "age band", "weight band"], ["case type", "age band"], ["case type"]]
        without = score(g, target)
        KEYS = [["case type", "lab band", "gender", "age band", "weight band"], ["case type", "lab band", "age band"],
                ["case type", "lab band"], ["case type"]]
        with_lab = score(g, target)
        KEYS = base
        if without and with_lab:
            say(f"  {target:<19} {lab:<14} {kind or 'all':<26} {without['model']:6.0%}     {with_lab['model']:6.0%}"
                f"  {with_lab['plain']:5.0%}  (n {with_lab['n']})")


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    c = cases()
    say(f"{c.height} admissions with a case type; {c.filter(pl.col('stay_id').is_not_null()).height} with an ICU stay")
    c = microbiology(stay_steps(ward_doses(icu_totals(c))))
    c = c.with_columns(
        pl.col("discharge_location").is_in(["HOME", "HOME HEALTH CARE"]).alias("home"),
        (pl.col("hospital_expire_flag") == 1).alias("died"))

    groups = {"all": c}
    for t in ["CORONARY BYPASS", "SEPTICEMIA OR SEVERE SEPSIS", "HEART FAILURE & SHOCK", "RENAL FAILURE",
              "INTRACRANIAL HEMORRHAGE OR CEREBRAL INFARCTION", "G.I. HEMORRHAGE",
              "MAJOR JOINT REPLACEMENT OR REATTACHMENT OF LOWER EXTREMITY", "SIMPLE PNEUMONIA & PLEURISY"]:
        groups[t.lower()] = c.filter(pl.col("case type").str.starts_with(t))
    for name, g in groups.items():
        icu = g.filter(pl.col("stay_id").is_not_null())
        say(f"\n== {name}: {g.height} admissions, {icu.height} with ICU")
        say("  target                       n   model  type  plain | given hours: model  type")
        for target, given, frame in ([("hospital days", None, g), ("icu hours", None, icu)]
                                     + [(n, "icu hours", icu) for n in ICU_ITEMS]
                                     + [(n, None, g) for n in WARD_DRUGS]
                                     + [(n, "icu hours", icu) for n in SCANS]
                                     + [(f"{n} hours", "icu hours", icu) for n in DEVICES]):
            if target not in frame.columns:
                continue
            s = score(frame, target, given)
            if not s or s["n"] < 30:
                continue
            p = lambda x, w: f"{x:{w}.0%}" if x is not None else " " * (w - 1) + "-"
            g_ = f" | {p(s['given'], 5)} {p(s['type given'], 5)}" if given else ""
            say(f"  {target:<26}{s['n']:6} {p(s['model'], 6)} {p(s['type'], 5)} {p(s['plain'], 6)}{g_}")
        cultured = g.filter(pl.col("blood culture grew").is_not_null())
        staph = g.filter(pl.col("MRSA").is_not_null())
        for flag, frame in [("home", g), ("died", g), ("blood culture grew", cultured), ("MRSA", staph)]:
            if frame.filter(pl.col("train")).height < 50 or frame.filter(~pl.col("train")).height < 50:
                continue
            b = brier(frame, flag)
            say(f"  P({flag}) {b['rate']:.2f}: Brier {b['brier']:.3f} against {b['base']:.3f}, skill {b['skill']:.2f}")
        if icu.height >= 200:
            for title, names in [("drugs used at all", list(ICU_ITEMS)), ("scans and cultures at all", list(SCANS)),
                                 ("devices used at all", [f"{n} hours" for n in DEVICES])]:
                uses = []
                for n in names:
                    if n in icu.columns:
                        b = brier(icu.with_columns(pl.col(n).is_not_null().alias(f"uses {n}")), f"uses {n}")
                        uses.append(f"{n} {b['rate']:.2f}/{b['skill']:.2f}")
                say(f"  {title} (share/skill): " + ", ".join(uses))
    if "targeted" in sys.argv[1:] or (CACHE / "first_labs.parquet").is_file():
        targeted(c, say)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
