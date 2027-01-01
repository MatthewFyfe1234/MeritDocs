"""Orders against administrations (2026-12-30, data/mimic-iv-hospital/testing-ideas.md, From EVIDENCE.md:
Specification before the work, Repetition fixed by the selection, Readings reconciled). A prescription specifies the
doses before they are given (hosp/prescriptions: doses_per_24_hrs from starttime to stoptime); the ward nurse records
each given (hosp/emar, Administered, tied to its order by pharmacy_id); the ICU records its drugs in icu/inputevents.

join: of the cut's admissions, how many emar administrations name a prescription (pharmacy_id) the prescriptions
   table holds, and how many prescriptions have one or more administrations. Read first, as the rest stand on it.
implied: each MAIN prescription with doses_per_24_hrs, its implied administrations (doses a day over its days) against
   those given; the share given within GIVEN of implied, fewer, more. Then each admission's ward doses step (the
   "doses" metric) against the model's forecast (simulation.agent_view readings, leave-one-out at r 0.5 and 0.8), by
   third of the admission's given over implied: the share over r 0.8 (nominal 0.20) and actual over forecast. A
   reconciliation in hindsight: whether the doses the orders fix explain the forecast's misses.
icu: for the admissions with an ICU stay (icu/icustays), the emar administrations timed within an ICU stay against
   those outside, and the inputevents rows, so the two records of what was given are read side by side: the share of
   ICU stays with emar records in them, and with inputevents.

   py -m testing.sources.mimic_iv.orders_given mimic-iv-hospital <join|implied|icu>
                                   writes data/mimic-iv-hospital/prospectingclaude/orders-given-<test>.txt"""

import math
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime

import business
from importers.common import slug
from importers.import_mimic_hospital import QUANTITY, admissions
from simulation import results
from simulation.agent_view import readings, units
from simulation.scoring import beyond
from testing.sources.mimic_iv.roles_scope import table

DATASET = "mimic-iv-hospital"
GIVEN = 0.2                                              # given within this share of implied counts as as ordered
LEAST = 30


def _t(x):
    return datetime.fromisoformat(x[:19]) if x else None


def prescribed(wanted):
    """{pharmacy_id: (admission, implied administrations or None)} for the MAIN prescriptions of the admissions."""
    print("reading hosp/prescriptions", file=sys.stderr, flush=True)
    out = {}
    for r in table("hosp/prescriptions"):
        if r["hadm_id"] not in wanted or r["drug_type"] != "MAIN" or not r["pharmacy_id"]:
            continue
        a, b = _t(r["starttime"]), _t(r["stoptime"])
        try:
            per = float(r["doses_per_24_hrs"])
        except ValueError:
            per = None
        implied = per * (b - a).total_seconds() / 86400 if per and a and b and b > a else None
        out[r["pharmacy_id"]] = (r["hadm_id"], implied)
    return out


def administered(wanted):
    """[(admission, pharmacy_id or "", time)] for the emar rows Administered in the admissions."""
    print("reading hosp/emar", file=sys.stderr, flush=True)
    return [(r["hadm_id"], r["pharmacy_id"], _t(r["charttime"])) for r in table("hosp/emar")
            if r["hadm_id"] in wanted and r["event_txt"] == "Administered"]


def join(wanted, say):
    rx, given = prescribed(wanted), administered(wanted)
    named = [p for _, p, _ in given if p]
    held = sum(p in rx for p in named)
    used = len({p for p in named if p in rx})
    say(f"{DATASET}: {len(wanted)} admissions of the cut; {len(given)} administrations, {len(named)} naming an order "
        f"(pharmacy_id), {held} of them an order prescriptions holds as MAIN ({held / max(len(given), 1):.0%} of all); "
        f"{used} of {len(rx)} MAIN prescriptions with one or more administrations ({used / max(len(rx), 1):.0%})")


def implied(wanted, say):
    rx, given = prescribed(wanted), administered(wanted)
    count = Counter(p for _, p, _ in given if p in rx)
    # emar covers part of the hospital (a third of the MAIN prescriptions have an administration): the admissions
    # with any order emar records given, and of those (2026-12-30, the reviewer's 1.3) every order, as within them a
    # prescription never given is one; then, as before, the orders given once or more
    covered = {rx[p][0] for p in count}
    on = {p for p, (h, x) in rx.items() if x and x >= 1 and h in covered}
    pairs = [(count[p], rx[p][1]) for p in on]
    if pairs:
        say(f"{DATASET}: {len(covered)} admissions with emar's administrations; their {len(pairs)} MAIN prescriptions "
            f"with doses a day and a span: never given {sum(g == 0 for g, _ in pairs) / len(pairs):.0%}; given within "
            f"{GIVEN:.0%} of implied {sum(abs(g - x) <= GIVEN * x for g, x in pairs) / len(pairs):.0%}, fewer "
            f"{sum(g < (1 - GIVEN) * x for g, x in pairs) / len(pairs):.0%}")
    kept = {p for p in on if count[p]}                   # an order never given is not on the ward
    pairs = [(count[p], rx[p][1]) for p in kept]
    if not pairs:
        say(f"{DATASET}: no prescription with implied administrations")
        return
    near = sum(abs(g - x) <= GIVEN * x for g, x in pairs)
    fewer = sum(g < (1 - GIVEN) * x for g, x in pairs)
    say(f"{DATASET}: {len(pairs)} MAIN prescriptions with doses a day and a span; given within {GIVEN:.0%} of implied "
        f"{near / len(pairs):.0%}, fewer {fewer / len(pairs):.0%}, more {1 - (near + fewer) / len(pairs):.0%}; median "
        f"given over implied {st.median(g / x for g, x in pairs):.2f}")
    by = defaultdict(lambda: [0.0, 0])                   # admission: [implied, given]
    for p in kept:
        h, x = rx[p]
        by[h][0] += x
        by[h][1] += count[p]
    share = {h: g / x for h, (x, g) in by.items() if x > 0}
    M = business.load_model(DATASET)
    job, team, n = re.fullmatch(r"(.+) \[(.+)\] step (\d+)", QUANTITY["doses"]).groups()
    step = slug(f"{job} {team} {n}")                     # the importer's step id (sid)
    value = {(i, s): v for i, s, _, _, v in units(M, "doses", [step], field=None) if i in share and v > 0}
    f = readings(M, "doses", sorted(value), (0.5, 0.8), f"{DATASET} doses")
    rows = sorted((share[i], beyond(v, f[(i, s)][1]), math.log(v / f[(i, s)][0]))
                  for (i, s), v in value.items() if (i, s) in f)
    if len(rows) < 3 * LEAST:
        say(f"  doses step: {len(rows)} admissions with a forecast, too few")
        return
    say(f"  doses step, {len(rows)} admissions, by third of given over implied: share over r 0.8 | actual over forecast")
    for t in range(3):
        part = rows[len(rows) * t // 3:len(rows) * (t + 1) // 3]
        say(f"    {part[0][0]:.2f} to {part[-1][0]:.2f}: {st.mean(o for _, o, _ in part):.2f} | "
            f"{math.exp(st.median(r for *_, r in part)):.2f}")


def icu(wanted, say):
    print("reading icu/icustays", file=sys.stderr, flush=True)
    stays = defaultdict(list)                            # admission: [(in, out, stay id)]
    for r in table("icu/icustays"):
        if r["hadm_id"] in wanted and r["intime"] and r["outtime"]:
            stays[r["hadm_id"]].append((_t(r["intime"]), _t(r["outtime"]), r["stay_id"]))
    given = administered(set(stays))
    within, outside, emar_in = 0, 0, set()
    for h, _, t in given:
        hit = next((sid for a, b, sid in stays[h] if t and a <= t <= b), None)
        within, outside = within + (hit is not None), outside + (hit is None)
        if hit:
            emar_in.add(hit)
    print("reading icu/inputevents", file=sys.stderr, flush=True)
    rows = Counter(r["stay_id"] for r in table("icu/inputevents") if r["hadm_id"] in stays)
    n = sum(len(v) for v in stays.values())
    both = sum(1 for v in stays.values() for *_, sid in v if sid in emar_in and rows[sid])
    say(f"{DATASET}: {len(stays)} admissions with {n} ICU stays; emar administrations within a stay {within}, outside "
        f"{outside}; stays with emar records {len(emar_in) / n:.0%}, with inputevents "
        f"{sum(rows[sid] > 0 for v in stays.values() for *_, sid in v) / n:.0%}, with both {both / n:.0%}")


TESTS = {"join": join, "implied": implied, "icu": icu}


def main(test="join"):
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    TESTS[test](set(admissions()), say)
    (results(DATASET) / f"orders-given-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
