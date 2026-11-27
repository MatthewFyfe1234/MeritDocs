"""Forecasting by tool: does knowing which tool does the work sharpen the forecast of how long it takes, and how well
it works? In MIMIC-IV's ICU: invasive ventilation by the ventilator's make (Ventilator Type) and mode, and continuous
dialysis (CRRT) by its mode, the tools charted during each episode.

Each episode (procedureevents: Invasive Ventilation, Dialysis - CRRT) takes the tool charted first during it, known
as it begins. The first entry can come hours in, and an episode with none charted is left out, the short episodes
most often, so the episodes tested run a little longer than all.
Its duration is forecast from the other episodes, half the patients training, half tested: the median of those of
its case type (first ICU unit), and then of its case type and tool; scored by typical error, the median of |actual -
forecast| / forecast. For dialysis, the work's effect too: creatinine and urea cleared per hour, the last value before
the run against the first after it, by mode.

Usage:
    py -m simulation.mimic_iv.tools stream    stream the tool entries from chartevents into the cache (long)
    py -m simulation.mimic_iv.tools           writes data/mimic-iv/prospectingclaude/tools.txt
"""

import sys
from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.source import episodes, more_labs, read, timed_labs, tool_entries

OUT = results("mimic-iv") / "tools.txt"
MIN = 30


def with_tool(ep, entries, kind):
    """Each episode with the tool of the kind charted first during it: known as the episode begins, where the one
       charted most is known only after (a ventilator's mode changes as weaning goes on)."""
    e = entries.filter(pl.col("name") == kind).with_columns(pl.col("time").str.to_datetime())
    j = ep.with_row_index("episode").join(e, on="hadm_id")
    j = j.filter((pl.col("time") >= pl.col("start")) & (pl.col("time") <= pl.col("end")))
    top = (j.sort("time").group_by("episode", maintain_order=True).first()
           .select("episode", pl.col("value").alias(kind)))
    return ep.with_row_index("episode").join(top, on="episode").drop("episode")


def forecast_by(df, keys, target, train, rows=None):
    """The typical error of the training episodes' median by keys, groups of MIN or more, on the tested episodes
       (rows, their "row" ids, where given, else every one forecast); and the ids forecast."""
    med = df.filter(train).group_by(keys).agg(pl.col(target).median().alias("f"), pl.len().alias("n")).filter(
        pl.col("n") >= MIN)
    t = df.filter(~train).join(med, on=keys, how="left").filter(pl.col("f").is_not_null() & (pl.col("f") > 0))
    if rows is not None:
        t = t.filter(pl.col("row").is_in(list(rows)))
    return ((t[target] - t["f"]).abs() / t["f"]).median(), set(t["row"].to_list())


def compare(df, tool, say):
    df = df.join(read("hosp/admissions", ["subject_id", "hadm_id", "admittime", "dischtime", "admission_type",
                                          "discharge_location", "hospital_expire_flag"])
                 .select(pl.col("hadm_id").cast(pl.Int64), "subject_id"), on="hadm_id")
    train = pl.col("subject_id") % 2 == 0
    common = df.group_by(tool).len().filter(pl.col("len") >= 200)[tool].to_list()
    df = df.filter(pl.col(tool).is_in(common)).with_row_index("row")
    _, covered = forecast_by(df, ["unit", tool], "hours", train)             # where the unit and tool pair has MIN+
    without, _ = forecast_by(df, ["unit"], "hours", train, covered)
    with_t, n = forecast_by(df, ["unit", tool], "hours", train, covered)
    say(f"  duration, typical error, both on the {len(n)} episodes the unit and {tool} cover: by unit {without:.0%}, "
        f"by unit and {tool} {with_t:.0%}")
    by = df.group_by(tool).agg(pl.len().alias("n"), pl.col("hours").median().alias("median hours")).sort("n",
                                                                                                         descending=True)
    for row in by.iter_rows(named=True):
        say(f"    {str(row[tool])[:34]:<34} n {row['n']:6}  median {row['median hours']:6.1f} h")
    return df


def main():
    if sys.argv[1:] == ["stream"]:
        print(tool_entries().height, "tool entries")
        return
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    entries = tool_entries()
    vent = episodes("Invasive Ventilation")
    for kind in ("ventilator type", "ventilator mode"):
        say(f"\n== invasive ventilation by {kind}")
        compare(with_tool(vent, entries, kind), kind, say)
    crrt = with_tool(episodes("Dialysis - CRRT"), entries, "crrt mode")
    say("\n== continuous dialysis (CRRT) by mode")
    crrt = compare(crrt, "crrt mode", say)
    labs = pl.concat([timed_labs().rename({"lab": "name"}).select("hadm_id", "name", "time", "value"),
                      more_labs().with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us")))
                      .select("hadm_id", "name", "time", "value")], how="diagonal")
    for lab in ("creatinine", "urea"):
        v = labs.filter(pl.col("name") == lab).select("hadm_id", "time", "value").sort("time").with_columns(
            pl.col("time").cast(pl.Datetime("us")))
        c = (crrt.with_columns(pl.col("start").cast(pl.Datetime("us")), pl.col("end").cast(pl.Datetime("us")))
             .sort("start")
             .join_asof(v.rename({"time": "bt", "value": "before"}), left_on="start", right_on="bt", by="hadm_id",
                        strategy="backward", tolerance=timedelta(hours=24))
             .sort("end")
             .join_asof(v.rename({"time": "at", "value": "after"}), left_on="end", right_on="at", by="hadm_id",
                        strategy="forward", tolerance=timedelta(hours=24))
             .filter(pl.col("before").is_not_null() & pl.col("after").is_not_null())
             .with_columns(((pl.col("before") - pl.col("after")) / pl.col("hours")).alias("cleared per hour")))
        say(f"  {lab} cleared per hour, by mode (median):")
        for row in (c.group_by("crrt mode").agg(pl.len().alias("n"), pl.col("cleared per hour").median().alias("m"))
                    .sort("n", descending=True).iter_rows(named=True)):
            say(f"    {str(row['crrt mode'])[:20]:<20} n {row['n']:5}  {row['m']:.3f}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
