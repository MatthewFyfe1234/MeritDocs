"""Responses to a material's dose, through the model's own forecast: a metric at a step depending on a set of others
during execution (the dose given and the level before it), as the paper's dependent metrics (MIMIC-IV, ICU).

For each material, the first order in a stay whose level was read before it and after it, with no second order
between, gives three records at the stay's ICU step: the dose (in the material's units), the level before, and the
change. The change is forecast from every other stay's records (business.analysis.forecasting.distribution),
leave-one-out, with the patient's age and weight:

   forward   read at the dose given and the level before; against the same without the level before, the textbook
             rule (a fixed change per unit) and the plain median change; median absolute error, and the share of
             changes over the forecast at r 0.8 (nominal 0.20)
   inverse   for stays on the wrong side of a target, the least dose in units whose forecast median reaches it; the
             dose given set against it, and the share reaching the target where given as forecast, above and below.
             An association: a clinician departs for reasons.

   py -m simulation.mimic_iv.responses_model [stays]    writes data/mimic-iv/prospectingclaude/responses-model.txt"""

import statistics as st
import sys
from datetime import timedelta

import polars as pl

import business
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.analysis.trace import Record
from simulation import results
from simulation.mimic_iv.source import more_labs, orders, timed_labs, vitals
from simulation.progress import Progress
from simulation.scoring import beyond, others_median

OUT = results("mimic-iv") / "responses-model.txt"
STEP, SAMPLES = "icu", 2000
WINDOWS = {"lab": (timedelta(hours=12), timedelta(hours=1), timedelta(hours=12)),
           "vital": (timedelta(hours=2), timedelta(minutes=30), timedelta(hours=3))}
# (name, d_items label, amount unit, amount a unit, level, kind, textbook change a unit, target, most units tried)
MATERIALS = [("red cells", "Packed Red Blood Cells", "mL", 300.0, "haemoglobin", "lab", 1.0, 8.0, 4),
             ("magnesium sulfate", "Magnesium Sulfate", "grams", 1.0, "magnesium", "lab", 0.17, 2.0, 6),
             ("potassium chloride", "Potassium Chloride", "mEq", 10.0, "potassium", "lab", 0.1, 4.0, 6),
             ("calcium gluconate", "Calcium Gluconate", "grams", 1.0, "calcium", "lab", 0.2, 8.5, 4),
             ("insulin (Humalog)", "Insulin - Humalog", "units", 2.0, "glucose", "lab", -15.0, 180.0, 10),
             ("metoprolol", "Metoprolol", "mg", 5.0, "heart rate", "vital", -5.0, 100.0, 4),
             ("hydralazine", "Hydralazine", "mg", 10.0, "MAP", "vital", -5.0, 100.0, 4),
             ("labetalol", "Labetalol", "mg", 10.0, "MAP", "vital", -5.0, 100.0, 6)]


def levels():
    labs = pl.concat([timed_labs().select("hadm_id", pl.col("lab").alias("name"),
                                          pl.col("time").cast(pl.Datetime("us")), "value"),
                      more_labs().select("hadm_id", "name", pl.col("time").str.to_datetime().cast(pl.Datetime("us")),
                                         "value")])
    v = vitals().select("hadm_id", pl.col("name").replace({"MAP (arterial)": "MAP", "MAP (cuff)": "MAP"}),
                        pl.col("time").str.to_datetime().cast(pl.Datetime("us")), "value")
    return pl.concat([labs, v])


def cases(label, unit, per, level, kind, all_levels, stays):
    before, start, end = WINDOWS[kind]
    o = (orders(label, unit).with_columns((pl.col("amount") / per).alias("units"),
                                          pl.col("time").cast(pl.Datetime("us")))
         .filter(pl.col("units") >= 0.5).sort("time"))
    v = all_levels.filter(pl.col("name") == level).select("hadm_id", pl.col("time").alias("t"), "value").sort("t")
    o = o.join_asof(v.rename({"t": "bt", "value": "before"}), left_on="time", right_on="bt", by="hadm_id",
                    strategy="backward", tolerance=before)
    o = (o.with_columns((pl.col("time") + start).alias("from")).sort("from")
         .join_asof(v.rename({"t": "at", "value": "after"}), left_on="from", right_on="at", by="hadm_id",
                    strategy="forward", tolerance=end - start))
    o = o.sort("time").with_columns(pl.col("time").shift(-1).over("hadm_id").alias("next"))
    o = o.filter(pl.col("before").is_not_null() & pl.col("after").is_not_null()
                 & (pl.col("next").is_null() | (pl.col("next") > pl.col("at"))))
    o = o.filter(pl.col("hadm_id").is_in(list(stays))).group_by("hadm_id").agg(pl.all().sort_by("time").first())
    return o.sort("hadm_id")


def main(limit=1000):
    M = business.load_model("mimic-iv")
    with_icu = {r.project for r in M["trace"] if r.step == STEP}
    stays = {int(p.rsplit("-", 1)[1]): p for p in with_icu}
    base = {("patient", "age"), ("patient", "weight")}
    all_levels = levels()
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    for name, label, unit, per, level, kind, rule, target, most in MATERIALS:
        o = cases(label, unit, per, level, kind, all_levels, stays)
        dose, lv, ch = f"{name} dose", f"{level} before", f"{level} change"
        trace = []
        for r in o.iter_rows(named=True):
            p, t = stays[r["hadm_id"]], str(r["time"])
            trace += [Record(p, STEP, t, None, None, None, dose, r["units"]),
                      Record(p, STEP, t, None, None, None, lv, r["before"]),
                      Record(p, STEP, t, None, None, None, ch, r["after"] - r["before"])]
        rows = list(o.iter_rows(named=True))
        tested = rows if len(rows) <= limit else [rows[k * len(rows) // limit] for k in range(limit)]
        memo = {}
        args = lambda i: (STEP, ch, i, trace, M["selections"], M["mu"], M["T"])
        both = base | {(DEPENDS, dose), (DEPENDS, lv)}
        out, inverse = [], []
        lower = rule < 0                                # the level is to come down to the target
        bar = Progress(name, len(tested))
        for r in tested:
            bar.step()
            i, u, b = stays[r["hadm_id"]], r["units"], r["before"]
            actual = r["after"] - r["before"]
            f2 = distribution(*args(i), uses=both, depends=(dose, lv), at=(u, b), samples=SAMPLES, memo=memo)
            f1 = distribution(*args(i), uses=base | {(DEPENDS, dose)}, depends=dose, at=u, samples=SAMPLES, memo=memo)
            if not (f2 and f1):
                continue
            out.append((actual, u, f2, f1))
            if (b > target) if lower else (b < target):
                need = None
                for k in range(1, most + 1):
                    f = distribution(*args(i), uses=both, depends=(dose, lv), at=(k, b), samples=SAMPLES, memo=memo)
                    if f and ((b + percentile(f, 0.5) <= target) if lower else (b + percentile(f, 0.5) >= target)):
                        need = k
                        break
                reached = (r["after"] <= target) if lower else (r["after"] >= target)
                inverse.append((round(u), need, reached))
        others = [a for a, *_ in out]
        plain = st.median(others)
        err = lambda fs: st.median(abs(a - f) for a, f in zip(others, fs))
        over = lambda fs: sum(beyond(a, f) for a, f in zip(others, fs)) / len(others)
        m2 = [percentile(f, 0.5) for *_, f, _ in out]
        m1 = [percentile(f, 0.5) for *_, f in out]
        say(f"== {name} and the {level} ({kind}): {o.height} stays with an order read before and after, "
            f"{len(out)} tested; median change {plain:+.2f}, median dose {st.median(u for _, u, *_ in out):.1f} units "
            f"of {per:g} {unit}")
        say(f"  forward, median absolute error: dose and level before {err(m2):.2f} "
            f"(over at r 0.8 {over([percentile(f, 0.8) for *_, f, _ in out]):.2f}) | dose only {err(m1):.2f} "
            f"({over([percentile(f, 0.8) for *_, f in out]):.2f}) | textbook {err([rule * u for _, u, *_ in out]):.2f} "
            f"| plain median {err(others_median(others)):.2f} (each case's own left out)")
        known = [(g, n, ok) for g, n, ok in inverse if n is not None]
        if known:
            share = lambda c: [ok for g, n, ok in known if c(g, n)]
            groups = (("as forecast", lambda g, n: g == n), ("above", lambda g, n: g > n),
                      ("below", lambda g, n: g < n))
            cells = []
            for label_, c in groups:
                s = share(c)
                cells.append(f"{label_} {len(s) / len(known):.0%} (reached {sum(s) / len(s):.0%})" if s else
                             f"{label_} 0%")
            say(f"  inverse, target {target:g}: {len(inverse)} on the wrong side, a dose found for {len(known)}; "
                + ", ".join(cells))
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)
