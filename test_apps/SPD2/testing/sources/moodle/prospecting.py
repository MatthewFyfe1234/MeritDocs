"""Moodle: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting moodle-...)."""

from datetime import date

import business
from simulation.contexting import explore, spans

# Moodle's major releases, about every six months, each after a code freeze of some weeks (approximate dates)
RELEASES = [date(2011, 7, 1), date(2011, 12, 5), date(2012, 6, 25), date(2012, 12, 3), date(2013, 5, 14),
            date(2013, 11, 18), date(2014, 5, 12), date(2014, 11, 10), date(2015, 5, 11), date(2015, 11, 16),
            date(2016, 5, 23), date(2016, 12, 5), date(2017, 5, 15), date(2017, 11, 13), date(2018, 5, 17),
            date(2018, 12, 3), date(2019, 5, 20)]


def fair():
    """The evaluation with the baseline on the model's information (uses), contexts on and off."""
    from simulation.prospecting import evaluate
    evaluate("moodle", "evaluation-turnaround-fair", "turnaround", 200)
    evaluate("moodle", "evaluation-turnaround-fair-nocontext", "turnaround", 200, contexts=False)


def context():
    """The saved runs with the weekday, without it and with a placebo, on the issues every run forecast."""
    from simulation.prospecting import common
    common("moodle", {"none": "evaluation-turnaround-nocontext.json", "context": "evaluation-turnaround.json",
                      "placebo": "evaluation-turnaround-placebo.json"})


def release(M, metric, unit):
    """Domain-specific: where in the release cycle a step became ready, by the weeks to the next release: under 4
       (the freeze), 4 to 12, or more."""
    def phase(d):
        weeks = min(((r - d).days for r in RELEASES if r >= d), default=999) / 7
        return "freeze" if weeks < 4 else "middle" if weeks < 12 else "early"
    return {k: phase(a.date()) for k, (a, b) in spans(M, metric, unit).items()}


def month():
    """The calendar month, and the week of the year, each step began in as context, with the fallback, each with a
       placebo: the same values shuffled across the steps, as many of each, meaning nothing (testing.forecasting.within_agent
       shows both within agents)."""
    import random
    from simulation.coupled import generic
    M = business.load_model("moodle")
    labels = {}
    for kind in ("month", "week"):
        real = generic(kind)(M, "turnaround")
        keys, values = list(real), list(real.values())
        random.Random(0).shuffle(values)
        labels |= {kind: real, f"{kind}-placebo": dict(zip(keys, values))}
    explore("moodle", "turnaround", "hours", 200, "evaluation-turnaround-nocontext.json", [], labels=labels)


def contexts():
    """Load, the agent's day, the time elapsed and the release cycle as contexts, and the last 90 days."""
    M = business.load_model("moodle")
    explore("moodle", "turnaround", "hours", 200, "evaluation-turnaround-nocontext.json",
            ["load", "agentday", "elapsed"], days=90, labels={"release": release(M, "turnaround", "hours")})
