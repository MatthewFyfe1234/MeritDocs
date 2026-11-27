"""A dose's own effect, apart from the state that set it (MIMIC-IV, ICU), two ways:

   thresholds    replacement protocols step the dose at a level: patients just either side are alike in state but
                 given different doses. The threshold is found from the data, the largest jump in the median dose
                 between adjacent bands of the level before; on each side, within a bandwidth, the dose and the
                 change are each fitted on the level before (a line each side), and their jumps at the threshold
                 compared: the dose's effect, the change's jump over the dose's (a fuzzy regression discontinuity);
                 the threshold found again in each bootstrap resample, so its intervals carry its choice from the data
   same patient  patients given the material more than once at different doses: the change fitted on the dose and
                 the level before within each patient (each patient's means taken out), so nothing fixed about the
                 patient enters

Every order whose level was read before and after with no second order between, as in responses_model; heparin's
dose is the change of rate, the new over the previous (log), its response the next PTT less the one before.
Intervals: 95%, from BOOT resamples of patients.

   py -m simulation.mimic_iv.dose_effect      writes data/mimic-iv/prospectingclaude/dose-effect.txt"""

import math
import random
from datetime import timedelta

import polars as pl

from business.analysis.forecasting import least_squares
from simulation import results
from simulation.mimic_iv.habit import orders
from simulation.mimic_iv.responses_model import MATERIALS, WINDOWS, levels

OUT = results("mimic-iv") / "dose-effect.txt"
BOOT, MIN_BAND = 300, 100
# name: (band width, bandwidth either side of the threshold, the level's range searched)
SETTINGS = {"magnesium sulfate": (0.1, 0.3, (1.2, 2.2)), "potassium chloride": (0.1, 0.3, (2.8, 4.2)),
            "calcium gluconate": (0.1, 0.4, (6.5, 9.0)), "red cells": (0.2, 0.8, (5.0, 9.0)),
            "heparin": (5.0, 15.0, (35.0, 120.0))}


def material_cases(label, unit, per, level, kind, all_levels):
    before, start, end = WINDOWS[kind]
    o = orders(label, unit).with_columns((pl.col("amount") / per).alias("dose")).filter(pl.col("dose") >= 0.5)
    v = all_levels.filter(pl.col("name") == level).select("hadm_id", pl.col("time").alias("t"), "value").sort("t")
    o = o.sort("time").join_asof(v.rename({"t": "bt", "value": "before"}), left_on="time", right_on="bt",
                                 by="hadm_id", strategy="backward", tolerance=before)
    o = (o.with_columns((pl.col("time") + start).alias("from")).sort("from")
         .join_asof(v.rename({"t": "at", "value": "after"}), left_on="from", right_on="at", by="hadm_id",
                    strategy="forward", tolerance=end - start))
    o = o.sort("time").with_columns(pl.col("time").shift(-1).over("hadm_id").alias("next"))
    o = o.filter(pl.col("before").is_not_null() & pl.col("after").is_not_null()
                 & (pl.col("next").is_null() | (pl.col("next") > pl.col("at"))))
    return [(r["hadm_id"], r["dose"], r["before"], r["after"] - r["before"]) for r in o.iter_rows(named=True)]


def heparin_cases():
    from simulation.mimic_iv.decisions import icu_decisions, state
    from simulation.mimic_iv.source import patients, timed_labs
    labs = timed_labs()
    d = (state(icu_decisions().filter(pl.col("decision") == "heparin infusion start"), labs, patients())
         .filter(pl.col("previous").is_not_null() & pl.col("value").is_not_null() & (pl.col("previous") > 0)))
    nxt = (labs.filter(pl.col("lab") == "ptt").select("hadm_id", pl.col("time").alias("nt"),
                                                       pl.col("value").alias("next")).sort("nt"))
    d = d.sort("time").join_asof(nxt, left_on="time", right_on="nt", by="hadm_id", strategy="forward",
                                 tolerance=timedelta(hours=12)).drop_nulls("next")
    return [(r["hadm_id"], math.log(r["dose"] / r["previous"]), r["value"], r["next"] - r["value"])
            for r in d.iter_rows(named=True)]


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2]


def threshold(rows, width, lo, hi):
    """The band edge in [lo, hi] with the largest jump in the median dose between the bands either side."""
    bands = {}
    for _, dose, b, _ in rows:
        if lo <= b < hi:
            bands.setdefault(math.floor(b / width + 1e-9), []).append(dose)
    keys = sorted(k for k, v in bands.items() if len(v) >= MIN_BAND)
    jumps = [(abs(median(bands[k + 1]) - median(bands[k])), (k + 1) * width, median(bands[k]), median(bands[k + 1]))
             for k in keys if k + 1 in bands and len(bands[k + 1]) >= MIN_BAND]
    return max(jumps) if jumps else None


def side_value(rows, c, h, below, k):
    """The fitted value at c of column k (1 dose, 3 change) on the level before, on one side within h."""
    pts = [r for r in rows if (c - h <= r[2] < c if below else c <= r[2] < c + h)]
    if len(pts) < 20:
        return None
    b = least_squares([[1, r[2] - c] for r in pts], [r[k] for r in pts])
    return b[0] if b else None


def discontinuity(rows, c, h):
    vals = [side_value(rows, c, h, s, k) for s in (True, False) for k in (1, 3)]
    if None in vals:
        return None
    dose_jump, change_jump = vals[2] - vals[0], vals[3] - vals[1]
    return dose_jump, change_jump, (change_jump / dose_jump if abs(dose_jump) > 1e-9 else None)


def within(rows):
    by = {}
    for p, dose, b, y in rows:
        by.setdefault(p, []).append((dose, b, y))
    X, Y = [], []
    for v in by.values():
        if len(v) < 2 or len({round(d, 3) for d, _, _ in v}) < 2:
            continue
        md, mb, my = (sum(x[k] for x in v) / len(v) for k in range(3))
        X += [[d - md, b - mb] for d, b, _ in v]
        Y += [y - my for _, _, y in v]
    b = least_squares(X, Y) if len(X) > 2 else None
    return (b[0] if b else None), len(X)


def pct(xs, q):
    xs = sorted(x for x in xs if x is not None)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    rng = random.Random(0)
    all_levels = levels()
    sets = [(name, material_cases(label, unit, per, level, kind, all_levels), f"{per:g} {unit}", level, rule)
            for name, label, unit, per, level, kind, rule, *_ in MATERIALS if name in SETTINGS]
    sets.append(("heparin", heparin_cases(), "log of the new rate over the previous", "PTT", None))
    for name, rows, unit, level, rule in sets:
        width, h, (lo, hi) = SETTINGS[name]
        patients = sorted({r[0] for r in rows})
        byp = {}
        for r in rows:
            byp.setdefault(r[0], []).append(r)
        resample = lambda: [r for _ in patients for r in byp[rng.choice(patients)]]
        say(f"== {name}, the {level}: {len(rows)} orders, {len(patients)} admissions; dose in units of {unit}"
            + (f"; textbook {rule:+g} a unit" if rule is not None else ""))
        t = threshold(rows, width, lo, hi)
        if t:
            _, c, below, above = t
            d = discontinuity(rows, c, h)
            near = sum(1 for r in rows if c - h <= r[2] < c + h)
            if d:
                # the threshold found again in each resample, so the intervals carry its choice from the data too
                def again(s):
                    tt = threshold(s, width, lo, hi)
                    return discontinuity(s, tt[1], h) if tt else None
                boot = [again(s) for s in (resample() for _ in range(BOOT))]
                effects = [x[2] for x in boot if x and x[2] is not None]
                say(f"  threshold: median dose {below:g} below {c:g}, {above:g} from it; {near} orders within {h:g}: "
                    f"the dose jumps {d[0]:+.2f}, the change {d[1]:+.3f} ({pct([x[1] for x in boot if x], 0.025):+.3f} "
                    f"to {pct([x[1] for x in boot if x], 0.975):+.3f}); per unit of dose "
                    f"{d[2]:+.3f} ({pct(effects, 0.025):+.3f} to {pct(effects, 0.975):+.3f})")
        b, n = within(rows)
        if b is not None:
            boot = [within(resample())[0] for _ in range(BOOT)]
            say(f"  same patient: {n} orders of patients given different doses; per unit of dose {b:+.3f} "
                f"({pct(boot, 0.025):+.3f} to {pct(boot, 0.975):+.3f})")
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
