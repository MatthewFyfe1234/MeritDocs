"""The shared parts of the tests of agents and steps against a project's outcome, for the datasets that record one
(OUTCOMES): each project's outcome, its expected value among like cases, each project step's residual against the
model's forecast and the random halves of the projects.

   outcome     1 where the project ends badly (MIMIC-IV: the patient died, or was readmitted within the importer's
               window; SF buildings: an inspection failed; the courts: a motion against the plaintiff granted; WAHIS:
               25,000 birds or more killed), else 0; projects without the outcome recorded left out
   like        the like cases: the categorical descriptor and a band of the numerical one OUTCOMES names, from the
               selection's root
   expected    each project's outcome among its like cases, leave-one-out (the like cases' mean without it; the
               dataset's mean where fewer than MIN like cases)
   residuals   every project step one agent did alone, its log ratio to the model's forecast of it, leave-one-out
               (simulation.agent_view expected), [(project, step, agent, residual)]
   half        a random half of the projects (crc32 of the id), True for the first"""

import math
import zlib

import business
from simulation.agent_view import expected, units

MIN = 10
YEAR = "year of the first record"                       # a band read from the dates, where they are real
OUTCOMES = {"mimic-iv-hospital": {"metric": "duration",
                                  "bad": [("destination", "Died"), ("readmitted", "Yes")],
                                  "like": ("case type", "age", (50, 70)),
                                  "band": "year band"},  # the years a project falls in, where the dates are shifted
            # a permit fails where any inspection of its construction stages failed (2026-12-15)
            "sf-buildings": {"metric": "days",
                             "bad": [("failed", lambda v: v > 0)],
                             "like": ("permit type", "estimated cost", (10_000, 100_000))},
            # a case where a motion against the plaintiff (to dismiss, for summary judgment) is granted
            "scales": {"metric": "duration",
                       "bad": [("ruling", "granted")],
                       "like": ("case type", "defendants", (2, 4)),
                       "band": YEAR},
            # an outbreak losing 25,000 birds or more (its top quarter), like cases by unit and flock size
            "wahis": {"metric": "days",
                      "bad": [("killed", lambda v: v >= 25_000)],
                      "like": ("unit", "susceptible", (1_500, 28_000)),
                      "band": YEAR}}


_years = {}


def band(M, dataset, p):
    """The project's band: the selection's descriptor OUTCOMES names, or with YEAR the year of its first record."""
    name = OUTCOMES[dataset].get("band")
    if name == YEAR:
        if id(M) not in _years:
            first = {}
            for r in M["trace"]:
                if r.time:
                    first[r.project] = min(first.get(r.project, str(r.time)), str(r.time))
            _years.clear()
            _years[id(M)] = {q: t[:4] for q, t in first.items()}
        return _years[id(M)].get(p)
    return root(M, p).get(name) if name else None


def categorical(M, metric):
    """{project: value} of a categorical metric, its first record."""
    out = {}
    for r in M["trace"]:
        if r.metric == metric and r.project in M["selections"] and r.project not in out:
            out[r.project] = r.value
    return out


def root(M, p):
    sel = M["selections"][p]
    return sel.instances[sel.roots[0]].values


def outcome(M, dataset):
    """{project: 0 or 1}, the projects with any of the dataset's outcome metrics recorded."""
    bad, out = OUTCOMES[dataset]["bad"], {}
    for r in M["trace"]:
        for metric, value in bad:                        # a value, or a test of the value
            if r.metric == metric and r.project in M["selections"]:
                hit = value(r.value) if callable(value) else r.value == value
                out[r.project] = max(out.get(r.project, 0), int(hit))
    return out


def like(M, dataset, p):
    kind, number, cuts = OUTCOMES[dataset]["like"]
    v = root(M, p)
    x = v.get(number)
    band = None if not isinstance(x, (int, float)) else sum(x >= c for c in cuts)
    return v.get(kind), band


def expected_outcome(M, dataset, out):
    """{project: its outcome expected among like cases}, leave-one-out."""
    groups = {}
    for p, y in out.items():
        groups.setdefault(like(M, dataset, p), []).append(y)
    total, n = sum(out.values()), len(out)
    exp = {}
    for p, y in out.items():
        g = groups[like(M, dataset, p)]
        exp[p] = (sum(g) - y) / (len(g) - 1) if len(g) > MIN else (total - y) / (n - 1)
    return exp


def residuals(M, dataset, label=None, field="agents", keep=None):
    """With field None, every project step, its agent None. keep, given the units, returns those to forecast, as a
       sample does (simulation.pilot)."""
    metric = OUTCOMES[dataset]["metric"]
    recs = units(M, metric, field=field)
    if keep:
        recs = keep(recs)
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], label or f"{dataset} expected")
    return [(p, s, who, math.log(v / exp[(p, s)])) for p, s, who, _, v in recs if (p, s) in exp]


def half(p):
    return zlib.crc32(p.encode()) % 2 == 0


def effects(res, out, exp, keep=lambda p: True):
    """Each agent's effect on the metric, the median of its residuals, and on the outcome, the mean over the projects
       it worked of the outcome less its expected value, for the projects keep allows: {agent: (effect, n)} each."""
    import statistics as st
    on, projects = {}, {}
    for p, _, who, e in res:
        if keep(p):
            on.setdefault(who, []).append(e)
            if p in out:
                projects.setdefault(who, set()).add(p)
    metric = {a: (st.median(v), len(v)) for a, v in on.items()}
    outcome = {a: (sum(out[p] - exp[p] for p in v) / len(v), len(v)) for a, v in projects.items()}
    return metric, outcome


def load(dataset):
    return business.load_model(dataset)
