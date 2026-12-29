"""What the trace shows of the mechanisms the model rests trust on, without adding to it, across the datasets.

   gates        stage-gating: how often a step began before a step that feeds it in the project's derived process,
                the records' order against the process's: what a gate on products would have stopped or flagged
   rounding     source integrity: how the recorded values bunch on round numbers (whole units, multiples of 5 and 10,
                and of 8 for hours, a working day), which a value read off a tool does not and one typed in by the
                person measured does
   consistency  the nearest the data comes to triangulation, two records of the same work set against each other:
                work recorded against the time elapsed (loans, mapping), and each agent's own timeline, how often an
                agent is recorded at two pieces of work at once (the machine shop's reports, the loans' sessions)
   deliveries   aggregate corroboration: how many deliveries an agent's signal takes to hold, the rank correlation of
                agents' median ratio to the step's median between two halves of their work, with m deliveries in each

   py -m simulation.prospecting trust-<test>      (data/prospectingclaude/trust-<test>.txt)"""

import json
import math
import statistics as st
from collections import defaultdict
from datetime import datetime, timedelta

import business
from business.structure.derivation import derive
from simulation.scoring import shown, spearman

ALL = [d for d in business.ORDER if d != "generic"]


def time_metric(dataset_id):
    ops = json.loads((business.dataset_dir(dataset_id) / "dataset.json").read_text(encoding="utf-8")).get("operators", {})
    return next((m for m, o in ops.items() if o == "time"), None)


def starts(M):
    """{(project, step): when the step began}, as text: as the importer dates its records (preparation.step_times),
       a record dated at its step's end read back to its start (the courts), so steps are ordered by their starts."""
    import preparation
    return {k: a.isoformat(sep=" ") for k, (a, _) in preparation.step_times(M).items()}


def gates():
    print("Steps begun before a step that feeds them, by the records' first times: projects with any, and pairs")
    for d in ALL:
        M = business.load_model(d)
        first = starts(M)
        projects = pairs = bad_projects = bad_pairs = 0
        for i, sel in M["selections"].items():
            p = derive(sel, M["mu"], M["G"])
            timed = [(u, v) for u, v in p.precedence if (i, u) in first and (i, v) in first]
            if not timed:
                continue
            bad = [1 for u, v in timed if first[(i, v)][:19] < first[(i, u)][:19]]
            projects, pairs = projects + 1, pairs + len(timed)
            bad_projects, bad_pairs = bad_projects + bool(bad), bad_pairs + len(bad)
        if projects:
            print(f"  {d:14} {bad_projects:6} of {projects:6} projects ({100 * bad_projects / projects:4.1f}%), "
                  f"{bad_pairs} of {pairs} ordered pairs ({100 * bad_pairs / pairs:.1f}%)")


def order(dataset_id):
    """Each pair of steps the derived processes order (u before v), over the projects with both begun: how often u
       began first (agree), the same day (level), v first (against), and the arc's basis (data, reasoned, or bridged
       over a skipped step); the pairs with any against, most first. Then every pair to the minute by the steps'
       spans: v begun after u ended, while u ran, or before u began (2026-12-08)."""
    M = business.load_model(dataset_id)
    basis = {(a["src"], a["tgt"]): a.get("basis", "?") for a in json.loads(
        (business.dataset_dir(dataset_id) / "master_process.json").read_text(encoding="utf-8"))["arcs"]}
    first = starts(M)
    counts = defaultdict(lambda: [0, 0, 0])
    for i, sel in M["selections"].items():
        for u, v in derive(sel, M["mu"], M["G"]).precedence:
            if (i, u) in first and (i, v) in first:
                a, b = first[(i, u)][:10], first[(i, v)][:10]
                counts[(u, v)][0 if a < b else 1 if a == b else 2] += 1
    rows = sorted(((c[2], u, v, c) for (u, v), c in counts.items() if c[2]), reverse=True)
    # how far each kind of arc agrees with the records, so masters can be compared (2026-11-30): the importer's
    # reasoned arcs against the schedules' own links, and the pairs bridged over a skipped step
    kinds = defaultdict(lambda: [0, 0, 0, 0])
    for (u, v), c in counts.items():
        k = kinds[basis.get((u, v), "bridged")]
        k[0] += 1
        for n in range(3):
            k[n + 1] += c[n]
    print(f"{dataset_id}: by the arc's basis, pairs of steps, then project pairs agree / same day / against "
          "(against as a share of those not the same day)")
    for b, (n, agree, level, against) in sorted(kinds.items()):
        share = against / (agree + against) if agree + against else 0
        print(f"  {b:9} {n:4} pairs: {agree} / {level} / {against} ({share:.0%})")
    print(f"{dataset_id}: ordered pairs with a step begun first against the order, agree / same day / against, basis")
    for _, u, v, c in rows:
        print(f"  {u} -> {v}: {c[0]} / {c[1]} / {c[2]} ({basis.get((u, v), 'bridged')})")
    # the arcs that cite a rule (2026-12-16): of the projects holding both ends of any, those where a target began on
    # an earlier day than its source, so the records depart from the rule's order; each such arc's departures. A
    # finding about the practice or the records, never a reason to change the importer
    cited = {(a["src"], a["tgt"]): a["source"] for a in json.loads(
        (business.dataset_dir(dataset_id) / "master_process.json").read_text(encoding="utf-8"))["arcs"]
        if a.get("source") and a["src"] and a["tgt"]}
    held, departing, by_arc = 0, 0, defaultdict(lambda: [0, 0])
    for i in M["selections"]:
        both = [(u, v) for u, v in cited if (i, u) in first and (i, v) in first]
        if not both:
            continue
        held += 1
        against = [(u, v) for u, v in both if first[(i, v)][:10] < first[(i, u)][:10]]
        departing += bool(against)
        for e in both:
            by_arc[e][0] += 1
            by_arc[e][1] += e in against
    print(f"{dataset_id}: the arcs citing a rule, {len(cited)}: of the {held} projects with both ends of any begun, "
          f"{departing} ({departing / max(held, 1):.1%}) with a target begun on an earlier day than its source")
    for (u, v), (n, k) in sorted(by_arc.items(), key=lambda x: -x[1][1]):
        print(f"  {u} -> {v} ({cited[(u, v)]}): {k} of {n} ({k / max(n, 1):.1%})")
    # every ordered pair to the minute, by the steps' spans (2026-12-08): whether v began once u had ended, as a
    # handover of u's product reads, while u ran, or before u began; an arc the forecast rests on (the machine shop's
    # final inspection to packing) checked against the order the records show, a finding where they differ
    import preparation
    spans = preparation.step_times(M)
    fine = defaultdict(lambda: [0, 0, 0])
    for i, sel in M["selections"].items():
        for u, v in derive(sel, M["mu"], M["G"]).precedence:
            if (i, u) in spans and (i, v) in spans:
                (ua, ue), (va, _) = spans[(i, u)], spans[(i, v)]
                fine[(u, v)][0 if va >= ue else 1 if va >= ua else 2] += 1
    print(f"{dataset_id}: every ordered pair to the minute, projects where v began after u ended / while u ran / "
          f"before u began, basis")
    for (u, v), c in sorted(fine.items(), key=lambda x: (-x[1][2] - x[1][1], x[0])):
        print(f"  {u} -> {v}: {c[0]} / {c[1]} / {c[2]} ({basis.get((u, v), 'bridged')})")


def rounding():
    print("The time metric's recorded values (per record, above 0): whole units; among the whole, multiples of 5 and 10"
          " (about 20% and 10% if unbunched) and, for hours, of 8")
    for d in ALL:
        m = time_metric(d)
        if not m:
            continue
        M = business.load_model(d)
        vs = [r.value for r in M["trace"] if r.metric == m and isinstance(r.value, (int, float)) and r.value > 0]
        if not vs:
            continue
        whole = [round(v) for v in vs if abs(v - round(v)) < 1e-6]
        line = f"  {d:14} {m:10} {len(vs):7} values, whole {100 * len(whole) / len(vs):3.0f}%"
        if len(whole) >= 50:
            big = [v for v in whole if v >= 10]          # multiples of 5 and 10 are judged where they can occur
            if len(big) >= 50:
                line += (f"; of the whole from 10: x5 {100 * sum(v % 5 == 0 for v in big) / len(big):3.0f}%, "
                         f"x10 {100 * sum(v % 10 == 0 for v in big) / len(big):3.0f}%")
            if m == "hours" or d in ("dslib-it",):
                big8 = [v for v in whole if v >= 8]
                if len(big8) >= 50:
                    line += f", x8 {100 * sum(v % 8 == 0 for v in big8) / len(big8):3.0f}% (about 12% if unbunched)"
        print(line)


def overlaps(intervals):
    """The share of an agent's intervals overlapping another of theirs, over all agents: {agent: [(start, end)]}."""
    total = clash = 0
    for ivs in intervals.values():
        ivs.sort()
        latest = None
        flagged = set()
        for n, (a, b) in enumerate(ivs):
            if latest is not None and a < latest[0]:
                flagged |= {n, latest[1]}
            if latest is None or b > latest[0]:
                latest = (b, n)
        total, clash = total + len(ivs), clash + len(flagged)
    return clash, total


def consistency():
    print("1. Work recorded against the time elapsed at the same step: steps of a project whose work exceeds it")
    for d, work, elapsed in (("bpic2012", "work", "turnaround"), ("hot", "work", "turnaround")):
        M = business.load_model(d)
        w, e = defaultdict(float), defaultdict(float)
        for r in M["trace"]:
            if r.metric == work:
                w[(r.project, r.step)] += r.value
            elif r.metric == elapsed:
                e[(r.project, r.step)] += r.value
        both = [k for k in w if k in e]
        over = [k for k in both if w[k] > e[k] * 1.01 + 1e-6]
        print(f"  {d}: {len(over)} of {len(both)} ({100 * len(over) / len(both):.1f}%)")
    print("\n2. Each agent's own timeline: records of an agent overlapping another of theirs in time")
    M = business.load_model("levy")
    iv = defaultdict(list)
    for r in M["trace"]:
        if r.metric == "hours" and r.agents and r.time:
            a = datetime.fromisoformat(str(r.time)[:19])
            for g in r.agents:
                iv[g].append((a, a + timedelta(hours=r.value)))
    clash, total = overlaps(iv)
    print(f"  levy, a worker's reports: {clash} of {total} ({100 * clash / total:.1f}%)")
    from testing.sources.bpic2012.prospecting import sessions
    iv = defaultdict(list)
    for (i, s), (_, _, ss) in sessions().items():
        for a, b, who in ss:
            if who:
                iv[who].append((a, b))
    clash, total = overlaps(iv)
    print(f"  bpic2012, a member of staff's sessions: {clash} of {total} ({100 * clash / total:.1f}%)")


DELIVERIES = [("lade", "minutes", "pickup"), ("sf-buildings", "days", "final"), ("bpic2012", "work", "complete"),
              ("moodle", "turnaround", "test"), ("hot", "work", "validate"), ("scales", "duration", "close"),
              ("msha", "hours", "inspect"), ("levy", "hours", "machining")]
MS = (2, 5, 10, 20, 50)


def deliveries():
    print("Agents' median log ratio to the step's median, in two halves of their deliveries (alternate, in time), m in"
          " each: the rank correlation across agents with 2m or more, and how many agents")
    for d, metric, step in DELIVERIES:
        M = business.load_model(d)
        value, when, who = defaultdict(float), {}, {}
        for r in M["trace"]:
            if r.step == step and r.metric == metric and r.agents and len(r.agents) == 1:
                k = r.project
                value[k] += r.value
                when[k] = min(when.get(k, str(r.time)), str(r.time))
                who[k] = next(iter(r.agents))
        vals = [v for v in value.values() if v > 0]
        if len(vals) < 100:
            print(f"  {d} {step}: too few")
            continue
        med = st.median(vals)
        by = defaultdict(list)
        for k, v in value.items():
            if v > 0:
                by[who[k]].append((when[k], math.log(v / med)))
        cells = []
        for m in MS:
            a, b = [], []
            for rows in by.values():
                if len(rows) >= 2 * m:
                    rows = sorted(rows)[:2 * m]
                    a.append(st.median(x for _, x in rows[0::2]))
                    b.append(st.median(x for _, x in rows[1::2]))
            cells.append(f"m {m}: {shown(spearman(a, b), '.2f')} ({len(a)})" if len(a) >= 10 else f"m {m}: -")
        print(f"  {d} {step}: " + " | ".join(cells))
