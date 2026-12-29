"""A method's effect planted where the method is chosen by how hard the case is (2026-12-22), to tell a real null (the
hospital's balanced fluids against saline, no difference by any design tried) from a blind spot. Each dataset's projects
with the outcome recorded (simulation.outcomes OUTCOMES) and its steps forecast, the outcome as it is. A method is given
to SHARE of them, the highest by a score with noise of its own (NOISE), by CHOICE:

   at random       a trial
   by the record   the outcome expected among like cases (simulation.outcomes expected_outcome), which the reading holds
   by the case     how hard the case ran: the mean of its steps' residuals against the model's forecast, which the like
                   cases do not hold; hidden severity, showing in the time as in the outcome
   by both         the two scores together

Each of the method's projects with a bad outcome is turned good with the chance that takes GAINS points off their rate.
Read as the real tests read it: the outcome less its expected value among like cases (recomputed on the planted
outcomes), the method's mean less the rest's, in points, its 95% interval over the projects. Over WORLDS worlds of each:
the mean read, and the share credited (interval below zero) and blamed (above).

Pass mark, fixed before the first run: at random and by the record, the 10-point gain credited in 80% of worlds or more
and the null credited or blamed in 5% or fewer. By the case is the blind spot: how far it moves the null, and whether
the 10-point gain still reads as a gain.

Held for how the case ran (2026-12-22, after by the case read a gain or a harm with nothing planted in seven of eleven
sources): the same outcomes read again with the case's score (its steps' mean residual, as recorded, without the
choice's noise) held linearly beside the method, the method's coefficient in points, its 95% interval classical. Its
pass mark, fixed before its first run: by the case, the null credited or blamed in 10% of worlds or fewer and the
10-point gain credited in 80% or more, in every source where the like cases alone missed either.

Held in fifths (2026-12-22, after the line left the mines' false gain as it was and Cincinnati's and Mapping's
partly, their outcomes yes or no): the score held by its fifths over the projects, so a link that is not a line is
held too. The same pass mark, fixed before its first run.

   py -m testing.planted.method_planted <dataset>|all [worlds]     writes the dataset's section of
                                                              data/prospectingclaude/method-planted.txt; with worlds
                                                              other than 40 (a check on a narrow miss) under
                                                              "<dataset> <worlds> worlds\""""

import math
import random
import statistics as st
import sys

import numpy as np

from simulation import across
from simulation.outcomes import HELD, MIN, OUTCOMES, like, load, outcome, residuals
from simulation.progress import Progress

WORLDS, SHARE, NOISE = 40, 0.3, 1.0
GAINS = (0, 5, 10)                                       # points off the method's bad-outcome rate
CHOICES = ("at random", "by the record", "by the case", "by both")


def groups(M, dataset, ps, out):
    """([the like-case groups each project belongs to], [the one each is read against]), as expected_outcome
       chooses it: those sharing HELD's factors too where more than MIN do, else its kind and size; -1 where neither
       has more than MIN."""
    keys, member = {}, []
    for p in ps:
        mine = [(held, like(M, dataset, p, held)) for held in ((True, False) if dataset in HELD else (False,))]
        for k in mine:
            keys.setdefault(k, []).append(p)
        member.append(mine)
    index = {k: j for j, k in enumerate(keys)}
    of = [next((index[k] for k in mine if len(keys[k]) > MIN), -1) for mine in member]   # the held first
    return [[index[k] for k in mine] for mine in member], of


def expected(ys, grouping):
    """Each project's outcome expected among its like cases, leave-one-out, each group summed over all its members."""
    member, of = grouping
    sums, counts = {}, {}
    for y, gs in zip(ys, member):
        for g in gs:
            sums[g] = sums.get(g, 0) + y
            counts[g] = counts.get(g, 0) + 1
    total, n = sum(ys), len(ys)
    return [(sums[g] - y) / (counts[g] - 1) if g >= 0 else (total - y) / (n - 1) for y, g in zip(ys, of)]


def read(ys, exp, given):
    """(the method's mean outcome less expected, less the rest's, in points; its 95% interval, normal)."""
    a = [y - e for y, e, m in zip(ys, exp, given) if m]
    b = [y - e for y, e, m in zip(ys, exp, given) if not m]
    d = st.fmean(a) - st.fmean(b)
    se = math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))
    return 100 * d, 100 * (d - 1.96 * se), 100 * (d + 1.96 * se)


def held(ys, exp, given, case, fifths=None):
    """The method's coefficient beside the case's score, the outcome less expected on both, in points: (read, 95%
       interval), classical; with fifths (each case's fifth of the score, 0 to 4) the score held by its fifths instead
       of along a line."""
    r = np.array(ys, float) - np.array(exp, float)
    if fifths is None:
        X = np.column_stack([np.ones(len(r)), np.array(given, float), np.array(case, float)])
    else:
        f = np.array(fifths)
        X = np.column_stack([np.ones(len(r)), np.array(given, float), *((f == k).astype(float) for k in range(1, 5))])
    beta, *_ = np.linalg.lstsq(X, r, rcond=None)
    resid = r - X @ beta
    s2 = resid @ resid / (len(r) - X.shape[1])
    se = math.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    return 100 * beta[1], 100 * (beta[1] - 1.96 * se), 100 * (beta[1] + 1.96 * se)


def shares(got):
    """(the mean read, the share credited, the share blamed)."""
    return (st.fmean(d for d, _, _ in got), sum(hi < 0 for _, _, hi in got) / len(got),
            sum(lo > 0 for _, lo, _ in got) / len(got))


def standard(xs):
    m, s = st.fmean(xs), st.pstdev(xs) or 1.0
    return [(x - m) / s for x in xs]


def run(dataset, say, worlds=WORLDS):
    M = load(dataset)
    out = outcome(M, dataset)
    hard = {}
    for p, _, _, e in residuals(M, dataset, field=None):
        if p in out:
            hard.setdefault(p, []).append(e)
    ps = sorted(hard)
    ys = [out[p] for p in ps]
    of = groups(M, dataset, ps, out)
    # the like cases' rate with the case itself in (2026-12-22; before, left out, so a case's own good outcome raised
    # its score and the method went to the cases that went well, a gain read where none was planted)
    member, chosen = of
    sums, counts = {}, {}
    for y, g in zip(ys, chosen):
        sums[g], counts[g] = sums.get(g, 0) + y, counts.get(g, 0) + 1
    record = standard([sums[g] / counts[g] for g in chosen])
    case = standard([st.fmean(hard[p]) for p in ps])
    both = standard([a + b for a, b in zip(record, case)])
    scores = {"at random": [0.0] * len(ps), "by the record": record, "by the case": case, "by both": both}
    rate = sum(ys) / len(ys)
    rho = st.correlation(case, ys)
    say(f"{dataset}: {len(ps)} projects, {100 * rate:.1f}% going badly; how hard the case ran goes with the outcome at "
        f"{rho:+.2f}; the method given to {SHARE:.0%}; {worlds} worlds each; read in points, the method less the rest, "
        f"each against its like cases, then with how the case ran held as well")
    bar, told, kept, inband = Progress(f"{dataset} worlds", len(CHOICES) * len(GAINS) * worlds), {}, {}, {}
    cuts = st.quantiles(case, n=5)
    fifth = [sum(x > c for c in cuts) for x in case]
    k = round(SHARE * len(ps))
    for choice in CHOICES:
        for gain in GAINS:
            got, also, banded = [], [], []
            for w in range(worlds):
                bar.step()
                rng = random.Random(f"{dataset} {choice} {gain} {w}")
                noisy = [x + rng.gauss(0, NOISE) for x in scores[choice]]
                top = set(sorted(range(len(ps)), key=lambda j: -noisy[j])[:k])
                given = [j in top for j in range(len(ps))]
                bad = sum(ys[j] for j in top) / k
                turn = min(1.0, gain / 100 / bad) if bad else 0.0
                planted = [0 if given[j] and y and rng.random() < turn else y for j, y in enumerate(ys)]
                exp = expected(planted, of)
                got.append(read(planted, exp, given))
                also.append(held(planted, exp, given, case))
                banded.append(held(planted, exp, given, case, fifth))
            told[(choice, gain)], kept[(choice, gain)], inband[(choice, gain)] = got, also, banded
            mean, credited, blamed = shares(got)
            m2, c2, b2 = shares(also)
            m3, c3, b3 = shares(banded)
            say(f"  {choice}, {gain} points planted: read {mean:+.1f} points; credited in {credited:.0%}, blamed in "
                f"{blamed:.0%}; held for how it ran {m2:+.1f}, credited in {c2:.0%}, blamed in {b2:.0%}; held in "
                f"fifths {m3:+.1f}, credited in {c3:.0%}, blamed in {b3:.0%}")
    ok = all(sum(hi < 0 for _, _, hi in told[(c, 10)]) >= 0.8 * worlds and
             sum(hi < 0 or lo > 0 for _, lo, hi in told[(c, 0)]) <= 0.05 * worlds
             for c in ("at random", "by the record"))
    say(f"  pass mark (at random and by the record: 10 points credited in 80%+, the null read in 5% or fewer): "
        f"{'passed' if ok else 'not passed'}")
    null = kept[("by the case", 0)]
    fixed = (sum(hi < 0 or lo > 0 for _, lo, hi in null) <= 0.10 * worlds and
             sum(hi < 0 for _, _, hi in kept[("by the case", 10)]) >= 0.8 * worlds)
    say(f"  pass mark, held for how it ran (by the case: the null read in 10% or fewer, 10 points credited in 80%+): "
        f"{'passed' if fixed else 'not passed'}")
    null = inband[("by the case", 0)]
    fixed = (sum(hi < 0 or lo > 0 for _, lo, hi in null) <= 0.10 * worlds and
             sum(hi < 0 for _, _, hi in inband[("by the case", 10)]) >= 0.8 * worlds)
    say(f"  pass mark, held in fifths (the same): {'passed' if fixed else 'not passed'}")


def main(which, worlds=WORLDS):
    if which not in ("all", *OUTCOMES):
        sys.exit(f"method_planted: {which} is not one of {', '.join(OUTCOMES)}")
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            key = dataset if worlds == WORLDS else f"{dataset} {worlds} worlds"
            with across("method-planted.txt", key, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True), worlds)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else WORLDS)
