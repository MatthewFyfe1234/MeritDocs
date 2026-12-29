"""Techniques credited, carried and risked (2026-12-23), for the speedrun's own questions (data/modded-nanogpt/SNN.md
3 to 5 and 7). A technique is a component of the model (a node other than the root and the options), one of its
alternatives (a categorical descriptor's value, "attention: kind sliding window"; "no" none), or a tool at the step (an
optimiser, a kernel, a precision; a PyTorch release none), arriving at the first project in order whose records have
it and kept by those after. Those the first project with records has are where the record starts, none
arriving. Each project's runs (business.analysis.trace run) are its samples of the step.

   credit    each technique's gain at the project bringing it: each run's log(actual / forecast), the forecast's median
             from the earlier projects' records alone (business distribution, as the model reads them), the runs'
             mean with its 95% interval (t, over the runs); credited where the interval is below zero. Beside it
             (2026-12-23, after a review: a new component has no earlier records, so no forecast), the runs' mean log
             against the project built on's (its material, else the project before), Welch's interval. Pass mark,
             fixed before its first run (SNN.md 3): at least half the techniques credited, for each reading.
   carried   a technique's credit, its project's gain on the project built on shared among the techniques it brings
             (the forecast's gain until the review above), counted again on every
             later project keeping it (the taper 1, as every later record keeps it); each contributor's credit, the
             project's agents', summed so, against summed at their own projects alone; the rank correlation of the two.
             Pass mark (SNN.md 4): below +0.8.
   spread    the interquartile range of a project's runs' log values, projects with 3 or more runs: those bringing a
             technique against the rest, their medians. Pass mark (SNN.md 5): a fifth or more wider.
   saved     the time each project saved against the one before (the means of their runs), summed by its kind of
             change (the root's descriptor, CHANGE): the share the new methods saved of all saved, as SNN.md 1 asks
             it, `room` reading agents' room, too few here; beside it each project's saving by kind, its mean and
             median, as most projects are new methods. Pass mark (SNN.md 1): over half.
   accepted  the projects with the outcome recorded: the share accepted of those necessitating the risky option's step,
             against those necessitating the others'. Pass mark (SNN.md 7): 10 points or more lower.

   rivals    each project's runs' mean forecast from the earlier projects (as credit), against the copy, the mean of
             the project built on, and the copy and shift, the copy less the median log gain of the RECENT projects
             before on their own bases; the median ratio error (in log) of each, the model's less each rival's, 95%
             resampling the projects. Pass mark (SNN.md 8): each interval below zero.
   scrambled the link broken, a control: the copy from a random earlier project in place of the one built on, its
             median ratio error against the real copy's. Pass mark (SNN.md 9): twice or more.
   incoming  SNN's form: the project built on as an input weighted by a fitted b (incoming), against the copy and the
             copy and shift. Pass mark (SNN.md 10): both intervals below zero.

   py -m testing.diffusion.techniques <dataset> credit|carried|spread|saved|accepted|rivals|scrambled|incoming     writes the
                                                                            dataset's section of
                                                                            data/prospectingclaude/techniques.txt"""

import math
import re
import statistics as st
import sys

import numpy as np

import business
from business.analysis.forecasting import distribution, percentile
from simulation import across
from simulation.progress import Progress
from simulation.scoring import interval, median, spearman

# for each dataset: the step and metric read, the option nodes (no components), the projects in their order (the
# accepted records, by number), the outcome (step, metric, the accepted value), the risky option and the others
SOURCES = {"modded-nanogpt": {"step": "train", "metric": "minutes", "options": ("devise", "optimise", "tune"),
                              "order": lambda i: int(i[1:]) if re.fullmatch(r"r\d+", i) else None,
                              "outcome": ("review", "accepted", "yes"), "risky": "devise", "others": ("tune", "optimise"),
                              # the record built on (2026-12-29), a node but no technique: its id and results
                              "apart": ("base",)}}
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26}


def runs(M, s, m, i):
    """Project i's runs at step s: {run: value of m}, each run's records summed."""
    out = {}
    for r in M["trace"]:
        if r.project == i and r.step == s and r.metric == m:
            out[r.replicate] = out.get(r.replicate, 0) + r.value
    return out


def arrivals(M, c):
    """The projects in order with runs, each with its techniques and those arriving there: [(i, has, new)]."""
    T = M["T"]
    order = sorted((k, i) for i in M["selections"] if (k := c["order"](i)) is not None)
    out, seen = [], None
    for _, i in order:
        if not runs(M, c["step"], c["metric"], i):
            continue
        parts = [x for x in M["selections"][i].instances.values() if x.node != T.root and x.node not in c["options"]
                 and x.node not in c.get("apart", ())]
        has = {T.nodes[x.node].name for x in parts}
        has |= {f"{T.nodes[x.node].name}: {d} {v}" for x in parts for d, v in x.values.items()
                if isinstance(v, str) and v != "no"}
        has |= {t for r in M["trace"] if r.project == i and r.step == c["step"] for t in (r.tools or ())
                if not t.startswith("pytorch-")}
        out.append((i, has, set() if seen is None else has - seen))
        seen = has if seen is None else seen | has
    return out


def built_on(M, c, i, fallback):
    """The project project i built on: its step's material where that project has runs, else fallback."""
    for r in M["trace"]:
        if r.project == i and r.step == c["step"]:
            for j in r.materials or ():
                if runs(M, c["step"], c["metric"], j):
                    return j
    return fallback


def gains(M, c, say):
    """Each project bringing a technique: (i, new, mean log ratio to the forecast, its 95% half width, the project
       built on, the mean log ratio to its runs, that difference's 95% half width)."""
    s, m = c["step"], c["metric"]
    seq = arrivals(M, c)
    bar, out = Progress("credit", sum(1 for *_, new in seq if new)), []
    for k, (i, has, new) in enumerate(seq):
        if not new:
            continue
        earlier = {j for j, *_ in seq[:k]}
        past = [r for r in M["trace"] if r.project in earlier]
        f = distribution(s, m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
        ys = list(runs(M, s, m, i).values())
        base = built_on(M, c, i, seq[k - 1][0])
        before = list(runs(M, s, m, base).values())
        logs = [math.log(y / percentile(f, 0.5)) for y in ys] if f else []
        mean = st.fmean(logs) if logs else None
        half = T95.get(len(logs) - 1, 2.0) * st.stdev(logs) / math.sqrt(len(logs)) if len(logs) > 1 else None
        a, b = [math.log(y) for y in ys], [math.log(y) for y in before]
        vs = st.fmean(a) - st.fmean(b) if b else None
        vhalf = (T95.get(min(len(a), len(b)) - 1, 2.0) * math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))
                 if len(a) > 1 and len(b) > 1 else None)  # Welch's, its degrees of freedom the smaller side's, cautious
        out.append((i, new, mean, half, base, vs, vhalf))
        bar.step()
    return out


def below(mean, half):
    """Whether a gain's 95% interval is below zero."""
    return mean is not None and half is not None and mean + half < 0


def credit(M, c, say):
    found = gains(M, c, say)
    n = sum(len(new) for _, new, *_ in found)
    shown = lambda g, h: f"{g:+.3f}" + ("" if h is None else f" ± {h:.3f}")
    say(f"{n} techniques arriving at {len(found)} projects; the gain in log {c['metric']}, 95% over the runs, against "
        f"the forecast and against the project built on:")
    for i, new, mean, half, base, vs, vhalf in found:
        say(f"  {i}: {', '.join(sorted(new))}: {'no forecast' if mean is None else shown(mean, half)}; against {base} "
            f"{'-' if vs is None else shown(vs, vhalf)}")
    for name, k in (("the forecast", 2), ("the project built on", 5)):
        hit = [t for g in found if below(g[k], g[k + 1]) for t in sorted(g[1])]
        say(f"credited against {name} (interval below zero): {len(hit)} of {n}, {100 * len(hit) / max(1, n):.0f}%"
            f"{': ' + ', '.join(hit) if hit else ''}; pass mark half: {'passed' if len(hit) >= n / 2 else 'not passed'}")


def carried(M, c, say):
    found = gains(M, c, say)
    seq = arrivals(M, c)
    agents = {i: {a for r in M["trace"] if r.project == i and r.step == c["step"] for a in (r.agents or ())}
              for i, *_ in seq}
    alone, total = {}, {}
    for i, new, mean, half, base, vs, vhalf in found:
        if vs is None:
            continue
        for t in new:
            share = -vs / len(new)                     # the gain on the project built on, shared among its techniques
            later = sum(1 for j, has, _ in seq if c["order"](j) > c["order"](i) and t in has)
            for a in agents[i] or ():
                alone[a] = alone.get(a, 0) + share / len(agents[i])
                total[a] = total.get(a, 0) + share * (1 + later) / len(agents[i])
    people = sorted(alone)
    rho = spearman([alone[a] for a in people], [total[a] for a in people]) if len(people) > 2 else None
    say(f"{len(people)} contributors credited; their credit at their own projects against carried on every later "
        f"project keeping it, rank correlation {'-' if rho is None else f'{rho:+.2f}'}")
    for a in sorted(people, key=lambda a: -total[a])[:10]:
        say(f"  {a}: alone {alone[a]:+.3f}, carried {total[a]:+.2f}")
    say(f"pass mark below +0.8: {'-' if rho is None else 'passed' if rho < 0.8 else 'not passed'}")


def spread(M, c, say):
    seq = arrivals(M, c)
    width = {}
    for i, has, new in seq:
        ys = list(runs(M, c["step"], c["metric"], i).values())
        if len(ys) >= 3:
            logs = np.log(ys)
            width[i] = (float(np.percentile(logs, 75) - np.percentile(logs, 25)), bool(new))
    bring = [w for w, b in width.values() if b]
    rest = [w for w, b in width.values() if not b]
    if not bring or not rest:
        say("too few projects on one side")
        return
    a, b = st.median(bring), st.median(rest)
    say(f"projects with 3 or more runs: {len(bring)} bringing a technique, {len(rest)} not; the runs' interquartile "
        f"range of log {c['metric']}, median {a:.4f} against {b:.4f}, ratio {a / b if b else float('inf'):.2f}")
    say(f"pass mark a fifth or more wider: {'passed' if b and a / b >= 1.2 else 'not passed'}")


def saved(M, c, say):
    seq = arrivals(M, c)
    kind = lambda i: next(x.values.get("change") for x in M["selections"][i].instances.values() if x.node == M["T"].root)
    mean = lambda i: st.fmean(runs(M, c["step"], c["metric"], i).values())
    by, each = {}, {}
    for (a, *_), (b, *_) in zip(seq, seq[1:]):
        by[kind(b)] = by.get(kind(b), 0) + mean(a) - mean(b)
        each.setdefault(kind(b), []).append(math.log(mean(a) / mean(b)))
    total = sum(by.values())
    say(f"{c['metric']} saved from {seq[0][0]} to {seq[-1][0]}, {total:.2f}, by kind of change: "
        + ", ".join(f"{k} {v:.2f} ({100 * v / total:.0f}%)" for k, v in sorted(by.items(), key=lambda kv: -kv[1])))
    say("each project's saving, log(before / after), by kind: "
        + ", ".join(f"{k} {len(v)} projects, mean {st.fmean(v):.3f}, median {st.median(v):.3f}"
                    for k, v in sorted(each.items(), key=lambda kv: -len(kv[1]))))
    share = by.get("new method", 0) / total
    say(f"pass mark the new methods' share over half: {'passed' if share > 0.5 else 'not passed'}")


def accepted(M, c, say):
    s, m, yes = c["outcome"]
    out = {}
    for r in M["trace"]:
        if r.step == s and r.metric == m:
            out[r.project] = r.value
    nodes = lambda i: {x.node for x in M["selections"][i].instances.values()}
    risky = [out[i] == yes for i in out if c["risky"] in nodes(i)]
    others = [out[i] == yes for i in out if c["risky"] not in nodes(i) and nodes(i) & set(c["others"])]
    a, b = st.fmean(risky), st.fmean(others)
    say(f"projects with the outcome: {len(risky)} necessitating {c['risky']}, accepted {100 * a:.0f}%; "
        f"{len(others)} necessitating {' or '.join(c['others'])} alone, accepted {100 * b:.0f}%; "
        f"not accepted {risky.count(False)} and {others.count(False)}")
    say(f"pass mark 10 points or more lower: {'passed' if 100 * (b - a) >= 10 else 'not passed'}")


RECENT = 5


def scrambled(M, c, say):
    import random
    s, m = c["step"], c["metric"]
    seq, rng = arrivals(M, c), random.Random(0)
    mean = lambda i: st.fmean(runs(M, s, m, i).values())
    err = lambda pairs: median([abs(math.log(a / b)) for a, b in pairs])
    real = [(mean(i), mean(built_on(M, c, i, seq[k - 1][0]))) for k, (i, *_) in enumerate(seq[1:], 1)]
    broken = [(mean(i), mean(rng.choice(seq[:k])[0])) for k, (i, *_) in enumerate(seq[1:], 1)]
    a, b = err(real), err(broken)
    say(f"{len(real)} projects; median ratio error in log {m} of the copy, from the project built on {a:.3f}, from a "
        f"random earlier one {b:.3f}, {b / a if a else float('inf'):.1f} times; pass mark twice or more: "
        f"{'passed' if b >= 2 * a else 'not passed'} (a control, passing by construction where each is faster)")


def rivals(M, c, say):
    s, m = c["step"], c["metric"]
    seq = arrivals(M, c)
    mean = lambda i: st.fmean(runs(M, s, m, i).values())
    gain, rows = {}, []                                   # each project's log gain on its base; the rows compared
    bar = Progress("rivals", len(seq) - 1)
    for k, (i, *_) in enumerate(seq[1:], 1):
        base = built_on(M, c, i, seq[k - 1][0])
        gain[i] = math.log(mean(i) / mean(base))
        recent = [gain[j] for j, *_ in seq[max(1, k - RECENT):k]]
        earlier = {j for j, *_ in seq[:k]}
        f = distribution(s, m, i, [r for r in M["trace"] if r.project in earlier], M["selections"], M["mu"], M["T"],
                         uses=M["uses"].get(m))
        if f and len(recent) == RECENT:
            copy = mean(base)
            rows.append({"actual": mean(i), "model": percentile(f, 0.5), "copy": copy,
                         "copy and shift": copy * math.exp(median(recent))})
        bar.step()
    err = lambda rs, k: median([abs(math.log(r[k] / r["actual"])) for r in rs])
    say(f"{len(rows)} records forecast from the earlier ones, with {RECENT} records before; median ratio error, "
        f"in log {m}: " + ", ".join(f"{k} {err(rows, k):.3f}" for k in ("model", "copy", "copy and shift")))
    passed = []
    for k in ("copy", "copy and shift"):
        less = lambda rs, k=k: err(rs, "model") - err(rs, k)
        low, high = interval(rows, less)
        passed.append(high < 0)
        say(f"  the model's less the {k}'s {less(rows):+.3f} ({low:+.3f} to {high:+.3f})")
    say(f"pass mark each interval below zero: {'passed' if all(passed) else 'not passed'}")


def incoming(M, c, say):
    """The record built on as an input weighted (2026-12-28, SNN.md 10): each project's runs' mean forecast as
       log y = a + b log x, x the mean of the project built on, a and b least squares over the earlier projects and
       their own bases (FIT_LEAST or more), r 0.8 the fit plus the 0.8 quantile of their residuals; against the copy
       and the copy and shift (as rivals), the model beside; median ratio error in log, the fitted's less each rival's,
       95% resampling the projects. Pass mark: the intervals against the copy and the copy and shift below zero."""
    from testing.forecasting.small_runs import weighted
    s, m = c["step"], c["metric"]
    seq = arrivals(M, c)
    mean = lambda i: st.fmean(runs(M, s, m, i).values())
    gain, pairs, rows = {}, [], []
    bar = Progress("incoming", len(seq) - 1)
    for k, (i, *_) in enumerate(seq[1:], 1):
        bar.step()
        base = built_on(M, c, i, seq[k - 1][0])
        x, y = math.log(mean(base)), math.log(mean(i))
        gain[i] = y - x
        recent = [gain[j] for j, *_ in seq[max(1, k - RECENT):k]]
        if len(pairs) >= FIT_LEAST and len(recent) == RECENT:
            earlier = {j for j, *_ in seq[:k]}
            f = distribution(s, m, i, [r for r in M["trace"] if r.project in earlier], M["selections"], M["mu"],
                             M["T"], uses=M["uses"].get(m))
            at, at8 = weighted(pairs, x)
            rows.append({"actual": mean(i), "fitted": math.exp(at), "fitted 0.8": math.exp(at8),
                         "copy": mean(base), "copy and shift": mean(base) * math.exp(median(recent)),
                         "model": percentile(f, 0.5) if f else None})
        pairs.append((x, y))
    err = lambda rs, k: median([abs(math.log(r[k] / r["actual"])) for r in rs if r[k] is not None])
    say(f"{len(rows)} records, each with {FIT_LEAST} or more earlier ones to fit on; median ratio error, in log {m}: "
        + ", ".join(f"{k} {err(rows, k):.3f}" for k in ("fitted", "copy", "copy and shift", "model"))
        + f"; the fitted over its r 0.8 {sum(r['actual'] > r['fitted 0.8'] for r in rows) / len(rows):.2f} "
          f"(nominal 0.20)")
    passed = []
    for k in ("copy", "copy and shift", "model"):
        got = [r for r in rows if r[k] is not None]
        less = lambda rs, k=k: err(rs, "fitted") - err(rs, k)
        low, high = interval(got, less)
        if k != "model":
            passed.append(high < 0)
        say(f"  the fitted's less the {k}'s {less(got):+.3f} ({low:+.3f} to {high:+.3f}, n {len(got)})"
            + (", beside" if k == "model" else ""))
    say(f"pass mark the intervals against the copy and the copy and shift below zero: "
        f"{'passed' if all(passed) else 'not passed'}")


FIT_LEAST = 10


MODES = {"credit": credit, "carried": carried, "spread": spread, "saved": saved, "accepted": accepted,
         "rivals": rivals, "scrambled": scrambled, "incoming": incoming}


def main(dataset, mode):
    if dataset not in SOURCES or mode not in MODES:
        sys.exit(f"techniques: one of {', '.join(SOURCES)}, and one of {', '.join(MODES)}")
    M = business.load_model(dataset)
    with across("techniques.txt", f"{dataset} {mode}", [f"{d} {k}" for d in SOURCES for k in MODES]):
        MODES[mode](M, SOURCES[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
