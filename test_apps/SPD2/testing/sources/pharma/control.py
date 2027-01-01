"""Control as corrective action (2026-12-30, data/pharma/testing-ideas.md, Control: Corrective action recorded). The
operator changes the press's speed while it runs, recorded every 10 seconds in the time series: the Control
definition's corrective action, in the records. An early correction is a new running speed, held HOLD readings, in the
first EARLY readings of production (the press counting good tablets, as importers.import_pharma splits the steps).

   follow    whether early corrections follow a deviation the forecast flagged: batches whose start-up ran past the
             model's r 0.8 forecast of it (simulation.agent_view readings, leave-one-out) against those within it,
             the share with an early correction, within each product, weighted by the flagged batches
   foretell  whether early corrections foretell the quality result: batches with one against those without, within
             each product, the share failing on quality (dissolution minimum under DISSOLUTION, or yield under
             YIELD) and the median dissolution minimum, weighted by the batches with one. Quality is not a metric the
             model forecasts, so read directly from Laboratory.csv

   py -m testing.sources.pharma.control pharma follow|foretell [speed|fill|compression] [step]
                                        writes data/pharma/prospectingclaude/control-<test>[-<setting>][-<step>].txt
                                        (step, the least change counted, a share: 0.02 for 2%)"""

import csv
import statistics as st
import sys
from collections import defaultdict

import business
from importers.import_pharma import SERIES, SOURCE
from importers.common import number
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "pharma"
EARLY = 360                                              # readings, an hour of production
HOLD = 6                                                 # readings a new speed is held to count, a minute
DISSOLUTION, YIELD = 80, 95


SETTINGS = {"speed": "tbl_speed", "fill": "tbl_fill", "compression": "main_comp"}


def corrected(setting="speed", step=0.0, sizes=None):
    """{batch: whether its setting changed in its first EARLY readings of production, the press running}, from the
       series: a new value held HOLD readings or more, against the value held before it, so the press ramping back up
       after a stop (23.7, 84.4 between steady 100s) is no correction. The setting the running speed, or (2026-12-30,
       after an early speed correction came on only 4 batches) the fill depth (tbl_fill) or the main compression
       force (main_comp), the operator's usual adjustments; the compression is the force measured, so a value held a
       minute may be drift as well as a setting changed: the share of batches corrected shows which. With step
       (2026-12-30, after fill and compression came on 617 and 396 of 1,005 batches, too many for corrections), only a
       new value more than that share from the one held counts; sizes, a list, collects every change's relative size."""
    column = SETTINGS[setting]
    found, state = {}, {}
    paths = sorted(SERIES.glob("*.csv"), key=lambda p: int(p.stem))
    for n, path in enumerate(paths):
        print(f"series {path.stem} ({n + 1} of {len(paths)})", file=sys.stderr, flush=True)
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                b = r["batch"]
                s = state.setdefault(b, {"started": False, "seen": 0, "held": None, "last": None, "run": 0})
                found.setdefault(b, False)
                if not s["started"]:
                    s["started"] = (number(r["produced"]) or 0) > 0
                    if not s["started"]:
                        continue
                if s["seen"] >= EARLY:
                    continue
                s["seen"] += 1
                value = number(r[column])
                if (number(r["tbl_speed"]) or 0) > 0 and value is not None:
                    s["run"] = s["run"] + 1 if value == s["last"] else 1
                    s["last"] = value
                    if s["run"] == HOLD:                 # a value held: the first sets the level, a new one corrects it
                        if s["held"] is not None and value != s["held"]:
                            size = abs(value - s["held"]) / abs(s["held"]) if s["held"] else float("inf")
                            if sizes is not None:
                                sizes.append(size)
                            if size > step:
                                found[b] = True
                        s["held"] = value
    return found


def quality():
    """{batch: (product, dissolution minimum, failed on quality)}, from Laboratory.csv."""
    with open(SOURCE / "Laboratory.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    out = {}
    for r in rows:
        d, y = number(r["dissolution_min"]), number(r["batch_yield"])
        if d is not None and y is not None:
            out[r["batch"]] = (r["code"], d, d < DISSOLUTION or y < YIELD)
    return out


def weighted(cells):
    """Within products, flagged less the rest of a mean, weighted by the flagged; (difference, flagged counted)."""
    used = [(a, b) for a, b in cells.values() if a and b]
    w = sum(len(b) for _, b in used)
    return (sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w, w) if w else (None, 0)


def follow(fixed, q, say):
    M = business.load_model(DATASET)
    keys = [(i, "start-up") for i in sorted(M["selections"]) if i in fixed]
    f = readings(M, "hours", keys, (0.8,), f"{DATASET} start-up hours")
    hours = defaultdict(float)
    for r in M["trace"]:
        if r.step == "start-up" and r.metric == "hours" and isinstance(r.value, (int, float)):
            hours[r.project] += r.value
    cells = defaultdict(lambda: ([], []))
    for (i, _), (h,) in f.items():
        if i in q:
            cells[q[i][0]][int(beyond(hours[i], h))].append(fixed[i])   # beyond gives 0.0 or 1.0
    flagged = sum(len(b) for _, b in cells.values())
    diff, w = weighted(cells)
    say(f"follow: {len(f)} batches with a start-up forecast, {flagged} past its r 0.8 forecast")
    say(f"  with an early correction, past less within, within products ({w} past in products with both): "
        f"{'-' if diff is None else f'{diff:+.3f}'}")


def foretell(fixed, q, say):
    fail, dmin = defaultdict(lambda: ([], [])), defaultdict(lambda: ([], []))
    for i, c in fixed.items():
        if i in q:
            code, d, failed = q[i]
            fail[code][c].append(failed)
            dmin[code][c].append(d)
    n = sum(c for c in fixed.values())
    a, w = weighted(fail)
    used = [(x, y) for x, y in dmin.values() if x and y]
    wd = sum(len(y) for _, y in used)
    b = sum(len(y) * (st.median(y) - st.median(x)) for x, y in used) / wd if wd else None
    say(f"foretell: {n} of {len(fixed)} batches with an early correction")
    say(f"  within products ({w} corrected in products with both): failing on quality, corrected less not "
        f"{'-' if a is None else f'{a:+.3f}'}; median dissolution minimum, corrected less not "
        f"{'-' if b is None else f'{b:+.2f}'} points")


TESTS = {"follow": follow, "foretell": foretell}


def main(test, setting="speed", step="0"):
    step, sizes = float(step), []
    fixed, q = corrected(setting, step, sizes), quality()
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"pharma: an early correction, a new {setting} ({SETTINGS[setting]}) held {HOLD} readings in the first {EARLY} "
        "of production" + (f", more than {step:.0%} from the value before" if step else ""))
    if sizes:
        z = sorted(x for x in sizes if x != float("inf"))
        say(f"  every new value held, its change from the one before ({len(sizes)}): quartiles {z[len(z) // 4]:.1%}, "
            f"{z[len(z) // 2]:.1%}, {z[3 * len(z) // 4]:.1%}; over 2% {sum(x > 0.02 for x in z) / len(z):.0%}, over 5% "
            f"{sum(x > 0.05 for x in z) / len(z):.0%}; batches counted corrected {sum(fixed.values())}")
    TESTS[test](fixed, q, say)
    name = f"control-{test}" + ("" if setting == "speed" else f"-{setting}") + (f"-{step:g}" if step else "")
    (results(DATASET) / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
