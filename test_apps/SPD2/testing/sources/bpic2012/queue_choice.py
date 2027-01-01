"""Staff choosing work from the queue (2026-12-30, data/bpic2012/testing-ideas.md, Self-selection from the queue). A
work item is scheduled, by the system or a member of staff, and waits until someone starts it, mostly someone else:
staff take items from a queue of their kind, and not always the oldest. The bank showed them no forecast, so what is
read is what their choice did unaided, against the model's forecast of each item (simulation.agent_view expected,
leave-one-out, so the forecast knows more than staff could; it is the yardstick, not what they saw).

A pick is an item's first START; the items waiting then, those of its step scheduled (first SCHEDULE, or the first
START where never scheduled, as the importer dates the step) and not yet started. A pick with others waiting is in
order where none of them was scheduled before it, out of order otherwise.

   quicker   whether items taken out of order are those the model forecasts quicker: the picked item's place among
             those waiting by its forecast (0 the quickest, 1 the slowest, ties halved; 0.5 where the forecast plays no
             part), out of order against in order, step by step, with a 95% interval; picks made from the same
             queue at the same time are not independent, so the interval is too narrow, to be read as a lower bound
             on the uncertainty
   beat      whether staff who pick out of order do better against the forecast: each pick done by its starter alone
             (simulation.agent_view units), its log ratio to the forecast; within each member of staff with LEAST or
             more picks and FEW or more of each kind, the median out of order less in order, with a sign test over
             them; and across staff, the rank correlation of the share they take out of order with their median ratio

   advantage, dispatch, own-wait   see each function (2026-12-30, From EVIDENCE.md)

   py -m testing.sources.bpic2012.queue_choice bpic2012 quicker|beat|advantage|dispatch|own-wait [metric]
                                        writes data/bpic2012/prospectingclaude/queue-choice-<test>-<metric>.txt
                                        (metric work by default, the hours worked on the item)"""

import math
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime

import business
from importers import import_bpic2012 as B
from simulation import results
from simulation.agent_view import expected, units
from simulation.scoring import sign_test, spearman

DATASET = "bpic2012"
LEAST = 20                                               # picks a member of staff needs to be read
FEW = 5                                                  # of each kind, in order and out of order


def items():
    """[(step, application, scheduled, first started, starter, scheduler or None)], from the source's events: each
       work item's first SCHEDULE (its first START where never scheduled) and its first START."""
    print("reading the event log", file=sys.stderr, flush=True)
    out = []
    for i, (_, events) in B.read_log().items():
        first = {}
        for e in events:
            step = B.STEP.get(e["concept:name"])
            if step is None:
                continue
            t, f = datetime.fromisoformat(e["time:timestamp"]), first.setdefault(step, [None, None, None, None])
            if e["lifecycle:transition"] == "SCHEDULE" and f[0] is None:
                f[0], f[3] = t, e.get("org:resource")
            elif e["lifecycle:transition"] == "START" and f[1] is None:
                f[1], f[2] = t, e.get("org:resource")
        out += [(step, i, min(s or t, t), t, who, by) for step, (s, t, who, by) in first.items() if t is not None]
    return out


def picks(found):
    """[(step, application, starter, in order, [others waiting])]: each pick with others of its step waiting, swept
       in time order, the items scheduled at a moment joining the queue before the picks at it."""
    out = []
    for step in B.ORDER:
        mine = [x for x in found if x[0] == step]
        moments = sorted([(x[2], 0, k) for k, x in enumerate(mine)] + [(x[3], 1, k) for k, x in enumerate(mine)])
        waiting = set()
        for _, kind, k in moments:
            if kind == 0:
                waiting.add(k)
                continue
            waiting.discard(k)
            if waiting:
                x = mine[k]
                others = [mine[o] for o in waiting]
                out.append((step, x[1], x[4], all(o[2] >= x[2] for o in others), [o[1] for o in others]))
    return out


def place(own, others):
    """The picked item's place among those waiting by forecast, 0 the quickest, 1 the slowest, ties halved."""
    below = sum(o < own for o in others) + 0.5 * sum(o == own for o in others)
    return below / len(others)


def quicker(M, metric, taken, say):
    keys = sorted({(i, s) for s, i, *_ in taken} | {(o, s) for s, _, _, _, w in taken for o in w})
    keys = [k for k in keys if k[0] in M["selections"]]
    f = expected(M, metric, keys, f"{DATASET} expected {metric}")
    say(f"bpic2012 {metric}: the picked item's place among those waiting by its forecast (0 quickest, 1 slowest; "
        "0.5 where the forecast plays no part), mean with its 95% interval")
    for step in B.ORDER:
        cells = []
        for label, flag in (("out of order", False), ("in order", True)):
            v = [place(f[(i, step)], [f[(o, step)] for o in w if (o, step) in f])
                 for s, i, _, o_, w in taken if s == step and o_ is flag and (i, step) in f
                 and any((o, step) in f for o in w)]
            if len(v) < 30:
                cells.append(f"{label} {len(v)}, too few")
                continue
            m, half = st.mean(v), 1.96 * st.stdev(v) / math.sqrt(len(v))
            cells.append(f"{label} {m:.2f} ({m - half:.2f} to {m + half:.2f}; n {len(v)})")
        say(f"  {step}: " + " | ".join(cells))


def beat(M, metric, taken, say):
    done = {(i, s): (a, v) for i, s, a, _, v in units(M, metric)}
    mine = [(s, i, f"r{who}", flag) for s, i, who, flag, _ in taken
            if who and done.get((i, s), (None,))[0] == f"r{who}"]
    f = expected(M, metric, sorted({(i, s) for s, i, *_ in mine}), f"{DATASET} expected {metric}")
    by = defaultdict(lambda: ([], []))                   # agent -> (in order, out of order) log ratios
    for s, i, a, flag in mine:
        if (f.get((i, s)) or 0) > 0:
            by[a][0 if flag else 1].append(math.log(done[(i, s)][1] / f[(i, s)]))
    say(f"bpic2012 {metric}: picks done by their starter alone, each against the model's forecast (log ratio, above 0 "
        f"slower than forecast); {len(mine)} picks, {len(by)} members of staff")
    within = [st.median(b) - st.median(a) for a, b in by.values()
              if len(a) + len(b) >= LEAST and len(a) >= FEW and len(b) >= FEW]
    if len(within) >= 5:
        w, l = sum(d < 0 for d in within), sum(d > 0 for d in within)
        say(f"  within staff ({len(within)} with {LEAST}+ picks, {FEW}+ of each): out of order against in order "
            f"{math.exp(st.median(within)):.2f} times, quicker against the forecast for {w} and slower for {l}, "
            f"p {sign_test(w, l):.3g}")
    else:
        say(f"  within staff: {len(within)} with {LEAST}+ picks and {FEW}+ of each, too few")
    staff = [(len(b) / (len(a) + len(b)), st.median(a + b)) for a, b in by.values() if len(a) + len(b) >= LEAST]
    rho = spearman([x for x, _ in staff], [y for _, y in staff]) if len(staff) >= 5 else None
    say(f"  across staff ({len(staff)} with {LEAST}+ picks): the share taken out of order against their median ratio, "
        f"rank correlation {'-' if rho is None else f'{rho:+.2f}'} (below 0, those taking out of order beat the "
        "forecast more)")


PICKS, OTHERS = 1500, 15                                 # advantage: picks read, evenly spaced; others waiting, at most


def advantage(M, metric, taken, say):
    """Self-selection as comparative advantage (2026-12-30, data/bpic2012/testing-ideas.md, From EVIDENCE.md): among
       the items waiting when a member of staff picked, was the pick the one where their own forecast beat
       everyone's by most? Each item's advantage for the starter, the log of the forecast in the starter's context
       (business step_forecast with the agent, their records weighted against everyone's) over everyone's, both
       leave-one-out medians; the picked item's place among those waiting by it (0 the most to the starter's
       advantage, 0.5 where it plays no part), mean with a 95% interval, step by step. Up to PICKS picks, OTHERS of
       those waiting each, chosen at random."""
    import random
    from business.analysis.forecasting import percentile
    rng = random.Random(0)
    mine = [x for x in taken if x[2] and x[1] in M["selections"]]
    mine = mine[::max(1, len(mine) // PICKS)][:PICKS]
    memo, cache = {}, {}

    def median(i, s, agent=None):
        k = (i, s, agent)
        if k not in cache:
            if i not in M["selections"]:
                cache[k] = None
            else:
                f = business.step_forecast(M, i, s, metric, agent=agent, memo=memo)
                cache[k] = percentile(f, 0.5) if f else None
        return cache[k]
    from simulation.progress import Progress
    bar = Progress(f"{DATASET} advantage {metric}", len(mine))
    by = defaultdict(list)
    for s, i, who, _, waiting in mine:
        bar.step()
        a = f"r{who}"
        pool = [i] + rng.sample(waiting, min(OTHERS, len(waiting)))
        adv = {}
        for o in pool:
            own, every = median(o, s, a), median(o, s)
            if own and every and own > 0 and every > 0:
                adv[o] = math.log(own / every)
        if i in adv and len(adv) > 1:
            by[s].append(place(adv[i], [v for o, v in adv.items() if o != i]))
    say(f"bpic2012 {metric}: the picked item's place among those waiting by the starter's advantage (0 most to their "
        f"advantage, 0.5 where it plays no part), mean with its 95% interval; {len(mine)} picks read")
    for s in B.ORDER:
        v = by.get(s, [])
        if len(v) < 30:
            say(f"  {s}: {len(v)}, too few")
            continue
        m, half = st.mean(v), 1.96 * st.stdev(v) / math.sqrt(len(v))
        say(f"  {s}: {m:.2f} ({m - half:.2f} to {m + half:.2f}; n {len(v)})")


def dispatch(M, metric, taken, say, found=None):
    """The dispatch replay (2026-12-30, data/bpic2012/testing-ideas.md, From EVIDENCE.md: built with comparative
       advantage). The recorded queues replayed: each step's items join when scheduled and leave at the recorded
       start times, each start serving one item chosen by a rule from those then waiting in the replay: as
       recorded, oldest first, or shortest forecast first (the model's leave-one-out median of the metric, one
       not forecast taken as the median of those that are); and (2026-12-30) at random, and shortest by the item's
       actual work, as if it were known, the bounds on what the forecast's order captures. The mean and median wait in hours under each, and the
       share of items waiting over a day. Staff, hours and start times are as recorded, so the rule changes only
       the order."""
    import heapq
    found = found or items()
    keys = sorted({(x[1], x[0]) for x in found if x[1] in M["selections"]})
    f = expected(M, metric, keys, f"{DATASET} expected {metric}")
    actual = {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            actual[(r.project, r.step)] = actual.get((r.project, r.step), 0) + r.value
    say(f"bpic2012 {metric}: the recorded queues replayed, the wait in hours under each rule (mean | median | share "
        f"over a day)")
    for step in B.ORDER:
        mine = [x for x in found if x[0] == step]
        if len(mine) < 30:
            continue
        known = sorted(v for (i, s), v in f.items() if s == step)
        fill = known[len(known) // 2] if known else 0
        size = {x[1]: f.get((x[1], step), fill) for x in mine}
        events = sorted([(x[2], 0, x[1]) for x in mine] + [(x[3], 1, x[1]) for x in mine])
        cells = []
        # (2026-12-30) the bounds on what the forecast captures: shortest by the item's actual work, as if known, and
        # a random order
        key = {"oldest": lambda i, t: t, "shortest": lambda i, t: size[i],
               "shortest actual": lambda i, t: actual.get((i, step), fill), "random": lambda i, t: rng.random()}
        rng = __import__("random").Random(0)
        for rule in ("recorded", "oldest", "random", "shortest", "shortest actual"):
            heap, waits, joined = [], [], {}
            for t, kind, i in events:
                if kind == 0:
                    joined[i] = t
                    if rule != "recorded":
                        heapq.heappush(heap, (key[rule](i, t), t, i))
                    continue
                if rule == "recorded":
                    waits.append((t - joined[i]).total_seconds() / 3600)
                    continue
                while heap:
                    _, at, o = heapq.heappop(heap)
                    waits.append((t - at).total_seconds() / 3600)
                    break
            cells.append(f"{rule} {st.mean(waits):.1f} | {st.median(waits):.1f} | "
                         f"{sum(w > 24 for w in waits) / len(waits):.2f}")
        say(f"  {step} ({len(mine)}): " + "; ".join(cells))


def own_wait(M, metric, taken, say, found=None):
    """The agent's own wait (2026-12-30, data/bpic2012/testing-ideas.md, From EVIDENCE.md): from an item's scheduling
       to its start, where the one who scheduled it starts it, the wait is theirs, not the queue's. Its share of the
       scheduled items; whether a member of staff's own waits persist: their median own wait in the earlier and
       later half of the dates, rank-correlated across staff with FEW or more in each half, beside the same for the
       waits on items someone else scheduled."""
    found = found or items()
    dates = sorted(x[3] for x in found)
    middle = dates[len(dates) // 2]
    kinds = {"own": defaultdict(lambda: ([], [])), "another's": defaultdict(lambda: ([], []))}
    n = defaultdict(int)
    for step, i, s, t, who, by in found:
        if not who or not by or s == t:
            continue
        k = "own" if who == by else "another's"
        n[k] += 1
        kinds[k][who][t >= middle].append((t - s).total_seconds() / 3600)
    other = n["another's"]
    say(f"bpic2012: scheduled items started, by their scheduler {n['own']}, by another {other}; each member "
        f"of staff's median wait in hours, earlier half against later, rank correlation across staff")
    for k, by in kinds.items():
        pairs = [(st.median(a), st.median(b)) for a, b in by.values() if len(a) >= FEW and len(b) >= FEW]
        rho = spearman([a for a, _ in pairs], [b for _, b in pairs]) if len(pairs) >= 5 else None
        say(f"  {k} waits: {len(pairs)} staff with {FEW}+ in each half, rank correlation "
            f"{'-' if rho is None else f'{rho:+.2f}'}")


TESTS = {"quicker": quicker, "beat": beat, "advantage": advantage, "dispatch": dispatch, "own-wait": own_wait}


def main(test, metric="work"):
    M = business.load_model(DATASET)
    found = items()
    if test in ("dispatch", "own-wait"):
        lines = []
        say = lambda s="": (print(s, flush=True), lines.append(s))
        TESTS[test](M, metric, None, say, found)
        (results(DATASET) / f"queue-choice-{test}-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return
    taken = picks(found)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    n = defaultdict(lambda: [0, 0])
    for s, _, _, flag, _ in taken:
        n[s][flag] += 1
    say("picks with others waiting, out of order / in order: " + ", ".join(f"{s} {n[s][0]} / {n[s][1]}" for s in B.ORDER))
    TESTS[test](M, metric, taken, say)
    (results(DATASET) / f"queue-choice-{test}-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
