"""The project's own record so far carried into the rest, a comparator applied to the model's forecast, not the model:
after k steps done (simulation.unfolding's checkpoints), how far its done steps ran over or under their forecasts
scales the forecast of the steps still to do, as earned value's performance factor scales a plan. The model's own
way, the record as a context it matches on, is testing.forecasting.own_record_context. Each done step's log ratio, l = log((actual + e) / (forecast median + e)), e a twentieth of the dataset's
median step forecast so a step near nothing reads as near even. The signal read from them:

   last       the latest done step's l: re-forecasting from the previous step
   mean       the mean of every done step's l: the pattern over all of them, as CPI
   recent     the mean weighted 0.5 a step back: the pattern, the latest counting most
   trend      the least squares line through l over the steps done, read at the next: whether the overrun grows
              (with one step done, its l)

and how it scales the steps still to do, the signal L clamped to [-3, 3]:

   full       times exp(L): all of it, as the unfolding's "adjusted" (linear in the ratio)
   fitted     times exp(b L), b fitted on the projects finished before this one's fold began (in the datasets
              tested leave-one-out, before this one began), at the same checkpoint (least squares through 0 of the
              rest's log ratio to its forecast on L, clamped to [0, 1.5]), 0 (the model) where fewer than MIN_FIT:
              how much of the record carries on, learnt from the past only
   fading     as fitted for the next step, b halving each step further on: the record carrying less the further off
   evidence   times exp(L n / (n + 2)), n the steps done: all of it once many steps are done, little after one

and a placebo: fitted on the mean signal of another project at the same checkpoint, at random. A gain is the
record's only where it beats the placebo: a forecast running long or short throughout gains from any nudge.

Every arm scored on the same checkpoints: typical error (median |actual - forecast| / forecast at r 0.5) and the
share over at r 0.8 (nominal 0.20); paired, the fitted mean and recent against the model and against the placebo,
with a sign test. Checks on the fit, the mean signal (2026-12-07): b from earlier projects allowed below 0, the
same by least absolute deviations (2026-12-08, so a few large overruns cannot pull it), and b from every other
project, later ones included. The runs named "-time" take their checkpoints at a time into the project, not after k steps
(simulation.unfolding, by_time), so projects whose steps overlap stay in.

   py -m testing.forecasting.own_record <run>|all     writes the run's section of data/prospectingclaude/own-record.txt"""

import math
import random
import statistics as st
import sys

import preparation
from business.analysis.forecasting import percentile
from simulation import across, unfolding
from simulation.scoring import beyond, error, sign_test

# run: (dataset, metric, projects at most, merge, by time)
RUNS = {
    "moodle": ("moodle", "turnaround", 500, None, False),
    "bpic2012": ("bpic2012", "turnaround", 500, None, False),
    "levy": ("levy", "hours", None, None, False),
    "scales": ("scales", "duration", 500, None, False),
    "sf-buildings": ("sf-buildings", "days", 500, None, False),
    "hot": ("hot", "turnaround", 500, None, False),
    "dslib-construction": ("dslib-construction", "cost", None, None, False),
    "dslib-it": ("dslib-it", "duration", None, None, False),
    "dslib-it-time": ("dslib-it", "duration", None, None, True),
    "msha-time": ("msha", "days", 1000, None, True),
    "scales-time": ("scales", "duration", 800, None, True),      # 1,000 held 2.7 GB, over the suite's cap (2026-12-30)
    "sf-buildings-time": ("sf-buildings", "days", 1000, None, True),
    "cincinnati-fleet": ("cincinnati-fleet", "days", 500, None, False),             # 2026-12-23
    "llm-training": ("llm-training", "minutes", None, None, False),
}
SIGNALS = ("last", "mean", "recent", "trend")
MAPPINGS = ("full", "fitted", "fading", "evidence")
MIN_FIT = 20                                     # earlier projects at the checkpoint before b is fitted, else 0


def signal(ls, how):
    if how == "last":
        return ls[-1]
    if how == "mean":
        return st.mean(ls)
    if how == "recent":
        w = [0.5 ** (len(ls) - 1 - j) for j in range(len(ls))]
        return sum(a * b for a, b in zip(w, ls)) / sum(w)
    if len(ls) < 2:                                       # trend, one step done
        return ls[0]
    xs = range(len(ls))
    mx, my = st.mean(xs), st.mean(ls)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ls)) / sum((x - mx) ** 2 for x in xs)
    return my + slope * (len(ls) - mx)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def robust(pairs):
    """b by least absolute deviations through 0 of [(L, y)]: the median of y / L weighted by |L|, clamped to
       [-1.5, 1.5], so a few large overruns do not pull b as least squares lets them (2026-12-08); 0 where none has a
       signal."""
    ranked = sorted((y / x, abs(x)) for x, y in pairs if abs(x) > 1e-12)
    half, acc = sum(w for _, w in ranked) / 2, 0.0
    for b, w in ranked:
        acc += w
        if acc >= half:
            return clamp(b, -1.5, 1.5)
    return 0.0


def least_squares(pairs, lo):
    """b by least squares through 0 of [(L, y)], clamped to [lo, 1.5]; 0 where none has a signal."""
    sxx = sum(x * x for x, _ in pairs)
    return clamp(sum(x * y for x, y in pairs) / sxx, lo, 1.5) if sxx > 1e-12 else 0.0


def fits(pairs_of, fit):
    """{i: b} for each project, b fitted on the [(L, y)] it may learn from, pairs_of {i: pairs}, 0 where fewer than
       MIN_FIT. A list several projects share is fitted once."""
    known = {}
    for pairs in pairs_of.values():
        if id(pairs) not in known:
            known[id(pairs)] = fit(pairs) if len(pairs) >= MIN_FIT else 0.0
    return {i: known[id(pairs)] for i, pairs in pairs_of.items()}


def finished_before(ids, start, end, L, y):
    """{i: [(L, y)]} of the projects finished before each began, for the datasets tested leave-one-out, whose every
       project is tested; none where its dates are unknown. (Those tested forward learn from their fold's finished
       projects, 2026-12-17: the few tested that had finished were often under MIN_FIT.)"""
    return {i: [(L[j], y[j]) for j in ids if start.get(i) and end.get(j) and end[j] < start[i]] for i in ids}


def paired(part, a, c):
    """How often forecasts a are closer to the actual than forecasts c, and the sign test."""
    both = [(abs(r[1] - percentile(x, 0.5)), abs(r[1] - percentile(z, 0.5))) for r, x, z in zip(part, a, c)]
    wins, losses = sum(p < q for p, q in both), sum(p > q for p, q in both)
    return f"closer in {wins}, further in {losses}; sign test p {sign_test(wins, losses):.3g}"


def run(name):
    dataset, metric, limit, merge, by_time = RUNS[name]
    forward = (preparation.settings(dataset).get("folds") or {}).get("kind") == "time"
    past = [] if forward else None                       # the finished projects' checkpoints, each fold's own
    rows = unfolding.unfolding(dataset, metric, limit, merge=merge, by_time=by_time, finished_rows=past)
    medians = [m for *_, d in rows for _, m in d["done"] if m > 0]
    if not medians:
        print(f"{name} {metric}: no checkpoints")
        return
    e = st.median(medians) / 20
    lr = lambda a, m: math.log((max(a, 0) + e) / (max(m, 0) + e))
    rng = random.Random(0)
    label = (lambda k: f"at {k:g} of the median span") if by_time else (lambda k: f"after {k} done")
    print(f"{name} {metric}: the rest forecast {'at a time into the project' if by_time else 'after k steps done'}, "
          f"by the project's own record so far; typical error (share over at r 0.8), n checkpoints; b fitted on the "
          f"projects finished before {'its fold' if forward else 'it'} began, {MIN_FIT} or more")
    for k in sorted({r[0] for r in rows}):
        part = [r for r in rows if r[0] == k and r[2].get("model")]
        if len(part) < 10:
            print(f"  {label(k)}: {len(part)} checkpoints, too few")
            continue
        ls = {r[3]: [lr(a, m) for a, m in r[4]["done"]] for r in part}
        y = {r[3]: lr(r[1], percentile(r[2]["model"], 0.5)) for r in part}   # the rest's log ratio to its forecast
        L = {s: {r[3]: clamp(signal(ls[r[3]], s), -3, 3) for r in part} for s in SIGNALS}
        ids = [r[3] for r in part]
        start, end = ({r[3]: r[4].get(x) for r in part} for x in ("start", "end"))
        shuffled = ids[:]
        rng.shuffle(shuffled)
        L["placebo"] = {i: L["mean"][j] for i, j in zip(ids, shuffled)}
        if forward:                                      # the pairs each project's b is fitted on, by signal
            by_fold = {r[4]["fold"]: [] for r in part}
            for f, at, _, actual, median, gone in past:
                if at == k and f in by_fold:
                    by_fold[f].append(([lr(a, m) for a, m in gone], lr(actual, median)))
            pools = {s: {f: [(clamp(signal(l, s), -3, 3), to) for l, to in seen] for f, seen in by_fold.items()}
                     for s in SIGNALS}
            pools["placebo"] = {}
            for f, pairs in pools["mean"].items():       # fitted as it is applied, on another project's record
                others = [x for x, _ in pairs]
                rng.shuffle(others)
                pools["placebo"][f] = [(x, to) for x, (_, to) in zip(others, pairs)]
            learns = {s: {r[3]: pools[s][r[4]["fold"]] for r in part} for s in L}
        else:
            learns = {s: finished_before(ids, start, end, L[s], y) for s in L}
        B = {s: fits(learns[s], lambda pairs: least_squares(pairs, 0)) for s in L}

        def arm(s, how, r):
            i, rest = r[3], r[2]["model"]
            if how == "fading":
                f = B[s][i] * L[s][i]
                return unfolding.summed([[x * math.exp(f * 0.5 ** d) for x in xs]
                                         for d, xs in enumerate(r[4]["rest"])], rng)
            done = len(r[4]["done"])
            f = math.exp({"full": 1.0, "fitted": B[s][i], "evidence": done / (done + 2)}[how] * L[s][i])
            return [x * f for x in rest]

        def score(forecasts):
            err = [error(r[1], percentile(f, 0.5)) for r, f in zip(part, forecasts)]
            over = sum(beyond(r[1], percentile(f, 0.8)) for r, f in zip(part, forecasts)) / len(part)
            return f"{st.median(err):.0%} ({over:.2f})"

        fitted = sum(B["mean"][i] > 0 for i in ids)
        print(f"  {label(k)} (n {len(part)}, {fitted} with b fitted): model {score([r[2]['model'] for r in part])}")
        for s in SIGNALS:
            cells = [f"{how} {score([arm(s, how, r) for r in part])}" for how in MAPPINGS]
            print(f"    {s:7} " + " | ".join(cells) + f"; b {st.mean(B[s][i] for i in ids):.2f}")
        placebo = [arm("placebo", "fitted", r) for r in part]
        print(f"    placebo fitted {score(placebo)}; b {st.mean(B['placebo'][i] for i in ids):.2f}")
        model = [r[2]["model"] for r in part]
        for s in ("mean", "recent"):
            own = [arm(s, "fitted", r) for r in part]
            print(f"    paired, fitted {s}: against the model {paired(part, own, model)} | against the placebo "
                  f"{paired(part, own, placebo)}", flush=True)
        # checks on the fit (2026-12-07), the mean signal: b from earlier projects allowed below 0, so a record
        # running against the rest can show; and b from every other project, later ones included, so a fit drifting
        # over time can show (not a forecast: it reads projects not yet begun)
        either = lambda pairs: least_squares(pairs, -1.5)
        everyone = {i: [(L["mean"][j], y[j]) for j in ids if j != i] for i in ids}
        for label_, b in (("earlier, either sign", fits(learns["mean"], either)),
                          ("earlier, robust", fits(learns["mean"], robust)),
                          ("every other project", fits(everyone, either))):
            check = [[x * math.exp(b[r[3]] * L["mean"][r[3]]) for x in r[2]["model"]] for r in part]
            print(f"    check, {label_}: {score(check)}; b {st.mean(b[i] for i in ids):.2f}; against the model "
                  f"{paired(part, check, model)}", flush=True)


def main(which, bounded=False):
    """With bounded (2026-12-08): the steps running at each fold's start in its past at least as long as they had
       run (simulation.running_bound), written to own-record-bounded.txt; leave-one-out sources are unchanged."""
    import contextlib
    from simulation.running_bound import bounded as bound
    for name in RUNS:
        if which in ("all", name):
            with across("own-record-bounded.txt" if bounded else "own-record.txt", name, list(RUNS)):
                with bound(name) if bounded else contextlib.nullcontext():
                    run(name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all", "bounded" in sys.argv[2:])
