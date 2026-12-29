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
