"""Responses to a material or tool through the model's own forecast, including the stays not given it (MIMIC-IV, ICU).
Each case is a stay's ICU step, its response a metric depending on the state before and the dose, zero where none
was given (simulation.responses.forward: leave-one-out, the patient's age and weight as descriptors).

   given      at a lab reading in the range where the material is often given, the dose given within GIVE after
              it (none: zero) and the change to the next reading RESPONSE after it, no further dose between; the
              stay's first such reading: potassium chloride (potassium 3.0-3.8), magnesium sulfate (magnesium
              1.4-2.0), red cells (haemoglobin 6-8), haemodialysis (potassium 4.5-7, the hours of the run)
   furosemide the urine passed in the 6 hours after a dose (mg) against the 6 before; the stays not given any, at a
              time with none within 12 hours, dose zero
   propofol   the sedation score (RASS) 30 minutes to 3 hours after propofol starts, by its rate, against the score
              before
   oxygen     at each FiO2 or PEEP charted, the change from the one before (zero where unchanged), and the SpO2's
              change from the last before to the median 30-120 minutes after
   fluids     a bolus of saline or lactated Ringer's (250 mL or more within an hour), MAP's change from before to the
              median 30-120 minutes after, by its volume

   py -m simulation.mimic_iv.stimulus [cases]     writes data/mimic-iv/prospectingclaude/stimulus.txt"""

import contextlib
import statistics as st
import sys
from datetime import timedelta

import polars as pl

from simulation import results
from simulation.prospecting import Tee
from simulation.responses import forward, mimic
from simulation.mimic_iv.source import CACHE, SOURCE, episodes, read, vitals
from simulation.mimic_iv.habit import orders
from simulation.mimic_iv.responses_model import levels

GIVE, RESPONSE = timedelta(hours=2), (timedelta(hours=3), timedelta(hours=12))
H = timedelta(hours=1)


def vitals_named(names):
    return (vitals().filter(pl.col("name").is_in(names))
            .select("hadm_id", "name", pl.col("time").str.to_datetime().cast(pl.Datetime("us")), "value").sort("time"))


def inputs(labels, unit):
    items = read("icu/d_items", ["itemid", "label"])
    ids = items.filter(pl.col("label").is_in(labels))["itemid"].to_list()
    ev = read("icu/inputevents", ["hadm_id", "itemid", "starttime", "endtime", "amount", "amountuom", "rate",
                                  "rateuom", "statusdescription"])
    return (ev.filter(pl.col("itemid").is_in(ids) & (pl.col("amountuom") == unit) & (pl.col("amount") > 0)
                      & (pl.col("statusdescription") != "Rewritten"))
            .with_columns(pl.col("hadm_id").cast(pl.Int64),
                          pl.col("starttime").str.to_datetime().cast(pl.Datetime("us")).alias("time"),
                          pl.col("endtime").str.to_datetime().cast(pl.Datetime("us")).alias("end")))


def anchored(stays, readings, doses, lo, hi, give=GIVE, response=RESPONSE):
    """The stay's first reading in [lo, hi) with the dose within give after it (zero if none), no dose from then to
       the next reading response after it; cases (project, step, time, {before, dose}, change)."""
    r = readings.filter(pl.col("hadm_id").is_in(list(stays))).sort("time")
    dose_by = {}
    for h, t, d in doses.select("hadm_id", "time", "dose").iter_rows():
        dose_by.setdefault(h, []).append((t, d))
    by = {}
    for h, t, v in r.select("hadm_id", "time", "value").iter_rows():
        by.setdefault(h, []).append((t, v))
    cases = []
    for h, vs in by.items():
        ds = dose_by.get(h, [])
        for k, (t, v) in enumerate(vs):
            if not lo <= v < hi:
                continue
            nxt = next(((u, w) for u, w in vs[k + 1:] if t + response[0] <= u <= t + response[1]), None)
            if nxt is None:
                continue
            given = sum(d for u, d in ds if t <= u < t + give)
            later = any(t + give <= u <= nxt[0] for u, _ in ds)
            before = any(t - give <= u < t for u, _ in ds)
            if later or before:
                continue
            cases.append((stays[h], "icu", str(t), {"before": v, "dose": given}, nxt[1] - v))
            break
    return cases


def contrast(cases, say):
    g = [c for c in cases if c[3]["dose"] > 0]
    n = [c for c in cases if c[3]["dose"] == 0]
    say(f"  given {len(g)}, not given {len(n)}; median change given {st.median(c[4] for c in g):+.2f}, not given "
        f"{st.median(c[4] for c in n):+.2f}" if g and n else f"  given {len(g)}, not given {len(n)}")


def given(M, stays, base, all_levels, limit, say):
    pot, mag, hb = (all_levels.filter(pl.col("name") == n) for n in ("potassium", "magnesium", "haemoglobin"))
    sets = [("potassium chloride", "Potassium Chloride", "mEq", 10.0, pot, 3.0, 3.8),
            ("magnesium sulfate", "Magnesium Sulfate", "grams", 1.0, mag, 1.4, 2.0),
            ("red cells", "Packed Red Blood Cells", "mL", 300.0, hb, 6.0, 8.0)]
    for name, label, unit, per, lv, lo, hi in sets:
        d = orders(label, unit).with_columns((pl.col("amount") / per).alias("dose"))
        cases = anchored(stays, lv, d, lo, hi)
        say(f"== given or not: {name}, level {lo:g}-{hi:g}, the change to the next reading 3-12 hours on")
        contrast(cases, say)
        forward(M, cases, f"{name} change", base, [(), ("before",), ("before", "dose")], limit, say)
    hd = (episodes("Hemodialysis").with_columns(pl.col("start").cast(pl.Datetime("us")).alias("time"))
          .select("hadm_id", "time", pl.col("hours").alias("dose")))
    cases = anchored(stays, pot, hd, 4.5, 7.0, response=(timedelta(hours=4), timedelta(hours=24)))
    say("== given or not: haemodialysis by its hours, potassium 4.5-7, the change to the next reading 4-24 hours on")
    contrast(cases, say)
    forward(M, cases, "dialysis potassium change", base, [(), ("before",), ("before", "dose")], limit, say)


def furosemide(M, stays, base, limit, say):
    items = read("icu/d_items", ["itemid", "label"])
    urine_ids = items.filter(pl.col("label").is_in(["Foley", "Void", "Condom Cath"]))["itemid"].to_list()
    path = CACHE / "outputevents-urine.parquet"
    if not path.is_file():
        pl.read_csv(SOURCE / "icu/outputevents.csv.gz", columns=["hadm_id", "itemid", "charttime", "value"],
                    dtypes={"value": pl.Float64}).write_parquet(path)
    out = (pl.read_parquet(path)
           .filter(pl.col("itemid").is_in(urine_ids) & pl.col("value").is_not_null())
           .select(pl.col("hadm_id").cast(pl.Int64), pl.col("charttime").str.to_datetime().cast(pl.Datetime("us"))
                   .alias("time"), "value"))
    urine = {}
    for h, t, v in out.filter(pl.col("hadm_id").is_in(list(stays))).iter_rows():
        urine.setdefault(h, []).append((t, v))
    doses = inputs(["Furosemide (Lasix)"], "mg").filter(pl.col("hadm_id").is_in(list(stays)))
    first = {}
    for h, t, a in doses.sort("time").select("hadm_id", "time", "amount").iter_rows():
        first.setdefault(h, []).append((t, a))
    window = timedelta(hours=6)
    cases = []
    for h, us in urine.items():
        ds = first.get(h, [])
        if ds:
            t, dose = ds[0]
            if any(t < u < t + window for u, _ in ds[1:]):
                continue
        else:
            t, dose = sorted(us)[len(us) // 2][0], 0.0      # a time mid-stay, none given within 12 hours
        before = sum(v for u, v in us if t - window <= u < t)
        after = sum(v for u, v in us if t <= u < t + window)
        if before > 0 and after > 0:
            cases.append((stays[h], "icu", str(t), {"urine before": before, "dose": dose}, after))
    say("== furosemide: urine passed in the 6 hours after a dose (mL), the stays not given any at dose zero")
    g = [c for c in cases if c[3]["dose"] > 0]
    say(f"  given {len(g)} (median dose {st.median(c[3]['dose'] for c in g):g} mg, quartiles "
        f"{sorted(c[3]['dose'] for c in g)[len(g) // 4]:g}-{sorted(c[3]['dose'] for c in g)[3 * len(g) // 4]:g}), "
        f"not given {len(cases) - len(g)}")
    forward(M, cases, "urine after", base, [(), ("urine before",), ("urine before", "dose")], limit, say)
    gl = [c for c in g]
    forward(M, gl, "urine after", base, [("urine before",), ("urine before", "dose")], limit, lambda s: say(
        s.replace("  ", "  given only: ", 1)))


def propofol(M, stays, base, limit, say):
    rass = vitals_named(["sedation (RASS)"]).filter(pl.col("hadm_id").is_in(list(stays)))
    starts = (inputs(["Propofol"], "mg").filter(pl.col("rateuom") == "mcg/kg/min")
              .filter(pl.col("hadm_id").is_in(list(stays))).sort("time").group_by("hadm_id").agg(pl.all().first())
              .select("hadm_id", "time", pl.col("rate").alias("dose")).sort("time"))
    d = starts.join_asof(rass.select("hadm_id", pl.col("time").alias("bt"), pl.col("value").alias("before")),
                         left_on="time", right_on="bt", by="hadm_id", strategy="backward", tolerance=2 * H)
    d = (d.with_columns((pl.col("time") + timedelta(minutes=30)).alias("from")).sort("from")
         .join_asof(rass.select("hadm_id", pl.col("time").alias("at"), pl.col("value").alias("after")),
                    left_on="from", right_on="at", by="hadm_id", strategy="forward", tolerance=150 * timedelta(minutes=1))
         .drop_nulls(["before", "after"]))
    cases = [(stays[r["hadm_id"]], "icu", str(r["time"]), {"RASS before": r["before"], "dose": r["dose"]},
              r["after"] - r["before"]) for r in d.iter_rows(named=True)]
    say("== propofol: the change in RASS 30 minutes to 3 hours after it starts, by its rate (mcg/kg/min)")
    forward(M, cases, "RASS change", base, [(), ("RASS before",), ("RASS before", "dose")], limit, say)


def oxygen(M, stays, base, limit, say):
    v = vitals_named(["FiO2", "PEEP", "SpO2"]).filter(pl.col("hadm_id").is_in(list(stays)))
    spo2 = {}
    for h, t, x in v.filter(pl.col("name") == "SpO2").select("hadm_id", "time", "value").iter_rows():
        spo2.setdefault(h, []).append((t, x))
    settings = {}
    for h, n, t, x in v.filter(pl.col("name") != "SpO2").iter_rows():
        settings.setdefault(h, []).append((t, n, x))
    cases = []
    for h, ss in settings.items():
        ss.sort()
        last = {}
        for t, n, x in ss:
            if n in last and h in spo2:
                before = [s for u, s in spo2[h] if t - H <= u <= t]
                after = [s for u, s in spo2[h] if t + timedelta(minutes=30) <= u <= t + 2 * H]
                others_changed = any(t < u <= t + 2 * H and m != n for u, m, _ in ss)
                if before and after and not others_changed:
                    cases.append((stays[h], "icu", str(t), {"SpO2 before": before[-1], "change": x - last[n],
                                                           "setting": 1.0 if n == "FiO2" else 0.0},
                                  st.median(after) - before[-1], n))
                    break
            last[n] = x
    for n in ("FiO2", "PEEP"):
        cs = [c[:5] for c in cases if c[5] == n]
        say(f"== {n}: SpO2's change, from the last before to the median 30-120 minutes after, by the change in "
            f"{n} (zero where unchanged); changed in {sum(1 for c in cs if c[3]['change'] != 0)} of {len(cs)}")
        forward(M, cs, f"SpO2 change ({n})", base, [(), ("SpO2 before",), ("SpO2 before", "change")], limit, say)


def fluids(M, stays, base, limit, say):
    m = vitals_named(["MAP (arterial)", "MAP (cuff)"]).filter(pl.col("hadm_id").is_in(list(stays)))
    b = (inputs(["NaCl 0.9%", "LR"], "mL").filter(pl.col("hadm_id").is_in(list(stays)))
         .filter((pl.col("amount") >= 250) & ((pl.col("end") - pl.col("time")) <= H))
         .sort("time").group_by("hadm_id").agg(pl.all().first()).select("hadm_id", "time", pl.col("amount").alias("dose"))
         .sort("time"))
    maps = {}
    for h, _, t, x in m.iter_rows():
        maps.setdefault(h, []).append((t, x))
    cases = []
    for h, t, dose in b.iter_rows():
        before = [x for u, x in maps.get(h, []) if t - H <= u <= t]
        after = [x for u, x in maps.get(h, []) if t + timedelta(minutes=30) <= u <= t + 2 * H]
        if before and after:
            cases.append((stays[h], "icu", str(t), {"MAP before": before[-1], "dose": dose}, st.median(after) - before[-1]))
    say(f"== fluid bolus: MAP's change, last before to the median 30-120 minutes after, by the volume (mL); volumes "
        f"{sorted(c[3]['dose'] for c in cases)[len(cases) // 4]:g}-{sorted(c[3]['dose'] for c in cases)[3 * len(cases) // 4]:g}")
    forward(M, cases, "MAP change (fluids)", base, [(), ("MAP before",), ("MAP before", "dose")], limit, say)


def main(limit=1500):
    M, stays, base = mimic()
    all_levels = levels()
    with open(results("mimic-iv") / "stimulus.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        say = lambda s="": print(s, flush=True)
        for test in (lambda: given(M, stays, base, all_levels, limit, say),
                     lambda: furosemide(M, stays, base, limit, say), lambda: propofol(M, stays, base, limit, say),
                     lambda: oxygen(M, stays, base, limit, say), lambda: fluids(M, stays, base, limit, say)):
            try:
                test()
            except Exception as e:                                  # one test failing leaves the others
                say(f"  failed: {type(e).__name__}: {e}")
            say()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1500)
