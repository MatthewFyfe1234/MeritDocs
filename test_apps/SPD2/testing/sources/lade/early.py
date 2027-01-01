"""The window's opening broken (2026-12-30, data/lade/testing-ideas.md, SPD: The window as the contract's term and a
qualification of time). The customer's window is a qualification of time on the pickup, set by a party: the step may
be done within it. Many pickups come before it opens. Read as a finding of its own: whether breaking it is a courier's
habit, or the place and day's, as a rule of the route or the customers of an area would make it.

Most area-days have one courier (a courier's area is their territory), so a courier is compared only with others on
the same area and day: the pickups of the importer's region (importers.import_lade REGION, its rows as read there) on
area-days with two or more couriers, early where picked up before the window's start, each taken less the early share
of the area-day's other couriers' pickups. Each courier with LEAST or more such pickups in each half of the dates (by
acceptance): the mean in the first half against the second, their rank correlation; and the spread of the couriers'
means over all their pickups. Each against SHUFFLES worlds with the couriers' names dealt among the pickups within each
area-day, so the place and day are kept and only the courier's identity is lost: the share of worlds at or above it.

   py -m testing.sources.lade.early lade     writes data/lade/prospectingclaude/early.txt
   py -m testing.sources.lade.early lade forecast     writes early-forecast.txt (see forecast)"""

import csv
import random
import statistics as st
import sys
from collections import defaultdict

from importers import import_lade as L
from simulation import results
from simulation.scoring import spearman

DATASET = "lade"
LEAST = 30                                               # compared pickups a courier needs in each half
SHUFFLES = 200


def pickups():
    """[(courier, accepted, early, (area, day))], read as the importer reads the region's rows."""
    out = []
    with open(L.SOURCE, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"] != L.REGION:
                continue
            accept, got, start = L.at(r["accept_time"]), L.at(r["pickup_time"]), L.at(r["time_window_start"])
            if accept and got and start and r["time_window_end"] and got >= accept:
                out.append((f"k{r['courier_id']}", accept, got < start, (r["aoi_id"], r["ds"])))
    return out


def compared(rows, who):
    """[(courier, accepted, early less the area-day's other couriers' share)] on area-days with two or more couriers,
       who the courier of each row (the real names, or dealt)."""
    cells = defaultdict(list)
    for k, (_, t, e, cell) in enumerate(rows):
        cells[cell].append((who[k], t, e))
    out = []
    for xs in cells.values():
        by = defaultdict(lambda: [0, 0])                 # courier -> [early, pickups]
        for c, _, e in xs:
            by[c][0] += e
            by[c][1] += 1
        if len(by) < 2:
            continue
        early, n = sum(e for _, _, e in xs), len(xs)
        for c, t, e in xs:
            out.append((c, t, e - (early - by[c][0]) / (n - by[c][1])))
    return out


def read(found, cut):
    """The couriers' rank correlation between halves, with LEAST or more in each, and the spread of their means."""
    halves, own = defaultdict(lambda: ([], [])), defaultdict(list)
    for c, t, x in found:
        halves[c][t >= cut].append(x)
        own[c].append(x)
    pairs = [(st.mean(a), st.mean(b)) for a, b in halves.values() if len(a) >= LEAST and len(b) >= LEAST]
    rho = spearman([x for x, _ in pairs], [y for _, y in pairs]) if len(pairs) >= 5 else None
    many = [st.mean(v) for v in own.values() if len(v) >= 2 * LEAST]
    return rho, len(pairs), (st.pstdev(many) if len(many) >= 5 else None), len(many)


def main(*_):
    rows = pickups()
    print(f"{len(rows)} pickups read", file=sys.stderr, flush=True)
    cut = sorted(t for _, t, _, _ in rows)[len(rows) // 2]
    real = [c for c, *_ in rows]
    found = compared(rows, real)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    rate = sum(e for _, _, e, _ in rows) / len(rows)
    cells = defaultdict(set)
    for c, _, _, cell in rows:
        cells[cell].add(c)
    say(f"lade region {L.REGION}: {len(rows)} pickups, picked up before the window opens on {rate:.1%}; "
        f"{sum(len(v) == 1 for v in cells.values()) / len(cells):.0%} of {len(cells)} area-days with one courier; "
        f"{len(found)} pickups on area-days with two or more, each against the area-day's other couriers")
    rho, n, spread, m = read(found, cut)
    by_cell = defaultdict(list)
    for k, (*_, cell) in enumerate(rows):
        by_cell[cell].append(k)
    rng, high_rho, high_spread = random.Random(0), 0, 0
    for k in range(SHUFFLES):
        dealt = list(real)
        for ks in by_cell.values():
            names = [real[j] for j in ks]
            rng.shuffle(names)
            for j, c in zip(ks, names):
                dealt[j] = c
        r, _, s, _ = read(compared(rows, dealt), cut)
        high_rho += r is not None and rho is not None and r >= rho
        high_spread += s is not None and spread is not None and s >= spread
        if (k + 1) % 20 == 0:
            print(f"  worlds {k + 1} of {SHUFFLES}", file=sys.stderr, flush=True)
    say(f"  couriers' early share against the area-day's others, first half against second ({n} couriers with {LEAST}+ "
        f"in each): rank correlation {'-' if rho is None else f'{rho:+.2f}'}; at or above it in {high_rho} of "
        f"{SHUFFLES} worlds with the names dealt within area-days")
    if spread is not None:
        say(f"  spread of the couriers' means ({m} couriers with {2 * LEAST}+): standard deviation {spread:.3f}; at or "
            f"above it in {high_spread} of {SHUFFLES} worlds")
    (results(DATASET) / "early.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


K = 20                                                   # the courier's pickups weighted against the area's, h / (h + K)


def forecast():
    """The window's opening as the term, the courier as a context (2026-12-30, after the habit held between halves,
       +0.89, and the window's end proved no term, met on 100%). The chance a pickup comes before the window opens,
       forecast at acceptance from the pickups accepted before it alone, in time order: the share early over all
       earlier pickups; over the area's (aoi); and the area's mixed with the courier's own earlier pickups, the
       courier's share weighted h / (h + K), h their earlier pickups. The Brier score of each and its skill against
       the overall share, over all and for the pickups whose courier had 50 or more before."""
    rows = sorted(pickups(), key=lambda r: r[1])
    print(f"{len(rows)} pickups read", file=sys.stderr, flush=True)
    # (2026-12-30, a review: the courier added nothing beyond the area, 0.031 against 0.033, as a courier's area
    # carries the courier) also where the area does not: the area-days with two or more couriers, and the pickups of a
    # courier with 50+ before, under half of them in this area
    several = defaultdict(set)
    for c, _, _, cell in rows:
        several[cell].add(c)
    n, early = 0, 0
    area, courier = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    here = defaultdict(int)                              # (courier, area): earlier pickups
    scored = []                    # (early, overall, area, with the courier, courier's h, shared area-day, away)
    for k, (c, _, e, (aoi, day)) in enumerate(rows):
        if k % 200_000 == 0:
            print(f"  pickup {k:,} of {len(rows):,}", file=sys.stderr, flush=True)
        if n >= 1000:
            base = early / n
            a = (area[aoi][0] + K * base) / (area[aoi][1] + K)
            h = courier[c][1]
            mine = courier[c][0] / h if h else a
            scored.append((e, base, a, (h * mine + K * a) / (h + K), h, len(several[(aoi, day)]) >= 2,
                           h >= 50 and here[(c, aoi)] < h / 2))
        n, early = n + 1, early + e
        area[aoi][0] += e
        area[aoi][1] += 1
        courier[c][0] += e
        courier[c][1] += 1
        here[(c, aoi)] += 1
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"lade region {L.REGION}: {len(scored)} pickups forecast at acceptance, the chance of picking up before the "
        f"window opens; Brier (skill against the overall share)")
    for label, part in (("all", scored), ("couriers with 50+ before", [r for r in scored if r[4] >= 50]),
                        ("area-days with two or more couriers", [r for r in scored if r[5]]),
                        ("couriers with 50+ before, under half in this area", [r for r in scored if r[6]])):
        if len(part) < 100:
            continue
        b = [st.mean((r[j] - r[0]) ** 2 for r in part) for j in (1, 2, 3)]
        say(f"  {label} (n {len(part)}, early {st.mean(r[0] for r in part):.1%}): overall {b[0]:.4f} | the area "
            f"{b[1]:.4f} ({1 - b[1] / b[0]:+.3f}) | the area and the courier {b[2]:.4f} ({1 - b[2] / b[0]:+.3f})")
    (results(DATASET) / "early-forecast.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != DATASET]     # the dataset named first, for the suite's folders
    forecast() if args == ["forecast"] else main()
