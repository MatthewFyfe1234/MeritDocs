"""Agents' work as the model forecasts it, for the tests of criteria, allocation and an agent's risk (2026-12-07).
The dates are cut in half by the records' times (random halves of the projects where the dates are shifted by
project); what is known at the cut is the first half's records whose steps had ended by then. Each second-half step,
or job, done by one agent alone is forecast through the model from that past:

   everyone    the step's forecast with every agent's records (business distribution, the empty context)
   agent       the forecast in a named agent's context, its own records mixed with everyone's at its share
               h / (h + k) (business.implementation.contexts.agent_samples), for the agent who did it or any other

and an agent's exposure at the cut is the model's count of its executions of the step (business.analysis.exposure
.exposure_table). The tests set their criteria and rankings on these, so the business rationale (the fit, the descriptors,
the context and its weighting, exposure) is the model's, and only the criterion, an implementation's choice, is
theirs.

For the descriptive tests over the whole record (2026-12-07): units, every project step done by one agent, and the
model's forecast of each, leave-one-out (readings, expected, expected_totals), the expected value they measure an
agent, a week or a context against, so what they find is beyond what the model already forecasts."""

import hashlib
import json
import math
import os
import random
import sys
import time

import business
import preparation
from simulation import hashed
from business import DATA
from business.analysis.accumulation import total
from business.analysis.exposure import exposure_table
from business.analysis.forecasting import percentile, recorded_value
from business.implementation.contexts import CONTEXT_K
from simulation.progress import Progress

SHIFTED = {"mimic-iv-hospital"}                          # dates shifted by patient: random halves of the projects


class View:
    """A dataset cut in half: the model, the metric, the past at the cut and each second-half piece of work done by one
       agent alone, (project, steps, agent, value)."""

    def __init__(self, dataset, metric, job=False, cap=None, bounded=False):
        """With bounded (2026-12-08), the steps running at the cut join the past at least as long as they had run
           (simulation.running_bound); only the elapsed metric is bounded so, and only where the dates are cut."""
        self.M = M = business.load_model(dataset)
        self.metric, self.memo = metric, {}
        G, S = M["G"], M["selections"]
        times = preparation.step_times(M)
        # only the projects in the dataset's years, as the evaluation keeps (2026-12-16; before, every year: the
        # courts' 14,958 cases where the evaluation keeps 9,391), the late years' sample lacking their longest
        kept = set(preparation.projects(M, preparation.settings(dataset)))
        start = {}
        for (p, _), (a, _) in times.items():
            if p in kept:
                start[p] = min(start.get(p, a), a)
        if dataset in SHIFTED:
            self.first = lambda p: p in kept and hashed(p) == 0
            ended = lambda r: self.first(r.project)
        else:
            cut = sorted(start.values())[len(start) // 2]
            self.first = lambda p: p in start and start[p] < cut
            ended = lambda r: (r.project, r.step) in times and times[(r.project, r.step)][1] < cut
        self.past = [r for r in M["trace"] if self.first(r.project) and ended(r)]
        if bounded and dataset not in SHIFTED:
            from simulation.running_bound import Running
            later = {p for p in start if not self.first(p)}
            added = Running(M).added(self.past, cut, later, random.Random(0))
            print(f"{dataset} {metric}: {len(added)} steps running at the cut added at least as long as they had run",
                  file=sys.stderr, flush=True)
            self.past = self.past + added
        units = {}                                       # (project, step or job): [records]
        for r in M["trace"]:
            if r.metric == metric and isinstance(r.value, (int, float)) and r.project in S:
                units.setdefault((r.project, G.steps[r.step].job if job else r.step), []).append(r)
        self.work = []                                   # second half: (project, steps, agent, value)
        for (i, _), rs in sorted(units.items()):
            agents = {a for r in rs for a in (r.agents or ())}
            if i not in kept or self.first(i) or len(agents) != 1 or any(not r.agents for r in rs):
                continue
            value = sum(recorded_value(rs, s, i, metric) for s in {r.step for r in rs})   # y_m(s, i), the model's
            if value > 0:
                self.work.append((i, tuple(sorted({r.step for r in rs})), next(iter(agents)), value))
        if cap and len(self.work) > cap:
            self.work = [self.work[k * len(self.work) // cap] for k in range(cap)]

    def forecast(self, i, steps, agent=None, k=CONTEXT_K):
        """The forecast of the steps' total in project i from the past at the cut, sample by sample: everyone's, or
           in the named agent's context, weighted at h / (h + k) (k 0, the agent's records alone wherever it has
           any), each step's as the offer forecasts it (business.step_forecast); None where any step has none."""
        found = []
        for s in steps:
            f = business.step_forecast(self.M, i, s, self.metric, self.past, agent=agent, memo=self.memo, k=k)
            if f is None:
                return None
            found.append(f)
        return total(dict(enumerate(found)), range(len(found)))

    def ranked(self, s, agents, priorities=None, r=0.5):
        """The agents in order of preference at step s from the past at the cut, [(agent, V(a))], as the offer ranks
           a job's eligible agents (business.rank_agents), at the step's latest project in the past (its records
           left out, as every forecast leaves its own project's): one project for all, so they are ranked alike."""
        at = [rec for rec in self.past if rec.step == s and rec.metric == self.metric]
        if not at:
            return []
        i = max(at, key=lambda rec: (str(rec.time or ""), rec.project)).project
        return business.rank_agents(self.M, i, s, sorted(agents), r, priorities or {self.metric: 1.0}, self.past,
                                    self.memo)

    def exposure(self, agent, steps):
        """The agent's executions of the steps at the cut, the model's count (business.analysis.exposure, its
           table of every agent's exposure at the cut, read once), the least over the steps."""
        if not hasattr(self, "table"):
            M = self.M
            self.table = exposure_table(M["agents"], M["G"].steps, self.past, {}, {}, M["selections"], M["mu"])
        return min(self.table.get(agent, {}).get(s, {}).get("executions", 0) for s in steps)

    def agents(self, steps):
        """The agents with any execution of every one of the steps at the cut."""
        if not hasattr(self, "table"):
            self.exposure(None, steps)
        return {a for a, at in self.table.items() if all(at.get(s, {}).get("executions") for s in steps)}


def rated_in(M, i, steps, metric, name, test, memo, trace=None, agent=None):
    """The model's rating of work in a context at project i's steps, log of its forecast as a share of everyone's,
       the mean over the steps (None where any has no forecast): test(record) the context, such as an agent's work
       for other clients before a date, weighted against everyone's at h / (h + k) as the offer weighs a further
       context (business.step_forecast's further); with agent, both in that agent's context first, so the rating is
       the context's beyond the agent's own. name, unique to the context while it is used: its working is taken
       out of memo after, so a test rating many keeps no more than one's."""
    found = []
    for s in steps:
        every = business.step_forecast(M, i, s, metric, trace, agent=agent, memo=memo)
        mine = business.step_forecast(M, i, s, metric, trace, agent=agent, memo=memo, further=[(name, test)])
        if every is None or mine is None:
            found = None
        elif found is not None:
            a, b = percentile(mine, 0.5), percentile(every, 0.5)
            found = found + [math.log(a / b)] if a > 0 and b > 0 else None
        forget(memo, s, name)
    return sum(found) / len(found) if found else None


def worked_on(trace):
    """The projects each agent's records name, {agent: frozenset(project)}: the most a context testing for an agent
       can match, given it as the context's projects so rated_in reads those alone (business.implementation.contexts
       records_in)."""
    found = {}
    for r in trace:
        for a in r.agents or ():
            found.setdefault(a, set()).add(r.project)
    return {a: frozenset(ps) for a, ps in found.items()}


def forget(memo, s, name):
    """A further context's working at step s taken out of memo (business.step_forecast's further), once used."""
    f = memo.pop(("context", ("further", s, name), None), None)
    if f is not None:
        for k in [k for k in memo if isinstance(k, tuple) and any(x is f for x in k)]:
            del memo[k]


def units(M, metric, steps=None, field="agents"):
    """Every project step done by one agent alone (or with one tool, field "tools"; every project step, its agent
       None, with field None), over the whole record, [(project, step, agent, time, value)]: y_m(s, i), the step's
       records combined, the unit the model forecasts; time its first record's (str, '' where none); value above
       zero."""
    found = {}
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.project in M["selections"] \
                and (steps is None or r.step in steps):
            found.setdefault((r.project, r.step), []).append(r)
    out = []
    for (i, s), rs in sorted(found.items()):
        agents = {a for r in rs for a in (getattr(r, field) or ())} if field else {None}
        if len(agents) != 1 or (field and any(not getattr(r, field) for r in rs)):
            continue
        value = recorded_value(rs, s, i, metric)
        if value > 0:
            out.append((i, s, next(iter(agents)), min((str(r.time) for r in rs if r.time), default=""), value))
    return out


KEPT = (0.2, 0.5, 0.8)                                   # the levels the cache keeps


def _fingerprint(dataset):
    """The dataset's build and the shared forecasting code (simulation.reproduce's), so a cache made before either
       changed is not read."""
    from simulation import reproduce
    h = hashlib.sha256(reproduce.fingerprint(business.dataset_dir(dataset)).encode())
    for f in reproduce.code_files():
        h.update(f.read_bytes())
    return h.hexdigest()


def _until(act):
    """act(), tried again for up to a minute while another test has the file open."""
    for _ in range(600):
        try:
            return act()
        except PermissionError:
            time.sleep(0.1)
    return act()


class Cache:
    """The model's forecasts already worked out for a dataset, in data/<dataset>/cache/<name>.json (2026-12-07): the
       same forecast whichever test asks, so the next test reads it while the dataset's build and the forecasting
       code stand. Off (nothing read or kept) for a model M copied with another trace. New values are merged in
       under a lock every SAVE seconds and at the end, so tests side by side keep each other's, and share the work
       between them (see fill)."""

    SAVE = 60

    def __init__(self, M, name):
        dataset = M.get("id")
        self.on = dataset is not None and M is business.load_model(dataset)
        self.known, self.new, self.saved = {}, {}, time.time()
        if self.on:
            self.fp, self.path = _fingerprint(dataset), business.dataset_dir(dataset) / "cache" / f"{name}.json"
            self.known = self._read()

    def _read(self):
        if not self.path.is_file():
            return {}
        kept = json.loads(_until(lambda: self.path.read_text(encoding="utf-8")))
        return kept["values"] if kept.get("fingerprint") == self.fp else {}

    def get(self, k):
        return self.known.get(k, self.new.get(k, ...))

    def put(self, k, v):
        if self.on:
            self.new[k] = v
            if time.time() - self.saved >= self.SAVE:
                self.save()

    def fill(self, keys, work, label):
        """The values of keys not yet known worked out, work(k) each, in an order of this process's own, so that
           tests side by side each do a part and read the rest from one another. Nothing where the cache is off."""
        if not self.on:
            return
        left = [k for k in keys if self.get(k) is ...]
        if not left:                                     # (2026-12-30: "0 of 0 projects" was read as nothing run)
            print(f"{label}: all {len(keys)} read from the saved forecasts", file=sys.stderr, flush=True)
            return
        random.Random(os.getpid()).shuffle(left)
        bar = Progress(label, len(left))
        for k in left:
            if self.get(k) is ...:
                self.put(k, work(k))
            bar.step()
        self.save()

    def save(self):
        if not (self.on and self.new):
            return
        self.saved = time.time()
        self.path.parent.mkdir(exist_ok=True)
        lock = self.path.with_name(self.path.name + ".lock")
        for _ in range(6000):                            # up to ten minutes
            try:
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                break
            except FileExistsError:
                time.sleep(0.1)
        try:
            values = self._read()
            values.update(self.new)
            # written beside and put in its place whole, so no test reads it half written
            beside = self.path.with_name(self.path.name + ".new")
            beside.write_text(json.dumps({"fingerprint": self.fp, "values": values}), encoding="utf-8")
            _until(lambda: os.replace(beside, self.path))
            self.known, self.new = values, {}
        finally:
            os.remove(lock)


def readings(M, metric, keys, rs, label=None, samples=201, zero=False):
    """The model's forecast at each (project, step) of keys read at each r of rs, leave-one-out: every other
       project's records, everyone's (the empty context), the descriptors the dataset says the metric uses (business
       distribution), {key: (value at each r)}, a key without a forecast, or with a median of zero, left out (with
       zero, one with a median of zero kept, for readings that need no ratio). Each kept read at KEPT (see Cache)."""
    if not set(rs) <= set(KEPT):
        raise ValueError(f"readings at {rs}: only {KEPT} are kept")
    cache = Cache(M, f"expected-{metric}-{samples}")
    memo, out = {}, {}

    def work(k):
        i, s = k.rsplit("|", 1)
        f = business.step_forecast(M, i, s, metric, memo=memo, samples=samples)
        return [percentile(f, r) for r in KEPT] if f else None

    keys = list(keys)
    cache.fill([f"{i}|{s}" for i, s in keys], work, label or f"expected {metric}")
    bar = None if cache.on else Progress(label or f"expected {metric}", len(keys))
    for i, s in keys:
        k = f"{i}|{s}"
        v = cache.get(k)
        if v is ...:                                     # the cache off
            v = work(k)
        if bar:
            bar.step()
        if v and (zero or v[KEPT.index(0.5)] > 0):
            out[(i, s)] = tuple(v[KEPT.index(r)] for r in rs)
    return out


def expected_totals(M, metric, projects, steps, label=None, trace=None, samples=201):
    """The model's forecast of the steps' total in each of projects, its median, {project: median}: each step's
       samples leave-one-out (business distribution, as readings), summed sample by sample (business total); from
       trace where given, such as the records of the first half of the dates, else every record. A project without a
       forecast at every step left out. Kept (see Cache) where it is from every record."""
    cache = Cache(M if trace is None else {}, f"totals-{metric}-{samples}")
    trace, memo, out = trace if trace is not None else M["trace"], {}, {}
    over, projects = "+".join(steps), list(projects)

    def work(k):
        i = k.rsplit("|", 1)[0]
        found = [business.step_forecast(M, i, s, metric, trace, memo=memo, samples=samples) for s in steps]
        return percentile(total(dict(enumerate(found)), range(len(found))), 0.5) if all(found) else None

    cache.fill([f"{i}|{over}" for i in projects], work, label or f"expected {metric}")
    bar = None if cache.on else Progress(label or f"expected {metric}", len(projects))
    for i in projects:
        m = cache.get(f"{i}|{over}")
        if m is ...:                                     # the cache off
            m = work(f"{i}|{over}")
        if bar:
            bar.step()
        if m and m > 0:
            out[i] = m
    return out


def expected(M, metric, keys, label=None, samples=201):
    """The model's forecast at each (project, step) of keys, its median, leave-one-out (see readings), {key: median}.
       The expected value the descriptive tests measure an agent, a week or a context against, so what they find is
       beyond what the model already forecasts (2026-12-07; before, the step's median or the median of like
       cases)."""
    return {k: v[0] for k, v in readings(M, metric, keys, (0.5,), label, samples).items()}


def read(f, r):
    """A forecast read at r, None where there is none."""
    return None if f is None else percentile(f, r)


def progress(label, n):
    return Progress(label, n)
