"""Four tests of agents' work, over every project step done by one agent: its log ratio to the model's forecast of it,
leave-one-out (simulation.agent_view expected; 2026-12-07, before, each record's ratio to its step's median), so what
is found is beyond what the model forecasts. "Record" below is such a project step, dated by its first record.

   newcomers     agents first recorded after the first quarter of the dates, at a step where they have 20+ records:
                 the change from their first 10 records to their next 10 (median log ratio), against agents recorded
                 from the start (within its first 5%), read from their first record after the quarter, so both span
                 like dates. Not MIMIC-IV, whose dates are shifted by patient.
   exposure      the time since the agent's last record at the same step (same day, within 7 days, 30, 90, longer):
                 each record against the agent's own median at the step. Not MIMIC-IV.
   handover      a step whose preceding step in the project (the latest earlier record of another step) was the same
                 agent's, against another agent's: within each agent at each step with 3+ of each, the difference of
                 the medians; median over them, and the share where continuing is faster.
   selection     where agents choose their work (HOT's tasks, Moodle's issues; the machine shop's assigned orders as a
                 control): an agent's advantage on a kind of work (the project's first categorical descriptor) is
                 their median on it less their median overall, first half of their records, each record's ratio
                 taken less everyone's median ratio for its kind at its step, so a kind the model's forecast
                 leaves easy (its descriptor not among those the metric uses) is no one's advantage; in the
                 second half,
                 whether they pick kinds where they were faster more than picking in proportion to the kinds'
                 shares would, and whether the advantage holds.

   py -m simulation.workers <test>|all [dataset]     writes data/prospectingclaude/<test>.txt, a section per dataset;
                                                     with a dataset, that one alone"""

import math
import statistics as st
import sys
from datetime import datetime, timezone

import business
from simulation import across, evaluation
from simulation.agent_view import expected, units

RUNS = [("levy", "hours"), ("lade", "minutes"), ("hot", "work"), ("msha", "hours"), ("sf-buildings", "days"),
        ("bpic2012", "work"), ("moodle", "work"), ("scales", "duration"), ("wahis", "days"),
        ("etp", "turnaround"), ("dslib-it", "duration"),  # the verified sources not run before (2026-12-05)
        ("mimic-iv-hospital", "duration")]
CHOSEN = ["hot", "moodle", "levy"]
SHIFTED = {"mimic-iv", "mimic-iv-hospital"}


def when(t):
    try:
        d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return d.astimezone(timezone.utc).replace(tzinfo=None) if d.tzinfo else d


def records(dataset, metric):
    """Each project step done by one agent, dated, with its log ratio to the model's forecast (simulation.agent_view
       units and expected): (project, step, agent, time, log ratio)."""
    M = business.load_model(dataset)
    recs = [(p, s, a, t, v) for p, s, a, t, v in units(M, metric) if when(t) is not None]
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], f"{dataset} expected")
    return M, [(p, s, a, when(t), math.log(v / exp[(p, s)])) for p, s, a, t, v in recs if (p, s) in exp]


def newcomers(dataset, recs, M, say):
    t0, t1 = min(r[3] for r in recs), max(r[3] for r in recs)
    quarter, early = t0 + (t1 - t0) / 4, t0 + (t1 - t0) / 20
    first = {}
    for r in recs:
        first[r[2]] = min(first.get(r[2], r[3]), r[3])
    seq = {}
    for r in sorted(recs, key=lambda r: r[3]):
        seq.setdefault((r[2], r[1]), []).append(r)
    out = {"newcomers": [], "from the start": []}
    for (a, s), rs in seq.items():
        if first[a] > quarter:
            rs, group = rs, "newcomers"
        elif first[a] <= early:
            rs, group = [r for r in rs if r[3] > quarter], "from the start"
        else:
            continue
        if len(rs) >= 20:
            out[group].append(st.median(r[4] for r in rs[10:20]) - st.median(r[4] for r in rs[:10]))
    cells = [f"{g} ({len(d)} agents at a step): next 10 against first 10 {math.exp(st.median(d)):.2f} times, faster "
             f"for {st.mean(x < 0 for x in d):.0%}" for g, d in out.items() if d]
    say(f"{dataset}: " + (" | ".join(cells) if cells else "too few"))


def exposure(dataset, recs, M, say):
    seq, own = {}, {}
    for r in sorted(recs, key=lambda r: r[3]):
        seq.setdefault((r[2], r[1]), []).append(r)
    bins = [("same day", 1), ("within 7 days", 7), ("8-30 days", 30), ("31-90 days", 90), ("longer", None)]
    out = {b: [] for b, _ in bins}
    for k, rs in seq.items():
        if len(rs) < 10:
            continue
        c = st.median(r[4] for r in rs)
        for prev, r in zip(rs, rs[1:]):
            gap = (r[3] - prev[3]).total_seconds() / 86400
            for b, lim in bins:
                if lim is None or gap < lim:
                    out[b].append(r[4] - c)
                    break
    cells = [f"{b} {math.exp(st.median(d)):.2f} ({len(d)})" for b, d in out.items() if len(d) >= 30]
    say(f"{dataset}: against the agent's own median at the step, by the time since their last record there: " +
        ("; ".join(cells) if cells else "too few"))


def handover(dataset, recs, M, say):
    by = {}
    for r in recs:
        by.setdefault(r[0], []).append(r)
    pairs = {}                                           # (agent, step) -> ([after own], [after another's])
    for rs in by.values():
        rs.sort(key=lambda r: r[3])
        for i, r in enumerate(rs):
            prev = next((q for q in reversed(rs[:i]) if q[1] != r[1] and q[3] < r[3]), None)
            if prev is not None:
                pairs.setdefault((r[2], r[1]), ([], []))[0 if prev[2] == r[2] else 1].append(r[4])
    d = [st.median(a) - st.median(b) for a, b in pairs.values() if len(a) >= 3 and len(b) >= 3]
    n = sum(len(a) for a, b in pairs.values() if len(a) >= 3 and len(b) >= 3)
    if len(d) < 5:
        say(f"{dataset}: {len(d)} agents at a step with 3+ steps after their own and 3+ after another's, too few")
        return
    say(f"{dataset}: {len(d)} agents at a step ({n} steps after their own): after their own step, "
        f"{math.exp(st.median(d)):.2f} times their value after another's; faster for {st.mean(x < 0 for x in d):.0%}")


def handover_like(dataset, recs, M, say):
    """As handover, comparing an agent's steps after their own against after another's only within like projects,
       those with the same categorical descriptors of those the metric uses, so that an agent kept on the simpler
       kinds of case does not read as continuity."""
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    uses = evaluation.case_mix(M, dict(RUNS)[dataset])
    like = {i: evaluation.like(S, kinds, uses) for i, S in M["selections"].items()}
    by = {}
    for r in recs:
        by.setdefault(r[0], []).append(r)
    pairs = {}                                           # (agent, step, like) -> ([after own], [after another's])
    for rs in by.values():
        rs.sort(key=lambda r: r[3])
        for i, r in enumerate(rs):
            prev = next((q for q in reversed(rs[:i]) if q[1] != r[1] and q[3] < r[3]), None)
            if prev is not None:
                pairs.setdefault((r[2], r[1], like.get(r[0])), ([], []))[0 if prev[2] == r[2] else 1].append(r[4])
    d = [st.median(a) - st.median(b) for a, b in pairs.values() if len(a) >= 3 and len(b) >= 3]
    n = sum(len(a) for a, b in pairs.values() if len(a) >= 3 and len(b) >= 3)
    if len(d) < 5:
        say(f"{dataset}: {len(d)} agents at a step within like projects with 3+ of each, too few")
        return
    say(f"{dataset}: {len(d)} agents at a step within like projects ({n} steps after their own): after their own step, "
        f"{math.exp(st.median(d)):.2f} times their value after another's; faster for {st.mean(x < 0 for x in d):.0%}")


def selection(dataset, recs, M, say):
    kind = {}
    for p, S in M["selections"].items():
        for i in S.instances.values():
            cats = [d.name for d in M["T"].nodes[i.node].descriptors if d.kind == "categorical"]
            if cats and i.values.get(cats[0]) is not None:
                kind[p] = str(i.values[cats[0]])
                break
    # each record against everyone's median for its kind at its step, so a kind easy for everyone is no agent's
    # advantage: what is left is the agent's own skill on the kind
    by_kind = {}
    for r in recs:
        if r[0] in kind:
            by_kind.setdefault((r[1], kind[r[0]]), []).append(r[4])
    km = {k: st.median(v) for k, v in by_kind.items()}
    seq = {}
    for r in sorted(recs, key=lambda r: r[3]):
        if r[0] in kind:
            seq.setdefault(r[2], []).append((*r[:4], r[4] - km[(r[1], kind[r[0]])]))
    chosen, chance, favoured, held = [], [], [], {"faster": [], "slower": []}
    share = {}
    for rs in seq.values():
        for r in rs[len(rs) // 2:]:
            share[kind[r[0]]] = share.get(kind[r[0]], 0) + 1
    for rs in seq.values():
        if len(rs) < 20:
            continue
        a, b = rs[:len(rs) // 2], rs[len(rs) // 2:]
        c = st.median(r[4] for r in a)
        on = {}
        for r in a:
            on.setdefault(kind[r[0]], []).append(r[4])
        adv = {k: st.median(v) - c for k, v in on.items() if len(v) >= 3}
        if len(adv) < 2:
            continue
        picks = [adv[kind[r[0]]] for r in b if kind[r[0]] in adv]
        if not picks:
            continue
        mine = {}                                        # the agent's own picks left out of the population's shares
        for r in b:
            mine[kind[r[0]]] = mine.get(kind[r[0]], 0) + 1
        others = {k: share.get(k, 0) - mine.get(k, 0) for k in adv}
        w = sum(others.values())
        expect = sum(adv[k] * others[k] for k in adv) / w if w else 0
        chosen.append(st.mean(picks))
        chance.append(expect)
        favoured.append(st.mean(picks) < expect)
        for r in b:
            k = kind[r[0]]
            if k in adv:
                held["faster" if adv[k] < 0 else "slower"].append(r[4] - c)
    if len(chosen) < 5:
        say(f"{dataset}: {len(chosen)} agents with 20+ records over two or more kinds, too few")
        return
    say(f"{dataset}: {len(chosen)} agents over two or more kinds; the advantage of the kinds they picked, second half, "
        f"{math.exp(st.mean(chosen)):.2f} times against {math.exp(st.mean(chance)):.2f} picking in proportion; picks "
        f"favoured their faster kinds for {st.mean(favoured):.0%}; the advantage held, their second half on kinds "
        f"they were faster at {math.exp(st.median(held['faster'])):.2f}, slower at {math.exp(st.median(held['slower'])):.2f}")


TESTS = {"newcomers": newcomers, "exposure": exposure, "handover": handover, "handover-like": handover_like,
         "selection": selection}


def main(which, only=None):
    names = [d for d, _ in RUNS]
    for dataset, metric in RUNS:
        if only and dataset != only:
            continue
        tests = [t for t in TESTS if which in ("all", t)
                 and not (t in ("newcomers", "exposure") and dataset in SHIFTED)
                 and not (t == "selection" and dataset not in CHOSEN)]
        if not tests:
            continue
        try:
            M, recs = records(dataset, metric)
        except Exception as e:
            print(f"{dataset}: failed to load, {type(e).__name__}: {e}")
            continue
        for t in tests:
            with across(f"{t}.txt", dataset, names):
                try:
                    TESTS[t](dataset, recs, M, lambda s="": print(s, flush=True))
                except Exception as e:
                    print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
