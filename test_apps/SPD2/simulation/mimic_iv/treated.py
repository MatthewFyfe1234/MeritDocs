"""The simple test of a material's or tool's effect: for the stays given it, the response forecast with the dose known
against the dose ignored, every stay (given or not, at the same range of the level) learnt from; and the same for the
stays not given it. If the material moves the response, knowing it forecasts the treated stays far better.

Cases as in stimulus.given (the stay's first reading in the range, the dose within 2 hours, the next reading 3-12
hours on); forecasts through the model (simulation.responses.forward), leave-one-out.

   py -m simulation.mimic_iv.treated      writes data/mimic-iv/prospectingclaude/treated.txt"""

import contextlib
import sys
from datetime import timedelta

import polars as pl

from simulation import results
from simulation.prospecting import Tee
from simulation.responses import forward, mimic
from simulation.mimic_iv.habit import orders
from simulation.mimic_iv.responses_model import levels
from simulation.mimic_iv.stimulus import anchored, contrast
from simulation.mimic_iv.source import episodes


def main(limit=1000):
    M, stays, base = mimic()
    lv = levels()
    pot, mag, hb = (lv.filter(pl.col("name") == n) for n in ("potassium", "magnesium", "haemoglobin"))
    sets = [("potassium chloride", orders("Potassium Chloride", "mEq").with_columns((pl.col("amount") / 10).alias("dose")),
             pot, 3.0, 3.8, None),
            ("magnesium sulfate", orders("Magnesium Sulfate", "grams").with_columns(pl.col("amount").alias("dose")),
             mag, 1.4, 2.0, None),
            ("red cells", orders("Packed Red Blood Cells", "mL").with_columns((pl.col("amount") / 300).alias("dose")),
             hb, 6.0, 8.0, None),
            ("haemodialysis", episodes("Hemodialysis").with_columns(pl.col("start").cast(pl.Datetime("us")).alias("time"))
             .select("hadm_id", "time", pl.col("hours").alias("dose")), pot, 4.5, 7.0,
             (timedelta(hours=4), timedelta(hours=24)))]
    with open(results("mimic-iv") / "treated.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        say = lambda s="": print(s, flush=True)
        for name, doses, level, lo, hi, response in sets:
            kw = {"response": response} if response else {}
            cases = anchored(stays, level, doses, lo, hi, **kw)
            say(f"== {name}, level {lo:g}-{hi:g}")
            contrast(cases, say)
            for label, pick in (("given", lambda c: c[3]["dose"] > 0), ("not given", lambda c: c[3]["dose"] == 0)):
                say(f" {label}:")
                forward(M, cases, f"{name} change", base, [("before",), ("before", "dose")], limit, say, test=pick)
            say()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)
