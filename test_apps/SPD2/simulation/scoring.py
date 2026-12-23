"""The measures the tests score by, in one place.

   typical      the typical error: the median of |actual - forecast| / forecast, at r 0.5, a forecast of 0 or less a
                miss (error)
   ratio        the typical ratio error: the median of |log(actual / forecast)|, given as exp of it less 1, so a
                forecast half the actual and one double it are both 100% off (ratio_error)
   over         the share of actuals over a forecast, at r, against 1 - r, a tie counted half (beyond)
   brier        the mean squared error of a forecast share against what happened (0 or 1)
   skill        1 - a score over a reference's (the base rate's, say): above 0 better than the reference
   spearman     the rank correlation of two lists
   cramers_v    the association of two categorical lists, 0 none to 1 one fixing the other
   sign_test    the two-sided p of a split of wins and losses as uneven, each a coin toss
   fold_sign_test  the same with the folds as the units, for projects that share a fold's past
   pinball      the quantile score of a forecast at r, a proper score: lower better, scaled by the actual
   interval     a bootstrap interval of a measure over cases, resampled with replacement
   checked      a warning where a forecast's scores look broken rather than poor, to check before writing it up"""

import math
import statistics as st
from collections import Counter


def error(actual, forecast):
    """|actual - forecast| / forecast; a forecast of 0 or less a miss (infinite), not left out: a fit can dip below
       zero, and leaving those out would flatter the forecast."""
    return abs(actual - forecast) / forecast if forecast > 0 else math.inf


def typical(pairs):
    """pairs: [(actual, forecast)], the median error (see error); None where no forecast is given."""
    errors = [error(a, f) for a, f in pairs if f is not None]
    return st.median(errors) if errors else None


def ratio_error(actual, forecast):
    """exp(|log(actual / forecast)|) - 1, over and under alike (2026-11-29): error caps a forecast above the actual
       at 100% off and leaves one below unbounded, so it favours forecasting high. A forecast or actual of 0 or less a
       miss (infinite), unless both are 0."""
    if actual == forecast == 0:
        return 0.0
    return math.exp(abs(math.log(actual / forecast))) - 1 if actual > 0 and forecast > 0 else math.inf


def ratio(pairs):
    """pairs: [(actual, forecast)], the median ratio error (see ratio_error); None where no forecast is given."""
    errors = [ratio_error(a, f) for a, f in pairs if f is not None]
    return st.median(errors) if errors else None


def beyond(actual, forecast):
    """1 where the actual is over the forecast, a half where it equals it, 0 under: a whole-number metric often equals
       its forecast, and counting that as under would read the share over low."""
    return 1.0 if actual > forecast else 0.5 if actual == forecast else 0.0


def checked(label, err=None, over8=None, n=None, before=None, err_before=None):
    """A line warning of scores that look broken rather than poor, or "" if none: rarely exceeded at r 0.8 (under
       0.10 against 0.20, the forecast too wide or shifted), exceeded most of the time (over 0.5, too narrow or
       short), a typical error over 150% or more than double the checkpoint before's (err_before), or more cases
       counted than at the checkpoint before (before), which a later checkpoint, reached by fewer projects, cannot
       have. A warning to look, not a verdict."""
    found = []
    if over8 is not None and over8 < 0.10:
        found.append(f"rarely exceeded at r 0.8 ({over8:.2f})")
    if over8 is not None and over8 > 0.5:
        found.append(f"exceeded at r 0.8 in {over8:.2f}")
    if err is not None and err > 1.5:
        found.append(f"typical error {err:.0%}")
    if err is not None and err_before and err > 2 * err_before:
        found.append(f"typical error {err:.0%} against {err_before:.0%} at the checkpoint before")
    if n is not None and before is not None and n > before:
        found.append(f"{n} counted against {before} at the checkpoint before")
    return f"      check {label}: " + "; ".join(found) if found else ""


def over(pairs):
    """pairs: [(actual, forecast at r)]: the share over it (see beyond), None where there are none."""
    pairs = [(a, f) for a, f in pairs if f is not None]
    return sum(beyond(a, f) for a, f in pairs) / len(pairs) if pairs else None


def brier(pairs):
    """pairs: [(forecast share, happened)], happened true or false."""
    return st.mean((p - bool(y)) ** 2 for p, y in pairs)


def skill(score, reference):
    return 1 - score / reference if reference else None


def spearman(xs, ys):
    """The rank correlation, tied values given the mean of their ranks; None where either list is constant."""
    def ranks(v):
        order = sorted(range(len(v)), key=lambda k: v[k])
        out = [0.0] * len(v)
        j = 0
        while j < len(order):
            e = j
            while e + 1 < len(order) and v[order[e + 1]] == v[order[j]]:
                e += 1
            for k in order[j:e + 1]:
                out[k] = (j + e) / 2
            j = e + 1
        return out
    a, b = ranks(xs), ranks(ys)
    ma, mb = st.mean(a), st.mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
    return num / den if den else None


def others_median(values):
    """For each value, the median of the others: a plain median that does not include the case it forecasts."""
    import bisect
    s, out = sorted(values), []
    m = len(s) - 1
    if m < 1:
        return [None] * len(values)
    at = lambda j, k: s[k] if k < j else s[k + 1]      # the k-th of the others, value j left out
    for v in values:
        j = bisect.bisect_left(s, v)
        out.append(at(j, m // 2) if m % 2 else (at(j, m // 2 - 1) + at(j, m // 2)) / 2)
    return out


def shown(x, spec="+.2f"):
    """A correlation or other measure for printing, "-" where it is None (a constant list, too few)."""
    return "-" if x is None else format(x, spec)


def cramers_v(pairs, pool=0, least=0):
    """pairs: [(x, y)]. Values seen fewer than pool times are pooled as "other"; None where fewer than least pairs, or
       either side has a single value."""
    if len(pairs) < least:
        return None
    if pool:
        a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
        pairs = [(x if a[x] >= pool else "other", y if b[y] >= pool else "other") for x, y in pairs]
    a, b, n = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), len(pairs)
    if len(a) < 2 or len(b) < 2:
        return None
    seen = Counter(pairs)
    chi = sum((seen.get((x, y), 0) - a[x] * b[y] / n) ** 2 / (a[x] * b[y] / n) for x in a for y in b)
    return math.sqrt(chi / (n * (min(len(a), len(b)) - 1)))


def between(groups, least, fewest):
    """The share of the values' variation lying between groups, {group: [values]}, of the groups with least or more
       values; None where fewer than fewest such groups."""
    kept = [v for v in groups.values() if len(v) >= least]
    if len(kept) < fewest:
        return None
    every = [y for v in kept for y in v]
    m = st.mean(every)
    total = sum((y - m) ** 2 for y in every)
    return sum(len(v) * (st.mean(v) - m) ** 2 for v in kept) / total if total else None


FLOOR = 1e-6                                     # a forecast at or below zero read as this share of the actual


def pinball(actual, forecast, r):
    """The quantile (pinball) score of the forecast at r on the log scale: u = log(actual) - log(forecast), r times u
       where the actual is over the forecast, 1 - r times -u where under. Proper for the quantile at r (a quantile
       keeps its place under the log, and no weight depends on the outcome), so it rewards sharpness and calibration
       together, and scale-free, a project's size not weighting it. A forecast at or below zero read as FLOOR times
       the actual, a heavy miss, not left out. None where the actual is not above zero. (Until 2026-11-28 the score
       was divided by the actual, which weights each case by its outcome and so is not proper: it favoured forecasting
       low.)"""
    if actual <= 0:
        return None
    u = math.log(actual) - math.log(max(forecast, FLOOR * actual))
    return u * r if u >= 0 else -u * (1 - r)


def interval(cases, measure, draws=1000, level=0.95, seed=0):
    """The bootstrap interval of measure(cases): the cases resampled with replacement draws times, the measure's
       (1 - level) / 2 and (1 + level) / 2 quantiles; (low, high), None where the measure gives none."""
    import random
    rng = random.Random(seed)
    got = sorted(v for v in (measure([rng.choice(cases) for _ in cases]) for _ in range(draws)) if v is not None)
    if not got:
        return None
    at = lambda q: got[min(len(got) - 1, int(q * len(got)))]
    return at((1 - level) / 2), at((1 + level) / 2)


def q(xs, p):
    """The p-quantile of xs, the value at that rank (no interpolation), as the tests read a spread (2026-12-05: the
       one copy, before rewritten in nine files)."""
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def median(v):
    """The median of v, the two middle values averaged where even; None where empty (the one copy, before in nine
       files)."""
    v, n = sorted(v), len(v)
    return None if not n else v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def sign_test(wins, losses):
    """Two-sided p of a split at least this uneven between wins and losses if each were a coin toss; the
       normal approximation past 1,000."""
    n, k = wins + losses, max(wins, losses)
    if n == 0:
        return 1.0
    if n > 1000:
        z = (k - n / 2 - 0.5) / math.sqrt(n / 4)
        return min(1.0, math.erfc(z / math.sqrt(2)))
    tail = sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def fold_sign_test(cases, draws=20000, seed=0):
    """Two-sided p of the wins less the losses, cases [(fold, +1 a win, -1 a loss, 0 a tie)], with each fold's net
       flipped as one (2026-12-21): projects forecast from one past are not independent, so the fold, not the project,
       is the unit a coin toss decides. Exact over every flip up to 16 folds with a net, drawn past that. With one
       project a fold, as leave-one-out, it is sign_test."""
    import itertools
    import random
    net = {}
    for fold, s in cases:
        net[fold] = net.get(fold, 0) + s
    d = [v for v in net.values() if v]
    if not d:
        return 1.0
    seen = abs(sum(d))
    if len(d) <= 16:
        flips = itertools.product((1, -1), repeat=len(d))
        hits = sum(abs(sum(f * v for f, v in zip(fs, d))) >= seen for fs in flips)
        return hits / 2 ** len(d)
    rng = random.Random(seed)
    hits = sum(abs(sum(v if rng.random() < 0.5 else -v for v in d)) >= seen for _ in range(draws))
    return (hits + 1) / (draws + 1)


def win(a, b):
    """+1 where a is the smaller, -1 where b is, 0 a tie: one case of a sign test."""
    return (a < b) - (a > b)
