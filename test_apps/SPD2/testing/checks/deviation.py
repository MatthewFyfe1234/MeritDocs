"""Deviation as an audit signal (2026-12-29, data/llm/llm-training/SNN.md 68, after a review): a model scoring far
   above its own forecast is unusual by the model's own account. In the saved run with every descriptor
   (descriptors-on-<metric>.json), the models whose score is above the forecast at r 0.9 against the rest, and those
   as far below it, beside, the far side the other way (below r 0.9 mirrored about r 0.5, the runs saving no lower
   rank; "r 0.1" below): the share of each no longer on the hub (the publication's
   "on the hub", the leaderboard's record of it), and the share whose card names the benchmark's source data (the
   model's "names <metric> data", where the card names any). The difference above less the rest, with its p by the
   two-proportion test.

   Pass mark, fixed before its run: the models above their r 0.9 gone from the hub more often than the rest, by 5
   points or more, p 0.05 or below, on 2 or more of llm-training's six scores, and not likewise those below their r
   0.1 (so it is the overperformance, not any miss); the source data named reported only, too few cards naming it.

   The score held fixed (2026-12-29, SNN.md 72, after 68 ran the other way): a model beating its forecast also tends
   to score high, and a high scorer may be kept for that alone. Within each quarter of the actual score, the models
   above the forecast's r 0.9 against the rest of the quarter, gone from the hub, pooled over the quarters by the
   Cochran-Mantel-Haenszel test. Pass mark, fixed before its run: kept more often (fewer gone than expected), p 0.05
   or below, on 3 or more of the six scores.

   py -m testing.checks.deviation <dataset> <metric>     writes the section "<dataset> <metric>" of
                                    data/prospectingclaude/deviation.txt"""

import math
import sys

import business
from simulation import Outdated, across, saved_runs
from simulation.descriptors import named

GAP, P = 0.05, 0.05
BANDS = 4                                                # quarters of the actual score (SNN.md 72)


def two_proportions(a, n, b, m):
    """Two-sided p that shares a / n and b / m differ, by the normal approximation."""
    if not n or not m:
        return 1.0
    pooled = (a + b) / (n + m)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n + 1 / m))
    return 1.0 if se == 0 else math.erfc(abs(a / n - b / m) / se / math.sqrt(2))


def main(dataset, metric):
    metric = named(dataset, metric)
    name = f"descriptors-on-{metric}.json"
    with across("deviation.txt", f"{dataset} {metric}", [dataset]):
        try:
            run = saved_runs(dataset, [name])[name]
        except (Outdated, FileNotFoundError, KeyError) as e:
            print(f"{dataset} {metric}: {name} not read, {e}")
            return
        M = business.load_model(dataset)
        gone, named_data = {}, {}
        for i, sel in M["selections"].items():
            for x in sel.instances.values():
                if "on the hub" in x.values:
                    gone[i] = x.values["on the hub"] == "no"
                if f"names {metric} data" in x.values:
                    named_data[i] = x.values[f"names {metric} data"] == "yes"
        side = {}
        for p in run["projects"]:
            a, f = p.get("actual"), p.get("model") or {}
            if isinstance(a, (int, float)) and f.get("0.9") is not None and f.get("0.5") is not None:
                low = 2 * f["0.5"] - f["0.9"]            # r 0.1, the runs saving no lower rank: r 0.9 mirrored
                side[p["project"]] = "above" if a > f["0.9"] else "below" if a < low else "within"
        print(f"{dataset} {metric}: {len(side)} models forecast in {name}, at r 0.9 and below its mirror")
        result = {}
        for label, of in (("gone from the hub", gone), ("naming the benchmark's source data", named_data)):
            print(f"  {label}:")
            rest = [i for i in side if i in of and side[i] != "above"]
            for s in ("above", "below"):
                mine = [i for i in side if i in of and side[i] == s]
                others = [i for i in side if i in of and side[i] != s]
                a, b = sum(of[i] for i in mine), sum(of[i] for i in others)
                if not mine or not others:
                    print(f"    {s}: none read")
                    continue
                gap, p = a / len(mine) - b / len(others), two_proportions(a, len(mine), b, len(others))
                result[(label, s)] = (gap, p)
                print(f"    {s} the forecast's r {'0.9' if s == 'above' else '0.1'}: {a} of {len(mine)} "
                      f"({a / len(mine):.2f}), the rest {b / len(others):.2f}; {gap:+.2f}, p {p:.3f}")
            print(f"    within: {sum(of[i] for i in rest if side[i] == 'within')} of "
                  f"{sum(1 for i in rest if side[i] == 'within')}")
        # (SNN.md 72) the score held fixed: within each quarter of the actual score, those above the forecast's r 0.9
        # against the rest of the quarter, gone from the hub; pooled over the quarters by Cochran-Mantel-Haenszel
        read = sorted((p["actual"], p["project"]) for p in run["projects"] if p["project"] in side and p["project"] in gone)
        cells, num, var = [], 0.0, 0.0
        for q in range(BANDS):
            band = [i for _, i in read[q * len(read) // BANDS:(q + 1) * len(read) // BANDS]]
            above = [i for i in band if side[i] == "above"]
            rest = [i for i in band if side[i] != "above"]
            a, n1, n0 = sum(gone[i] for i in above), len(above), len(rest)
            n, gone_all = n1 + n0, a + sum(gone[i] for i in rest)
            cells.append((q + 1, n1, a, n0, gone_all - a))
            if n1 and n0 and n > 1:
                num += a - n1 * gone_all / n
                var += n1 * n0 * gone_all * (n - gone_all) / (n * n * (n - 1))
        print(f"  gone from the hub by quarter of the score (SNN.md 72), above the forecast's r 0.9 against the rest of "
              f"the quarter:")
        for q, n1, a, n0, b in cells:
            print(f"    quarter {q}: above {a} of {n1} ({a / n1 if n1 else 0:.2f}), the rest {b} of {n0} "
                  f"({b / n0 if n0 else 0:.2f})")
        if var > 0:
            z = num / math.sqrt(var)
            p = math.erfc(abs(z) / math.sqrt(2))
            print(f"  pooled over the quarters, above less expected {num:+.1f} models, p {p:.3f}: "
                  f"{'kept more often, the score held fixed' if num < 0 and p <= P else 'not clear'}")
        up, down = result.get(("gone from the hub", "above")), result.get(("gone from the hub", "below"))
        if up:
            ok = up[0] >= GAP and up[1] <= P and not (down and down[0] >= GAP and down[1] <= P)
            print(f"  above gone more often, by {GAP:.2f} or more, p {P} or below, and not below likewise: "
                  f"{'yes' if ok else 'no'} (SNN.md 68 counts the scores)")


if __name__ == "__main__":
    main(*sys.argv[1:])
