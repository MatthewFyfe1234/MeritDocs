"""Washington public works: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting
washington-...). Each one question, read from the importer's extract (data/washington/RATIONALE.md), so that a project
the importer leaves out is still counted, or from the projects file where the extract does not hold the field."""

import csv
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import date

from business import DATA
from simulation.prospecting import pct

SOURCE = DATA / "washington" / "source"
LEAST = 50                                               # projects a group needs to be shown
NOTICE_FROM = 35_000                                     # dollars over which a notice is required (RCW 60.28.051)
SHUFFLES = 200
REQUIRED = 0.15                                         # apprentices' share of the hours (RCW 39.04.320)


def _projects():
    return json.loads((SOURCE / "extract.json").read_text(encoding="utf-8"))["projects"]


def _days(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def _quartiles(xs):
    a, b, c = st.quantiles(xs, n=4)
    return f"median {b:.0f} days (quartiles {a:.0f} and {c:.0f})"


def _dated(o):
    return [a for a in o["affidavits"] if a["start"] and a["end"]]


def yearly():
    """Whether a firm's several affidavits on one project are yearly reports of one spell of work, as unit-priced
       contracts must file (MRSC, Project Closeout), or separate spells: each affidavit after the firm's first against
       the one before it, by start, by contract type. Yearly: it starts within a week of the last one's end, and that
       end is the turn of the year or the span about a year. Else overlapping it, following it within a week, or
       after a gap."""
    found, firms, repeat = defaultdict(Counter), Counter(), Counter()
    for o in _projects().values():
        kind = o["values"]["contract type"].strip("*") or "not given"
        by = defaultdict(list)
        for a in _dated(o):
            by[a["ubi"]].append((a["start"], a["end"]))
        for spans in by.values():
            firms[kind] += 1
            repeat[kind] += len(spans) > 1
            spans.sort()
            for (s0, e0), (s1, e1) in zip(spans, spans[1:]):
                gap = _days(e0, s1)
                turn = e0[5:] >= "12-25" or e0[5:] <= "01-07"
                about = 330 <= _days(s0, e0) <= 400
                found[kind]["yearly" if -7 <= gap <= 7 and (turn or about) else "same dates" if (s0, e0) == (s1, e1)
                            else "overlapping" if gap < 0 else "following" if gap <= 7 else "after a gap"] += 1
    kinds = ("yearly", "following", "after a gap", "overlapping", "same dates")
    every = sum(found.values(), Counter())
    n = sum(every.values())
    print(f"washington: {sum(firms.values())} firms on projects, {pct(sum(repeat.values()) / sum(firms.values()))} with "
          f"several dated affidavits; {n} affidavits after a firm's first: "
          + ", ".join(f"{k} {pct(every[k] / n)}" for k in kinds))
    for kind, c in sorted(found.items(), key=lambda kv: -sum(kv[1].values())):
        m = sum(c.values())
        if m >= LEAST:
            print(f"  {kind}: {pct(repeat[kind] / firms[kind])} of {firms[kind]} firms, {m} later affidavits: "
                  + ", ".join(f"{k} {pct(c[k] / m)}" for k in kinds))


def notice():
    """Where the notice of completion is filed and what it waits for. Its share by contract amount, the law requiring
       it over $35,000, and by award year; its days from the last firm's completion and from the last affidavit, the
       one it follows more closely being the likelier gate; and, over $35,000, the share within 45 and 60 days of
       the last completion, by agency category."""
    P = _projects()
    bands, years = defaultdict(list), defaultdict(list)
    after_work, after_filing, by = [], [], defaultdict(list)
    for o in P.values():
        amount = o["values"]["contract amount"]
        band = ("not given" if amount is None else f"to ${NOTICE_FROM:,}" if amount <= NOTICE_FROM
                else "to $350,000" if amount <= 350_000 else "to $1,000,000" if amount <= 1e6 else "over $1,000,000")
        bands[band].append(bool(o["notice"]))
        if amount is not None and amount > NOTICE_FROM:
            years[o["award"][:4]].append(bool(o["notice"]))
        ends = [a["end"] for a in _dated(o)]
        filed = [a["received"] for a in o["affidavits"] if a["received"]]
        if o["notice"] and ends and filed:
            w, f = _days(max(ends), o["notice"]), _days(max(filed), o["notice"])
            after_work.append(w)
            after_filing.append(f)
            by[o["values"]["agency category"]].append(w)
    print(f"washington: the notice of completion on {pct(sum(bool(o['notice']) for o in P.values()) / len(P))} of "
          f"{len(P)} projects")
    for name, groups in (("contract amount", bands), ("award year, over $35,000", years)):
        print(f"  by {name}: " + ", ".join(f"{k} {pct(sum(v) / len(v))} of {len(v)}" for k, v in sorted(groups.items())
                                          if len(v) >= LEAST))
    print(f"  {len(after_work)} notices: after the last completion {_quartiles(after_work)}; after the last affidavit "
          f"{_quartiles(after_filing)}; before the last completion {pct(sum(x < 0 for x in after_work) / len(after_work))}"
          f", before the last affidavit {pct(sum(x < 0 for x in after_filing) / len(after_filing))}; within 7 days after "
          f"the last affidavit {pct(sum(0 <= x <= 7 for x in after_filing) / len(after_filing))}")
    print(f"  within 45 days of the last completion {pct(sum(x <= 45 for x in after_work) / len(after_work))}, 60 "
          f"{pct(sum(x <= 60 for x in after_work) / len(after_work))}")
    for k, xs in sorted(by.items(), key=lambda kv: -len(kv[1]))[:10]:
        if len(xs) >= LEAST:
            print(f"    {k or 'not given'} ({len(xs)}): {_quartiles(xs)}")


def apprentices():
    """Whether the apprentice requirement is met, and whether it shapes the work: the apprentices' share of the hours
       (the projects file's final hours) where 15% is required and where it is not, by contract amount, and how many
       land just above the 15% against just below. SNN: a rule as an outcome, and a threshold's pull."""
    rows = []
    kept = _projects()
    csv.field_size_limit(10 ** 9)
    with open(SOURCE / "projects.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            total = float(r["final_total_hours"] or 0)
            if r["project_id"] in kept and total > 0:
                rows.append((r["apprentice_utilization"] == "true", float(r["contract_total_amt"] or 0),
                             float(r["final_apprentice_hours"] or 0) / total))
    print(f"washington: {len(rows)} of {len(kept)} projects with final hours")
    for required in (True, False):
        for low, high, name in ((0, 1e6, "under $1,000,000"), (1e6, 2e6, "$1,000,000 to $2,000,000"),
                                (2e6, 1e99, "over $2,000,000")):
            xs = [s for q, a, s in rows if q == required and low <= a < high]
            if len(xs) >= LEAST:
                print(f"  {'required' if required else 'not required'}, {name} ({len(xs)}): median share "
                      f"{pct(st.median(xs))}, none {pct(sum(x == 0 for x in xs) / len(xs))}, 15% or more "
                      f"{pct(sum(x >= REQUIRED for x in xs) / len(xs))}; from 13 to 15% "
                      f"{sum(REQUIRED - 0.02 <= x < REQUIRED for x in xs)}, from 15 to 17% "
                      f"{sum(REQUIRED <= x < REQUIRED + 0.02 for x in xs)}")


def _component_hours(a):
    """The components an affidavit reports work on."""
    from importers.import_washington import component
    return {component(t) for t in a["trades"]}


def _gap(rows, seed=0):
    """rows [(stratum, group True or False, value)]: the group's mean less the others' within each stratum holding
       both, weighted by the two counts' harmonic share; the strata and the group's rows read; and the share of
       SHUFFLES shuffles of the groups within the strata giving a gap as wide either way (p)."""
    import random
    strata = defaultdict(list)
    for s, g, y in rows:
        strata[s].append((g, y))
    strata = [v for v in strata.values() if 0 < sum(g for g, _ in v) < len(v)]
    if not strata:
        return None, 0, 0, None

    def gap(sets):
        top = weight = 0.0
        for v in sets:
            a, b = [y for g, y in v if g], [y for g, y in v if not g]
            w = len(a) * len(b) / len(v)
            top, weight = top + w * (sum(a) / len(a) - sum(b) / len(b)), weight + w
        return top / weight
    real, rng, beat = gap(strata), random.Random(seed), 0
    for n in range(SHUFFLES):
        if n % 50 == 0:
            print(f"  shuffles {n} of {SHUFFLES}", file=sys.stderr, flush=True)
        dealt = []
        for v in strata:
            gs = [g for g, _ in v]
            rng.shuffle(gs)
            dealt.append([(g, y) for g, (_, y) in zip(gs, v)])
        beat += abs(gap(dealt)) >= abs(real)
    return real, len(strata), sum(g for v in strata for g, _ in v), (beat + 1) / (SHUFFLES + 1)


def together():
    """Whether firms that have worked together before do better together. Each subcontractor's work on a project (the
       intents name who hired whom), its days against the model's forecast (simulation.outcomes residuals, the mean
       over the components it did alone) and its days from finishing to its affidavit, on projects it started from
       2021 on, the history read from 2019, every kind of project: hired by a firm it had worked for before against
       one it had not. Compared within the same subcontractor and year, so a busy or quick firm is not read as a
       familiar one, then within the same hirer and year; and by the number of projects together before. The gap
       against the same with familiar and new dealt at random within each stratum. SNN: the network's ties."""
    import math
    from simulation.outcomes import load, residuals
    P = _projects()
    jobs = []                                            # (start, subcontractor, hirer, project, its affidavits)
    for pid, o in P.items():
        by = defaultdict(list)
        for a in _dated(o):
            i = o["intents"].get(a["intent"])
            if i and i["hirer"] and i["hirer"] != a["ubi"]:
                by[a["ubi"], i["hirer"]].append(a)
        jobs += [(min(a["start"] for a in xs), u, h, pid, xs) for (u, h), xs in by.items()]
    jobs.sort(key=lambda j: j[:4])
    alone = defaultdict(dict)                            # project: {component: residual}, one firm's alone
    for p, s, _, e in residuals(load("washington"), "washington"):
        alone[p[1:]][s] = e
    seen, rows = Counter(), []
    for start, u, h, pid, xs in jobs:
        k = seen[u, h]                                   # projects the two started together before this one
        seen[u, h] += 1
        if start < "2021" or pid not in alone:
            continue
        mine = set().union(*map(_component_hours, xs))
        es = [alone[pid][c] for c in mine if c in alone[pid]]
        late = [_days(a["end"], a["received"]) for a in xs if a["received"]]
        late = [d for d in late if d >= 0]
        rows.append((u, h, start[:4], k, sum(es) / len(es) if es else None, math.log1p(max(late)) if late else None))
    print(f"washington: {len(rows)} subcontracts started from 2021 on the projects modelled, "
          f"{pct(sum(r[3] > 0 for r in rows) / len(rows))} with a hirer worked for before (since 2019)")
    for name, at in (("days against the forecast", 4), ("days from finishing to the affidavit", 5)):
        xs = [r for r in rows if r[at] is not None]
        print(f"  {name}, familiar hirer against new:")
        for held, key in (("subcontractor", 0), ("hirer", 1)):
            g, strata, n, p = _gap([((r[key], r[2]), r[3] > 0, r[at]) for r in xs])
            print(f"    within the same {held} and year: " + ("none to compare" if g is None else
                  f"{math.exp(g) - 1:+.1%} ({n} familiar, in {strata} strata; p {p:.3f})"))
        mean = defaultdict(list)                         # each less its subcontractor's year, by projects together
        for r in xs:
            mean[r[0], r[2]].append(r[at])
        bands = defaultdict(list)
        for r in xs:
            v = mean[r[0], r[2]]
            if len(v) > 1:
                b = "none" if r[3] == 0 else "1" if r[3] == 1 else "2 to 4" if r[3] < 5 else "5 or more"
                bands[b].append(r[at] - sum(v) / len(v))
        print("    by projects together before, against the subcontractor's own year: "
              + ", ".join(f"{b} {math.exp(sum(v) / len(v)) - 1:+.1%} ({len(v)})" for b in
                          ("none", "1", "2 to 4", "5 or more") if len(v := bands[b]) >= LEAST))


def last_affidavit():
    """Who holds up the collecting of affidavits, which the retainage waits for. On each project modelled, the firm
       filing last: how often it is the prime, or the last to finish its work; by component, how often a firm on it
       files last against its chance were each of the project's firms as likely; whether firms' lateness (days from
       finishing to filing) is their own, its rank correlation between random halves of the projects against the
       firms shuffled; and the days the last affidavit would come sooner if no firm took longer than the median firm
       to file. SNN: the constraint, and whose it is."""
    import math
    import random
    from simulation.outcomes import MIN, half, load
    from simulation.scoring import shown, spearman
    P, kept = _projects(), load("washington")["selections"]
    last = Counter()
    seen, expect, hits = Counter(), Counter(), Counter()
    rows, cases = [], []                                 # (firm, project, log lateness); each project's [(end, filed)]
    for p in kept:
        o = P[p[1:]]
        firms = {}                                       # firm: [last end, last filed, components]
        for a in _dated(o):
            if a["received"] and _days(a["end"], a["received"]) >= 0:
                f = firms.setdefault(a["ubi"], ["", "", set()])
                f[0], f[1] = max(f[0], a["end"]), max(f[1], a["received"])
                f[2] |= _component_hours(a)
        if len(firms) < 2:
            continue
        filed = max(f[1] for f in firms.values())
        late = [u for u, f in firms.items() if f[1] == filed]
        share = 1 / len(late)                            # shared where several file the same day
        last["projects"] += 1
        last["prime"] += share * (o["prime"] in late)
        last["prime by chance"] += (o["prime"] in firms) / len(firms)
        finish = max(f[0] for f in firms.values())
        last["last to finish"] += share * sum(firms[u][0] == finish for u in late)
        for u, f in firms.items():
            rows.append((u, p, math.log1p(_days(f[0], f[1]))))
            for c in f[2]:
                seen[c] += 1
                expect[c] += 1 / len(firms)
                hits[c] += share * (u in late)
        cases.append([(f[0], f[1]) for f in firms.values()])
    n = last["projects"]
    print(f"washington: {n} projects with two or more firms' affidavits dated; the last to file is the prime on "
          f"{pct(last['prime'] / n)} (by chance {pct(last['prime by chance'] / n)}), and a firm that also finished last "
          f"on {pct(last['last to finish'] / n)}")
    print("  filing last, by component, against its chance: " + ", ".join(
        f"{c} {hits[c] / expect[c]:.2f} ({seen[c]})" for c in sorted(seen, key=lambda c: -hits[c] / expect[c])
        if seen[c] >= 2 * LEAST))

    def agreement(rows):
        halves = (defaultdict(list), defaultdict(list))
        for u, p, y in rows:
            halves[half(p)][u].append(y)
        both = [u for u in halves[0] if len(halves[0][u]) >= MIN and len(halves[1][u]) >= MIN]
        return spearman([st.median(halves[0][u]) for u in both], [st.median(halves[1][u]) for u in both]), len(both)
    real, firms = agreement(rows)
    rng, us, beat = random.Random(0), [r[0] for r in rows], 0
    for k in range(SHUFFLES):
        if k % 50 == 0:
            print(f"  shuffles {k} of {SHUFFLES}", file=sys.stderr, flush=True)
        rng.shuffle(us)
        beat += agreement([(u, p, y) for u, (_, p, y) in zip(us, rows)])[0] >= real
    print(f"  a firm's lateness between random halves of the projects: {shown(real)} over {firms} firms with {MIN}+ in "
          f"each (p {(beat + 1) / (SHUFFLES + 1):.3f})")
    typical = st.median(math.expm1(y) for *_, y in rows)
    from datetime import timedelta
    day = date.fromisoformat
    sooner = [(day(max(f for _, f in c)) - max(min(day(f), day(e) + timedelta(days=round(typical))) for e, f in c)).days
              for c in cases]
    wait = [_days(max(e for e, _ in c), max(f for _, f in c)) for c in cases]
    print(f"  a firm files a median {typical:.0f} days after finishing; were none to take longer, the last affidavit "
          f"would come {_quartiles(sooner)} sooner, on a wait of {_quartiles(wait)} from the last completion")


def limits():
    """Whether amounts and shares gather at the rules' limits. Contract amounts, every project awarded from 2019: the
       count in each $10,000 about $350,000, under which a small works contract need not be advertised, and in each
       $100,000 about $1 million and $2 million, with each count over the one before it, so a fall at the limit reads
       against the falls either side and at other round numbers; exact multiples of $10,000, a figure rounded, apart.
       And where 15% apprentices is required, the projects at each point of share from 5 to 25%. SNN: a rule shaping
       the work."""
    amounts, rounded, shares = defaultdict(list), 0, []
    csv.field_size_limit(10 ** 9)
    with open(SOURCE / "projects.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if not "2019" <= r["award_date"][:4] <= "2024":
                continue
            amount, total = float(r["contract_total_amt"] or 0), float(r["final_total_hours"] or 0)
            if amount and amount % 10_000 == 0:
                rounded += 1
            elif amount:
                amounts["small works" if "Small Works" in r["contract_type"] else "other contracts"].append(amount)
            if r["apprentice_utilization"] == "true" and total > 0:
                shares.append(float(r["final_apprentice_hours"] or 0) / total)

    def counts(xs, edges, name):
        ns = [sum(a < x <= b for x in xs) for a, b in zip(edges, edges[1:])]
        return ", ".join(f"{name(b)} {n}" + (f" ({n / m:.2f})" if m else "")
                         for b, n, m in zip(edges[1:], ns, [0] + ns))
    k = lambda x: f"${x / 1000:,.0f}k"
    print(f"washington: {sum(map(len, amounts.values()))} contracts by amount, {rounded} at a multiple of $10,000 "
          f"apart; each band named by its top, its count, and that over the band before's")
    for name, xs in sorted(amounts.items()):
        print(f"  {name} ({len(xs)}), by $10,000: {counts(xs, range(270_000, 440_001, 10_000), k)}")
        print(f"  {name}, by $100,000: {counts(xs, range(500_000, 2_500_001, 100_000), k)}")
    print(f"  apprentices' share where 15% is required ({len(shares)}), by point (the band to 15% falls just short, the "
          f"next meets it): {counts([100 * s + 1e-9 for s in shares], range(5, 26), lambda b: f'{b}%')}")


def apprentice_pace():
    """Whether apprentices go with slower work. Each project with its apprentices' share of the hours recorded: its
       components' days and labour hours against the model's forecasts, the median over them, by the share; and the
       rank correlation of share with each, both taken within the award year, the contract's size and the number of
       components, against the shares shuffled within those. SNN: the knowledge passed on, and its cost. The share is
       recorded where a notice was filed, so the larger, closed projects; apprentices are not sent at random."""
    import math
    import random
    from simulation.agent_view import expected, units
    from simulation.outcomes import load
    from simulation.scoring import shown, spearman
    M, P = load("washington"), _projects()
    for metric in ("days", "labour hours"):
        recs = [(p, s, v) for p, s, _, _, v in units(M, metric, field=None)
                if s not in ("bid", "start", "affidavits", "close") and P[p[1:]]["apprentices"] is not None]
        exp = expected(M, metric, [(p, s) for p, s, _ in recs], f"washington expected {metric}")
        res = defaultdict(list)
        for p, s, v in recs:
            if exp.get((p, s), 0) > 0:
                res[p].append(math.log(v / exp[p, s]))
        bands, strata = defaultdict(list), defaultdict(list)
        for p, es in res.items():
            o = P[p[1:]]
            y, x, amount = st.median(es), o["apprentices"], o["values"]["contract amount"] or 0
            bands["none" if x == 0 else "to 5%" if x < .05 else "5 to 15%" if x < REQUIRED else "15 to 25%" if x < .25
                  else "25% or more"].append(y)
            size = sum(amount > c for c in (35_000, 350_000, 1e6, 5e6))
            strata[o["award"][:4], size, min(len(es), 10)].append((x, y))
        print(f"washington: {len(res)} projects with the apprentices' share and {metric} forecast; {metric} as a share "
              f"of the forecast, by the share: " + ", ".join(
                  f"{b} {math.exp(st.median(bands[b])):.2f} ({len(bands[b])})" for b in
                  ("none", "to 5%", "5 to 15%", "15 to 25%", "25% or more") if len(bands[b]) >= LEAST))
        sets = [v for v in strata.values() if len(v) >= 5]

        def link(sets):                                  # both less their stratum's median, then ranked
            xs, ys = [], []
            for v in sets:
                mx, my = st.median(x for x, _ in v), st.median(y for _, y in v)
                xs += [x - mx for x, _ in v]
                ys += [y - my for _, y in v]
            return spearman(xs, ys)
        real, rng, beat = link(sets), random.Random(0), 0
        for _ in range(SHUFFLES):
            dealt = []
            for v in sets:
                xs = [x for x, _ in v]
                rng.shuffle(xs)
                dealt.append([(x, y) for x, (_, y) in zip(xs, v)])
            beat += abs(link(dealt)) >= abs(real)
        print(f"  within the year, size and number of components: {shown(real)} over {sum(map(len, sets))} projects in "
              f"{len(sets)} strata (p {(beat + 1) / (SHUFFLES + 1):.3f})")


def trade_order():
    """The order the trades start in, for the arcs between them: for each pair of systems (the importer's SYSTEMS) on
       a project, the share of projects, where their first starts differ, in which the first starts before the other,
       and in which it has also finished by then (one waiting for the other, not overlapping). Multi-trade firms'
       trades share one span, so only pairs of different firms are read."""
    from importers.import_washington import SYSTEM_OF, SYSTEMS, component
    names = {s: name for s, name, _ in SYSTEMS if s}
    before, done, n = Counter(), Counter(), Counter()
    for o in _projects().values():
        spans = defaultdict(list)                        # system: [(start, end, firm)]
        for a in _dated(o):
            for j in {SYSTEM_OF[component(t)] for t in a["trades"]} - {None}:
                spans[j].append((a["start"], a["end"], a["ubi"]))
        for g in spans:
            for h in spans:
                if g >= h:
                    continue
                shared = {u for *_, u in spans[g]} & {u for *_, u in spans[h]}
                a = [x for x in spans[g] if x[2] not in shared]
                b = [x for x in spans[h] if x[2] not in shared]
                if not a or not b or min(a)[0] == min(b)[0]:
                    continue
                for (p, xs), (q, ys) in (((g, a), (h, b)), ((h, b), (g, a))):
                    n[p, q] += 1
                    if min(xs)[0] < min(ys)[0]:
                        before[p, q] += 1
                        done[p, q] += max(e for _, e, _ in xs) <= min(ys)[0]
    print("washington: each pair of systems, the one starting first more often, of the projects where different "
          "firms start them on different days; and, of those, the first finished before the other starts")
    for (p, q), m in sorted(n.items(), key=lambda kv: -kv[1]):
        if m >= LEAST and before[p, q] * 2 >= m and not (before[p, q] * 2 == m and p > q):
            print(f"  {names[p]} before {names[q]}: {pct(before[p, q] / m)} of {m}; finished first "
                  f"{pct(done[p, q] / before[p, q])}")


def _chain(o, a, intent):
    return ("the prime's own" if a["ubi"] == o["prime"] else "hirer not named" if not intent["hirer"]
            else "hired by the prime" if intent["hirer"] == o["prime"] else "2 or deeper")


def chain_context():
    """The chain of hiring as a context (2026-12-30, after testing.sources.washington.intents chain: the prime's own
       work ran 2.52 times a step hired by the prime, within like units, two or more deep 0.60). Whether reading the
       step's place in the chain sharpens the forecast of the trades' steps, not only marks the slow ones. Known
       before the work, from the firm's intent: its hirer and the prime. Each trade's step done by one firm with one
       affidavit and its one intent, as intents.found reads it, labelled the prime's own, hired by the prime, 2 or
       deeper, or hirer not named; other steps unlabelled ("?", left to everyone's records). With the fallback, in the
       model (simulation.contexting explore), against a run without context made alongside."""
    _as_context("chain", _chain)


def _as_context(name, label_of):
    """Each trade's step done by one firm with one affidavit and its one intent (as intents.found reads it), labelled
       label_of(project, affidavit with its "step", intent) (None unlabelled), read as a context with the fallback
       (simulation.contexting explore), against a run without context made alongside."""
    import business
    from simulation.contexting import explore
    from simulation.prospecting import evaluate
    M = business.load_model("washington")
    label = _labels(M, name, label_of)
    evaluate("washington", f"evaluation-days-{name}-none", "days", 300, contexts=False)
    explore("washington", "days", "days", 300, f"evaluation-days-{name}-none.json", [], labels={name: label})


def labels(which):
    """A builder of the labels for testing.forecasting.mixed_contexts (2026-12-30: the contexts that mark slow steps
       within like units but split the past too thinly as filters, mixed in instead): "chain" or "late-start"."""
    return lambda M, metric: _labels(M, which, {"chain": _chain, "late-start": _late}[which])


def _labels(M, name, label_of):
    """{(project, step): label} for each trade's step done by one firm with one affidavit and its one intent."""
    from importers import import_washington as W
    from simulation.agent_view import units
    P = _projects()
    steps = {c[0] for c in W.COMPONENTS}
    print(f"washington: labelling each trade's step, {name}", file=sys.stderr, flush=True)
    label = {}
    for p, s, _, _, _ in units(M, "days", steps):
        o = P.get(p[1:])
        if o is None:
            continue
        mine = [a for a in _dated(o) if any(W.component(t) == s for t in a["trades"])]
        if len(mine) != 1 or mine[0]["intent"] not in o["intents"]:
            continue
        g = label_of(o, {**mine[0], "step": s}, o["intents"][mine[0]["intent"]])
        if g is not None:
            label[(p, s)] = g
    print(f"washington: {len(label)} steps labelled: "
          + ", ".join(f"{k} {n}" for k, n in Counter(label.values()).most_common()), flush=True)
    return label


def late_start():
    """The start against the intent's expected start as a context (2026-12-30, after testing.sources.washington.
       intents changed: a start 30 or more days after the expected start ran 0.77 times within like units). Known on
       the day the work starts. On the intents filed before their expected start alone, as intents reads them, so a
       start copied from the intent after the fact is not read: on time or earlier, 1 to 29 days later, 30 or more."""
    _as_context("late-start", _late)


def _late(o, a, intent):
    if not (intent["expected"] and intent["received"]) or intent["received"] >= intent["expected"]:
        return None
    d = _days(intent["expected"], a["start"])
    return "on time or earlier" if d <= 0 else "1 to 29 days later" if d < 30 else "30 or more later"


def intent_trades():
    """The specification before the work (2026-12-30, data/washington/testing-ideas.md, From EVIDENCE.md:
       Specification before the work): whether the trade a firm's affidavit reports was planned in its intent, filed
       before the work. A trade's step labelled "planned" where the intent's planned trades name its component,
       "not planned" where the intent plans others; an intent planning none unlabelled. Known before the work."""
    from importers import import_washington as W

    def planned(o, a, intent):
        named = {W.component(pl["trade"]) for pl in intent["planned"]}
        if not named:
            return None
        return "planned" if a["step"] in named else "not planned"
    _as_context("intent-trades", planned)


def same_firm():
    """One firm doing several trades in a row (2026-12-30, data/washington/testing-ideas.md, From EVIDENCE.md: same
       firm, two trades): whether a trade's step runs differently where its firm's intent plans other trades as well,
       so the firm moves from one to the next on the project. Labelled by the components the intent plans: this one
       alone, or this and others; an intent planning none, or not this one, unlabelled. Known before the work."""
    from importers import import_washington as W

    def several(o, a, intent):
        named = {W.component(pl["trade"]) for pl in intent["planned"]} - {None}
        if a["step"] not in named:
            return None
        return "this trade alone" if len(named) == 1 else "this and others"
    _as_context("same-firm", several)


def completion_dates():
    """Affidavit dates against the project's completion (2026-12-30, data/washington/testing-ideas.md, From EVIDENCE.md:
       Readings reconciled). Each firm's affidavit states its own work's completion date; the project states the work
       completed (projects.csv date_work_completed). A firm's end on the project's own day may be the project's date
       copied, not the firm's. The share of dated affidavits ending on that day, before it and after it; then each
       trade's step with one affidavit (as _as_context reads it) against the model's forecast (simulation.agent_view
       readings, leave-one-out): the share over r 0.8 (nominal 0.20) and actual over forecast, ending on the day
       against before."""
    import math
    import business
    from importers import import_washington as W
    from simulation.agent_view import readings, units
    from simulation.scoring import beyond
    completed = {}
    csv.field_size_limit(10 ** 9)
    with open(SOURCE / "projects.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["date_work_completed"]:
                completed[r["project_id"]] = r["date_work_completed"][:10]
    P = _projects()
    where = Counter()
    for p, o in P.items():
        for a in _dated(o):
            if p in completed:
                d = _days(completed[p], a["end"])
                where["on the day" if d == 0 else "before" if d < 0 else "after"] += 1
    n = sum(where.values())
    print(f"washington: {n} dated affidavits, their end against the project's completion: "
          + ", ".join(f"{k} {pct(v / n)}" for k, v in where.most_common()), flush=True)
    M = business.load_model("washington")
    steps = {c[0] for c in W.COMPONENTS}
    label, value = {}, {}
    for p, s, _, _, v in units(M, "days", steps):
        o = P.get(p[1:])
        if o is None or p[1:] not in completed or not v:
            continue
        mine = [a for a in _dated(o) if any(W.component(t) == s for t in a["trades"])]
        if len(mine) == 1:
            d = _days(completed[p[1:]], mine[0]["end"])
            if d <= 0:
                label[(p, s)], value[(p, s)] = ("on the day" if d == 0 else "before"), v
    f = readings(M, "days", sorted(value), (0.5, 0.8), "washington days, completion dates")
    for g in ("on the day", "before"):
        rows = [(beyond(value[k], f[k][1]), math.log(value[k] / f[k][0])) for k in value if label[k] == g and k in f]
        if len(rows) >= LEAST:
            print(f"  {g} ({len(rows)}): over at r 0.8 {pct(st.mean(o for o, _ in rows))}, actual over forecast "
                  f"{math.exp(st.median(r for _, r in rows)):.2f}", flush=True)
    # (2026-12-30, after the first run: the steps ending on the completion day 1.03 times, those before 0.71) the
    # steps ending before it forecast again from a past with the steps ending on the day left out: whether the copied
    # dates are what lengthens everyone's forecast
    copied = {k for k, g in label.items() if g == "on the day"}
    clean = {**M, "trace": [r for r in M["trace"] if (r.project, r.step) not in copied]}
    before = sorted(k for k, g in label.items() if g == "before")
    f2 = readings(clean, "days", before, (0.5, 0.8), "washington days, the copied dates left out")
    rows = [(beyond(value[k], f2[k][1]), math.log(value[k] / f2[k][0])) for k in before if k in f2 and f2[k][0] > 0]
    if len(rows) >= LEAST:
        print(f"  before, the past without the steps ending on the day ({len(rows)}): over at r 0.8 "
              f"{pct(st.mean(o for o, _ in rows))}, actual over forecast {math.exp(st.median(r for _, r in rows)):.2f}",
              flush=True)


def first_job():
    """A given forecast for a step with no history (2026-12-30, data/washington/testing-ideas.md, From EVIDENCE.md).
       A firm's first job in the records: its trade's step done by it alone (as _as_context reads it), the firm on no
       earlier step. The model's forecast (simulation.agent_view readings, leave-one-out) on first jobs against the
       firms' later jobs: how many have a forecast, the share over r 0.8 and the median absolute log error. Then the
       intent as the given forecast, for every first job: the step's median days over the other steps, scaled by the
       intent's amount (the log-log slope of days on amount over the other steps at the step), against the step's
       plain median; the median absolute log error of each, and where the model had no forecast, the given alone."""
    import math
    import business
    from importers import import_washington as W
    from simulation.agent_view import readings, units
    from simulation.scoring import beyond, sign_test
    M = business.load_model("washington")
    P = _projects()
    steps = {c[0] for c in W.COMPONENTS}
    rows = []                                            # (project, step, start, firm, amount, days)
    for p, s, _, _, v in units(M, "days", steps):
        o = P.get(p[1:])
        if o is None or not v:
            continue
        mine = [a for a in _dated(o) if any(W.component(t) == s for t in a["trades"])]
        if len(mine) == 1:
            a = mine[0]
            amount = (o["intents"].get(a["intent"]) or {}).get("amount")
            rows.append((p, s, a["start"], a["ubi"], amount, v))
    rows.sort(key=lambda x: x[2])
    seen, first = set(), set()
    for p, s, _, firm, *_ in rows:
        if firm not in seen:
            first.add((p, s))
        seen.add(firm)
    f = readings(M, "days", [(p, s) for p, s, *_ in rows], (0.5, 0.8), "washington days, first jobs")
    print(f"washington: {len(rows)} trade steps by one firm, {len(first)} a firm's first", flush=True)
    for name, pick in (("first jobs", lambda k: k in first), ("later jobs", lambda k: k not in first)):
        k = [(p, s, v) for p, s, _, _, _, v in rows if pick((p, s))]
        have = [(v, f[(p, s)]) for p, s, v in k if (p, s) in f]
        if have:
            print(f"  {name} ({len(k)}): forecast {pct(len(have) / len(k))}, over at r 0.8 "
                  f"{pct(st.mean(beyond(v, h) for v, (_, h) in have))}, median absolute log error "
                  f"{st.median(abs(math.log(v / m)) for v, (m, _) in have):.2f}", flush=True)
    by = defaultdict(list)
    for p, s, _, _, amount, v in rows:
        if amount and amount > 0:
            by[s].append((p, math.log(amount), math.log(v)))
    # each step's sums, so each first job's fit leaves it out by subtraction; the median over all, its own one of many
    sums = {s: (len(v), sum(x for _, x, _ in v), sum(y for *_, y in v), sum(x * x for _, x, _ in v),
                sum(x * y for _, x, y in v), st.median(y for *_, y in v)) for s, v in by.items()}
    given, plain, alone = [], [], []
    for p, s, _, _, amount, v in rows:
        if (p, s) not in first or not amount or amount <= 0:
            continue
        n, sx, sy, sxx, sxy, my = sums[s]
        x0, y0 = math.log(amount), math.log(v)
        n, sx, sy, sxx, sxy = n - 1, sx - x0, sy - y0, sxx - x0 * x0, sxy - x0 * y0
        if n < LEAST:
            continue
        mx = sx / n
        var = sxx / n - mx * mx
        beta = (sxy / n - mx * sy / n) / var if var > 1e-12 else 0
        g = my + beta * (x0 - mx)
        given.append(abs(math.log(v) - g))
        plain.append(abs(math.log(v) - my))
        if (p, s) not in f:
            alone.append(abs(math.log(v) - g))
    if given:
        w = sum(a < b for a, b in zip(given, plain))
        l = sum(a > b for a, b in zip(given, plain))
        print(f"  first jobs, the intent's amount as the given forecast ({len(given)}): median absolute log error "
              f"{st.median(given):.2f} against the step's plain median {st.median(plain):.2f}; nearer {w}, further {l}, "
              f"p {sign_test(w, l):.3g}" + (f"; where the model had none ({len(alone)}) {st.median(alone):.2f}"
                                            if alone else ""), flush=True)


def labour_cost():
    """A metric depending on another (2026-12-30, data/washington/testing-ideas.md, From EVIDENCE.md: Labour cost given
       the hours). Each affidavit's trade lines (affidavit-trades.csv), its labour cost the hours times the hourly
       rate and fringe benefits. Its forecast unaided, the median cost of the trade's other lines, against given its
       hours, those times the median rate with fringe of the trade's other lines in the same county: the median
       absolute log error of each, by trade with LEAST or more lines. How much of the cost the hours carry, and the
       rest the rate, set by the prevailing wage."""
    import math
    from importers import import_washington as W
    ids = {a["id"] for o in _projects().values() for a in o["affidavits"]}
    lines = []                                           # (trade, county, hours, rate)
    for r in W.rows("affidavit-trades.csv"):
        if r["id"] in ids:
            h = W.number(r["number_of_hours_worked"])
            rate = (W.number(r["hourly_rate"]) or 0) + (W.number(r["hourly_fringe_benefits_rate"]) or 0)
            if h and h > 0 and rate > 0:
                lines.append((W.component(W.labelled(r["trade"], r["job_classification"])), r["county"], h, rate))
    by, cell = defaultdict(list), defaultdict(list)
    for t, c, h, rate in lines:
        by[t].append(h * rate)
        cell[(t, c)].append(rate)
    med = {t: st.median(v) for t, v in by.items()}
    rate_med = {k: st.median(v) for k, v in cell.items() if len(v) >= 5}
    err = defaultdict(lambda: ([], []))
    for t, c, h, rate in lines:
        if (t, c) in rate_med and len(by[t]) >= LEAST:
            cost = h * rate
            err[t][0].append(abs(math.log(cost / med[t])))
            err[t][1].append(abs(math.log(cost / (h * rate_med[(t, c)]))))
    print(f"washington: {len(lines)} trade lines with hours and a rate; labour cost's median absolute log error, "
          f"unaided | given the hours", flush=True)
    for t, (a, b) in sorted(err.items(), key=lambda kv: -len(kv[1][0])):
        print(f"  {t} ({len(a)}): {st.median(a):.2f} | {st.median(b):.2f}", flush=True)


def amount_reissued():
    """The amount re-issued, an upper bound (2026-12-30, after testing.sources.washington.intents changed: an
       affidavit's amount above its intent's ran 1.78 times within like units). The affidavit states the amount once
       the work is done, so this is hindsight, as sf-buildings' revised cost: the most the changed amount could add
       were it known as it changed. As a context: the affidavit's amount within 5% of the intent's, above or below
       (affidavits.csv contractamount, against the intent's amount)."""
    from importers import import_washington as W
    from testing.sources.washington.intents import scan
    amount, ids = {}, {a["id"] for o in _projects().values() for a in o["affidavits"]}
    scan("affidavits.csv", lambda r: r["id"] in ids, lambda r: amount.__setitem__(r["id"], W.number(r["contractamount"])))

    def changed(o, a, intent):
        x, i = amount.get(a["id"]), intent["amount"]
        if not x or not i:
            return None
        return "within 5%" if 0.95 <= x / i <= 1.05 else "above" if x > i else "below"
    _as_context("amount-reissued", changed)

