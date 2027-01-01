"""Readings reconciled (2026-12-30, data/lade/testing-ideas.md, From EVIDENCE.md: Readings reconciled). EVIDENCE.md
holds that independent records of the same work are not in these sources; here two are: the courier's recorded pickup
time, entered in the app, and the phone's GPS fix taken at the pickup (pickup_gps_time, its place), against the
package's own place (lng, lat). A fix far from the stop, or at another time than the recorded pickup, marks a pickup
time entered later or elsewhere.

Each pickup of the importer's region (importers.import_lade REGION, its rows as read there):

   reconcile   the share with a fix; the fix's distance from the stop (median, share beyond NEAR metres) and its time
               against the recorded pickup (share the same minute, share more than MINUTES apart either way)
   scored      the pickups in three groups, the fix agreeing (within NEAR metres and MINUTES), disagreeing, or
               missing; each group's pickup minutes against the model's forecast (simulation.agent_view readings,
               leave-one-out, at r 0.5 and 0.8, up to LIMIT pickups a group, evenly spaced): typical error and the
               share over r 0.8 (nominal 0.20). The first direct test of triangulation in the report: where the
               records agree, do the forecasts hold better?

   py -m testing.sources.lade.reconciled lade     writes data/lade/prospectingclaude/reconciled.txt"""

import csv
import math
import statistics as st
import sys
from datetime import datetime

import business
from importers import import_lade as L
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond, error

DATASET = "lade"
NEAR = 200                                               # metres from the stop a fix may be and agree
MINUTES = 5                                              # minutes from the recorded pickup a fix may be and agree
LIMIT = 2000                                             # pickups scored in each group


def metres(lng1, lat1, lng2, lat2):
    """The great-circle distance, in metres."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lng2 - lng1) / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


def fixes():
    """{order: (metres from the stop, minutes from the recorded pickup) or None where no fix}."""
    print("reading the pickups", file=sys.stderr, flush=True)
    out = {}
    with open(L.SOURCE, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"] != L.REGION or not r["pickup_time"]:
                continue
            try:
                d = metres(float(r["lng"]), float(r["lat"]), float(r["pickup_gps_lng"]), float(r["pickup_gps_lat"]))
                t = (datetime.fromisoformat(L.at(r["pickup_gps_time"])) -
                     datetime.fromisoformat(L.at(r["pickup_time"]))).total_seconds() / 60
                out[r["order_id"]] = (d, t)
            except (TypeError, ValueError):
                out[r["order_id"]] = None
    return out


def main(*_):
    found = fixes()
    have = [v for v in found.values() if v]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"lade region {L.REGION}: {len(found)} pickups, a GPS fix at the pickup on {len(have) / len(found):.0%}")
    if have:
        d = [x for x, _ in have]
        t = [y for _, y in have]
        say(f"  the fix's distance from the stop: median {st.median(d):.0f} m, beyond {NEAR} m on "
            f"{sum(x > NEAR for x in d) / len(d):.0%}, beyond 1 km on {sum(x > 1000 for x in d) / len(d):.0%}")
        say(f"  the fix's time against the recorded pickup: the same minute on {sum(abs(y) < 1 for y in t) / len(t):.0%}, "
            f"more than {MINUTES} minutes apart on {sum(abs(y) > MINUTES for y in t) / len(t):.0%} (fix earlier "
            f"{sum(y < -MINUTES for y in t) / len(t):.0%}, later {sum(y > MINUTES for y in t) / len(t):.0%})")
    M = business.load_model(DATASET)
    value = {r.project: r.value for r in M["trace"] if r.step == "pickup" and r.metric == "minutes"}
    group = {}
    for i, v in found.items():
        if i in value:
            group[i] = "missing" if v is None else "agreeing" if v[0] <= NEAR and abs(v[1]) <= MINUTES else "disagreeing"
    chosen = []
    for g in ("agreeing", "disagreeing", "missing"):
        ids = sorted(i for i, x in group.items() if x == g)
        chosen += ids if len(ids) <= LIMIT else [ids[k * len(ids) // LIMIT] for k in range(LIMIT)]
    f = readings(M, "minutes", [(i, "pickup") for i in chosen], (0.5, 0.8), f"{DATASET} pickup minutes")
    say(f"  pickup minutes against the model's forecast, by the fix (up to {LIMIT} a group): typical error, over at "
        "r 0.8 (nominal 0.20)")
    for g in ("agreeing", "disagreeing", "missing"):
        v = [(value[i], *f[(i, "pickup")]) for i in chosen if group[i] == g and (i, "pickup") in f]
        if len(v) < 30:
            say(f"    {g}: {len(v)}, too few")
            continue
        say(f"    {g} ({len(v)} of {sum(x == g for x in group.values())}): {st.median(error(y, m) for y, m, _ in v):.0%}, "
            f"over {sum(beyond(y, h) for y, _, h in v) / len(v):.2f}")
    # (2026-12-30, after the first run: the disagreeing 0.24 over against the agreeing 0.15) which disagreement, and
    # the disagreeing scored again with the fix's time as the pickup's, where the fix is the truer record
    dis = [i for i in chosen if group[i] == "disagreeing" and (i, "pickup") in f]
    for label, keep in ((f"far, beyond {NEAR} m, the time agreeing", lambda v: v[0] > NEAR and abs(v[1]) <= MINUTES),
                        (f"off the time by more than {MINUTES} minutes", lambda v: abs(v[1]) > MINUTES)):
        part = [i for i in dis if keep(found[i])]
        if len(part) < 30:
            say(f"    disagreeing, {label}: {len(part)}, too few")
            continue
        rows = [(value[i], *f[(i, "pickup")]) for i in part]
        say(f"    disagreeing, {label} ({len(part)}): {st.median(error(y, m) for y, m, _ in rows):.0%}, "
            f"over {sum(beyond(y, h) for y, _, h in rows) / len(rows):.2f}")
    timed = [(value[i] + found[i][1], *f[(i, "pickup")]) for i in dis if value[i] + found[i][1] > 0]
    if len(timed) >= 30:
        say(f"    disagreeing, the fix's time as the pickup's ({len(timed)}): "
            f"{st.median(error(y, m) for y, m, _ in timed):.0%}, over {sum(beyond(y, h) for y, _, h in timed) / len(timed):.2f}")
    (results(DATASET) / "reconciled.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
