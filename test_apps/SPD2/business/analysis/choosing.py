"""Choosing by priorities: a query q = (T-hat, r, pi), and each option open to a project (an alternative the
   need leaves open, a process variant, an eligible agent for a job, a tool or material at a step) valued by
   its forecasts read at the risk level and the priorities, V(o), the lowest preferred."""

import statistics
from dataclasses import dataclass


@dataclass
class Query:
    """q = (T-hat, r, pi): a need with a risk level and a set of priorities. The response is the forecasts,
       the executable and its contracts, offered to the eligible agents (see business.offer)."""
    need: object                                 # T-hat, a Selection
    r: float = 0.5                               # the risk level, 1 - r the tolerated risk; the middle unless set
    priorities: dict = None                      # pi, {metric: share}, the shares summing to one


def priorities(shares):
    """pi from a party's importance given each metric, {metric: weight}: the weights as shares of their total."""
    whole = sum(shares.values())
    if whole <= 0:
        raise ValueError("priorities: the weights must sum to more than zero")
    return {m: w / whole for m, w in shares.items()}


def value(forecasts, pi, typical, better):
    """V(o) = sum over m of pi_m y-hat_m(o) / y-bar_m: an option's forecasts, each relative to what is typical
       and scaled by its priority, the ratio inverted for a metric where more is better (better[m] "more");
       lower is better. A metric with no forecast for the option, or nothing typical, is left out."""
    total = 0.0
    for m, share in pi.items():
        y, bar = forecasts.get(m), typical.get(m)
        if y is None or not bar or (better.get(m) == "more" and not y):
            continue
        total += share * (bar / y if better.get(m) == "more" else y / bar)
    return total


def preferred(options, pi, better, typical=None):
    """The options in order of preference, [(option, V(o))], lowest value first: options gives each option's
       forecasts, {option: {metric: value}}, read at the risk level; typical y-bar_m, where not given, the
       options' median for each metric."""
    if typical is None:
        typical = {m: statistics.median(ys) for m in pi
                   if (ys := [f[m] for f in options.values() if f.get(m) is not None])}
    valued = [(o, value(f, pi, typical, better)) for o, f in options.items()]
    return sorted(valued, key=lambda ov: (ov[1], str(ov[0])))


def combined(values, say):
    """Several parties' values of each option combined, each weighted by the party's say: values gives each
       party's {option: V(o)}, say each party's weight. Lower is better."""
    whole = sum(say.values())
    options = set().union(*(v.keys() for v in values.values()))
    return {o: sum(say[p] * values[p][o] for p in values if o in values[p]) / whole for o in options}


def undominated(options, better):
    """The options no other is at least as good as on every metric and better on one, so that no party would
       exchange one for another: options gives each option's forecasts, {option: {metric: value}}."""
    def as_good(a, b, m):
        return a[m] >= b[m] if better.get(m) == "more" else a[m] <= b[m]
    keep = []
    for o, f in options.items():
        beaten = any(all(m in g and as_good(g, f, m) for m in f) and any(m in g and g[m] != f[m] for m in f)
                     for p, g in options.items() if p != o)
        if not beaten:
            keep.append(o)
    return keep
