"""Whether the credit rule credits what it should (2026-12-19), for TBP's innovation: an innovation of known gain planted
in real records, as no source holds one with a clear start, and read back by three rules.

A dataset's own step, the one with the most agents working it across its dates (ACTIVE or more records before the
variant and after), its residuals as they are (simulation.dated, centred), real trends and differences between agents
included. The variant is recorded once 40% of the step's records are in; half the agents adopt it, each at a date of
its own over the next 30%, and a third of those do not declare it. From its adoption an adopter's work takes GAIN less
(in log). In the worlds of each of TRENDS everyone's work also quickens steadily by that much over the record: none, a
mild one, and one as large as the gain.

   before              the declared adopters' work with the variant against the forecast held before it, the mean of all
                       work before it
   before, agent held  the same, each against its own work before, as the model estimates the agents' effects jointly
   alongside           against work without the variant at the same time, the agent and the period held (two-way, PERIODS
                       periods), agents who do not declare read as not using it

For each, the mean gain credited and the share of WORLDS worlds where it is credited, its 95% interval below zero (by
agent): with no gain planted, credit is false, about 2.5% expected. Undeclared adopters: agents declaring nothing whose
work breaks after the variant, the period held, beyond a one-sided 5%, among those who adopted and those who did not.

"power" asks how many adopters a credit needs, by the rule "alongside", all declaring: for each
number of adopters (ADOPTERS, and half the active agents), over POWER worlds, the records made with the variant, the
gain's standard error, and the smallest gain credited four times in five (2.8 standard errors), as a share of the time;
and how often GAIN itself is credited.

   py -m testing.planted.credit_planted <dataset>|all [power]     writes the dataset's section of
                                                             data/prospectingclaude/credit-rule.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.dated import centred, dated
from simulation.progress import Progress

WORLDS, GAIN, PERIODS, ACTIVE = 400, -0.2, 12, 5
TRENDS = (0.0, -0.05, -0.2)
ADOPTERS, POWER = (5, 10, 20, 40, 80, 160), 30
DATASETS = ("washington", "moodle", "scales", "sf-buildings")


def within(xs, groups):
    """xs less their group's mean."""
    xs = list(xs)
    for ks in groups:
        if ks:
            mean = sum(xs[k] for k in ks) / len(ks)
            for k in ks:
                xs[k] -= mean
    return xs


def holding(agents, periods, n):
    """A function taking out of a list what its agents and periods explain, exactly: the agents' means, then the
       periods, themselves less the agents' means, by least squares."""
    less = lambda xs: within(xs, agents)
    cols = []
    for ks in periods[1:]:
        x = [0.0] * n
        for k in ks:
            x[k] = 1.0
        cols.append(less(x))
    dot = lambda a, b: sum(map(float.__mul__, a, b))
    size = len(cols)
    # the inverse of the periods' products, by elimination
    rows = [[dot(a, b) for b in cols] + [float(i == j) for j in range(size)] for i, a in enumerate(cols)]
    for i in range(size):
        j = max(range(i, size), key=lambda j: abs(rows[j][i]))
        rows[i], rows[j] = rows[j], rows[i]
        if abs(rows[i][i]) < 1e-9:
            raise ValueError("a period no agent links to the others")
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for j in range(size):
            if j != i and rows[j][i]:
                rows[j] = [v - rows[j][i] * u for v, u in zip(rows[j], rows[i])]
    inverse = [r[size:] for r in rows]

    def held(xs):
        xs = less([float(x) for x in xs])
        on = [dot(c, xs) for c in cols]
        for c, line in zip(cols, inverse):
            by = dot(line, on)
            xs = [x - by * v for x, v in zip(xs, c)]
        return xs
    return held


def grouped(key):
    by = {}
    for k, g in enumerate(key):
        by.setdefault(g, []).append(k)
    return list(by.values())


def slope(y, d, agents):
    """(the gain of d, its standard error by agent), y and d already less what is held."""
    top = sum(v * v for v in d)
    if top < 1e-9:
        return None, None
    b = sum(u * v for u, v in zip(y, d)) / top
    return b, math.sqrt(sum(sum(d[k] * (y[k] - b * d[k]) for k in ks) ** 2 for ks in agents)) / top


def power(at, agents, held, active, start, say):
    """The smallest gain credited, by the number of adopters."""
    n, half = len(at), len(active) // 2
    sizes = sorted({k for k in ADOPTERS if k < half} | {half})
    bar = Progress("power", len(sizes) * POWER)
    plain = held([e for _, e in at])
    for size in sizes:
        errs, made, hits = [], [], []
        for w in range(POWER):
            bar.step()
            rng = random.Random(f"power {size} {w}")
            when = {a: start + rng.random() * 0.3 * n for a in rng.sample(active, size)}
            d = [float(who in when and k >= when[who]) for k, (who, _) in enumerate(at)]
            dd = held(d)
            b, err = slope([y + GAIN * v for y, v in zip(plain, dd)], dd, agents)
            if b is None:
                continue
            errs.append(err)
            made.append(sum(d))
            hits.append(b + 1.96 * err < 0)
        err = st.median(errs)
        say(f"  {size} adopters, a median of {st.median(made):.0f} records with the variant: standard error {err:.2f}; "
            f"the smallest gain credited four times in five {1 - math.exp(-2.8 * err):.0%} of the time; a gain of "
            f"{1 - math.exp(GAIN):.0%} credited in {st.mean(hits):.0%}")


def busiest(dataset):
    """(the step with the most active agents, its records [(agent, residual)] in order of time, those agents, where
       the variant is recorded)."""
    _, rows = dated(dataset)
    rows = centred(rows)
    best = None
    for s in sorted({r[1] for r in rows}):
        at = [(who, e) for _, x, who, _, e in rows if x == s]                # in order of time
        start, seen = int(0.4 * len(at)), {}
        for k, (who, _) in enumerate(at):
            seen.setdefault(who, [0, 0])[k >= start] += 1
        active = sorted(w for w, (a, b) in seen.items() if min(a, b) >= ACTIVE)
        if best is None or len(active) > len(best[2]):
            best = (s, at, active, start)
    return best


def run(dataset, say, how=None):
    s, at, active, start = busiest(dataset)
    if len(active) < 10:
        say(f"{dataset}: {len(active)} agents across the dates at {s}, too few")
        return
    n = len(at)
    agents, periods = grouped([w for w, _ in at]), grouped([k * PERIODS // n for k in range(n)])
    mine = {at[ks[0]][0]: ks for ks in agents}
    say(f"{dataset}, {s}: {n} records, {len(agents)} agents, {len(active)} of them with {ACTIVE}+ before and after; "
        f"{POWER if how else WORLDS} worlds of each kind")
    held = holding(agents, periods, n)
    if how:
        return power(at, agents, held, active, start, say)
    bar = Progress(f"{dataset} worlds", 2 * len(TRENDS) * WORLDS)
    for gain in (GAIN, 0.0):
        for trend in TRENDS:
            got, found = {"before": [], "before, agent held": [], "alongside": []}, {True: [], False: []}
            for w in range(WORLDS):
                bar.step()
                rng = random.Random(f"{trend} {w}")
                adopt = rng.sample(active, len(active) // 2)
                when = {a: start + rng.random() * 0.3 * n for a in adopt}
                silent = set(adopt[:len(adopt) // 3])
                y = [e + trend * k / n + (gain if who in when and k >= when[who] else 0.0)
                     for k, (who, e) in enumerate(at)]
                d = [float(who in when and who not in silent and k >= when[who]) for k, (who, _) in enumerate(at)]
                # the variant's work and all before it, nothing else
                some = [k for k in range(n) if d[k] or k < start]
                place = {k: j for j, k in enumerate(some)}
                group = [[place[k] for k in ks if k in place] for ks in agents]
                for rule, less in (("before", [range(len(some))]), ("before, agent held", group)):
                    got[rule].append(slope(within([y[k] for k in some], less), within([d[k] for k in some], less), group))
                yy, dd = held(y), held(d)
                b, err = slope(yy, dd, agents)
                got["alongside"].append((b, err))
                # those declaring nothing: their own break at the variant, less the period's level among them
                level = [0.0] * n
                for ks in periods:
                    plain = [y[k] for k in ks if not d[k]]
                    mean = st.fmean(plain) if plain else 0.0
                    for k in ks:
                        level[k] = mean
                for a in active:
                    if a in when and a not in silent:
                        continue
                    v = [(k, y[k] - level[k]) for k in mine[a]]
                    x, z = [e for k, e in v if k < start], [e for k, e in v if k >= start]
                    se = math.sqrt(st.variance(x) / len(x) + st.variance(z) / len(z))
                    found[a in silent].append(se > 0 and (st.mean(z) - st.mean(x)) / se < -1.645)
            cells = []
            for rule, v in got.items():
                v = [(b, e) for b, e in v if b is not None]
                cells.append(f"{rule} {st.mean(b for b, _ in v):+.2f}, credited in "
                             f"{st.mean(b + 1.96 * e < 0 for b, e in v):.0%}")
            say(f"  gain {gain:+.1f}, {f'everyone quickening {trend:+.2f}' if trend else 'no trend planted'}: " + "; ".join(cells)
                + f"; breaks flagged in {st.mean(found[True]):.0%} of undeclared adopters, {st.mean(found[False]):.0%} "
                f"of those who did not adopt")


def main(which, how=None):
    if which not in ("all", *DATASETS) or how not in (None, "power"):
        sys.exit(f"credit_planted: {which} {how or ''} is not one of {', '.join(DATASETS)}, with power or nothing")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("credit-rule.txt", f"{dataset} {how}" if how else dataset,
                        [k for d in DATASETS for k in (d, f"{d} power")]):
                run(dataset, lambda s="": print(s, flush=True), how)


if __name__ == "__main__":
    main(*sys.argv[1:])
