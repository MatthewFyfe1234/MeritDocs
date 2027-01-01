"""Maintenance against its schedule (2026-12-30, data/cincinnati-fleet/testing-ideas.md, From EVIDENCE.md: A
specification written before the work, A repair after maintenance as a forecast). Each maintenance order carries the
date the city's schedule set for it (datetime_pm_sched), written before the work.

plan: the schedule against the work done. Over every maintenance order with a scheduled date and a vehicle in at the
   shop (datetime_unit_in): the days from the scheduled date to the vehicle in, by band (8 or more early, within 7, 8 to
   60 late, over 60 late), and the share whose order was finished. Then the sampled visits' maintenance alone of its
   kind, its wait and work steps against the model's forecast (simulation.agent_view readings, leave-one-out at r 0.5
   and 0.8), by band: the share over r 0.8 (nominal 0.20) and actual over forecast.
repair-chance: the chance a repair follows within COMEBACK days of a maintenance finished (a reason the maintenance
   could bear on, the importer's NOT_COMEBACK left out), known when the maintenance ends. Over every vehicle's
   maintenance orders, each read leave-one-out from the others in its cell: the base rate, by the band, by the vehicle's
   use held (quarters of the meter reading and of the vehicle's orders a year), and by both; the Brier score of each,
   and the band's difference within the use cells (weighted by the late orders), as early maintenance may mark heavy
   use.

   py -m testing.sources.cincinnati_fleet.schedule cincinnati-fleet plan|repair-chance
                                   writes data/cincinnati-fleet/prospectingclaude/schedule-<test>.txt"""

import csv
import math
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import date

import business
from importers import import_cincinnati_fleet as C
from importers.common import number
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "cincinnati-fleet"
COMEBACK = C.COMEBACK
BANDS = ("8+ early", "within 7", "8 to 60 late", "over 60 late")


def band(d):
    return BANDS[0] if d <= -8 else BANDS[1] if d <= 7 else BANDS[2] if d <= 60 else BANDS[3]


def day(text):
    return date.fromisoformat(text[:10]) if text else None


def every():
    print("reading every work order", file=sys.stderr, flush=True)
    return list(csv.DictReader(open(C.ORDERS, encoding="utf-8")))


def plan(say):
    rows = every()
    late, done = Counter(), Counter()
    for r in rows:
        if C.kind(r) == "maintenance" and r["datetime_pm_sched"] and r["datetime_unit_in"]:
            b = band((day(r["datetime_unit_in"]) - day(r["datetime_pm_sched"])).days)
            late[b] += 1
            done[b] += r["work_order_status"] in C.FINISHED
    n = sum(late.values())
    say(f"{DATASET}: {n} maintenance orders scheduled and in at the shop; days from the scheduled date to the vehicle "
        f"in, by band (share finished):")
    for b in BANDS:
        say(f"  {b}: {late[b] / n:.0%} ({done[b] / max(late[b], 1):.0%} finished)")
    M = business.load_model(DATASET)
    _, visits, _ = C.read()
    banded = {}
    for v, orders in visits.items():
        mine = [r for r, _ in orders if C.kind(r) == "maintenance"]
        if v in M["selections"] and len(mine) == 1 and mine[0]["datetime_pm_sched"] and mine[0]["datetime_unit_in"]:
            r = mine[0]
            banded[v] = band((day(r["datetime_unit_in"]) - day(r["datetime_pm_sched"])).days)
    for s in ("wait", "work"):
        step = C.step("maintenance", s)
        value = {(r.project, r.step): r.value for r in M["trace"]
                 if r.step == step and r.metric == "days" and r.project in banded}
        f = readings(M, "days", sorted(value), (0.5, 0.8), f"{DATASET} days schedule")
        say(f"  the sample's maintenance {s}, by band: over at r 0.8 | actual over forecast, where both above 0")
        for b in BANDS:
            k = [x for x in value if banded[x[0]] == b and x in f]
            if len(k) < 20:
                say(f"    {b}: {len(k)}, too few")
                continue
            ratios = [math.log(value[x] / f[x][0]) for x in k if value[x] > 0 and f[x][0] > 0]
            say(f"    {b} ({len(k)}): {st.mean(beyond(value[x], f[x][1]) for x in k):.2f} | "
                + (f"{math.exp(st.median(ratios)):.2f}" if ratios else "-"))


def repair_chance(say):
    rows = every()
    last = max(day(r["datetime_open"]) for r in rows if r["datetime_open"])
    repairs = defaultdict(list)
    count = Counter()
    for r in rows:
        count[r["eq_equip_no"]] += 1
        why = (C.reason(r["reas_for_repair_desc"]) or "").upper()
        if r["job_type"] == "REPAIR" and r["datetime_out_service"] and why not in C.NOT_COMEBACK:
            repairs[r["eq_equip_no"]].append(day(r["datetime_out_service"]))
    span = defaultdict(list)
    for r in rows:
        if r["datetime_open"]:
            span[r["eq_equip_no"]].append(day(r["datetime_open"]))
    rate = {v: len(ds) / max((max(ds) - min(ds)).days / 365, 0.25) for v, ds in span.items()}
    found = []                                           # (band, meter, rate, 1 or 0)
    for r in rows:
        if C.kind(r) != "maintenance" or not (r["datetime_pm_sched"] and r["datetime_unit_in"] and r["datetime_finished"]):
            continue
        end = day(r["datetime_finished"])
        if (last - end).days < COMEBACK:
            continue
        hit = any(end < d <= date.fromordinal(end.toordinal() + COMEBACK) for d in repairs.get(r["eq_equip_no"], ()))
        meter = number(r["meter_1_reading"])
        found.append((band((day(r["datetime_unit_in"]) - day(r["datetime_pm_sched"])).days),
                      meter if meter and meter > 0 else None, rate.get(r["eq_equip_no"]), int(hit)))
    quarter = lambda xs: (lambda c: lambda x: None if x is None else sum(x > q for q in c))(
        st.quantiles([x for x in xs if x is not None], n=4))
    qm, qr = quarter([m for _, m, _, _ in found]), quarter([v for *_, v, _ in found])
    found = [(b, qm(m), qr(v), y) for b, m, v, y in found if m is not None and v is not None]
    say(f"{DATASET}: {len(found)} maintenance orders with a scheduled date, a meter and {COMEBACK} days after; a repair "
        f"followed {st.mean(y for *_, y in found):.1%}; by band:")
    for b in BANDS:
        ys = [y for x, *_, y in found if x == b]
        say(f"  {b}: {st.mean(ys):.1%} of {len(ys)}" if ys else f"  {b}: none")
    cells = {"base": lambda b, m, v: (), "band": lambda b, m, v: (b,), "use held": lambda b, m, v: (m, v),
             "band and use": lambda b, m, v: (b, m, v)}
    for name, key in cells.items():
        n, k = Counter(), Counter()
        for b, m, v, y in found:
            n[key(b, m, v)] += 1
            k[key(b, m, v)] += y
        brier = st.mean(((k[c] - y) / (n[c] - 1) - y) ** 2 for b, m, v, y in found
                        if (n[c := key(b, m, v)]) > 1)
        say(f"  Brier, {name} (leave-one-out): {brier:.4f}")
    use = defaultdict(lambda: defaultdict(list))
    for b, m, v, y in found:
        use[(m, v)][b].append(y)
    for b in BANDS:
        if b == BANDS[1]:
            continue
        pairs = [(c[b], c[BANDS[1]]) for c in use.values() if len(c[b]) >= 10 and len(c[BANDS[1]]) >= 10]
        w = sum(len(a) for a, _ in pairs)
        if w:
            say(f"  within use cells ({len(pairs)}): {b} less within 7, "
                f"{sum(len(a) * (st.mean(a) - st.mean(o)) for a, o in pairs) / w:+.1%}")


TESTS = {"plan": plan, "repair-chance": repair_chance}


def main(test="plan"):
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    TESTS[test](say)
    (results(DATASET) / f"schedule-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
