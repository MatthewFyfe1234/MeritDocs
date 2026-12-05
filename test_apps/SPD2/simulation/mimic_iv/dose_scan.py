"""Doses far beyond the rest (2026-11-30): 29 heparin rates of 5,000 to 192,000 units an hour, where an infusion
runs at about 1,000, flattened the fit on the rate before (heparin-check.txt), and are now left out (decisions.py
CEILING). Here, with no forecast made, every other drug the decision tests read, before any ceiling: each ICU
infusion's starting rate per order and each ward order's dose, as decisions.py takes them; the count, the median, the
99th and 99.9th percentiles, the largest, and how many lie ten times the median or more. A drug with a long tail
there is a candidate for the same check by hand; nothing is cut here. Reads only.

   py -m simulation.mimic_iv.dose_scan      writes data/mimic-iv/prospectingclaude/dose-scan.txt"""

import polars as pl

from simulation import results
from simulation.mimic_iv.decisions import ICU, WARD
from simulation.mimic_iv.source import read


def rows():
    items = read("icu/d_items", ["itemid", "label"])
    ev = read("icu/inputevents", ["itemid", "starttime", "rate", "rateuom", "orderid"])
    for name, label, unit, *_ in ICU:
        ids = items.filter(pl.col("label") == label)["itemid"].to_list()
        e = (ev.filter(pl.col("itemid").is_in(ids) & (pl.col("rateuom") == unit) & (pl.col("rate") > 0))
             .sort("starttime").group_by("orderid").first())
        yield name, unit, e["rate"]
    rx = read("hosp/prescriptions", ["drug", "starttime", "dose_val_rx", "dose_unit_rx"])
    for name, drug, unit, *_ in WARD:
        e = (rx.filter((pl.col("drug") == drug) & (pl.col("dose_unit_rx") == unit) & pl.col("starttime").is_not_null())
             .select(pl.col("dose_val_rx").cast(pl.Float64, strict=False).alias("dose")).filter(pl.col("dose") > 0))
        yield name, unit, e["dose"]


def main():
    lines = ["Doses as the decision tests read them, before any ceiling: n, median, 99th / 99.9th percentile, largest; "
             "ten times the median or more (count, share), the five largest"]
    for name, unit, v in rows():
        v = v.drop_nulls()
        med = v.median()
        far = v.filter(v >= 10 * med)
        top = ", ".join(f"{x:g}" for x in v.sort(descending=True).head(5).to_list())
        line = (f"  {name:28} {unit:11} n {len(v):>8}  median {med:g}  99th {v.quantile(0.99):g} / 99.9th "
                f"{v.quantile(0.999):g}  largest {v.max():g};  10x median: {len(far)} ({len(far) / len(v):.2%}); "
                f"top {top}")
        print(line, flush=True)
        lines.append(line)
    (results("mimic-iv") / "dose-scan.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
