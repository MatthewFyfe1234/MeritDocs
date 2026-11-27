"""The measures the tests score by, in one place.

   typical      the typical error: the median of |actual - forecast| / forecast, at r 0.5, a forecast of 0 or less a
                miss (error)
   over         the share of actuals over a forecast, at r, against 1 - r, a tie counted half (beyond)
   brier        the mean squared error of a forecast share against what happened (0 or 1)
   skill        1 - a score over a reference's (the base rate's, say): above 0 better than the reference
   spearman     the rank correlation of two lists
   cramers_v    the association of two categorical lists, 0 none to 1 one fixing the other
   sign_test    the two-sided p of a split of wins and losses as uneven, each a coin toss
   pinball      the quantile score of a forecast at r, a proper score: lower better, scaled by the actual
   interval     a bootstrap interval of a measure over cases, resampled with replacement"""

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


def beyond(actual, forecast):
    """1 where the actual is over the forecast, a half where it equals it, 0 under: a whole-number metric often equals
       its forecast, and counting that as under would read the share over low."""
    return 1.0 if actual > forecast else 0.5 if actual == forecast else 0.0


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


def pinball(actual, forecast, r):
    """The quantile (pinball) score of the forecast at r, as a share of the actual: r times the shortfall where the
       actual is over the forecast, 1 - r times the excess where under. Proper, so it rewards sharpness and
       calibration together; a forecast at or below zero scored as it is, not left out. None where the actual is not
       above zero."""
    if actual <= 0:
        return None
    u = (actual - forecast) / actual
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
