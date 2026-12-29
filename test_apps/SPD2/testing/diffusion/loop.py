"""The whole loop, simulated (2026-12-20), for TBP's main claim and SNN's diffusion: firms work, record, read the records
they can see, take up what looks better and now and then try something new, for YEARS years. Whether good practice then
spreads sooner and work improves where the trace is shared, and when it does not. A simulation: it shows what follows
from the settings, not what real firms would do.

Taken from a source's records, at its step with the most active agents: the firms (its agents, FIRMS of them drawn), how
many records each makes in a year, how far their usual levels differ, and how far one record falls from its agent's level.

Each quarter every firm does its work by one method, the standard one at first. A record is the firm's level, the method's
effect, how that method suits the firm, and noise. A firm reads the records it sees less the recording firm's level, as
well as its records let that be known. A method's forecast is its mean over those records at n / (n + 20), the firm's own
records weighed against the rest at h / (h + 20), as the model mixes contexts. In a quarter a firm turns to the method
forecast best with chance follow, and with chance attempt tries one: a method it sees with under 20 records or, as often
and where there is none, a new one of its own. New methods' effects are drawn about half a spread worse than the standard
one, so about three in ten are better. Three worlds, the same but for what a firm sees:

   alone      its own records
   contacts   its own and those of a few other firms, for what spreads without a trace by word and by people moving
   trace      those and every firm's that declares (2026-12-20; before, not its contacts' unless they declared, which made a
              thin trace worse than none)

Settings (BASE), each varied alone from the base, then several at once:

   spread     the spread of new methods' effects, as a share of the spread between the firms' levels
   suits      how far a method's effect differs from firm to firm, as a share of that spread
   follow, attempt, contacts, firms    as above
   silent     the share of firms whose records are not in the trace, though they read it
   delay      years before a record is in the trace
   boast      the share of firms declaring their own new methods as quicker than they are, by one spread
   idle       the share of new methods no longer tried where there is a trace, others' being free to copy
   settle     1 where a firm stops trying once it sees a method forecast half a spread better than the standard one, in
              every world, so that sharing can end the search early
   mix        0 where a firm reads everyone's records alike, its own weighed no more

For each, over WORLDS worlds: the time saved in the last year, the mean over the work of its method's true effect for the
firm; how much less time the work then takes with the trace than with contacts alone and the 95% interval of that mean; in how many worlds the trace ended the worse; and
reach, the years from the first trial to a quarter of the firms working by it, for the best new method of the first half,
the median, "never" where most worlds do not get there.

Credit (2026-12-20), for TBP's crediting of an originator by the gain measured across its adopters: what trying pays a
firm, when what counts is its time against the field's, since others copying what works erodes its lead. Each new
method's return to its inventor over HOLD quarters, alone, with contacts and in the trace, and in the trace with CREDITS
of what the others working by it save besides; and the credit at which trying in the trace pays nothing, as much as
alone, and as much as with contacts. The credit is not taken from the adopters' standing, which a real one would be.

   py -m testing.diffusion.loop <dataset>|all          writes the dataset's section of data/prospectingclaude/loop.txt
   py -m testing.diffusion.loop <dataset>|all credit   writes it in data/prospectingclaude/loop-credit.txt"""

import math
import statistics as st
import sys
from datetime import datetime

import numpy as np

from simulation import across
from testing.planted.credit_planted import DATASETS
from simulation.dated import centred, dated
from simulation.progress import Progress

YEARS, QUARTERS, WORLDS, PRIOR, LEAST, HOLD = 10, 4, 200, 20, 5, 8
CREDITS = (0.0, 0.05, 0.1, 0.25, 0.5)
SEES = ("alone", "contacts", "trace")
BASE = {"spread": 0.5, "suits": 0.5, "follow": 0.5, "attempt": 0.05, "contacts": 3, "firms": 100, "silent": 0.0,
        "delay": 0.0, "boast": 0.0, "idle": 0.0, "settle": 0, "mix": 1}
VARIED = {"spread": (0.25, 1.0), "suits": (0.0, 1.0, 2.0), "follow": (0.1, 1.0), "attempt": (0.01, 0.2),
          "contacts": (1, 10), "firms": (20, 300), "silent": (0.5, 0.9), "delay": (1.0, 3.0), "boast": (0.1, 0.3, 0.6),
          "idle": (0.5, 0.8, 0.9, 1.0), "settle": (1,), "mix": (0,)}
TOGETHER = [{"silent": 0.5, "delay": 1.0}, {"silent": 0.5, "delay": 1.0, "boast": 0.3, "idle": 0.5, "suits": 1.0},
            {"silent": 0.9, "delay": 3.0, "boast": 0.6, "idle": 0.9, "suits": 2.0, "follow": 0.1},
            {"suits": 2.0, "mix": 0}, {"settle": 1, "boast": 0.3}]


def measured(dataset):
    """(the step, each firm's records a year, the spread between the firms' levels, the spread of one firm's records)."""
    _, rows = dated(dataset)
    rows = centred(rows)
    by = {}
    for _, s, who, t, e in rows:
        by.setdefault(s, {}).setdefault(who, []).append((str(t), e))
    s = max(sorted(by), key=lambda x: sum(len(v) >= 2 * LEAST for v in by[x].values()))
    mine = [v for v in by[s].values() if len(v) >= LEAST]
    ends = sorted(t for v in mine for t, _ in v)
    day = lambda t: datetime.fromisoformat(t[:10])
    years = (day(ends[int(0.99 * (len(ends) - 1))]) - day(ends[int(0.01 * len(ends))])).days / 365.25
    n = sum(len(v) for v in mine)
    within = sum(st.variance(e for _, e in v) * (len(v) - 1) for v in mine) / (n - len(mine))
    # the spread of the firms' means beyond what their records' own spread makes
    between = st.pvariance([st.fmean(e for _, e in v) for v in mine]) - st.fmean(within / len(v) for v in mine)
    return s, np.array([len(v) / years for v in mine]), math.sqrt(max(between, 0.0025)), math.sqrt(within)


def world(sees, seed, rates, between, noise, o, keep=None):
    """(the mean effect in the last year, the best new method's years to a quarter of the firms or None); where keep is
       a dict, what credit_returns reads is put in it."""
    rng = np.random.default_rng(seed)
    F, T, unit = o["firms"], YEARS * QUARTERS, o["spread"] * between
    rate = rng.choice(rates, F) / QUARTERS
    off = rng.normal(0, 1, F) / np.sqrt(rate * QUARTERS / noise ** 2 + 1 / between ** 2)   # its level misread by
    most = 1 + int(F * T * o["attempt"] * 1.5) + 20
    effect = np.concatenate([[0.0], rng.normal(0.5 * unit, unit, most - 1)])
    suits = rng.normal(0, 1, (F, most)) * o["suits"] * unit
    suits[:, 0] = 0.0
    inventor, born, used = np.full(most, -1), np.zeros(most), np.zeros((T, most))
    declares, boasts = rng.random(F) >= o["silent"], rng.random(F) < o["boast"]
    links = np.eye(F)
    for f in range(F):
        links[f, rng.choice(np.delete(np.arange(F), f), min(o["contacts"], F - 1), replace=False)] = 1
    S, N, now, made = np.zeros((F, most)), np.zeros((F, most)), np.zeros(F, int), 1
    late, past, saved = round(o["delay"] * QUARTERS), [], []
    everyone = np.arange(F)
    for q in range(T):
        s, n = S[:, :made], N[:, :made]
        if sees == "alone":
            seen_s, seen_n = s, n
        elif sees == "contacts":
            seen_s, seen_n = links @ s, links @ n
        else:
            told = np.zeros_like(s)                      # what a firm declares beyond what it knows
            own = np.flatnonzero(inventor[:made] >= 0)
            told[inventor[own], own] = np.where(boasts[inventor[own]], -unit, 0.0)
            then_s, then_n = np.zeros_like(s), np.zeros_like(n)
            if q > late:
                a, b = past[q - late - 1]
                then_s[:, :a.shape[1]], then_n[:, :b.shape[1]] = a, b
            then_s, then_n = (then_s + told * then_n) * declares[:, None], then_n * declares[:, None]
            # its own and its contacts' as they are, and from the trace the rest
            seen_s, seen_n = links @ s + then_s.sum(0) - links @ then_s, links @ n + then_n.sum(0) - links @ then_n
        wide = seen_s / (seen_n + PRIOR)
        if o["mix"]:
            h = n / (n + PRIOR)
            forecast = h * s / np.maximum(n, 1) + (1 - h) * wide
        else:
            forecast = wide
        forecast = np.where((seen_n > 0) | (np.arange(made) == 0), forecast, np.inf)
        turn = rng.random(F) < o["follow"]
        now = np.where(turn, forecast.argmin(1), now)
        trying = rng.random(F) < o["attempt"]
        if o["settle"]:
            trying &= forecast.min(1) - forecast[:, 0] > -0.5 * unit
        unproven = (seen_n > 0) & (seen_n < PRIOR)
        unproven[:, 0] = False
        for f in np.flatnonzero(trying):
            few = np.flatnonzero(unproven[f])
            few = few[few != now[f]]
            if len(few) and rng.random() < 0.5:
                now[f] = rng.choice(few)
            elif made < most and not (sees == "trace" and rng.random() < o["idle"]):
                now[f], inventor[made], born[made] = made, f, q
                made += 1
        count = rng.poisson(rate)
        true = effect[now] + suits[everyone, now]
        S[everyone, now] += count * (true + off) + rng.normal(0, 1, F) * np.sqrt(count) * noise
        N[everyone, now] += count
        past.append((S[:, :made].copy(), N[:, :made].copy()) if sees == "trace" else None)
        used[q] = np.bincount(now, minlength=most)
        if keep is not None:
            keep.setdefault("true", []).append(true.copy())
            keep.setdefault("now", []).append(now.copy())
        if q >= T - QUARTERS:
            saved.append((rate * true).sum() / rate.sum())
    if keep is not None:
        keep.update(inventor=inventor[:made], born=born[:made], rate=rate, declares=declares)
    early = [m for m in range(1, made) if born[m] < T / 2]
    reach = None
    if early:
        best = min(early, key=lambda m: effect[m])
        there = np.flatnonzero(used[:, best] >= F / 4)
        reach = (there[0] - born[best]) / QUARTERS if len(there) else None
    return st.fmean(saved), reach


def credit_returns(keep, credit, traced):
    """[(what each new method brought its inventor over the HOLD quarters from its first trial: its time saved against
       the field's, less the same in the quarter before, and credit times what the others working by it saved against
       the standard method, each in records' worth of work)]. Firms try at random, so an inventor's standing before is
       no different from the others'. Credit is paid only in the trace and to an inventor who declares."""
    true, now, rate = np.array(keep["true"]), np.array(keep["now"]), keep["rate"]
    T = len(true)
    field = (true * rate).sum(1) / rate.sum()                    # the field's time each quarter, weighed by its work
    got = []
    for m in range(1, len(keep["born"])):
        f, q = keep["inventor"][m], int(keep["born"][m])
        if q < 1 or q + HOLD > T:
            continue
        ahead = sum(field[t] - true[t, f] for t in range(q, q + HOLD)) - HOLD * (field[q - 1] - true[q - 1, f])
        gain = ahead * rate[f]
        if credit and traced and keep["declares"][f]:
            for t in range(q, q + HOLD):
                users = np.flatnonzero((now[t] == m) & (np.arange(len(rate)) != f))
                gain += credit * (rate[users] * -true[t, users]).sum()
        got.append(gain)
    return got


def credited(dataset, say):
    """Whether crediting an originator makes trying pay where a trace lets the others copy: what trying pays at the
       base in each world, and the credit at which it pays in the trace nothing, as much as alone, and as much as with
       contacts."""
    s, rates, between, noise = measured(dataset)
    say(f"{dataset}, {s}: {len(rates)} firms, the base settings, {WORLDS} worlds; a new method's return to its inventor "
        f"over {HOLD} quarters, in records' worth of work, the mean over every new method and its 95% interval")
    bar = Progress(f"{dataset} credit", WORLDS * len(SEES))
    got = {x: [] for x in SEES}
    paid = {c: [] for c in CREDITS}
    for w in range(WORLDS):
        for x in SEES:
            bar.step()
            keep = {}
            world(x, w, rates, between, noise, BASE, keep)
            got[x] += credit_returns(keep, 0.0, False)
            if x == "trace":
                for c in CREDITS:
                    paid[c] += credit_returns(keep, c, True)
    tell = lambda v: f"{st.fmean(v):+.2f} ({st.fmean(v) - 1.96 * st.stdev(v) / math.sqrt(len(v)):+.2f} to " \
                     f"{st.fmean(v) + 1.96 * st.stdev(v) / math.sqrt(len(v)):+.2f}, {len(v)} methods)"
    say("  no credit: " + "; ".join(f"{x} {tell(got[x])}" for x in SEES))
    for c in CREDITS[1:]:
        say(f"  credit {c:g} of what the adopters save, in the trace: {tell(paid[c])}")
    # the return rises with the credit in a straight line, so where it reaches a level is read off two points
    slope = (st.fmean(paid[CREDITS[-1]]) - st.fmean(paid[0.0])) / CREDITS[-1]
    for label, level in (("nothing", 0.0), ("as much as alone", st.fmean(got["alone"])),
                         ("as much as with contacts", st.fmean(got["contacts"]))):
        need = (level - st.fmean(paid[0.0])) / slope if slope > 0 else math.inf
        say(f"  the credit at which trying in the trace pays {label}: {max(need, 0.0):.2f} of what the adopters save")


def run(dataset, say):
    s, rates, between, noise = measured(dataset)
    say(f"{dataset}, {s}: {len(rates)} firms, a median of {st.median(rates):.1f} records a year (a tenth make "
        f"{np.quantile(rates, 0.9):.0f} or more), their levels {between:.2f} apart (a standard deviation, in log), one "
        f"record {noise:.2f} from its firm's level")
    say(f"  {YEARS} years, {WORLDS} worlds; the time saved in the last year: alone, contacts, trace; the time with the "
        "trace against contacts alone, less is above zero (95%), worlds where the trace ended the worse; reach in years: contacts, trace")
    runs = [{}] + [{k: v} for k, vs in VARIED.items() for v in vs] + TOGETHER
    bar = Progress(f"{dataset} worlds", len(runs) * WORLDS)
    for change in runs:
        o, saved, reach = {**BASE, **change}, {x: [] for x in SEES}, {x: [] for x in SEES}
        for w in range(WORLDS):
            bar.step()
            for x in SEES:
                a, b = world(x, w, rates, between, noise, o)
                saved[x].append(a)
                reach[x].append(math.inf if b is None else b)
        less = [a - b for a, b in zip(saved["trace"], saved["contacts"])]
        mean, half = st.fmean(less), 1.96 * st.stdev(less) / math.sqrt(WORLDS)
        share = lambda x: 1 - math.exp(x)
        years = lambda v: "never" if st.median(v) == math.inf else f"{st.median(v):.1f}"
        name = ", ".join(f"{k} {v:g}" for k, v in change.items()) or "the base"
        say(f"  {name}: " + ", ".join(f"{share(st.fmean(saved[x])):.1%}" for x in SEES)
            + f"; {share(mean):+.1%} ({share(mean + half):+.1%} to {share(mean - half):+.1%}), "
            f"worse in {sum(x > 0 for x in less) / WORLDS:.0%}; {years(reach['contacts'])}, {years(reach['trace'])}")


def main(which, arm=None):
    if which not in ("all", *DATASETS) or arm not in (None, "credit"):
        sys.exit(f"loop: {which} is not one of {', '.join(DATASETS)}, or {arm} is not credit")
    file, job = ("loop-credit.txt", credited) if arm else ("loop.txt", run)
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across(file, dataset, list(DATASETS)):
                job(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:3])
