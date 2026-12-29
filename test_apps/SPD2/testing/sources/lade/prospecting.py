"""LaDe's parcel pickups: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting lade-...)."""

import json
import math
import statistics as st

from simulation import results
from simulation.prospecting import coarser, pct, two
from simulation.scoring import beyond, typical


def coarse():
    """Hour bands in place of the hour, and both with the fallback."""
    coarser("lade", "minutes", ["pickup"], "hour", "hourband", "evaluation-minutes", 500,
            {"none": "evaluation-minutes-nocontext.json", "hour": "evaluation-minutes.json"})


def contexts():
    """Load, the courier's day and Chinese holidays as contexts, and the last 30 days (simulation.contexting)."""
    from simulation.contexting import explore
    explore("lade", "minutes", "minutes", 500, "evaluation-minutes-nocontext.json", ["load", "agentday", "holiday-cn"],
            days=30)


def placebo():
    """The saved runs with and without the hour and the placebos, scored in several ways: the usual error (relative
       to the forecast), relative to the actual, the log ratio (symmetric) and in minutes, with the median forecast
       and the share over at r 0.5; then on the pickups every run forecast."""
    d = results("lade")
    runs = {"none": "evaluation-minutes-nocontext.json", "hour": "evaluation-minutes.json",
            **{f"placebo{k}": f"evaluation-minutes-placebo{k}.json" for k in ("", "1", "2", "3")}}
    print("run: forecast median | over r 0.5 | |a-f|/f | |a-f|/a | |log a/f| | |a-f| minutes | n")
    for name, f in runs.items():
        e = json.loads((d / f).read_text(encoding="utf-8"))
        ps = [(p["actual"], p["model"]["0.5"]) for p in e["projects"] if p["model"]["0.5"] and p["actual"] > 0]
        med = lambda xs: st.median(list(xs))
        print(f"  {name}: {med(f for _, f in ps):.0f} | {sum(beyond(a, f) for a, f in ps) / len(ps):.2f} | "
              f"{pct(med(abs((a - f) / f) for a, f in ps))} | {pct(med(abs(a - f) / a for a, f in ps))} | "
              f"{med(abs(math.log(a / f)) for a, f in ps):.3f} | {med(abs(a - f) for a, f in ps):.0f} | {len(ps)}")
    loaded = {k: {p["project"]: p for p in json.loads((d / f).read_text(encoding="utf-8"))["projects"]
                  if p["model"]["0.5"] is not None} for k, f in runs.items()}
    common = set.intersection(*(set(v) for v in loaded.values()))
    print(f"On the {len(common)} pickups every run forecast: |a-f|/f (0 or less a miss), over at r 0.8")
    for k, v in loaded.items():
        ps = [v[i] for i in common]
        print(f"  {k}: {pct(typical([(p['actual'], p['model']['0.5']) for p in ps]))}, "
              f"{two(sum(beyond(p['actual'], p['model']['0.8']) for p in ps) / len(ps))}")
    dropped = [loaded["none"][i] for i in loaded["none"] if i not in loaded["placebo1"]]
    print(f"Forecast without context but not with placebo1: {len(dropped)}, their error without context "
          f"{pct(typical([(p['actual'], p['model']['0.5']) for p in dropped]))}")
    f0 = {i: p["model"]["0.5"] for i, p in loaded["none"].items() if p["model"]["0.5"] > 0}
    shifts = [p["model"]["0.5"] / f0[i] for i, p in loaded["placebo1"].items() if i in f0]
    print(f"placebo1 forecast / none, per pickup: quartiles {[round(q, 2) for q in st.quantiles(shifts, n=4)]}")
