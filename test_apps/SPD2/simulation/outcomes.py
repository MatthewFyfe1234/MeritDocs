"""The shared parts of the tests of agents and steps against a project's outcome, for the datasets that record one
(OUTCOMES): each project's outcome, its expected value among like cases, each project step's residual against the
model's forecast and the random halves of the projects.

   outcome     1 where the project ends badly (MIMIC-IV: the patient died, or was readmitted within the importer's
               window; SF buildings: an inspection failed; the courts: a motion against the plaintiff granted; WAHIS:
               25,000 birds or more killed; New York's trees: a later inspection found a defect), else 0; projects
               without the outcome recorded left out
   like        the like cases: the categorical descriptor and a band of the numerical one OUTCOMES names, from the
               selection's root, or the node named (node.descriptor)
   expected    each project's outcome among its like cases, leave-one-out (the like cases' mean without it; the
               dataset's mean where fewer than MIN like cases)
   residuals   every project step one agent did alone, its log ratio to the model's forecast of it, leave-one-out
               (simulation.agent_view expected), [(project, step, agent, residual)]
   half        a random half of the projects (crc32 of the id), True for the first"""

import math
import zlib
from datetime import datetime, timedelta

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
                      "band": YEAR},
            # a defect found by an inspection nobody requested within WITHIN years of the work (the importer's
            # "defect found", at the last timed work step), like cases by the order's type and the tree's trunk
            # diameter (2026-12-17)
            "nyc-trees": {"metric": "days",
                          "bad": [("defect found", 1)],
                          "like": ("order.type", "tree.diameter", (6, 18)),
                          "band": YEAR},
            # the occupancy permit's approval in its slowest quarter (175 days or more, against the Act's 10-day
            # inspection), so mostly the corrections the inspection asked for: a rough read of the building's quality,
            # the step's records ("metric@step"), like cases by main use and building area (2026-12-18)
            "taipei": {"metric": "days",
                       "bad": [("days@approve", lambda v: v >= 175)],
                       "like": ("main use", "building area", (150, 750)),
                       "band": YEAR},
            # the park rated acceptable on under 80% of its inspections in the year after the works (its bottom
            # quarter, 26%), like cases by park type and funding (2026-12-18)
            "nyc-parks": {"metric": "days",
                          "bad": [("acceptable after", lambda v: v < 0.8)],
                          "like": ("park type", "funding", (1_000_000, 5_000_000)),
                          "band": YEAR}}
# those with no outcome recorded too, read by band and residuals alone (2026-12-17): Washington's public buildings, which
# record nothing of the work's quality (2026-12-18)
MEASURED = {**OUTCOMES, "washington": {"metric": "days", "bad": [], "band": YEAR}}
# the steps of the office's paperwork, no agent's work, so left out wherever agents are read: an agency's own (bid,
# close), the prime's wait for the first trade (start), and one whose agent is named by the time read (affidavits,
# whichever firm filed last) (2026-12-18)
PAPERWORK = {"washington": ("bid", "start", "affidavits", "close")}


_first = {}


def first(M):
    """{project: its first record's time}, as text."""
    if id(M) not in _first:
        out = {}
        for r in M["trace"]:
            if r.time:
                out[r.project] = min(out.get(r.project, str(r.time)), str(r.time))
        _first.clear()
        _first[id(M)] = out
    return _first[id(M)]


def band(M, dataset, p):
    """The project's band: the selection's descriptor MEASURED names, or with YEAR the year of its first record."""
    name = MEASURED[dataset].get("band")
    if name == YEAR:
        return (first(M).get(p) or "")[:4] or None
    return root(M, p).get(name) if name else None


def early(M):
    """A split of the projects by date, for halves that test persistence over time rather than consistency: True for
       those whose first record falls before the median one's (2026-12-18)."""
    times = first(M)
    cut = sorted(times.values())[len(times) // 2] if times else ""
    return lambda p: times.get(p, cut) < cut


# groups a test reads from the source, not the specification: (dataset, name) -> a function returning project -> group
FROM_SOURCE = {("taipei", "district"): "simulation.taipei.district"}


def within(M, dataset, res, by):
    """The residuals taken within a group (2026-12-18): each less the median of its step's in the project's group, so
       an agent working mostly in one era or borough is not read as quick or slow for it. by: "band" (the dataset's
       band), a descriptor, "node.name", or a function of the project (one read from the source)."""
    import importlib
    import statistics as st
    if (dataset, by) in FROM_SOURCE:
        module, name = FROM_SOURCE[(dataset, by)].rsplit(".", 1)
        by = getattr(importlib.import_module(module), name)()
    group = by if callable(by) else (lambda p: band(M, dataset, p)) if by == "band" else \
        (lambda p: described(M, p, by))
    at = {}
    for p, s, _, e in res:
        at.setdefault((s, group(p)), []).append(e)
    mid = {k: st.median(v) for k, v in at.items()}
    return [(p, s, who, e - mid[(s, group(p))]) for p, s, who, e in res]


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


def described(M, p, key):
    """A descriptor's value in project p's selection: "node.name" the first instance of that node's (2026-12-17, for a
       dataset whose root says little of the case, nyc-trees' planting space), a bare name the root's."""
    if "." not in key:
        return root(M, p).get(key)
    node, name = key.split(".", 1)
    return next((x.values.get(name) for x in M["selections"][p].instances.values() if x.node == node), None)


def outcome(M, dataset):
    """{project: 0 or 1}, the projects with any of the dataset's outcome metrics recorded; none where it records
       none (MEASURED)."""
    bad, out = MEASURED[dataset]["bad"], {}
    for r in M["trace"]:
        for name, value in bad:                          # a value, or a test of the value
            metric, _, step = name.partition("@")        # "metric@step": that step's records alone
            if r.metric == metric and (not step or r.step == step) and r.project in M["selections"]:
                hit = value(r.value) if callable(value) else r.value == value
                out[r.project] = max(out.get(r.project, 0), int(hit))
    return out


_since = {}


def since_work(M, p):
    """Years from the work's end (Close order's) to the first later inspection, where the outcome is read from later
       inspections (nyc-trees): defects found rise with the time since."""
    if id(M) not in _since:
        close, later = {}, {}
        for r in M["trace"]:
            if r.step == "close" and r.metric == "days" and r.time:
                close[r.project] = datetime.fromisoformat(str(r.time)[:19]) + timedelta(days=r.value)
            elif r.step == "reinspect" and r.metric == "days" and r.time:    # it ends at the inspection
                t = datetime.fromisoformat(str(r.time)[:19]) + timedelta(days=r.value)
                later[r.project] = min(later.get(r.project, t), t)
        _since.clear()
        _since[id(M)] = {q: (later[q] - close[q]).days / 365.25 for q in later if q in close}
    return _since[id(M)].get(p)


# held beside the like cases where enough of them share it (2026-12-18), each a descriptor or a function of the
# project, with cuts where numerical: the hospital's acuity at arrival, the trees' years from the work to the inspection
HELD = {"mimic-iv-hospital": [("admission route", None), ("comorbidities", (1, 3)), ("lactate", (2, 4))],
        "nyc-trees": [(since_work, (1, 2))],
        # a public building's inspection allowed 20 days, not 10; the year, as slow approvals rose from about a sixth to
        # a third of buildings over the years
        "taipei": [("public use", None), (lambda M, p: int(band(M, "taipei", p) or 0), (2006, 2011, 2016))]}


def cut(x, cuts):
    return x if cuts is None else None if not isinstance(x, (int, float)) else sum(x >= c for c in cuts)


def like(M, dataset, p, held=False):
    """The like cases' key: the case's kind and a band of its size, with HELD's factors too where held."""
    kind, number, cuts = OUTCOMES[dataset]["like"]
    key = (described(M, p, kind), cut(described(M, p, number), cuts))
    if held:
        key += tuple(cut(k(M, p) if callable(k) else described(M, p, k), c) for k, c in HELD.get(dataset, []))
    return key


def expected_outcome(M, dataset, out):
    """{project: its outcome expected among like cases}, leave-one-out: those sharing HELD's factors too where more
       than MIN do, else those of its kind and size, else all."""
    groups = {}
    for p, y in out.items():
        for held in ((True, False) if dataset in HELD else (False,)):
            groups.setdefault((held, like(M, dataset, p, held)), []).append(y)
    total, n = sum(out.values()), len(out)
    exp = {}
    for p, y in out.items():
        g = next((g for g in (groups.get((True, like(M, dataset, p, True)), []), groups[(False, like(M, dataset, p))])
                  if len(g) > MIN), None)
        exp[p] = (sum(g) - y) / (len(g) - 1) if g else (total - y) / (n - 1)
    return exp


def residuals(M, dataset, label=None, field="agents", keep=None, metric=None):
    """With field None, every project step, its agent None; else those of work, PAPERWORK left out. keep, given the
       units, returns those to forecast, as a sample does (simulation.pilot). metric, one other than the dataset's
       (MEASURED; 2026-12-18). A step forecast at zero (one timed at zero days) is left out."""
    metric = metric or MEASURED[dataset]["metric"]
    recs = [u for u in units(M, metric, field=field) if not field or u[1] not in PAPERWORK.get(dataset, ())]
    if keep:
        recs = keep(recs)
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], label or f"{dataset} expected")
    return [(p, s, who, math.log(v / exp[(p, s)])) for p, s, who, _, v in recs
            if exp.get((p, s), 0) > 0]


def at_step(M, step):
    """{project: the one agent of its step}, where it has one."""
    found = {}
    for r in M["trace"]:
        if r.step == step and r.agents:
            found.setdefault(r.project, set()).update(r.agents)
    return {p: next(iter(a)) for p, a in found.items() if len(a) == 1}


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
