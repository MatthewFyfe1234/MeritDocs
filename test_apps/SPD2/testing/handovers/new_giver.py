"""Whether a receiver's work changes with who it receives from (2026-12-20), for SNN's shift swap (Figure 4) on real records:
when an agent's next piece of work comes from a different giver than its last, does the time it takes change as the two
givers' records with other receivers say?

At each pair of steps a product is handed across (simulation.handovers), the later step's residuals (simulation.dated,
centred), in order of time. A giver's rating, at the time of the later piece, is the model's: the receiver's forecast
with the work the giver handed to other receivers before then as a further context, as a share of the receiver's
forecast alone (changes), LEASTS or more such pieces. Over a receiver's pieces in a row from different givers: the rank correlation of the change in its
residual with the difference in the givers' ratings; the slope, 1 where a rating carries over whole; and the change
where the better-rated giver came in less where the worse did, 95% intervals over the receivers resampled.

The same with the givers' names dealt afresh among each receiver's pieces (SHUFFLES times) says what chance gives, the
share of them as high (p).

   py -m testing.handovers.new_giver <dataset>|all     writes the dataset's section of data/prospectingclaude/new-giver.txt"""

import math
import random
import sys

from simulation import across
from simulation.agent_view import rated_in
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from simulation.progress import Progress
from simulation.scoring import interval, shown, spearman
from testing.trace.switching import parted, slope

LEASTS, SHUFFLES = (3, 10), 20                           # 2026-12-28, 100 before: each now the model's forecasts


def dealt(rows, rng):
    """The rows with the givers' names dealt afresh among each receiver's pieces; rows [(time, project, giver,
       receiver, residual)]."""
    mine, made = {}, list(rows)
    for k, row in enumerate(rows):
        mine.setdefault(row[3], []).append(k)
    for ks in mine.values():
        names = [rows[k][2] for k in ks]
        rng.shuffle(names)
        for k, g in zip(ks, names):
            made[k] = (*rows[k][:2], g, *rows[k][3:])
    return made


def changes(M, metric, v, rows, memo, read=None, label=None):
    """{least: [(receiver, the new giver's rating less the old's, the change in the residual)]}; rows [(time, project,
       giver, receiver, residual)] in order of time, the later step v's. Each giver's rating the model's at the piece:
       its forecast with the work the giver handed to other receivers before then as a further context, beyond the
       receiver's own context (simulation.agent_view rated_in, agent the receiver; 2026-12-28, before, the residuals
       of that work less its receivers' levels, shrunk at h / (h + k) by hand), givers with least or more such pieces.
       With read, a value for each row (or a tuple of them, the change then a tuple), the change is in that
       (testing.handovers.harder_work)."""
    giver_of = {p: g for _, p, g, _, _ in rows}
    handed_by = {}                                       # giver: its projects, the most its context can match
    for p, g in giver_of.items():
        handed_by.setdefault(g, set()).add(p)
    handed_by = {g: frozenset(ps) for g, ps in handed_by.items()}
    gave, last = {}, {}                                  # giver: {receiver: pieces}; receiver: (giver, value) of its last
    out = {n: [] for n in LEASTS}
    bar = Progress(label, len(rows)) if label else None
    for (t, p, giver, receiver, e), y in zip(rows, read or [r[4] for r in rows]):
        if bar:
            bar.step()
        before = last.get(receiver)
        if before and before[0] != giver:
            counts = [sum(n for b, n in gave.get(g, {}).items() if b != receiver) for g in (before[0], giver)]
            rating = []
            for g in (before[0], giver) if max(counts) and min(counts) >= min(LEASTS) else ():
                test = lambda rec, g=g: bool(giver_of.get(rec.project) == g and rec.agents and receiver not in rec.agents
                                             and rec.time and str(rec.time) < t)
                test.projects = handed_by[g]             # read on the giver's projects alone (contexts.records_in)
                rating.append(rated_in(M, p, [v], metric, f"gave {g} not {receiver}", test, memo, agent=receiver))
            if len(rating) == 2 and None not in rating:
                for least in LEASTS:
                    if min(counts) >= least:
                        out[least].append((receiver, rating[1] - rating[0],
                                           tuple(a - b for a, b in zip(y, before[1])) if isinstance(y, tuple)
                                           else y - before[1]))
        last[receiver] = (giver, y)
        at = gave.setdefault(giver, {})
        at[receiver] = at.get(receiver, 0) + 1
    return out


def rank(rs):
    return spearman([d for _, d, _ in rs], [y for _, _, y in rs]) if rs else None


def run(dataset, say):
    M, rows = dated(dataset, PAIRS[dataset][0])
    say(f"{dataset}, {PAIRS[dataset][0]}: the change in a receiver's work when its giver changes")
    metric, memo = PAIRS[dataset][0], {}
    for (u, v), later in handed(dataset, centred(rows), M).items():
        real = changes(M, metric, v, later, memo, label=f"{dataset} {u} to {v}, rated")
        chance = {n: [] for n in LEASTS}
        for w in range(SHUFFLES if len(real[LEASTS[0]]) >= 50 else 0):
            for n, rs in changes(M, metric, v, dealt(later, random.Random(w)), memo,
                                 label=f"{dataset} {u} to {v}, dealt afresh {w + 1} of {SHUFFLES}").items():
                if (r := rank(rs)) is not None:
                    chance[n].append(r)
        for n, rs in real.items():
            by = {}
            for r in rs:
                by.setdefault(r[0], []).append(r)
            cases = list(by.values())
            label = f"  {u} to {v}, both givers with {n}+ pieces for others"
            if len(rs) < 50 or len(cases) < 10:
                say(f"{label}: {len(rs)} changes, {len(cases)} receivers, too few")
                continue
            flat = lambda cs: [r for c in cs for r in c]
            say(f"{label}: {len(rs)} changes, {len(cases)} receivers")
            high = sum(r >= rank(rs) for r in chance[n])
            for name, of in (("rank correlation", rank), ("slope", slope),
                             ("better giver in less worse, in log",
                              lambda rs: None if (x := parted(rs)) is None else x[0] - x[1])):
                span = interval(cases, lambda cs: of(flat(cs)), draws=500)
                say(f"    {name}: {shown(of(rs))} ({span[0]:+.2f} to {span[1]:+.2f})"
                    + (f"; p {(high + 1) / (len(chance[n]) + 1):.3f} against givers dealt afresh"
                       if of is rank else ""))
            if x := parted(rs):
                say(f"    the time taken after: {math.exp(x[0]) - 1:+.0%} with the better, {math.exp(x[1]) - 1:+.0%} "
                    f"with the worse")


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"new_giver: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("new-giver.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
