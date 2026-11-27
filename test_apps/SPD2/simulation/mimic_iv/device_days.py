"""Tool exposure and decay, at the level of the individual unit: each line, catheter and tube placed in a patient in
the ICU is one unit, its exposure the days it stays in, its failure an infection while it is in.

Each device (procedureevents, by type) runs from its insertion to its removal. A failure is a positive culture of the
kind the device risks, taken from 48 hours after insertion to its removal: blood for lines, urine for the urinary
catheter, a proxy for a device infection (a positive culture may have another source). For each type: devices,
device-days, failures per 1,000 device-days, and that rate by day in place, whether it rises as the unit stays in.

A positive blood culture is charged to every line in place when it was taken, the source not knowing which line it
came from: with several lines in, one culture counts as several failures, so the lines' rates are upper bounds,
highest where lines are kept together (the longest stays, the latest days in place).

   py -m simulation.mimic_iv.device_days    writes data/mimic-iv/prospectingclaude/device-days.txt"""

from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.source import read

OUT = results("mimic-iv") / "device-days.txt"
DEVICES = {"Multi Lumen": "blood", "PICC Line": "blood", "Arterial Line": "blood", "Dialysis Catheter": "blood",
           "PA Catheter": "blood", "Cordis/Introducer": "blood", "Foley Catheter": "urine"}
SPECIMENS = {"blood": "BLOOD CULTURE", "urine": "URINE"}
DAYS = [(2, 4), (4, 8), (8, 15), (15, 1000)]


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    items = read("icu/d_items", ["itemid", "label"])
    pe = read("icu/procedureevents", ["stay_id", "itemid", "starttime", "endtime"])
    stays = read("icu/icustays", ["hadm_id", "stay_id", "first_careunit", "intime", "outtime", "los"])
    micro = read("hosp/microbiologyevents", ["hadm_id", "spec_type_desc", "org_name", "ab_name", "interpretation"])
    times = read("hosp/microbiologyevents", ["hadm_id", "spec_type_desc", "org_name", "charttime"])
    pos = (times.filter(pl.col("org_name").is_not_null() & pl.col("hadm_id").is_not_null()
                        & ~pl.col("org_name").str.contains("(?i)cancelled|no growth"))
           .select(pl.col("hadm_id").cast(pl.Int64), "spec_type_desc", pl.col("charttime").str.to_datetime().alias("t"))
           .unique())
    say("Devices, device-days, positive cultures of their kind from 48 hours in, per 1,000 device-days; by day in place")
    units = {}
    for label, kind in DEVICES.items():
        ids = items.filter(pl.col("label") == label)["itemid"].to_list()
        d = (pe.filter(pl.col("itemid").is_in(ids)).join(stays.select("stay_id", "hadm_id"), on="stay_id")
             .select(pl.col("hadm_id").cast(pl.Int64), pl.col("starttime").str.to_datetime().alias("in"),
                     pl.col("endtime").str.to_datetime().alias("out"))
             .with_columns(((pl.col("out") - pl.col("in")).dt.total_minutes() / 1440).alias("days"))
             .filter(pl.col("days") > 0).with_row_index("unit"))
        c = pos.filter(pl.col("spec_type_desc") == SPECIMENS[kind])
        j = d.join(c, on="hadm_id", how="left").filter(
            (pl.col("t") >= pl.col("in") + timedelta(hours=48)) & (pl.col("t") <= pl.col("out")))
        first = j.group_by("unit").agg(((pl.col("t").min() - pl.col("in").first()).dt.total_minutes() / 1440)
                                       .alias("day failed"))
        d = d.join(first, on="unit", how="left")
        total_days = d["days"].sum()
        failures = d["day failed"].is_not_null().sum()
        cells = []
        for lo, hi in DAYS:
            at_risk = d.filter(pl.col("days") > lo)
            exposure = (at_risk["days"].clip(None, hi) - lo).sum()
            failed = d.filter((pl.col("day failed") >= lo) & (pl.col("day failed") < hi)).height
            cells.append(f"days {lo}-{hi if hi < 1000 else '+'}: {1000 * failed / exposure:5.1f}" if exposure else "")
        say(f"  {label:<18} {d.height:6} units, {total_days:9.0f} device-days, {failures:5} failures, "
            f"{1000 * failures / total_days:5.1f} per 1,000 | " + " | ".join(cells))
        units[label] = d
    forecast_by_tool(units, say)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def forecast_by_tool(units, say):
    """Each unit's chance of failing on each day it is in, from day 2, forecast three ways from half the admissions
       and scored on the other half by the Brier score: pooled (one rate), by type, and by type and age (the day in
       place, in the bins of DAYS)."""
    rows = []                                            # (train, type, age bin, failed that day)
    for label, d in units.items():
        for h, days, failed in d.select("hadm_id", "days", "day failed").iter_rows():
            last = min(days, failed) if failed is not None else days
            for day in range(2, int(last) + 1):
                age = next(f"{lo}-{hi}" for lo, hi in DAYS if lo <= day < hi)
                rows.append((h % 2 == 0, label, age, failed is not None and int(failed) == day))
    train = [r for r in rows if r[0]]
    test = [r for r in rows if not r[0]]
    rate = lambda rs: sum(r[3] for r in rs) / len(rs)
    pooled = rate(train)
    by_type, by_age = {}, {}
    for r in train:
        by_type.setdefault(r[1], []).append(r)
        by_age.setdefault((r[1], r[2]), []).append(r)
    type_rate = {k: rate(v) for k, v in by_type.items()}
    age_rate = {k: rate(v) if len(v) >= 500 else type_rate[k[0]] for k, v in by_age.items()}
    brier = lambda p: sum((p(r) - r[3]) ** 2 for r in test) / len(test)
    b0 = brier(lambda r: pooled)
    b1 = brier(lambda r: type_rate.get(r[1], pooled))
    b2 = brier(lambda r: age_rate.get((r[1], r[2]), type_rate.get(r[1], pooled)))
    say(f"\nA unit's chance of failing tomorrow, {len(test)} unit-days tested (half the admissions):")
    say(f"  Brier: pooled {b0:.6f}; by type {b1:.6f} (skill {1 - b1 / b0:+.3f}); by type and age {b2:.6f} "
        f"(skill {1 - b2 / b0:+.3f})")
    pa = [r for r in test if r[1] == "PA Catheter"]
    if pa:
        bp = lambda p: sum((p(r) - r[3]) ** 2 for r in pa) / len(pa)
        t1, t2 = bp(lambda r: type_rate[r[1]]), bp(lambda r: age_rate.get((r[1], r[2]), type_rate[r[1]]))
        say(f"  PA catheters alone ({len(pa)} unit-days): by type {t1:.6f}, by type and age {t2:.6f} "
            f"(skill over type {1 - t2 / t1:+.3f})")


if __name__ == "__main__":
    main()
