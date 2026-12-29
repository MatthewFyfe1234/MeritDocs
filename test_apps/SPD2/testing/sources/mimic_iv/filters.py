"""CRRT filters, read from MIMIC-IV's ICU charting, for mimic-iv-hospital's importer (its filter life at the dialysis
nurse's step). A filter starts at the start of a CRRT run, or where a filter change is charted (its reason, or the
procedure), and ends at the next or the run's end; its exposure is the hours since it started.

The first MIMIC-IV's tests of the filters' wear, delivery, clearance, life and telemetry were removed with that
dataset (2026-12-05); their results stay in its git history."""

from datetime import timedelta

import polars as pl

from testing.sources.mimic_iv.source import SOURCE, read, stream

ITEMS = {"225956": "change reason", "229247": "TMP", "229248": "pressure drop", "224150": "filter pressure",
         "224144": "blood flow", "226457": "ultrafiltrate", "224153": "replacement", "228005": "prefilter",
         "224154": "dialysate", "224191": "removal", "228004": "citrate", "224145": "heparin"}
MERGE = timedelta(minutes=30)                         # filter changes this close together, one change charted twice


def charted():
    def convert(v):
        h, i, t, x = v
        return (int(h), ITEMS[i], t, x) if h and x else None
    df = stream("crrt", SOURCE / "icu/chartevents.csv.gz", set(ITEMS), "itemid",
                ["hadm_id", "itemid", "charttime", "value"], convert)
    return df.with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us")),
                           pl.col("value").cast(pl.Float64, strict=False).alias("number"))


def filters(ch):
    """{hadm: [(start, end, reason at the end)]}"""
    pe = read("icu/procedureevents", ["stay_id", "itemid", "starttime", "endtime"])
    stays = read("icu/icustays", ["hadm_id", "stay_id"])
    runs = (pe.filter(pl.col("itemid") == 225802).join(stays, on="stay_id")
            .select(pl.col("hadm_id").cast(pl.Int64), pl.col("starttime").str.to_datetime().cast(pl.Datetime("us")),
                    pl.col("endtime").str.to_datetime().cast(pl.Datetime("us"))))
    changes = (pe.filter(pl.col("itemid") == 225436).join(stays, on="stay_id")
               .select(pl.col("hadm_id").cast(pl.Int64), pl.col("starttime").str.to_datetime().cast(pl.Datetime("us"))))
    reasons = ch.filter(pl.col("name") == "change reason").select("hadm_id", "time", "value")
    cut = {}
    for h, t in changes.iter_rows():
        cut.setdefault(h, []).append((t, ""))
    for h, t, v in reasons.iter_rows():
        cut.setdefault(h, []).append((t, v))
    out = {}
    for h, a, b in runs.iter_rows():
        found = sorted((t, v) for t, v in cut.get(h, []) if a < t < b)
        # one change charted twice (the procedure and its reason, minutes apart) merged: changes within MERGE of the
        # one before are the same, its reason kept, so no filter lasts a few minutes by double charting
        inside = []
        for t, v in found:
            if inside and t - inside[-1][0] <= MERGE:
                inside[-1] = (inside[-1][0], inside[-1][1] or v)
            else:
                inside.append((t, v))
        starts, ends = [a] + [t for t, _ in inside], [t for t, _ in inside] + [b]
        why = [v for _, v in inside] + ["run ended"]
        out.setdefault(h, []).extend(zip(starts, ends, why))
    return out
