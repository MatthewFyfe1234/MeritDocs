"""Reading MIMIC-IV's tables as published (data/mimic-iv/source/), each read once and kept in CACHE, for the MIMIC
tests: the screens on the source and the tests through the model alike.

   read(name, columns)     a table's columns, kept as parquet
   stream(...)             the rows of a large gzipped table that a test keeps, streamed once
   timed_labs()            every value of LABS with its time (labevents)
   more_labs(), vitals()   further labs (MORE_LABS) and the ICU's charted vitals (VITALS)
   patients()              each admission's case type, age and sex
   orders(label, unit)     an ICU material's orders: first start, weight, amount
   tool_entries(), more_tool_entries(), episodes(label)
                           the tools charted in the ICU, and a procedure's episodes"""

import csv
import gzip
import re

import polars as pl

from business import DATA

SOURCE = DATA / "mimic-source"                   # the full MIMIC-IV, as published (moved 2026-12-05)
CACHE = SOURCE / "cache"
SEVERITY = re.compile(r"\s+W(/O)?\s+(MCC|CC|CC/MCC|MV.*|O\.R\..*|CARD CATH.*|COMPLICATING.*)$")

# Labs, by their labels in d_labitems (blood), read with their times
LABS = {"creatinine": "Creatinine", "haemoglobin": "Hemoglobin", "inr": "INR(PT)", "glucose": "Glucose",
        "potassium": "Potassium", "lactate": "Lactate", "platelets": "Platelet Count", "ptt": "PTT"}
VITALS = {220052: "MAP (arterial)", 220181: "MAP (cuff)", 220045: "heart rate", 220277: "SpO2",
          228096: "sedation (RASS)", 220210: "respiratory rate", 223761: "temperature", 223835: "FiO2",
          220339: "PEEP"}
MORE_LABS = {"sodium": [50983, 52623], "bicarbonate": [50882], "urea": [51006, 52647], "white cells": [51301, 51755],
             "magnesium": [50960], "phosphate": [50970], "calcium": [50893], "pH": [50820], "pO2": [50821],
             "pCO2": [50818], "troponin": [51003], "bilirubin": [50885, 53089], "vancomycin level": [51009],
             "fibrinogen": [51214]}
# The tools charted in the ICU (chartevents), and further devices whose type or make is charted
ITEMS = {"223848": "ventilator type", "223849": "ventilator mode", "229314": "ventilator mode",
         "226732": "o2 device", "227290": "crrt mode"}
MORE_ITEMS = {"230177": "crrt filter type", "225956": "crrt filter change reason", "229680": "impella type",
              "229821": "vad device", "224336": "cvl catheter type", "227124": "dialysis catheter type",
              "229536": "dialysis catheter type", "223955": "pacemaker type", "229540": "sheath type",
              "228419": "compression device", "225514": "bronchoscopy type", "229535": "line type"}


def read(name, columns):
    """A table's columns, read once and kept as parquet in CACHE."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{name.replace('/', '_')}-{'-'.join(columns)}.parquet"
    if not path.is_file():
        pl.read_csv(SOURCE / f"{name}.csv.gz", columns=columns, infer_schema_length=10000).write_parquet(path)
    return pl.read_parquet(path)


def stream(name, path, keep, key, columns, convert):
    """Rows of a large gzipped table kept where keep(row), in parquet parts under CACHE/name/, read once."""
    parts = CACHE / name
    if (parts / "done").is_file():
        return pl.read_parquet(parts / "*.parquet")
    parts.mkdir(parents=True, exist_ok=True)
    rows, n = [], 0
    with gzip.open(path, "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        at = [head.index(c) for c in columns]
        k = head.index(key)
        for row in r:
            if row[k] in keep:
                out = convert([row[i] for i in at])
                if out:
                    rows.append(out)
                    if len(rows) >= 2_000_000:
                        pl.DataFrame(rows, orient="row", schema=["hadm_id", "name", "time", "value"]).write_parquet(
                            parts / f"{n:04}.parquet")
                        rows, n = [], n + 1
    pl.DataFrame(rows, orient="row", schema=["hadm_id", "name", "time", "value"]).write_parquet(parts / f"{n:04}.parquet")
    (parts / "done").write_text("")
    return pl.read_parquet(parts / "*.parquet")


def timed_labs():
    """Every value of LABS, with its time, streamed from labevents once and kept in CACHE."""
    path = CACHE / "labs_timed.parquet"
    if path.is_file():
        return pl.read_parquet(path)
    items = read("hosp/d_labitems", ["itemid", "label", "fluid"]).filter(pl.col("fluid") == "Blood")
    want = {str(i): name for name, label in LABS.items()
            for i in items.filter(pl.col("label") == label)["itemid"].to_list()}
    parts, rows = [], []
    flush = lambda: (parts.append(pl.DataFrame(rows, schema=["hadm_id", "lab", "time", "value"], orient="row")),
                     rows.clear())
    with gzip.open(SOURCE / "hosp/labevents.csv.gz", "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        h, item, t, v = (head.index(k) for k in ("hadm_id", "itemid", "charttime", "valuenum"))
        for row in r:
            name = want.get(row[item])
            if name and row[h] and row[v]:
                rows.append((int(row[h]), name, row[t], float(row[v])))
                if len(rows) >= 2_000_000:
                    flush()
    flush()
    df = pl.concat(parts).with_columns(pl.col("time").str.to_datetime())
    df.write_parquet(path)
    return df


def vitals():
    names = {str(i): n for i, n in VITALS.items()}
    def convert(v):
        h, i, t, x = v
        return (int(h), names[i], t, float(x)) if h and x else None
    return stream("vitals", SOURCE / "icu/chartevents.csv.gz", set(names), "itemid",
                  ["hadm_id", "itemid", "charttime", "valuenum"], convert)


def more_labs():
    names = {str(i): n for n, ids in MORE_LABS.items() for i in ids}
    def convert(v):
        h, i, t, x = v
        return (int(h), names[i], t, float(x)) if h and x else None
    return stream("labs_more", SOURCE / "hosp/labevents.csv.gz", set(names), "itemid",
                  ["hadm_id", "itemid", "charttime", "valuenum"], convert)


def patients():
    """Each admission's case type, age and sex."""
    adm = read("hosp/admissions", ["subject_id", "hadm_id", "admittime", "dischtime", "admission_type",
                                   "discharge_location", "hospital_expire_flag"])
    pat = read("hosp/patients", ["subject_id", "gender", "anchor_age", "anchor_year"])
    drg = (read("hosp/drgcodes", ["hadm_id", "drg_type", "description"]).filter(pl.col("drg_type") == "HCFA")
           .group_by("hadm_id").first()
           .with_columns(pl.col("description").str.replace(SEVERITY.pattern, "").alias("case type"))
           .select("hadm_id", "case type"))
    return (adm.join(pat, on="subject_id").join(drg, on="hadm_id", how="left")
            .with_columns((pl.col("anchor_age") + pl.col("admittime").str.slice(0, 4).cast(pl.Int32)
                           - pl.col("anchor_year")).alias("age"))
            .select("subject_id", "hadm_id", "case type", "gender", "age"))


def orders(label, unit):
    """An ICU material's orders: each order's first start, the patient's weight, and its amount in unit."""
    items = read("icu/d_items", ["itemid", "label"])
    ev = read("icu/inputevents", ["stay_id", "hadm_id", "caregiver_id", "itemid", "starttime", "rate", "rateuom",
                                  "patientweight", "orderid"])
    amounts = read("icu/inputevents", ["orderid", "amount", "amountuom", "statusdescription"])
    ids = items.filter(pl.col("label") == label)["itemid"].to_list()
    first = (ev.filter(pl.col("itemid").is_in(ids)).sort("starttime").group_by("orderid").first()
             .select("orderid", "hadm_id", pl.col("starttime").str.to_datetime().alias("time"),
                     pl.col("patientweight").alias("weight")))
    total = (amounts.filter((pl.col("amountuom") == unit) & (pl.col("statusdescription") != "Rewritten"))
             .group_by("orderid").agg(pl.col("amount").sum()))
    return first.join(total, on="orderid").filter(pl.col("amount") > 0).with_columns(pl.col("hadm_id").cast(pl.Int64))


def tool_entries():
    def convert(v):
        h, i, t, x = v
        return (int(h), ITEMS[i], t, x) if h and x else None
    return stream("tools", SOURCE / "icu/chartevents.csv.gz", set(ITEMS), "itemid",
                  ["hadm_id", "itemid", "charttime", "value"], convert)


def more_tool_entries():
    def convert(v):
        h, i, t, x = v
        return (int(h), MORE_ITEMS[i], t, x) if h and x else None
    return stream("tools_more", SOURCE / "icu/chartevents.csv.gz", set(MORE_ITEMS), "itemid",
                  ["hadm_id", "itemid", "charttime", "value"], convert)


def episodes(label):
    """Each episode of a procedure, by its ICU stay: (hadm_id, stay_id, start, end, hours, unit)."""
    items = read("icu/d_items", ["itemid", "label"])
    ids = items.filter(pl.col("label") == label)["itemid"].to_list()
    pe = read("icu/procedureevents", ["stay_id", "itemid", "starttime", "endtime"])
    stays = read("icu/icustays", ["hadm_id", "stay_id", "first_careunit", "intime", "outtime", "los"])
    return (pe.filter(pl.col("itemid").is_in(ids))
            .with_columns(pl.col("starttime").str.to_datetime().alias("start"),
                          pl.col("endtime").str.to_datetime().alias("end"))
            .with_columns(((pl.col("end") - pl.col("start")).dt.total_minutes() / 60).alias("hours"))
            .filter(pl.col("hours") > 0)
            .join(stays.select("stay_id", "hadm_id", pl.col("first_careunit").alias("unit")), on="stay_id")
            .select("hadm_id", "stay_id", "start", "end", "hours", "unit")
            .with_columns(pl.col("hadm_id").cast(pl.Int64)))
