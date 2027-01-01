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
   half        a random half of the projects (crc32 of the id), True for the first; where ids are
               "<group>--<n>" (MLPerf: a submission's runs) by the group, so a group's projects fall together"""

import math
import zlib
from datetime import datetime, timedelta

import business
from simulation import group, hashed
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
                          "band": YEAR},
            # the vehicle back for a repair within 30 days of the visit (the importer's "comeback", at the repair's
            # work), like cases by department and meter reading (its quartiles); the shops read on downtime hours, as
            # predicted (data/cincinnati-fleet/SNN.md, 2026-12-21)
            "cincinnati-fleet": {"metric": "downtime hours",
                                 "bad": [("comeback", 1)],
                                 "like": ("department", "meter", (15_000, 85_000)),
                                 "band": YEAR},
            # an inspection citing a significant and substantial violation (30%), the inspector's finding, read from the
            # selection; like cases by mine type and employees (its quartiles) (2026-12-22)
            "msha": {"metric": "days",
                     "of": lambda M, p: int(any((x.values.get("significant and substantial") or 0) > 0
                                                for x in M["selections"][p].instances.values() if x.node == "violation")),
                     "like": ("mine type", "employees", (3, 17)),
                     "band": YEAR},
            # a task the validator sent back, invalidated (29% of those validated), like cases by project and area
            # (2026-12-22)
            "hot": {"metric": "work",
                    "bad": [("outcome@validate", "invalidated")],
                    "like": ("project", "area", (0.02, 0.25)),
                    "band": YEAR},
            # an issue sent back by its peer review or its test (the importer's "failed"), like cases by priority and
            # the words of its description as filed (2026-12-22)
            "moodle": {"metric": "work",
                       "bad": [("failed", 1)],
                       "like": ("priority", "description words", (24, 96)),
                       "band": YEAR},
            # LLM production (2026-12-23): a leaderboard model in the bottom quarter of the six benchmarks' average
            # over every model scored (see low_scores); MLPerf's runs, every one reaching its target, none; like cases
            # by architecture and size in billions. Before (2026-12-22), MLPerf alone: no outcome, like cases the
            # accelerator and the accelerators' count
            "llm-training": {"metric": "minutes", "of": lambda M, p: low_scores(M).get(p),
                             "like": ("model.architecture", "model.parameters", (3, 14)), "band": YEAR},
            # the speedrun (2026-12-23): an attempt not accepted at Review; like cases by the change and the steps
            # trained for (its quartiles)
            "modded-nanogpt": {"metric": "minutes", "bad": [("accepted@review", "no")],
                               "like": ("model.change", "model.steps", (1500, 3200)), "band": YEAR},
            # the machine shop (2026-12-30): an order with any part rejected (122 of 225), like cases by part and
            # quantity (its quartiles); three months, so no band
            "levy": {"metric": "hours", "bad": [("rejected", lambda v: v > 0)],
                     "like": ("part.type", "quantity", (15, 110))}}
# those with no outcome recorded too, read by band and residuals alone (2026-12-17): Washington's public buildings, which
# record nothing of the work's quality (2026-12-18)
# Its like cases (2026-12-22, after a review: the shuffle within like cases needs them): the contract type, the
# project's kind, and the contract amount in hard_cases' bands
MEASURED = {**OUTCOMES, "washington": {"metric": "days", "bad": [], "band": YEAR,
                                       "like": ("contract type", "contract amount", (100_000, 1_000_000))},
            # added 2026-12-30, sources with agents across many projects never read by the agent tests. The loans: no
            # outcome imported, the staff's own work; no kind recorded (""), like cases by the amount's quartiles. Six
            # months, so no band.
            "bpic2012": {"metric": "work", "bad": [], "like": ("", "amount", (5_500, 20_000))},
            # LaDe's couriers: no outcome, late pickups too rare to read (60 of 31,391); like cases by area type and
            # the window's quartiles
            "lade": {"metric": "minutes", "bad": [], "like": ("area type", "window minutes", (166, 265))}}
# the steps of the office's paperwork, no agent's work, so left out wherever agents are read: an agency's own (bid,
# close), the prime's wait for the first trade (start), and one whose agent is named by the time read (affidavits,
# whichever firm filed last) (2026-12-18)
PAPERWORK = {"washington": ("bid", "start", "affidavits", "close"),
             # MLPerf: its agents read at Train alone, as predicted (Initialise outside the score; Evaluate, since the
             # master's remake, 2026-12-22, the run's own overhead); the hub's (2026-12-23) at Upload alone, the
             # leaderboard's evaluation one scorer's for every model, the method's days the base's take-up
             "llm-training": ("initialise", "evaluate", "leaderboard", "continuing", "fine-tuning", "merging")}
SCORES = ["IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO"]      # the leaderboard's, LLM production
_low = {}


def low_scores(M):
    """{project: 1 where its six benchmarks' average is in the bottom quarter of the models of its year, else 0}, the
       models with all six recorded (LLM production, 2026-12-23). Within the year, as later models score higher (over
       every model, 55% of 2023's fell in the bottom quarter, 22% of 2025's): the outcome a model's quality for its
       time, not its age."""
    if id(M) not in _low:
        got = {}
        for r in M["trace"]:
            if r.metric in SCORES and isinstance(r.value, (int, float)):
                got.setdefault(r.project, {})[r.metric] = r.value
        mean = {p: sum(v.values()) / len(SCORES) for p, v in got.items() if len(v) == len(SCORES)}
        years = {}
        for p, v in mean.items():
            years.setdefault(band(M, "llm-training", p), []).append(v)
        cut = {y: sorted(v)[len(v) // 4] for y, v in years.items()}
        _low.clear()
        _low[id(M)] = {p: int(v < cut[band(M, "llm-training", p)]) for p, v in mean.items()}
    return _low[id(M)]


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
FROM_SOURCE = {("taipei", "district"): "testing.sources.taipei.district"}


def within(M, dataset, res, by):
    """The residuals taken within a group (2026-12-18): each less the median of its step's in the project's group, so
       an agent working mostly in one era or borough is not read as quick or slow for it. by: "band" (the dataset's
       band), a descriptor, "node.name", or a function of the project (one read from the source); or several of the
       first three joined by "+", their cells together (2026-12-30, MLPerf's round, benchmark and framework)."""
    import importlib
    import statistics as st
    if (dataset, by) in FROM_SOURCE:
        module, name = FROM_SOURCE[(dataset, by)].rsplit(".", 1)
        by = getattr(importlib.import_module(module), name)()
    one = lambda key: (lambda p: band(M, dataset, p)) if key == "band" else (lambda p: described(M, p, key))
    if callable(by):
        group = by
    else:
        parts = [one(key) for key in by.split("+")]
        group = lambda p: tuple(f(p) for f in parts)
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
    if "of" in MEASURED[dataset]:                        # read from the selection (2026-12-22), or computed; None
        of = MEASURED[dataset]["of"]                     # where not recorded (2026-12-23)
        return {p: v for p in M["selections"] if (v := of(M, p)) is not None}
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
    kind, number, cuts = MEASURED[dataset]["like"]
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


def residuals(M, dataset, label=None, field="agents", keep=None, metric=None, every=False, grouped=True):
    """With field None, every project step, its agent None; else those of work, PAPERWORK left out, unless every
       (2026-12-23, for MLPerf's Initialise and Evaluate read by their agents). keep, given the units, returns those
       to forecast, as a sample does (testing.agents.pilot). metric, one other than the dataset's (MEASURED; 2026-12-18).
       A step forecast at zero (one timed at zero days) is left out.

       Where ids are "<group>--<n>" (MLPerf: a submission's runs, replicates differing by seed), each group's step by
       one agent is one row, its residual the median of its runs', under the group's first project id, so effects,
       counts and shuffles go by submission, not run (2026-12-30, after a review: by run, the release's effect read
       p 0.01, by submission 0.10); grouped=False keeps the runs. No other dataset's ids have groups."""
    import statistics as st
    metric = metric or MEASURED[dataset]["metric"]
    paper = () if every else PAPERWORK.get(dataset, ())
    recs = [u for u in units(M, metric, field=field) if not field or u[1] not in paper]
    if keep:
        recs = keep(recs)
    exp = expected(M, metric, [(p, s) for p, s, *_ in recs], label or f"{dataset} expected")
    rows = [(p, s, who, math.log(v / exp[(p, s)])) for p, s, who, _, v in recs
            if exp.get((p, s), 0) > 0]
    if not grouped or all(group(p) == p for p, *_ in rows):
        return rows
    joined = {}
    for p, s, who, e in sorted(rows, key=lambda x: x[0]):
        joined.setdefault((group(p), s, who), (p, []))[1].append(e)
    return [(p, s, who, st.median(es)) for (_, s, who), (p, es) in joined.items()]


def at_step(M, step):
    """{project: the one agent of its step}, where it has one."""
    found = {}
    for r in M["trace"]:
        if r.step == step and r.agents:
            found.setdefault(r.project, set()).update(r.agents)
    return {p: next(iter(a)) for p, a in found.items() if len(a) == 1}


def half(p):
    return hashed(p) == 0


def salted(k):
    """The k-th random half of the projects, 0 the usual one (2026-12-22, after a review: one fixed half may be
       lucky). By blake2b, not crc32: crc32 is linear, so a salt only flipped the half of every id of one length, and
       where ids share a length every salted half was the usual one or its mirror."""
    import hashlib
    return half if k == 0 else (lambda p: hashlib.blake2b(f"{k} {group(p)}".encode(), digest_size=8).digest()[0] % 2 == 0)


OWN = 0.9


def own_out(res, keep=lambda p: True):
    """The records keep allows, each agent's at a step moved by the pull its own records put on the step's forecast
       (2026-12-22, after a review: where an agent does much of a step's work, its own records set the forecast and
       pull its residuals toward nothing): with share w of the step's records and median residual m there, by
       w m / (1 - w), as if the forecast were the step's level from the others alone; an agent with OWN or more of a
       step's records left out there, as nothing else forecasts it. Read within what keep allows, so one half's
       records do not move the other's."""
    pull = own_pulls(res, keep)
    return [(p, s, who, e + pull[s, who]) for p, s, who, e in res if keep(p) and pull[s, who] is not None]


def own_pulls(res, keep=lambda p: True):
    """{(step, agent): the pull own_out takes out, None where the agent is left out}, of the records keep allows."""
    import statistics as st
    at = {}
    for p, s, who, e in res:
        if keep(p):
            at.setdefault(s, {}).setdefault(who, []).append(e)
    pull = {}
    for s, by in at.items():
        n = sum(map(len, by.values()))
        for who, v in by.items():
            w = len(v) / n
            pull[s, who] = None if w >= OWN else w * st.median(v) / (1 - w)
    return pull


def own_halves(res, split=half):
    """own_out read in each half of split apart, both halves returned."""
    return own_out(res, split) + own_out(res, lambda p: not split(p))


def options(how):
    """(own, splits) from a test's command-line words "own" and "splits=<n>"."""
    return "own" in how, next((int(h.split("=", 1)[1]) for h in how if h.startswith("splits=")), 1)


def variant(own, splits):
    """The words naming those options in a test's section key."""
    return " ".join(x for x in ("own" if own else "", f"splits {splits}" if splits > 1 else "") if x)


def spread_of(xs):
    """The median and range of readings, those None left out: (median, low, high), or None where there are none."""
    import statistics as st
    xs = [x for x in xs if x is not None]
    return (st.median(xs), min(xs), max(xs)) if xs else None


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


def ratings(M, dataset, res, keep, least=MIN, metric=None, r=0.5, label=None, past=None):
    """{(step, agent): log V(a)}: each agent's rating at each step where it has least or more of res's project steps
       among the projects keep allows, by the model from those projects' records alone, or from past, a trace,
       where given (the records before a date, say), as the offer ranks a job's eligible agents
       (business.rank_agents): V(a) its forecast in its own context, read at r, as a share of everyone's, at the
       step's latest project in that past, below zero the quicker. Rating and ranking are the model's; a test reads
       what came of them."""
    from business import rank_agents
    from simulation.progress import Progress
    metric = metric or MEASURED[dataset]["metric"]
    count = {}
    for p, s, who, _ in res:
        if keep(p):
            count[s, who] = count.get((s, who), 0) + 1
    by = {}
    for (s, who), n in count.items():
        if n >= least:
            by.setdefault(s, []).append(who)
    past = [rec for rec in M["trace"] if keep(rec.project)] if past is None else past
    latest = {}
    for rec in past:
        if rec.step in by and rec.metric == metric:
            key = (str(rec.time or ""), rec.project)
            latest[rec.step] = max(latest.get(rec.step, key), key)
    memo, out = {}, {}
    bar = Progress(label or f"{dataset} ratings", len(by))
    for s in sorted(by):
        bar.step()
        if s in latest:
            for a, v in rank_agents(M, latest[s][1], s, sorted(by[s]), r, {metric: 1.0}, past, memo):
                if v > 0:
                    out[s, a] = math.log(v)
    return out


def over_steps(rated):
    """{agent: its ratings' mean over the steps it is rated at}, from ratings' {(step, agent): log V(a)}: for a test
       that ranks agents across steps, where the model ranks them at each step."""
    by = {}
    for (_, a), v in rated.items():
        by.setdefault(a, []).append(v)
    return {a: sum(v) / len(v) for a, v in by.items()}


def clustered(steps, groups, values, rng, periods=None):
    """values dealt afresh at each step keeping their clustering (2026-12-22, after a review: dealt one by one, the
       records of an agent or client no longer move together, so a planted test's intervals face less clustering
       than the real records): each value taken as its group's mean at the step plus what is left, the groups' means
       dealt among the step's groups and what is left among its records. With periods, the group's spells kept too
       (a later review: an agent's quick and slow spells are clustering as well): each value as its group's mean, its
       group's departure in the period from that, and what is left, the departures shuffled among the group's own
       periods at the step, so its spells stay its own but no longer fall when they did. Returns the new values in
       order; rng a random.Random."""
    periods = periods or [None] * len(values)
    cells = {}
    for k, (s, g, t) in enumerate(zip(steps, groups, periods)):
        cells.setdefault(s, {}).setdefault(g, {}).setdefault(t, []).append(k)
    mean = lambda ks: sum(values[k] for k in ks) / len(ks)
    got = [0.0] * len(values)
    for by in cells.values():
        means = {g: mean([k for ks in spells.values() for k in ks]) for g, spells in by.items()}
        spell = {(g, t): mean(ks) - means[g] for g, spells in by.items() for t, ks in spells.items()}
        left = [values[k] - means[g] - spell[g, t] for g, spells in by.items() for t, ks in spells.items() for k in ks]
        rng.shuffle(left)
        moved = list(means.values())
        rng.shuffle(moved)
        rest = iter(left)
        for g, m in zip(by, moved):
            ts = list(by[g])
            swapped = [spell[g, t] for t in ts]
            rng.shuffle(swapped)
            for t, d in zip(ts, swapped):
                for k in by[g][t]:
                    got[k] = m + d + next(rest)
    return got


def load(dataset):
    return business.load_model(dataset)


def blind(M, less):
    """M with the descriptors less names ("node.name", comma separated) read by no metric (2026-12-30, after a review:
       the forecast reading MLPerf's accelerator takes the chip's effect out before an agent-and-tool test sees it). A
       copy, so the saved forecasts are not read or kept for it (agent_view Cache)."""
    if not less:
        return M
    drop = {tuple(d.replace(*sp).split(".", 1)) for d in less.split(",") for sp in (("", ""), ("_", " "))}   # "_" a space
    return {**M, "uses": {m: {u for u in us if u not in drop} for m, us in M["uses"].items()}}
