"""Whether a receiver's work changes with who it receives from (2026-12-20), for SNN's shift swap (Figure 4) on real records:
when an agent's next piece of work comes from a different giver than its last, does the time it takes change as the two
givers' records with other receivers say?

At each pair of steps a product is handed across (simulation.handovers), the later step's residuals (simulation.dated,
centred), in order of time. A giver's rating, at the time of the later piece, is the mean of the residuals of the work
it gave to other receivers before then, each less its receiver's own mean so far, LEASTS or more of them, shrunk at
h / (h + k). Over a receiver's pieces in a row from different givers: the rank correlation of the change in its
residual with the difference in the givers' ratings; the slope, 1 where a rating carries over whole; and the change
where the better-rated giver came in less where the worse did, 95% intervals over the receivers resampled.

The same with the givers' names dealt afresh among each receiver's pieces (SHUFFLES times) says what chance gives, the
share of them as high (p).

   py -m simulation.new_giver <dataset>|all     writes the dataset's section of data/prospectingclaude/new-giver.txt"""

import math
import random
import sys

from business.project import CONTEXT_K
from simulation import across
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from simulation.progress import Progress
from simulation.scoring import interval, shown, spearman
from simulation.switching import parted, slope

LEASTS, SHUFFLES = (3, 10), 100


def dealt(rows, rng):
    """The rows with the givers' names dealt afresh among each receiver's pieces."""
    mine, made = {}, list(rows)
    for k, (_, receiver, _) in enumerate(rows):
        mine.setdefault(receiver, []).append(k)
    for ks in mine.values():
        names = [rows[k][0] for k in ks]
        rng.shuffle(names)
        for k, g in zip(ks, names):
            made[k] = (g, *rows[k][1:])
    return made


def changes(rows, read=None):
    """{least: [(receiver, the new giver's rating less the old's, the change in the residual)]}; rows
       [(giver, receiver, residual)] in order of time. With read, a value for each row, the change is in that, the
       ratings still made on the residuals (simulation.harder_work)."""
    level, record, last = {}, {}, {}                     # receiver: (sum, n); giver: receiver: (sum, n); its last piece
    out = {n: [] for n in LEASTS}
    for (giver, receiver, e), y in zip(rows, read or [e for _, _, e in rows]):
        before = last.get(receiver)
        if before and before[0] != giver:
            had = []
            for g in (before[0], giver):
                some = [v for b, v in record.get(g, {}).items() if b != receiver]
                had.append((sum(s for s, _ in some), sum(n for _, n in some)))
            (a, n), (b, m) = had
            for least in LEASTS:
                if min(n, m) >= least:
                    out[least].append((receiver, b / (m + CONTEXT_K) - a / (n + CONTEXT_K), y - before[1]))
        last[receiver] = (giver, y)
        s, n = level.get(receiver, (0.0, 0))
        if n:                                            # its receiver's own level known, from what it did before
            at = record.setdefault(giver, {})
            x, k = at.get(receiver, (0.0, 0))
            at[receiver] = (x + e - s / n, k + 1)
        level[receiver] = (s + e, n + 1)
    return out


def rank(rs):
    return spearman([d for _, d, _ in rs], [y for _, _, y in rs]) if rs else None


def run(dataset, say):
    M, rows = dated(dataset, PAIRS[dataset][0])
    say(f"{dataset}, {PAIRS[dataset][0]}: the change in a receiver's work when its giver changes")
    for (u, v), later in handed(dataset, centred(rows), M).items():
        told = [(giver, receiver, e) for _, _, giver, receiver, e in later]
        real = changes(told)
        chance, bar = {n: [] for n in LEASTS}, Progress(f"{dataset} {u} to {v}", SHUFFLES)
        for w in range(SHUFFLES if len(real[LEASTS[0]]) >= 50 else 0):
            bar.step()
            for n, rs in changes(dealt(told, random.Random(w))).items():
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
