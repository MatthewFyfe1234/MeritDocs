"""Choosing from small runs (2026-12-23), for DataDecide's question (data/datadecide/SNN.md 1 and 2): whether what the
smallest projects show of a choice holds at the largest. Each project's score is the mean of the metrics' recorded values
(each the mean of its runs, business recorded_value), the choice and the size its descriptors.

   order   the choices' order at the smallest size against at the largest: the share of pairs of choices ordered
           alike. Pass mark, fixed before its first run (SNN.md 1): 75% or more.
   cost    the choice best at the smallest size, taken to the largest: its score there less the largest's best, in
           points. Pass mark (SNN.md 2): within 1 point.

Each also at every size between, against the largest, so where the order starts to hold shows. Read at the end of
training, Pretrain to the end; a checkpoint at its own step (2026-12-29; before, each checkpoint a project).

   forecast  each largest project, held out whole (its fold, preparation fold_of: the sizes below it alone), forecast
             at each metric (business distribution, the dataset's uses, its median), the metrics' mean against the
             actual: the typical error, and the share of pairs the forecasts order as the actual scores do. Pass mark
             (SNN.md 3): the typical error 2% or under and the pairs 75% or more.
   early     at each size, the choices' order at a checkpoint part way (EARLY of the training) against at the end: the
             share of pairs alike. Pass mark (SNN.md 4): 80% or more at each size from FROM up.

   below     at each size with two below it, each choice forecast as in forecast, against two rivals: the copy, the
             same choice's score at the size below; the copy and shift, the copy plus the median shift of all choices
             between the two sizes below. Each size's median error in points and pairs ordered as the actual; pooled,
             the model's median error less each rival's, 95% resampling the projects. Pass mark (SNN.md 5): both
             differences' intervals below zero.
   fit       the same projects against each choice's own line, its score fitted to the log of the size over the sizes
             below (least squares) and read at the size held out. Pass mark (SNN.md 6): the interval below zero.
   scrambled the link broken, a control: the copy from a random choice at the size below, the labels shuffled, its
             median error and pairs against the real copy's. Pass mark (SNN.md 7): twice the error, or pairs 60% or
             under.

   incoming  as below, against the copy and the copy and shift, SNN's form: the score at the size below as an input
             weighted by a fitted b (weighted). Pass mark (SNN.md 8): both intervals below zero.
   checkpoint the final score from the model's own checkpoint at 10%, 25% and 50% of training, weighted. Pass mark
             (SNN.md 9): every interval below zero at each share.
   unseen    a choice forecast with its own records left out at every size, from the parts it shares, against the
             level. Pass mark (SNN.md 10): the interval below zero, the largest's pairs 75% or more.
   priorities two parties' benchmarks (PRIORITIES) choosing at the largest from the forecasts. Pass mark (SNN.md 11):
             the picks differ, each within 1 point of its party's best.
   both      the final score from the checkpoint and the size below at once, both weights fitted (plane), against
             each alone. Pass mark (SNN.md 12): both intervals below zero at each share.
   relative  incoming's and checkpoint's r 0.8 in proportion to the score (proportional). Pass mark (SNN.md 13):
             between 0.15 and 0.25 over it in each.
   calibrated the same forms' r 0.8 from their own errors at the size below. Pass mark (SNN.md 14): between 0.15 and
             0.25 over it in each.

   py -m testing.forecasting.small_runs <dataset> order|cost|forecast|early|below|fit|scrambled|incoming|checkpoint|unseen|
                               priorities|both|relative|calibrated                          writes the dataset's
                                                                                  section of
                                                        data/prospectingclaude/small-runs.txt"""

import math
import statistics as st
import sys
from itertools import combinations

import business
import preparation
from business.analysis.choosing import preferred
from business.analysis.forecasting import distribution, percentile, recorded_value
from simulation import across
from simulation.progress import Progress, records_by_project
from simulation.scoring import interval, median

# for each dataset: the step at the end of training and the step at each share of it, the metrics scored, the
# descriptors of the choice and of the size, higher better
SOURCES = {"datadecide": {"step": "pretrain", "choice": "recipe", "size": "parameters",
                          "steps": {1.0: "pretrain", 0.5: "pretrain-50", 0.25: "pretrain-25", 0.1: "pretrain-10"},
                          "metrics": ["arc_challenge", "arc_easy", "boolq", "csqa", "hellaswag", "mmlu", "openbookqa",
                                      "piqa", "socialiqa", "winogrande"]}}


EARLY, FROM = 0.1, 150e6


def root(M, i):
    return next(x for x in M["selections"][i].instances.values() if x.node == M["T"].root).values


def scores(M, c, share=1.0, ids=False):
    """{size: {choice: score}} at that share of training, the score the metrics' mean, in points ({size: {choice:
       project}} with ids)."""
    own = records_by_project(M["trace"])
    out = {}
    for i, rs in own.items():
        v = root(M, i)
        ys = [recorded_value(rs, c["steps"][share], i, m) for m in c["metrics"]]
        if all(y is not None for y in ys):
            out.setdefault(v[c["size"]], {})[v[c["choice"]]] = i if ids else 100 * st.fmean(ys)
    return out


def alike(a, b):
    """The share of pairs of choices both orders rank the same way."""
    keys = sorted(set(a) & set(b))
    pairs = [(x, y) for x, y in combinations(keys, 2) if a[x] != a[y] and b[x] != b[y]]
    return sum((a[x] > a[y]) == (b[x] > b[y]) for x, y in pairs) / len(pairs) if pairs else None


def order(M, c, say):
    S = scores(M, c)
    sizes = sorted(S)
    top = S[sizes[-1]]
    say(f"{len(top)} choices; the share of pairs ordered alike, each size against the largest ({sizes[-1]:g}):")
    for n in sizes[:-1]:
        say(f"  {n:g}: {100 * alike(S[n], top):.0f}%")
    share = alike(S[sizes[0]], top)
    say(f"the smallest ({sizes[0]:g}) against the largest: {100 * share:.0f}%; pass mark 75% or more: "
        f"{'passed' if share >= 0.75 else 'not passed'}")


def cost(M, c, say):
    S = scores(M, c)
    sizes = sorted(S)
    top = S[sizes[-1]]
    best = max(top.values())
    say(f"the largest ({sizes[-1]:g}): best {max(top, key=top.get)}, {best:.2f} points; the choice best at each size, "
        f"taken to the largest:")
    for n in sizes[:-1]:
        pick = max(S[n], key=S[n].get)
        say(f"  {n:g}: {pick}, {top[pick] - best:+.2f}")
    pick = max(S[sizes[0]], key=S[sizes[0]].get)
    lost = best - top[pick]
    say(f"the smallest's pick costs {lost:.2f} points at the largest; pass mark within 1: "
        f"{'passed' if lost <= 1 else 'not passed'}")


def forecast(M, c, say):
    given = business.dataset_info(M["id"]).get("preparation", {})
    largest = max(scores(M, c))
    projects = scores(M, c, ids=True)[largest]
    actual = scores(M, c)[largest]
    bar, made, errors = Progress("forecast", len(projects)), {}, []
    for choice, i in sorted(projects.items()):
        past = preparation.fold_of(M, given, i).past
        fs = [distribution(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
              for m in c["metrics"]]
        if all(fs):
            made[choice] = 100 * st.fmean(percentile(f, 0.5) for f in fs)
            errors.append(abs(made[choice] - actual[choice]) / actual[choice])
        bar.step()
    typical = st.median(errors)
    share = alike(made, actual)
    say(f"the largest ({largest:g}): {len(made)} of {len(projects)} choices forecast from the sizes below; the "
        f"benchmarks' mean, typical error {100 * typical:.1f}%, pairs ordered as the actual {100 * share:.0f}%")
    for choice in sorted(made, key=lambda k: -actual[k])[:5]:
        say(f"  {choice}: forecast {made[choice]:.2f}, actual {actual[choice]:.2f}")
    say(f"pass mark error 2% or under and pairs 75% or more: "
        f"{'passed' if typical <= 0.02 and share >= 0.75 else 'not passed'}")


def early(M, c, say):
    end, part = scores(M, c), scores(M, c, EARLY)
    say(f"the choices' order at {100 * EARLY:.0f}% of training against at the end, the share of pairs alike, by size:")
    held = []
    for n in sorted(part):
        share = alike(part[n], end[n])
        say(f"  {n:g}: {100 * share:.0f}%")
        if n >= FROM:
            held.append(share >= 0.8)
    say(f"pass mark 80% or more at each size from {FROM:g}: {'passed' if held and all(held) else 'not passed'}")


def made(M, c, given, i):
    """Project i's forecast, the metrics' mean of their medians in points, from its fold's past; None where any is
       missing."""
    past = preparation.fold_of(M, given, i).past
    fs = [distribution(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
          for m in c["metrics"]]
    return 100 * st.fmean(percentile(f, 0.5) for f in fs) if all(fs) else None


def made_from(M, c, given, i, share):
    """Project i's final forecast as the master makes it at a checkpoint (2026-12-29): its Offer (business offer) from
       its fold's past, with its own records at the steps to that share of training committed, each score at the end
       drawing on the checkpoint's through P(s); the metrics' mean of their medians in points, None where any is
       missing."""
    own = [r for r in M["trace"] if r.project == i]
    committed = {s: {m: y for m in c["metrics"] if (y := recorded_value(own, s, i, m)) is not None}
                 for k, s in c["steps"].items() if k <= share}
    past = preparation.fold_of(M, given, i).past
    offered = business.offer({**M, "trace": past}, M["selections"], i, 0.5, committed=committed)
    fs = [offered.step_samples.get(c["step"], {}).get(m) for m in c["metrics"]]
    return 100 * st.fmean(percentile(f, 0.5) for f in fs) if all(fs) else None


def line(xs, ys, at):
    """The least-squares line of ys on xs, read at at."""
    mx, my = st.fmean(xs), st.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
    return my + b * (at - mx)


def rivalled(M, c):
    """At each size with two below it, each choice: {"size", "choice", "actual", "model", "copy", "copy and shift",
       "fit"}, the rivals as in below and fit."""
    given = business.dataset_info(M["id"]).get("preparation", {})
    S, ids = scores(M, c), scores(M, c, ids=True)
    sizes = sorted(S)
    rows = []
    bar = Progress("rivals", sum(len(S[n]) for n in sizes[2:]))
    for k, n in enumerate(sizes[2:], 2):
        a, b = S[sizes[k - 1]], S[sizes[k - 2]]
        shift = median([a[x] - b[x] for x in a if x in b])
        for choice, y in sorted(S[n].items()):
            f = made(M, c, given, ids[n][choice])
            seen = [(math.log(m), S[m][choice]) for m in sizes[:k] if choice in S[m]]
            if f is not None and choice in a and len(seen) >= 2:
                rows.append({"size": n, "choice": choice, "actual": y, "model": f, "copy": a[choice],
                             "copy and shift": a[choice] + shift,
                             "fit": line([x for x, _ in seen], [v for _, v in seen], math.log(n))})
            bar.step()
    return rows


def against(rows, rivals, say, side="model", beside=(), verdict=True):
    """Each size's median error in points and pairs ordered as the actual, the side (the model unless said) and each
       rival; pooled, the side's median error less each rival's, 95% resampling the projects; whether every interval
       is below zero, returned and, with verdict, said. beside: rivals shown and compared, not in the pass mark."""
    names = (side,) + rivals + beside
    say(f"each size forecast from those below; median error in points, pairs ordered as the actual, for "
        f"{', '.join(names)}:")
    for n in sorted({r["size"] for r in rows}):
        rs = [r for r in rows if r["size"] == n]
        paired = lambda k: alike({r['choice']: r[k] for r in rs}, {r['choice']: r['actual'] for r in rs})
        cells = [f"{k} {median([abs(r['actual'] - r[k]) for r in rs]):.2f}, "
                 + ("-" if paired(k) is None else f"{100 * paired(k):.0f}%")       # one value for all: no pairs
                 for k in names]
        say(f"  {n:g} (n {len(rs)}): " + "; ".join(cells))
    passed = []
    for k in rivals + beside:
        less = lambda rs, k=k: median([abs(r["actual"] - r[side]) for r in rs]) - \
            median([abs(r["actual"] - r[k]) for r in rs])
        low, high = interval(rows, less)
        if k in rivals:
            passed.append(high < 0)
        say(f"pooled (n {len(rows)}): the {side}'s median error less the {k}'s {less(rows):+.2f} points "
            f"({low:+.2f} to {high:+.2f})" + (", beside" if k in beside else ""))
    if verdict:
        say(f"pass mark {'each' if len(rivals) > 1 else 'the'} interval below zero: "
            f"{'passed' if all(passed) else 'not passed'}")
    return all(passed)


def below(M, c, say):
    against(rivalled(M, c), ("copy", "copy and shift"), say)


def fit(M, c, say):
    against(rivalled(M, c), ("fit",), say)


def scrambled(M, c, say):
    import random
    S, rng = scores(M, c), random.Random(0)
    sizes = sorted(S)
    real, broken = [], []                                 # (size, choice, actual, copy)
    for k, n in enumerate(sizes[1:], 1):
        a = S[sizes[k - 1]]
        dealt = list(a.values())
        rng.shuffle(dealt)
        dealt = dict(zip(a, dealt))
        for choice, y in S[n].items():
            if choice in a:
                real.append((n, choice, y, a[choice]))
                broken.append((n, choice, y, dealt[choice]))
    err = lambda rs: median([abs(y - f) for _, _, y, f in rs])
    pairs = lambda rs: st.fmean(alike({r[1]: r[3] for r in rs if r[0] == n}, {r[1]: r[2] for r in rs if r[0] == n})
                                for n in sizes[1:])
    a, b, p = err(real), err(broken), pairs(broken)
    say(f"the copy from the size below, {len(real)} projects: median error in points, real {a:.2f}, the labels "
        f"shuffled {b:.2f} ({b / a if a else float('inf'):.1f} times); pairs ordered as the actual, the mean over "
        f"sizes, real {100 * pairs(real):.0f}%, shuffled {100 * p:.0f}%")
    say(f"pass mark twice the error or pairs 60% or under: {'passed' if b >= 2 * a or p <= 0.6 else 'not passed'} "
        f"(a control, passing by construction)")


def weighted(points, x):
    """SNN's form for an incoming metric (2026-12-28): y = a + b x, a and b least squares over points [(x, y)], the
       weight b fitted, not fixed at 1; the forecast at x and its r 0.8, the fit plus the 0.8 quantile of the points'
       residuals."""
    xs, ys = [p for p, _ in points], [y for _, y in points]
    at = line(xs, ys, x)
    resid = sorted(y - line(xs, ys, p) for p, y in points)
    return at, at + resid[min(len(resid) - 1, int(0.8 * len(resid)))]


def proportional(points, x):
    """weighted's forecast with its r 0.8 in proportion to the score (2026-12-28, SNN.md 13): the forecast times the
       0.8 quantile of the points' ratios to the fit, so the band widens as the score rises."""
    xs, ys = [p for p, _ in points], [y for _, y in points]
    at = line(xs, ys, x)
    ratios = sorted(y / line(xs, ys, p) for p, y in points)
    return at * ratios[min(len(ratios) - 1, int(0.8 * len(ratios)))]


def plane(points, x):
    """Two incoming metrics (2026-12-28, SNN.md 12): y = a + b1 x1 + b2 x2, least squares over points [((x1, x2), y)],
       both weights fitted; the forecast at x (x1, x2) and its r 0.8 as weighted's. Falls back to the first input's
       line where the two inputs move together exactly."""
    m1, m2 = st.fmean(p[0] for p, _ in points), st.fmean(p[1] for p, _ in points)
    my = st.fmean(y for _, y in points)
    s11 = sum((p[0] - m1) ** 2 for p, _ in points)
    s22 = sum((p[1] - m2) ** 2 for p, _ in points)
    s12 = sum((p[0] - m1) * (p[1] - m2) for p, _ in points)
    s1y = sum((p[0] - m1) * (y - my) for p, y in points)
    s2y = sum((p[1] - m2) * (y - my) for p, y in points)
    det = s11 * s22 - s12 ** 2
    if not det:
        return weighted([(p[0], y) for p, y in points], x[0])
    b1, b2 = (s1y * s22 - s2y * s12) / det, (s2y * s11 - s1y * s12) / det
    at = lambda p: my + b1 * (p[0] - m1) + b2 * (p[1] - m2)
    resid = sorted(y - at(p) for p, y in points)
    return at(x), at(x) + resid[min(len(resid) - 1, int(0.8 * len(resid)))]


def over(rows, side):
    """The share of rows over the side's r 0.8 (side + " 0.8")."""
    rs = [r for r in rows if r.get(side + " 0.8") is not None]
    return sum(r["actual"] > r[side + " 0.8"] for r in rs) / len(rs) if rs else None


def incoming(M, c, say):
    """The incoming metric weighted (2026-12-28, SNN.md 8): each size from the third, each choice forecast from its
       score at the size below, y = a + b x fitted over the choices between the two sizes below (weighted), against
       the copy and the copy and shift (rivalled), the model beside."""
    rows = incoming_rows(M, c)
    say(f"the fitted weight: over its r 0.8 {over(rows, 'fitted'):.2f} (nominal 0.20)")
    against(rows, ("copy", "copy and shift"), say, side="fitted", beside=("model",))


def incoming_rows(M, c):
    """incoming's rows, each with "fitted", its r 0.8 ("fitted 0.8") and its r 0.8 in proportion ("proportional
       0.8")."""
    S, rows = scores(M, c), rivalled(M, c)
    sizes = sorted(S)
    for r in rows:
        k = sizes.index(r["size"])
        a, b = S[sizes[k - 1]], S[sizes[k - 2]]
        pts = [(b[x], a[x]) for x in a if x in b]
        r["fitted"], r["fitted 0.8"] = weighted(pts, r["copy"])
        r["proportional 0.8"] = proportional(pts, r["copy"])
    return rows


CHECKPOINTS = (0.1, 0.25, 0.5)


def checkpoint(M, c, say):
    """A model's own checkpoint as the incoming metric (2026-12-28, SNN.md 9): at each share of CHECKPOINTS, each size
       with a smaller one checkpointed there, each choice's final score forecast from its score at the checkpoint, y =
       a + b x fitted over the choices at the nearest smaller size with both (weighted), against the copy, the
       checkpoint's score, and the copy and shift, plus the median gain to the end at that smaller size; beside, the
       model, with the project's own records to the checkpoint, read through P(s) (made_from; 2026-12-29, before, the
       size held out whole, so no checkpoint read). Pass mark: every interval below zero at each share."""
    made_at, verdicts = {}, []
    for share in CHECKPOINTS:
        rows = checkpoint_rows(M, c, share, made_at)
        say(f"\nat {100 * share:g}% of training, {len(rows)} models; the fitted weight over its r 0.8 "
            f"{over(rows, 'fitted'):.2f} (nominal 0.20)")
        verdicts.append(against(rows, ("copy", "copy and shift"), say, side="fitted", beside=("model",),
                                verdict=False))
    say(f"\npass mark every interval below zero at each share: {'passed' if all(verdicts) else 'not passed'}")


def checkpoint_rows(M, c, share, made_at):
    """checkpoint's rows at a share, each with "fitted", its r 0.8 ("fitted 0.8") and its r 0.8 in proportion
       ("proportional 0.8"); made_at caches the model's forecasts across shares."""
    given = business.dataset_info(M["id"]).get("preparation", {})
    end, ids, part = scores(M, c), scores(M, c, ids=True), scores(M, c, share)
    sizes = sorted(n for n in part if n in end)
    rows = []
    bar = Progress(f"checkpoint {share:g}", sum(len(part[n]) for n in sizes[1:]))
    for k, n in enumerate(sizes[1:], 1):
        m = sizes[k - 1]
        pts = [(part[m][x], end[m][x]) for x in part[m] if x in end[m]]
        gain = median([y - x for x, y in pts])
        for choice, x in sorted(part[n].items()):
            bar.step()
            if choice not in end[n]:
                continue
            i = ids[n][choice]
            if (i, share) not in made_at:
                made_at[i, share] = made_from(M, c, given, i, share)
            if made_at[i, share] is None:
                continue
            f, f8 = weighted(pts, x)
            rows.append({"size": n, "choice": choice, "actual": end[n][choice], "fitted": f, "fitted 0.8": f8,
                         "proportional 0.8": proportional(pts, x), "copy": x, "copy and shift": x + gain,
                         "model": made_at[i, share]})
    return rows


def both(M, c, say):
    """Two incoming metrics at once (2026-12-28, SNN.md 12): at each share of CHECKPOINTS, each size with a smaller
       one checkpointed there and a size below each, each choice's final score forecast from its own checkpoint and
       its final score at the size below, both weights fitted over the choices at the nearest smaller size (plane);
       against each input alone, weighted over the same choices. Pass mark: both intervals below zero at each
       share."""
    end = scores(M, c)
    ends = sorted(end)
    under = lambda n: max((s for s in ends if s < n), default=None)
    verdicts = []
    for share in CHECKPOINTS:
        part = scores(M, c, share)
        sizes = sorted(n for n in part if n in end)
        rows = []
        for k, n in enumerate(sizes[1:], 1):
            m = sizes[k - 1]
            bm, bn = under(m), under(n)
            if bm is None or bn is None:
                continue
            pts = [((part[m][x], end[bm][x]), end[m][x]) for x in part[m] if x in end[m] and x in end[bm]]
            if len(pts) < 5:
                continue
            for choice, x in sorted(part[n].items()):
                if choice not in end[n] or choice not in end[bn]:
                    continue
                f, f8 = plane(pts, (x, end[bn][choice]))
                rows.append({"size": n, "choice": choice, "actual": end[n][choice], "both": f, "both 0.8": f8,
                             "checkpoint": weighted([(p[0], y) for p, y in pts], x)[0],
                             "size below": weighted([(p[1], y) for p, y in pts], end[bn][choice])[0]})
        say(f"\nat {100 * share:g}% of training, {len(rows)} models; both over their r 0.8 "
            f"{over(rows, 'both'):.2f} (nominal 0.20)")
        verdicts.append(against(rows, ("checkpoint", "size below"), say, side="both", verdict=False))
    say(f"\npass mark both intervals below zero at each share: {'passed' if all(verdicts) else 'not passed'}")


def relative(M, c, say):
    """The r 0.8 in proportion to the score (2026-12-28, SNN.md 13): incoming's and checkpoint's fitted forms, each
       with its r 0.8 from the residuals in points (weighted) and in proportion (proportional), the share of actuals
       over each. Pass mark: the proportional's share between 0.15 and 0.25 in incoming and at each checkpoint
       share."""
    made_at, held = {}, []
    for label, rows in [("incoming", incoming_rows(M, c))] + \
            [(f"checkpoint {100 * s:g}%", checkpoint_rows(M, c, s, made_at)) for s in CHECKPOINTS]:
        p = over(rows, "proportional")
        held.append(0.15 <= p <= 0.25)
        say(f"{label} ({len(rows)} models): over the r 0.8 in points {over(rows, 'fitted'):.2f}, in proportion "
            f"{p:.2f} (nominal 0.20)")
    say(f"pass mark in proportion between 0.15 and 0.25 in each: {'passed' if all(held) else 'not passed'}")


def unseen(M, c, say):
    """A new choice from its parts (2026-12-28, SNN.md 10): each size from the third, each choice forecast from the
       sizes below as in below, its own records left out at every size, so read only through the parts it shares,
       against the level, the median of every choice at the size below plus the median shift between the two below
       (what is known of a choice never run); beside, the model with the choice's own smaller sizes (rivalled). Pass
       mark: the interval below zero, and the largest size's pairs ordered as the actual 75% or more."""
    given = business.dataset_info(M["id"]).get("preparation", {})
    S, ids = scores(M, c), scores(M, c, ids=True)
    sizes = sorted(S)
    of = {i: root(M, i).get(c["choice"]) for i in M["selections"]}
    seen = {(r["size"], r["choice"]): r["model"] for r in rivalled(M, c)}
    rows, missed = [], 0
    bar = Progress("unseen", sum(len(S[n]) for n in sizes[2:]))
    for k, n in enumerate(sizes[2:], 2):
        a, b = S[sizes[k - 1]], S[sizes[k - 2]]
        level = median(list(a.values())) + median([a[x] - b[x] for x in a if x in b])
        for choice, y in sorted(S[n].items()):
            bar.step()
            i = ids[n][choice]
            past = [r for r in preparation.fold_of(M, given, i).past if of.get(r.project) != choice]
            fs = [distribution(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
                  for m in c["metrics"]]
            if not all(fs) or (n, choice) not in seen:
                missed += 1
                continue
            rows.append({"size": n, "choice": choice, "actual": y, "unseen": 100 * st.fmean(percentile(f, 0.5) for f in fs),
                         "level": level, "model": seen[(n, choice)]})
    say(f"{len(rows)} forecast with the choice's own records left out, {missed} not (no forecast, or none with them)")
    ok = against(rows, ("level",), say, side="unseen", beside=("model",), verdict=False)
    top = [r for r in rows if r["size"] == sizes[-1]]
    share = (alike({r["choice"]: r["unseen"] for r in top}, {r["choice"]: r["actual"] for r in top}) if top
             else None) or 0.0                           # under two forecast there: no pairs, so none ordered
    say(f"the largest ({sizes[-1]:g}), {len(top)} choices: pairs ordered as the actual {100 * share:.0f}%")
    say(f"pass mark the interval below zero and the largest's pairs 75% or more: "
        f"{'passed' if ok and share >= 0.75 else 'not passed'}")


# two parties' priorities over DataDecide's benchmarks (2026-12-28, SNN.md 11): knowledge against commonsense
PRIORITIES = {"datadecide": {"knowledge": ["mmlu", "arc_challenge", "arc_easy", "openbookqa", "csqa"],
                             "commonsense": ["hellaswag", "piqa", "winogrande", "socialiqa", "boolq"]}}


def priorities(M, c, say):
    """Two parties' priorities (PRIORITIES, each its benchmarks weighed evenly) choosing at the largest size from the
       model's forecasts (forecast's, each benchmark's median), the model's preferred, V(o) (business choosing;
       2026-12-28, before, the highest mean picked here), the costs in points on the party's mean of its benchmarks:
       whether they rank the choices apart (the rank
       correlation of the two means, actual), whether they pick apart, and what each pick costs each party at the
       largest (its best less the pick's, actual); beside, picking from the largest size from FROM's actual scores.
       Pass mark: the two picks differ, each within 1 point of its own party's best."""
    from simulation.scoring import spearman
    sets, given = PRIORITIES[M["id"]], business.dataset_info(M["id"]).get("preparation", {})
    own = records_by_project(M["trace"])
    largest = max(scores(M, c))
    ids = scores(M, c, ids=True)
    mean = lambda vals, ms: 100 * st.fmean(vals[m] for m in ms)
    actual, fore = {}, {}
    bar = Progress("priorities", len(ids[largest]))
    for choice, i in sorted(ids[largest].items()):
        bar.step()
        actual[choice] = {m: recorded_value(own[i], c["step"], i, m) for m in c["metrics"]}
        past = preparation.fold_of(M, given, i).past
        fs = {m: distribution(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
              for m in c["metrics"]}
        if all(fs.values()):
            fore[choice] = {m: percentile(f, 0.5) for m, f in fs.items()}
    small = min((n for n in scores(M, c) if n >= FROM), default=None)
    early_ = {}
    if small is not None:
        for choice, i in ids[small].items():
            early_[choice] = {m: recorded_value(own[i], c["step"], i, m) for m in c["metrics"]}
    names = list(sets)
    rho = spearman([mean(actual[x], sets[names[0]]) for x in sorted(actual)],
                   [mean(actual[x], sets[names[1]]) for x in sorted(actual)])
    say(f"the largest ({largest:g}), {len(actual)} choices, {len(fore)} forecast; the two parties' means rank the "
        f"choices alike at {rho:+.2f} (rank correlation, actual)")
    picks = {}
    for name, ms in sets.items():
        best = max(mean(actual[x], ms) for x in actual)
        pi, more = {m: 1 / len(ms) for m in ms}, {m: "more" for m in ms}
        pick = preferred(fore, pi, more)[0][0]
        rule = preferred(early_, pi, more)[0][0] if early_ else None
        picks[name] = (pick, best - mean(actual[pick], ms))
        cells = "; ".join(f"costs {other} {max(mean(actual[x], sets[other]) for x in actual) - mean(actual[pick], sets[other]):.2f}"
                          for other in sets)
        say(f"  {name} ({', '.join(ms)}): best {max(actual, key=lambda x: mean(actual[x], ms))} at {best:.2f}; "
            f"picked from the forecasts {pick}, {cells}" +
            (f"; from {small:g}'s actual {rule}, costs {name} {best - mean(actual[rule], ms):.2f}" if rule in actual
             else ""))
    apart = len({p for p, _ in picks.values()}) > 1
    say(f"pass mark the picks differ and each within 1 point of its party's best: "
        f"{'passed' if apart and all(lost <= 1 for _, lost in picks.values()) else 'not passed'}")


def calibrated(M, c, say):
    """An r 0.8 from past forecast errors (2026-12-28, SNN.md 14): incoming's and checkpoint's fitted forms, each
       size's r 0.8 the forecast plus the 0.8 quantile of the form's errors (actual less forecast) at the size below
       it in the same rows, the first size left out; the share of actuals over it, against over weighted's r 0.8 on
       the same rows. Pass mark: between 0.15 and 0.25 in incoming and at each checkpoint share."""
    made_at, held = {}, []
    for label, rows in [("incoming", incoming_rows(M, c))] + \
            [(f"checkpoint {100 * s:g}%", checkpoint_rows(M, c, s, made_at)) for s in CHECKPOINTS]:
        sizes = sorted({r["size"] for r in rows})
        kept = []
        for k, n in enumerate(sizes[1:], 1):
            errs = sorted(r["actual"] - r["fitted"] for r in rows if r["size"] == sizes[k - 1])
            q = errs[min(len(errs) - 1, int(0.8 * len(errs)))]
            for r in rows:
                if r["size"] == n:
                    kept.append(dict(r, **{"calibrated 0.8": r["fitted"] + q}))
        p = over(kept, "calibrated")
        held.append(0.15 <= p <= 0.25)
        by = ", ".join(f"{n:g} {100 * over([r for r in kept if r['size'] == n], 'calibrated'):.0f}%"
                       for n in sizes[1:])
        say(f"{label} ({len(kept)} models): over the r 0.8 from past errors {p:.2f}, from the fit's residuals "
            f"{over(kept, 'fitted'):.2f} (nominal 0.20); by size: {by}")
    say(f"pass mark from past errors between 0.15 and 0.25 in each: {'passed' if all(held) else 'not passed'}")


MODES = {"order": order, "cost": cost, "forecast": forecast, "early": early, "below": below, "fit": fit,
         "scrambled": scrambled, "incoming": incoming, "checkpoint": checkpoint, "unseen": unseen,
         "priorities": priorities, "both": both, "relative": relative, "calibrated": calibrated}


def main(dataset, mode):
    if dataset not in SOURCES or mode not in MODES:
        sys.exit(f"small_runs: one of {', '.join(SOURCES)}, and one of {', '.join(MODES)}")
    M = business.load_model(dataset)
    with across("small-runs.txt", f"{dataset} {mode}", [f"{d} {k}" for d in SOURCES for k in MODES]):
        MODES[mode](M, SOURCES[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
