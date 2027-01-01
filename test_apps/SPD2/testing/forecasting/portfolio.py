"""Portfolio risk (2026-12-30, data/<dataset>/testing-ideas.md, From EVIDENCE.md: Portfolio risk). EVIDENCE.md holds
that independence understates the risk where steps share a source, shown within projects; here at the level of a
firm's book of work: an agent's steps running at the same time share the firm's crews, cash and attention. Do their
overruns move together beyond chance, and how much wider is the book's overrun than independence gives?

Each step done by one agent alone (simulation.agent_view units), its value against the model's forecast
(simulation.agent_view readings, leave-one-out, r 0.5 and 0.8, up to LIMIT steps evenly spaced), the log ratio taken
less the agent's own mean, so an agent's habit is not read as moving together. Its span preparation.step_times'; an
agent's steps on one project with the same span counted once.

   pairs   for agents with two or more steps, up to PER steps each: the correlation of the log ratios over pairs of
           one agent's steps whose spans overlap, against pairs not overlapping; and the overlapping pairs'
           correlation against SHUFFLES worlds with the ratios dealt among each agent's steps (p, at or above)
   book    each agent's steps begun in the same month as its book: the spread of the book's summed log ratios over
           the sum of the steps' own spreads (1 where independent), against the same dealt (p)
   limits  each book's r 0.8 limit as independent steps give it and as widened by what other agents' books show
           (2026-12-30, see limits)

   py -m testing.forecasting.portfolio <dataset> <metric> [steps, comma separated]
                                    writes data/<dataset>/prospectingclaude/portfolio.txt"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np

import business
import preparation
from simulation import results
from simulation.agent_view import readings, units

LIMIT, PER, SHUFFLES = 20000, 60, 200
Z80 = 0.8416                                             # the standard normal's 0.8 quantile


def pair_index(by, index):
    """Index arrays (first, second) of the pairs of one agent's steps, overlapping in time and not."""
    same, apart = ([], []), ([], [])
    for ks in by.values():
        for x in range(len(ks)):
            for y in range(x + 1, len(ks)):
                (k1, a1, b1), (k2, a2, b2) = ks[x], ks[y]
                into = same if a1 <= b2 and a2 <= b1 else apart
                into[0].append(index[k1])
                into[1].append(index[k2])
    return tuple((np.array(a, dtype=np.int64), np.array(b, dtype=np.int64)) for a, b in (same, apart))


def corr(values, pair):
    a, b = values[pair[0]], values[pair[1]]
    return float(np.corrcoef(a, b)[0, 1]) if len(a) >= 30 and a.std() and b.std() else None


def book_spread(values, groups):
    num = sum(float(values[g].sum()) ** 2 for g in groups)
    den = sum(float((values[g] ** 2).sum()) for g in groups)
    return num / den if den else None


def main(dataset, metric, steps=None):
    M = business.load_model(dataset)
    found = units(M, metric, set(steps.split(",")) if steps else None)
    if len(found) > LIMIT:
        found = [found[k * len(found) // LIMIT] for k in range(LIMIT)]
    f = readings(M, metric, [(i, s) for i, s, *_ in found], (0.5, 0.8), f"{dataset} portfolio {metric}")
    times = preparation.step_times(M)
    raw, agent, width = {}, {}, {}
    # (2026-12-30, after review) one agent's steps on a project with the same start and end are one span of work
    # recorded once a step (Washington's trades on one affidavit), so counted once: the first by step
    spans, twice = set(), 0
    for i, s, a, _, v in sorted(found, key=lambda u: (u[0], u[1])):
        if (i, s) not in times or (i, s) not in f or f[(i, s)][0] <= 0:
            continue
        if (span := (i, a, times[(i, s)])) in spans:
            twice += 1
            continue
        spans.add(span)
        raw[(i, s)], agent[(i, s)] = math.log(v / f[(i, s)][0]), a
        if f[(i, s)][1] > f[(i, s)][0]:                  # the step's spread in logs, read off its r 0.8
            width[(i, s)] = math.log(f[(i, s)][1] / f[(i, s)][0]) / Z80
    mine = defaultdict(list)
    for k, a in agent.items():
        mine[a].append(k)
    rng = random.Random(0)
    ratio, by, books = {}, {}, defaultdict(list)
    for a, ks in mine.items():
        if len(ks) < 2:
            continue
        m = st.mean(raw[k] for k in ks)
        ks = ks if len(ks) <= PER else rng.sample(ks, PER)
        for k in ks:
            ratio[k] = raw[k] - m
            books[(a, times[k][0].strftime("%Y-%m"))].append(k)
        by[a] = [(k, times[k][0], times[k][1]) for k in ks]
    books = {b: ks for b, ks in books.items() if len(ks) >= 2}
    keys = sorted(ratio)
    index = {k: n for n, k in enumerate(keys)}
    values = np.array([ratio[k] for k in keys])
    same_pairs, apart_pairs = pair_index(by, index)
    groups = [np.array([index[k] for k in ks]) for ks in books.values()]
    agents = [np.array([index[k] for k, _, _ in ks]) for ks in by.values()]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"{dataset} {metric}: {len(raw)} steps by one agent with a forecast, {len(by)} agents with two or more "
        f"(up to {PER} each), {twice} steps sharing another's span counted once; log ratios less the agent's mean")
    same, apart = corr(values, same_pairs), corr(values, apart_pairs)
    book = book_spread(values, groups)
    high_pair, high_book, deal = 0, 0, np.random.default_rng(0)
    for k in range(SHUFFLES):
        if k % 50 == 0:
            print(f"  world {k + 1} of {SHUFFLES}", file=sys.stderr, flush=True)
        dealt = values.copy()
        for g in agents:                                 # the ratios dealt among each agent's own steps
            dealt[g] = deal.permutation(values[g])
        s2 = corr(dealt, same_pairs)
        high_pair += s2 is not None and same is not None and s2 >= same
        b2 = book_spread(dealt, groups)
        high_book += b2 is not None and book is not None and b2 >= book
    shown = lambda x: "-" if x is None else f"{x:+.3f}"
    say(f"  pairs of one agent's steps: overlapping in time {shown(same)} ({len(same_pairs[0])} pairs), not "
        f"{shown(apart)} ({len(apart_pairs[0])}); overlapping as high in {high_pair} of {SHUFFLES} worlds dealt "
        "within agents")
    if book is not None:
        say(f"  books (one agent's steps begun in a month, {len(books)} with two or more): the spread of the book's "
            f"summed log ratios {book:.2f} times the steps' own; as high in {high_book} of {SHUFFLES} worlds")
        # (2026-12-30, after the first runs: books wider, overlapping pairs not) the firm's own load, or a shock every
        # firm shares that month? Each ratio less the month's mean over the other agents' steps begun then, and the
        # book read again, against the same dealt
        total, count, own_t, own_n = defaultdict(float), defaultdict(int), defaultdict(float), defaultdict(int)
        for k in keys:
            m, a = times[k][0].strftime("%Y-%m"), agent[k]
            total[m] += ratio[k]
            count[m] += 1
            own_t[(a, m)] += ratio[k]
            own_n[(a, m)] += 1
        others = lambda k: ((total[mo] - own_t[(agent[k], mo)]) / (count[mo] - own_n[(agent[k], mo)])
                            if count[(mo := times[k][0].strftime("%Y-%m"))] > own_n[(agent[k], mo)] else 0.0)
        net = np.array([ratio[k] - others(k) for k in keys])
        book2, high2 = book_spread(net, groups), 0
        for k in range(SHUFFLES):
            dealt = net.copy()
            for g in agents:
                dealt[g] = deal.permutation(net[g])
            b2 = book_spread(dealt, groups)
            high2 += b2 is not None and book2 is not None and b2 >= book2
        if book2 is not None:
            say(f"  books, each step less the month's mean over the other agents' steps: {book2:.2f} times the "
                f"steps' own; as high in {high2} of {SHUFFLES} worlds")
        for line in limits(books, raw, width):
            say(line)
    (results(dataset) / "portfolio.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def limits(books, raw, width):
    """(2026-12-30, for SNN's contracts: is an agent's risk read job by job, or across its book?) Each book's limit at
       r 0.8 on its summed log ratios, its steps' spreads (read off each forecast's r 0.8, a lognormal's) added as if
       independent, against the same widened by the factor the other half of the agents' books show, the one that
       puts a fifth of them over (their 80th percentile of summed log ratio over summed spread, over Z80, squared;
       a mean of squares, first used, was set by the heaviest tails): the share of books over each (nominal 0.20),
       beside the steps' own share over their r 0.8."""
    from simulation.outcomes import half
    rows = []                                            # (agent, summed log ratio, summed spreads squared)
    for (a, _), ks in books.items():
        ks = [k for k in ks if k in width]
        if len(ks) >= 2:
            rows.append((a, sum(raw[k] for k in ks), sum(width[k] ** 2 for k in ks)))
    if len(rows) < 60:
        return [f"  book limits: {len(rows)} books, too few"]
    def fifth(h):
        z = sorted(x / math.sqrt(v) for a, x, v in rows if half(a) != h and v > 0)
        return (max(z[int(0.8 * len(z))], 0.0) / Z80) ** 2 if z else 1.0
    factor = {h: fifth(h) for h in (True, False)}
    plain = st.mean(x > Z80 * math.sqrt(v) for _, x, v in rows)
    widened = st.mean(x > Z80 * math.sqrt(factor[half(a)] * v) for a, x, v in rows)
    steps = [raw[k] > Z80 * width[k] for k in width]
    return [f"  book limits at r 0.8 ({len(rows)} books; nominal 0.20): the steps over their own {st.mean(steps):.2f}; "
            f"the books over, their steps as independent {plain:.2f}, widened by the other half's factor "
            f"({factor[True]:.2f} and {factor[False]:.2f}) {widened:.2f}"]


if __name__ == "__main__":
    main(*sys.argv[1:])
