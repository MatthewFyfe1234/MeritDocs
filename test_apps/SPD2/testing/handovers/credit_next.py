"""Whether a practice whose benefit falls on the next step is traced to where it began (2026-12-20), for SNN's records that
follow the links: the damp cloth round the tin, whose gain shows in the icing. The answer is planted in real records, as
no source holds one known.

At each pair of steps a product is handed across (simulation.handovers), the later step's residuals as they are
(simulation.dated, centred), with who gave and who received on each. Half the givers with ACTIVE or more records each
side of START of the record take up a practice from then on, and their receivers' work takes GAIN less (in log), the
giver's own nothing. Over WORLDS worlds:

   declared     the practice recorded: its gain at the later step, the giver, the receiver and the period held, and at
                the earlier step, where it has none; how often each is credited, its 95% interval below zero by giver
   undeclared   only who did what is known: after START, each agent's effect on the later step's work. The slip is how
                far the receivers of the adopters' work are read as better than those of others' (the correlation of a
                receiver's effect with the share of its work that came from adopters), reading the receiver alone and
                reading giver and receiver together; and how much better the adopters are read than the other givers,
                of the gain planted

The same with nothing planted says what each reads by chance.

   py -m testing.handovers.credit_next <dataset>|all     writes the dataset's section of
                                                  data/prospectingclaude/credit-next.txt"""

import random
import statistics as st
import sys

from simulation import across
from testing.planted.credit_planted import grouped, slope, within
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from testing.planted.linkage import together
from simulation.progress import Progress
from simulation.scoring import shown, spearman

WORLDS, GAIN, START, ACTIVE, PERIODS, ROUNDS, LEAST = 100, -0.2, 0.4, 5, 8, 40, 10
RATIO = 10                                               # the noise's variance over the effects', as records shrink by


def held(xs, groupings):
    """xs less the givers', the receivers' and the periods' means, taken in turn until they settle."""
    for _ in range(ROUNDS):
        before = xs
        for groups in groupings:
            xs = within(xs, groups)
        if max(abs(a - b) for a, b in zip(xs, before)) < 1e-4:
            break
    return xs


def credited(y, d, groupings, givers):
    """(the gain read, whether it is credited) of d on y; None where nothing is left of d, or the step was not timed."""
    if len(y) < LEAST:
        return None
    b, err = slope(held(y, groupings), held(d, groupings), givers)
    return None if b is None else (b, b + 1.96 * err < 0)


def pair(dataset, names, rows, first, say):
    """One pair of steps: rows its later work, first {project: the earlier step's residual}."""
    n = len(rows)
    start = int(START * n)
    sides = {}
    for k, (_, _, giver, _, _) in enumerate(rows):
        sides.setdefault(giver, [0, 0])[k >= start] += 1
    active = sorted(a for a, (x, y) in sides.items() if min(x, y) >= ACTIVE)
    label = f"{names[0]} to {names[1]}"
    if len(active) < LEAST:
        say(f"  {label}: {n} handed on, {len(active)} givers with {ACTIVE}+ before and after, too few")
        return
    givers, receivers = [r[2] for r in rows], [r[3] for r in rows]
    gs, periods = grouped(givers), grouped([k * PERIODS // n for k in range(n)])
    groupings = [gs, grouped(receivers), periods]
    own = [k for k in range(n) if rows[k][1] in first]   # those whose earlier step was read too
    place = {k: j for j, k in enumerate(own)}
    own_gs = grouped([givers[k] for k in own])
    own_groupings = [own_gs, grouped([k * PERIODS // n for k in own])]
    after = [k for k in range(n) if k >= start]
    got, bar = {}, Progress(f"{dataset} {label}", 2 * WORLDS)
    for gain in (GAIN, 0.0):
        add = lambda k, v: got.setdefault((gain, k), []).append(v) if v is not None else None
        for w in range(WORLDS):
            bar.step()
            rng = random.Random(f"{label} {w}")
            takes = set(rng.sample(active, len(active) // 2))
            d = [float(k >= start and givers[k] in takes) for k in range(n)]
            y = [r[4] + gain * x for r, x in zip(rows, d)]
            add("later", credited(y, d, groupings, gs))
            add("earlier", credited([first[rows[k][1]] for k in own], [d[k] for k in own], own_groupings, own_gs))
            alone, share = {}, {}
            for k in after:
                alone.setdefault(receivers[k], []).append(y[k])
                share.setdefault(receivers[k], []).append(d[k])
            some = [b for b, v in alone.items() if len(v) >= ACTIVE]
            if len(some) >= LEAST:
                shares = [st.fmean(share[b]) for b in some]
                both = together([(receivers[k], givers[k], y[k]) for k in after], RATIO)
                # quicker is lower, so a slip reads as a negative correlation: shown turned about
                for way, est in (("alone", {b: sum(v) / (len(v) + RATIO) for b, v in alone.items()}), ("both", both)):
                    r = spearman([-est[b] for b in some], shares)
                    add(f"slip {way}", r)
            est = together([(givers[k], receivers[k], y[k]) for k in after], RATIO)
            rest = [a for a in active if a not in takes]
            add("adopters", st.fmean(est[a] for a in takes) - st.fmean(est[a] for a in rest))
    say(f"  {label}: {n} handed on, {len(gs)} givers ({len(active)} active), {len(groupings[1])} receivers, each giver "
        f"passing to a median of {st.median(len({receivers[k] for k in ks}) for ks in gs if len(ks) >= ACTIVE):.0f}")
    for gain in (GAIN, 0.0):
        cell = lambda k: (f"{st.fmean(b for b, _ in got[gain, k]):+.2f}, credited in "
                          f"{st.fmean(c for _, c in got[gain, k]):.0%}") if got.get((gain, k)) else "-"
        mean = lambda k: st.fmean(got[gain, k]) if got.get((gain, k)) else None
        say(f"    {'a gain of ' + format(-gain, '.1f') if gain else 'nothing'} planted, declared: at {names[1]} "
            f"{cell('later')}; at {names[0]} {cell('earlier')}; undeclared: the slip to the receivers "
            f"{shown(mean('slip alone'))} read alone, {shown(mean('slip both'))} with the giver; the adopters read as "
            f"{shown(mean('adopters'))} against the other givers")


def run(dataset, say):
    M, rows = dated(dataset, PAIRS[dataset][0])
    rows = centred(rows)
    say(f"{dataset}, {PAIRS[dataset][0]}: {WORLDS} worlds of each kind, the gain {GAIN} in log at the later step")
    for (u, v), later in handed(dataset, rows, M).items():
        pair(dataset, (u, v), later, {p: e for p, s, _, _, e in rows if s == u}, say)


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"credit_next: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("credit-next.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
