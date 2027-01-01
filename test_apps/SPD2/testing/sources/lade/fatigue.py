"""An agent tires (2026-12-30, data/lade/testing-ideas.md, From EVIDENCE.md: An agent tires). The doubt on fatigue is
that a busy day may just be easy work. Here the area-day is held: pickups in the same area on the same day, the
place, customers and weather alike, compared by how far each was into its courier's day.

Each pickup of the model (importers.import_lade, the region's), its minutes against the model's forecast
(simulation.agent_view readings, leave-one-out, r 0.5 and 0.8, the window and area type read as the model reads them):
the log ratio. Its place in the courier's day, the courier's pickups that day before it (by the recorded pickup time).
Within each area-day with pickups at two or more places in their couriers' days, both taken less the area-day's mean:
the correlation of place with log ratio, and by band of place the mean log ratio less the area-day's (as a ratio) and
the share over r 0.8 less the area-day's. Above zero, later pickups run longer than their area-day's.

   py -m testing.sources.lade.fatigue lade     writes data/lade/prospectingclaude/fatigue.txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_lade as L
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "lade"
BANDS = ((0, 4), (5, 14), (15, 29), (30, 10 ** 6))      # pickups before it in the courier's day


def places():
    """{order: (courier, day, area, pickup time)} of the region's pickups."""
    import csv
    print("reading the pickups", file=sys.stderr, flush=True)
    out = {}
    with open(L.SOURCE, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"] == L.REGION and r["pickup_time"]:
                out[r["order_id"]] = (r["courier_id"], r["ds"], r["aoi_id"], L.at(r["pickup_time"]))
    return out


def main(*_):
    where = places()
    M = business.load_model(DATASET)
    value = {r.project: r.value for r in M["trace"] if r.step == "pickup" and r.metric == "minutes"
             and r.project in where and isinstance(r.value, (int, float)) and r.value > 0}
    day = defaultdict(list)
    for i in value:
        c, d, _, t = where[i]
        day[(c, d)].append((t, i))
    before = {}
    for xs in day.values():
        for k, (_, i) in enumerate(sorted(xs)):
            before[i] = k
    f = readings(M, "minutes", sorted((i, "pickup") for i in value), (0.5, 0.8), f"{DATASET} pickup minutes")
    cells = defaultdict(list)
    for i, y in value.items():
        if (i, "pickup") in f and f[(i, "pickup")][0] > 0:
            m, h = f[(i, "pickup")]
            _, d, a, _ = where[i]
            cells[(a, d)].append((before[i], math.log(y / m), beyond(y, h)))
    rows = []                                            # (place, place less the cell's, log ratio less, over less)
    for xs in cells.values():
        if len({p for p, _, _ in xs}) < 2:
            continue
        mp, mr, mo = st.mean(p for p, _, _ in xs), st.mean(r for _, r, _ in xs), st.mean(o for *_, o in xs)
        rows += [(p, p - mp, r - mr, o - mo) for p, r, o in xs]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"lade region {L.REGION}: {len(value)} pickups, {len(rows)} in area-days with pickups at two or more places "
        "in their couriers' days; each against its area-day")
    if len(rows) >= 100:
        r = st.correlation([x[1] for x in rows], [x[2] for x in rows])
        say(f"  place in the courier's day against the log ratio to the forecast, within area-days: correlation {r:+.3f}")
        for lo, hi in BANDS:
            v = [x for x in rows if lo <= x[0] <= hi]
            if len(v) >= 30:
                say(f"    {lo} to {hi if hi < 10 ** 6 else 'more'} before it ({len(v)}): "
                    f"{math.exp(st.mean(x[2] for x in v)):.3f} times the area-day's, over at r 0.8 "
                    f"{st.mean(x[3] for x in v):+.3f}")
    (results(DATASET) / "fatigue.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
