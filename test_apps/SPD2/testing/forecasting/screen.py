"""Screening (2026-12-29, SNN.md 49 and 50): whether the model's forecast picks out the models whose score lands in the
   top quarter (or bottom), before they are scored, better than simpler rules: copying the bases' score (their mean,
   where every base carries it) and, given name=<descriptor>, flagging by that descriptor alone (yes first). Each rule
   ranks the models and takes as many as land in the quarter, so all take the same number; the share it takes that do
   land there, and the forecast's less each rival's, with 95% intervals over the models resampled. The quarter's cut
   the score's quartile over the models tested; on the models every rule ranks. Reads the saved run with every
   descriptor, no forecast rerun.

   py -m testing.forecasting.screen <dataset> <metric> top|bottom [name=<node.descriptor>] [run=<run>]     writes the
                                    section "<dataset> <metric> <top|bottom>[ <run>]" of
                                    data/prospectingclaude/screen.txt; run another saved run than "on", named as
                                    points names it (2026-12-29, SNN.md 59)
   ... share=<s>                    the top (or bottom) share s in place of a quarter (2026-12-29, SNN.md 85: rare
                                    harm, UGI's top tenth of Hazardous); the section ends " share <s>\""""

import random
import sys

from simulation import Outdated, across, saved_runs
from simulation.descriptors import named
from simulation.outcomes import described, load
from simulation.scoring import interval


def copies(M, metric):
    """{model: its bases' mean score}, where every base carries it."""
    out = {}
    for i, sel in M["selections"].items():
        scores = [x.values.get(metric) for x in sel.instances.values() if x.node == "base"]
        if scores and all(isinstance(v, (int, float)) for v in scores):
            out[i] = sum(scores) / len(scores)
    return out


def caught(rows, rule, top):
    """The share of the models the rule ranks highest (lowest, for the bottom) that land in the quarter, as many taken
       as land there; ties in the rule broken by a fixed shuffle."""
    k = sum(r["in"] for r in rows)
    if not k:
        return None
    ordered = sorted(rows, key=lambda r: (-r[rule] if top else r[rule], r["tie"]))
    return sum(r["in"] for r in ordered[:k]) / k


def main(dataset, metric, side, *more):
    metric, top = named(dataset, metric), side == "top"
    flag = next((named(dataset, a.split("=", 1)[1]) for a in more if a.startswith("name=")), None)
    run = next((a.split("=", 1)[1] for a in more if a.startswith("run=")), "on")
    share = float(next((a.split("=", 1)[1] for a in more if a.startswith("share=")), 0.25))
    name = f"descriptors-{run.replace('_', '-').replace(' ', '-')}-{metric}.json"
    section = f"{dataset} {metric} {side}" + ("" if run == "on" else f" {run}") + \
        ("" if share == 0.25 else f" share {share:g}")
    with across("screen.txt", section, [dataset]):
        try:
            saved = saved_runs(dataset, [name])[name]
        except Outdated as e:
            print(f"{dataset} {metric}: {name} not scored, {e}")
            return
        M = load(dataset)
        copy, rng = copies(M, metric), random.Random(0)
        rows = []
        for p in saved["projects"]:
            i = p["project"]
            if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None and i in copy:
                row = {"actual": p["actual"], "forecast": p["model"]["0.5"], "copy": copy[i], "tie": rng.random()}
                if flag:
                    v = described(M, i, flag)
                    if v is None:
                        continue
                    row["name"] = 1.0 if v == "yes" else 0.0
                rows.append(row)
        if len(rows) < 20:
            print(f"{dataset} {metric}: {len(rows)} models every rule ranks, too few")
            return
        values = sorted(r["actual"] for r in rows)
        cut = values[min(len(values) - 1, int((1 - share) * len(values)))] if top else values[int(share * len(values))]
        for r in rows:
            r["in"] = r["actual"] >= cut if top else r["actual"] <= cut
        rules = ["forecast", "copy"] + (["name"] if flag else [])
        part = "quarter" if share == 0.25 else f"{share:g}"
        print(f"{dataset} {metric}, the {side} {part} (cut {cut:g}): {len(rows)} models every rule ranks, "
              f"{sum(r['in'] for r in rows)} land in it; the share of those each rule takes that do")
        print("  " + "; ".join(f"{rule} {caught(rows, rule, top):.2f}" for rule in rules))
        ok = True
        for rival in rules[1:]:
            low, high = interval(rows, lambda rs: None if caught(rs, "forecast", top) is None
                                 else caught(rs, "forecast", top) - caught(rs, rival, top)) or (float("nan"),) * 2
            ok &= low > 0
            print(f"  forecast less {rival} {caught(rows, 'forecast', top) - caught(rows, rival, top):+.2f} "
                  f"({low:+.2f} to {high:+.2f})")
        print(f"  pass mark the forecast above every rival, each interval above zero: {'passed' if ok else 'not passed'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
