"""Looks for the endpoints of the ICU's materials and tools: for each drug or fluid started, and each device put to
use, which measured values (labs and vitals) are recorded around it, and how far each moves.

For each start, an endpoint's value before is its last within BEFORE of the start, and after is its first in the
window AFTER following it. Coverage is the share of starts with both; response is the median change, after minus
before, in units of the endpoint's drift: the median absolute change between consecutive readings of it across the
ICU. A response near zero says the endpoint does not follow the start, beyond its usual wandering; an association
only, as a start is itself a response to the patient's state.

Usage:
    py -m simulation.mimic_iv.endpoints stream    stream the vitals and further labs into the cache (long)
    py -m simulation.mimic_iv.endpoints           writes data/mimic-iv/prospectingclaude/endpoints.txt
"""

import sys
from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.source import more_labs, read, timed_labs, vitals

OUT = results("mimic-iv") / "endpoints.txt"
TOP = 40                                         # the most often started materials scanned
WINDOWS = {"vital": (timedelta(hours=2), (timedelta(minutes=30), timedelta(hours=3))),
           "lab": (timedelta(hours=24), (timedelta(hours=1), timedelta(hours=24)))}


def endpoints():
    """Every endpoint reading: (hadm_id, endpoint, kind, time, value)."""
    labs = pl.concat([timed_labs().rename({"lab": "name"}).with_columns(pl.col("time").cast(pl.Datetime("us"))),
                      more_labs().with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us")))],
                     how="diagonal").with_columns(pl.lit("lab").alias("kind"))
    v = vitals().with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us")), pl.lit("vital").alias("kind"))
    return pl.concat([labs.select("hadm_id", "name", "kind", "time", "value"),
                      v.select("hadm_id", "name", "kind", "time", "value")]).sort("time")


def starts():
    """Each material's order started and each device's use begun: (hadm_id, what, time)."""
    items = read("icu/d_items", ["itemid", "label"])
    ev = read("icu/inputevents", ["stay_id", "hadm_id", "itemid", "starttime", "rate", "rateuom", "amount",
                                  "amountuom", "patientweight", "orderid"])
    first = ev.sort("starttime").group_by("orderid").first().join(items, on="itemid")
    top = first.group_by("label").len().sort("len", descending=True).head(TOP)["label"].to_list()
    m = first.filter(pl.col("label").is_in(top)).select("hadm_id", pl.col("label").alias("what"),
                                                        pl.col("starttime").alias("time"))
    pe = read("icu/procedureevents", ["stay_id", "itemid", "value", "valueuom"])
    stays = read("icu/icustays", ["hadm_id", "stay_id", "first_careunit", "intime", "outtime", "los"])
    pe_t = read("icu/procedureevents", ["stay_id", "itemid", "starttime"]).join(items, on="itemid")
    tools = ["Invasive Ventilation", "Non-invasive Ventilation", "Dialysis - CRRT", "Hemodialysis", "Arterial Line",
             "Multi Lumen", "PA Catheter", "Intubation", "Extubation", "Bronchoscopy"]
    t = (pe_t.filter(pl.col("label").is_in(tools)).join(stays.select("stay_id", "hadm_id"), on="stay_id")
         .select("hadm_id", pl.col("label").alias("what"), pl.col("starttime").alias("time")))
    return pl.concat([m.with_columns(pl.lit("material").alias("type")), t.with_columns(pl.lit("tool").alias("type"))]
                     ).with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us")),
                                    pl.col("hadm_id").cast(pl.Int64)).drop_nulls().sort("time")


def drift(e):
    """Each endpoint's median absolute change between consecutive readings in an admission."""
    return (e.sort("time").with_columns((pl.col("value") - pl.col("value").shift(1).over(["hadm_id", "name"]))
                                        .abs().alias("d"))
            .group_by("name").agg(pl.col("d").median().alias("drift")))


def main():
    if sys.argv[1:] == ["stream"]:
        print(vitals().height, "vital readings;", more_labs().height, "further lab readings")
        return
    e, s = endpoints(), starts()
    scale = drift(e)
    lines = []
    say = lambda x="": (print(x, flush=True), lines.append(x))
    say("Each material or tool started: per endpoint, coverage (share of starts with a reading before and after) and")
    say("response (median change, less the median change around all starts, in units of the endpoint's drift). Shown")
    say("where coverage is 20% or more and the response is 0.5 drifts or more either way.")
    rows = []
    for name in e["name"].unique().to_list():
        x = e.filter(pl.col("name") == name)
        kind = x["kind"][0]
        before_w, (after_lo, after_hi) = WINDOWS[kind]
        b = s.join_asof(x.select("hadm_id", pl.col("time").alias("bt"), pl.col("value").alias("before")),
                        left_on="time", right_on="bt", by="hadm_id", strategy="backward", tolerance=before_w)
        a = (b.with_columns((pl.col("time") + after_lo).alias("from"))
             .sort("from").join_asof(x.select("hadm_id", pl.col("time").alias("at"), pl.col("value").alias("after")),
                                     left_on="from", right_on="at", by="hadm_id", strategy="forward",
                                     tolerance=after_hi - after_lo))
        d = scale.filter(pl.col("name") == name)["drift"][0] or 1.0
        background = (a["after"] - a["before"]).median() or 0.0       # the change around any start
        a = a.with_columns(pl.col("after") - background)
        g = (a.group_by(["type", "what"]).agg(
            pl.len().alias("starts"),
            (pl.col("before").is_not_null() & pl.col("after").is_not_null()).mean().alias("coverage"),
            ((pl.col("after") - pl.col("before")).median() / d).alias("response"))
             .with_columns(pl.lit(name).alias("endpoint")))
        rows.append(g)
    r = pl.concat(rows).filter((pl.col("coverage") >= 0.2) & (pl.col("response").abs() >= 0.5))
    for (typ, what), g in sorted(r.group_by(["type", "what"]), key=lambda kv: (kv[0][0], kv[0][1])):
        g = g.sort(pl.col("response").abs(), descending=True)
        say(f"\n{typ} {what} ({g['starts'][0]} starts)")
        for row in g.iter_rows(named=True):
            say(f"    {row['endpoint']:<18} coverage {row['coverage']:4.0%}  response {row['response']:+5.1f}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
