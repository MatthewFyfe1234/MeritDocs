"""The intent as the contract (2026-12-30, data/washington/testing-ideas.md, SPD: Contract). Each firm files an
intent before its work, stating its terms (the expected start, the amount, the workers by trade, time and materials or
fixed, who hired it), and an affidavit after, stating what was delivered. The model reads none of these terms at a
trade's step (importers.import_washington reads the prime's intent at Close alone). Here, one term at a time, whether
the step runs otherwise against the model's forecast where the term was kept, changed or set one way rather than
another.

A unit is a trade's step done by one firm (simulation.agent_view units), its days against the model's forecast of it
(simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8: the forecast knows the past and the future, so it is
the yardstick, not what the agency could have known), with that firm's one affidavit naming the step's trades and the
one intent it reports under (data/washington/source/extract.json). By group: the median ratio of actual to forecast and
the share over r 0.8 (nominal 0.20); and each group against the first, within like units (the step, the contract type
and the quarter of the contract amount), the difference in mean log ratio weighted by the group's units in strata with
FEW or more of each, with a 95% interval over the strata (DRAWS resamples).

   changed   the contract kept or changed in delivery, three readings: the start against the expected start, on the
             intents filed before it only, so a start copied from the intent after the fact is not read (on time or
             earlier, 1 to 29 days later, 30 or more), the share starting on the expected day shown; the affidavit's
             amount against the intent's (within 5%, above, below); the workers reported against those planned (as
             planned, more, fewer)
   form      time and materials against fixed: also within each firm holding both, the median log ratio of its time and
             materials units less its fixed ones, with a sign test over the firms (Parkinson by the contract's form,
             the firm held)
   chain     the contract's place in the chain of hiring: the prime's own work, hired by the prime, hired by another
             firm, itself hired (2 or deeper), the hirer not named
   security  the project's bond waived, and its retainage waived (projects.csv), each yes against no
   required  the project's requirements on who may work: apprentice utilization required, women- and minority-owned
             utilization required, federally funded, each yes against no

   py -m testing.sources.washington.intents washington <test>
                                writes data/washington/prospectingclaude/intents-<test>.txt"""

import json
import math
import random
import statistics as st
import sys
from collections import defaultdict
from datetime import date

import business
from importers import import_washington as W
from simulation import results
from simulation.agent_view import readings, units
from simulation.scoring import beyond, sign_test

DATASET = "washington"
FEW = 5                                                  # units of each group a stratum needs
DRAWS = 200                                              # resamples of the strata for the interval
EVERY = 500_000                                          # rows between progress lines when reading a source file


def say_to(lines):
    return lambda s="": (print(s, flush=True), lines.append(s))


def days(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def scan(name, keep, take):
    """take(row) for each row of a source file that keep(row) holds, with progress on stderr."""
    print(f"reading {name}", file=sys.stderr, flush=True)
    for n, r in enumerate(W.rows(name), 1):
        if n % EVERY == 0:
            print(f"  {n:,} rows", file=sys.stderr, flush=True)
        if keep(r):
            take(r)


def found(M):
    """[(project id, step, firm's ubi, affidavit, intent, its id, project, actual days)] for each unit with its one
       affidavit and one intent, and the forecasts {(project, step): (at r 0.5, at r 0.8)}."""
    print("reading the importer's extract", file=sys.stderr, flush=True)
    P = json.loads(W.CACHE.read_text(encoding="utf-8"))["projects"]
    steps = {c[0] for c in W.COMPONENTS}
    out = []
    for p, s, _, _, value in units(M, "days", steps):
        o = P.get(p[1:])
        if o is None:
            continue
        mine = [a for a in o["affidavits"] if a["start"] and a["end"]
                and any(W.component(t) == s for t in a["trades"])]
        if len({a["ubi"] for a in mine}) != 1 or len(mine) != 1:
            continue
        a = mine[0]
        if a["intent"] in o["intents"]:
            out.append((p[1:], s, a["ubi"], a, o["intents"][a["intent"]], a["intent"], o, value))
    f = readings(M, "days", sorted({("p" + x[0], x[1]) for x in out}), (0.5, 0.8), f"{DATASET} expected days")
    return [x for x in out if ("p" + x[0], x[1]) in f], f


def quarters(rows):
    cuts = sorted(x[6]["values"]["contract amount"] or 0 for x in rows)
    return lambda a: sum((a or 0) > cuts[len(cuts) * q // 4] for q in (1, 2, 3))


def read(rows, f, group, order, say, title):
    """Each group's median ratio and share over r 0.8, and each against the first within like units."""
    quarter = quarters(rows)
    scored = []
    for x in rows:
        g = group(x)
        if g is None:
            continue
        m, h = f[("p" + x[0], x[1])]
        if m > 0:
            stratum = (x[1], x[6]["values"]["contract type"], quarter(x[6]["values"]["contract amount"]))
            scored.append((g, stratum, math.log(max(x[7], 0.5) / m), beyond(x[7], h)))
    say(f"{title} ({len(scored)} units)")
    for g in order:
        v = [s for s in scored if s[0] == g]
        if len(v) < 20:
            say(f"  {g}: {len(v)}, too few")
            continue
        say(f"  {g} ({len(v)}): median actual / forecast {math.exp(st.median(r for _, _, r, _ in v)):.2f}, over at "
            f"r 0.8 {sum(o for *_, o in v) / len(v):.2f}")
    strata = defaultdict(lambda: defaultdict(list))
    for g, s, r, _ in scored:
        strata[s][g].append(r)
    for g in order[1:]:
        used = [(len(c[g]), st.mean(c[g]) - st.mean(c[order[0]])) for c in strata.values()
                if len(c[g]) >= FEW and len(c[order[0]]) >= FEW]
        w = sum(n for n, _ in used)
        if len(used) < 3:
            say(f"  {g} against {order[0]}, within like units: {len(used)} strata with {FEW}+ of each, too few")
            continue
        est = lambda u: sum(n * d for n, d in u) / sum(n for n, _ in u)
        rng = random.Random(0)
        draws = sorted(est([rng.choice(used) for _ in used]) for _ in range(DRAWS))
        say(f"  {g} against {order[0]}, within like units ({len(used)} strata, {w} units): "
            f"{math.exp(est(used)):.2f} times ({math.exp(draws[int(0.025 * DRAWS)]):.2f} to "
            f"{math.exp(draws[int(0.975 * DRAWS)]):.2f})")


def changed(rows, f, say):
    def start(x):
        a, i = x[3], x[4]
        if not (i["expected"] and i["received"]) or i["received"] >= i["expected"]:
            return None                                  # filed on or after its expected start: perhaps copied
        late = days(i["expected"], a["start"])
        return "on time or earlier" if late <= 0 else "1 to 29 days later" if late < 30 else "30 or more later"
    exact = [x for x in rows if start(x) is not None]
    say(f"intents filed before their expected start: {len(exact)}, the start on the expected day on "
        f"{sum(x[3]['start'] == x[4]['expected'] for x in exact) / max(len(exact), 1):.0%}")
    read(rows, f, start, ["on time or earlier", "1 to 29 days later", "30 or more later"], say,
         "the start against the expected start")
    ids = {x[3]["id"] for x in rows}
    amount, workers = {}, defaultdict(float)
    scan("affidavits.csv", lambda r: r["id"] in ids,
         lambda r: amount.__setitem__(r["id"], W.number(r["contractamount"])))
    scan("affidavit-trades.csv", lambda r: r["id"] in ids,
         lambda r: workers.__setitem__(r["id"], workers[r["id"]] + (W.number(r["number_of_workers"]) or 0)))

    def money(x):
        a, i = amount.get(x[3]["id"]), x[4]["amount"]
        if not a or not i:
            return None
        return "within 5%" if 0.95 <= a / i <= 1.05 else "above" if a > i else "below"

    def crew(x):
        planned = sum(t["workers"] or 0 for t in x[4]["planned"])
        actual = workers.get(x[3]["id"])
        if not planned or not actual:
            return None
        return "as planned" if actual == planned else "more" if actual > planned else "fewer"
    read(rows, f, money, ["within 5%", "above", "below"], say, "the affidavit's amount against the intent's")
    read(rows, f, crew, ["as planned", "more", "fewer"], say, "the workers reported against those planned")


def form(rows, f, say):
    kind = lambda x: {"True": "time and materials", "False": "fixed"}.get(x[4]["time and materials"])
    read(rows, f, kind, ["fixed", "time and materials"], say, "the contract's form")
    by = defaultdict(lambda: ([], []))
    for x in rows:
        k, (m, _) = kind(x), f[("p" + x[0], x[1])]
        if k and m > 0:
            by[x[2]][k == "time and materials"].append(math.log(max(x[7], 0.5) / m))
    d = [st.median(b) - st.median(a) for a, b in by.values() if len(a) >= FEW and len(b) >= FEW]
    if len(d) < 5:
        say(f"  within firms holding both, {FEW}+ of each: {len(d)}, too few")
        return
    w, l = sum(x > 0 for x in d), sum(x < 0 for x in d)
    say(f"  within firms holding both ({len(d)}, {FEW}+ of each): time and materials against fixed "
        f"{math.exp(st.median(d)):.2f} times, slower for {w} and quicker for {l}, p {sign_test(w, l):.3g}")


def chain(rows, f, say):
    def depth(x):
        o, ubi, hirer = x[6], x[2], x[4]["hirer"]
        if ubi == o["prime"]:
            return "the prime's own"
        if not hirer:
            return "hirer not named"
        return "hired by the prime" if hirer == o["prime"] else "2 or deeper"     # hired by a firm itself hired
    read(rows, f, depth, ["hired by the prime", "the prime's own", "2 or deeper", "hirer not named"], say,
         "the contract's place in the chain of hiring")


def security(rows, f, say):
    kept = {x[0] for x in rows}
    terms = {}
    scan("projects.csv", lambda r: r["project_id"] in kept,
         lambda r: terms.__setitem__(r["project_id"], (r["bond_waived"], r["retainage_waived"])))
    # bond_waived true or false; retainage_waived Waived, No or (3 projects) Reduced, left out
    yes = lambda v: {"true": "waived", "waived": "waived", "false": "held", "no": "held"}.get((v or "").strip().lower())
    read(rows, f, lambda x: yes(terms.get(x[0], (None, None))[0]), ["held", "waived"], say, "the bond")
    read(rows, f, lambda x: yes(terms.get(x[0], (None, None))[1]), ["held", "waived"], say, "the retainage")


def required(rows, f, say):
    yes = lambda v: {"true": "required", "yes": "required", "false": "not", "no": "not"}.get(str(v or "").lower())
    for field, title in (("apprentice utilization required", "apprentice utilization"),
                         ("OMWBE utilization required", "women- and minority-owned utilization"),
                         ("federally funded", "federal funding")):
        read(rows, f, lambda x, k=field: yes(x[6]["values"].get(k)), ["not", "required"], say, title)


TESTS = {"changed": changed, "form": form, "chain": chain, "security": security, "required": required}


def main(test):
    M = business.load_model(DATASET)
    rows, f = found(M)
    lines = []
    say = say_to(lines)
    say(f"washington: {len(rows)} trades' steps done by one firm, with its one affidavit and its intent")
    TESTS[test](rows, f, say)
    (results(DATASET) / f"intents-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
