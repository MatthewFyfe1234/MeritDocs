"""Forecasts by practitioner: for each caregiver who adjusts a heparin or insulin infusion, their decisions forecast
from their own past decisions against everyone's, and their outcomes set against what the lab before predicts.

Decisions and outcomes as in adjustments. A caregiver's own forecast is the median ratio of their training
decisions in the same lab band (at least OWN of them), else none; pooled is everyone's in that band. Each caregiver's
outcome rate, the share of their decisions followed by a lab in range, is set against the rate expected from the lab
bands they faced (the pooled rate in each band, averaged over their decisions): above expected says their decisions
did better than most for patients like theirs. Dates are shifted per patient, so a caregiver's past is the half of
the patients set aside for training, not their earlier decisions in time.

Usage:
    py -m simulation.mimic_iv.practitioners writes data/mimic-iv/prospectingclaude/practitioners.txt
"""

import polars as pl

from simulation.mimic_iv.adjustments import CHANGED, DRUGS
from simulation.mimic_iv.decisions import icu_decisions, state
from simulation.mimic_iv.source import patients, timed_labs
from simulation import results

OUT = results("mimic-iv") / "practitioners.txt"
OWN = 10                                         # training decisions a caregiver needs in a band
SEEN = 50                                        # test decisions a caregiver needs to be scored on outcomes


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    labs, who = timed_labs(), patients()
    d = state(icu_decisions().filter(pl.col("decision").is_in(list(DRUGS))), labs, who)
    for name, (lab, (low, high), window) in DRUGS.items():
        x = (d.filter((pl.col("decision") == name) & pl.col("previous").is_not_null() & pl.col("value").is_not_null()
                      & pl.col("caregiver_id").is_not_null())
             .with_columns((pl.col("dose") / pl.col("previous")).alias("ratio")))
        nxt = (labs.filter(pl.col("lab") == lab).select("hadm_id", pl.col("time").alias("next time"),
                                                         pl.col("value").alias("next")).sort("next time"))
        x = (x.sort("time").join_asof(nxt, left_on="time", right_on="next time", by="hadm_id", strategy="forward",
                                      tolerance=window)
             .with_columns(pl.when(pl.col("next").is_null()).then(None)
                           .otherwise((pl.col("next") >= low) & (pl.col("next") <= high)).alias("in range")))
        train, test = x.filter(pl.col("train")), x.filter(~pl.col("train"))
        pooled = train.group_by("lab band").agg(pl.col("ratio").median().alias("pooled"))
        own = (train.group_by(["caregiver_id", "lab band"]).agg(pl.col("ratio").median().alias("own"),
                                                                 pl.len().alias("n"))
               .filter(pl.col("n") >= OWN).drop("n"))
        t = (test.join(pooled, on="lab band").join(own, on=["caregiver_id", "lab band"], how="left")
             .filter(pl.col("own").is_not_null()))
        err = lambda f: ((t["dose"] - t["previous"] * t[f]).abs() / (t["previous"] * t[f])).median()
        changed = t.filter((pl.col("ratio").log().abs()) > CHANGED)
        err_c = lambda f: ((changed["dose"] - changed["previous"] * changed[f]).abs()
                           / (changed["previous"] * changed[f])).median()
        say(f"== {name.replace(' start', '')}: {x['caregiver_id'].n_unique()} caregivers; "
            f"{t.height} test decisions by caregivers with their own past in the band")
        say(f"  new rate, typical error: own {err('own'):.0%}, pooled {err('pooled'):.0%}; where it changed: "
            f"own {err_c('own'):.0%}, pooled {err_c('pooled'):.0%}")

        def gaps(df, name):
            """Each caregiver's rate in range less the rate expected from the bands they faced, the band's rate
               among the other caregivers' decisions, so their own do not set what they are judged against."""
            hit = pl.col("in range").cast(pl.Float64)
            band = df.group_by("lab band").agg(hit.sum().alias("bs"), pl.len().alias("bn"))
            own = df.group_by(["caregiver_id", "lab band"]).agg(hit.sum().alias("os"), pl.len().alias("on"))
            e = (df.join(band, on="lab band").join(own, on=["caregiver_id", "lab band"])
                 .with_columns(pl.when(pl.col("bn") > pl.col("on"))
                               .then((pl.col("bs") - pl.col("os")) / (pl.col("bn") - pl.col("on")))
                               .otherwise(None).alias("expected")))
            return (e.group_by("caregiver_id")
                    .agg(pl.len().alias("n"), pl.col("in range").mean().alias("rate"), pl.col("expected").mean())
                    .filter(pl.col("n") >= SEEN).with_columns((pl.col("rate") - pl.col("expected")).alias(name)))

        o = test.filter(pl.col("in range").is_not_null())
        by = gaps(o, "gap")
        # does a caregiver's gap hold between the two halves? Their gap on training patients against test patients
        o_tr = train.filter(pl.col("in range").is_not_null())
        by_tr = gaps(o_tr, "gap train")
        both = by.join(by_tr.select("caregiver_id", "gap train"), on="caregiver_id")
        corr = both.select(pl.corr("gap", "gap train")).item() if both.height > 2 else None
        q = by["gap"].quantile
        say(f"  next {lab} in range: {o['in range'].mean():.0%}; {by.height} caregivers with {SEEN}+ decisions; "
            f"their gap from expected: 10th {q(0.1):+.0%}, median {q(0.5):+.0%}, 90th {q(0.9):+.0%}")
        if corr is not None:
            say(f"  the same caregivers' gap on the other half of patients ({both.height}): correlation {corr:.2f}")
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
