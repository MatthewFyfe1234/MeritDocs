"""Preparing a dataset's records for testing the model: which projects are tested, and, for each, which
   records stand for the past it is forecast from, in folds.

   Set in dataset.json as "preparation" (each part optional):
     years   [first, last]: only projects filed in these years, a project's filing being its first record;
             a sample of closed projects lacks the longest of those filed late, so late years are left out
     folds   {"kind": "time", "months": n} (or "days": n): blocks of n months (or days) by filing, each block tested on the records
             whose steps had ended before it began (a record's value is known only then; when it ended is read
             as the importer dates its records, dataset.json's "records"), from any project, those still open
             included up to then; a project closed once its last step had ended; the first block is history
             only. "from": "YYYY-MM", the blocks of months counted from that month rather than the first
             filing's (2026-12-22, MLPerf: calendar halves, so each block is one round). {"kind": "others"} (the default): each project tested on every other
             project's records, for data not ordered in time (MIMIC's dates are shifted per patient). Its
             own records stay in the past given, as a forecast never draws on them, so that a metric
             depending on another is read at the value the project recorded. {"kind": "order", "descriptor":
             "node.name"} (2026-12-23, DataDecide's sizes): blocks by the descriptor's value, each tested on the
             records of the projects below it alone, the smallest history only, so a size is held out whole.
     sample  n: with folds of others, only n projects tested, evenly spaced through them by id, each still
             forecast from every other project's records; for a dataset too large to test every project.
     history {"descriptor": "node.name", "months": n}: with folds in time, the projects filed in the first n
             months of their group (the descriptor's value: the blueprint projects) history only, never tested,
             each group's own first block (see history)."""

import json
from bisect import bisect_left
from collections.abc import Set
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import business


@dataclass
class Fold:
    """Projects tested together on one past."""
    name: str                                    # the block, such as "2016 H1", or the project held out
    tested: list                                 # the projects tested, by id
    past: list                                   # the records they are forecast from
    closed: set                                  # the projects whole by then, each with every record in past


class AllBut(Set):
    """Every project but one, as a set (2026-11-28): the leave-one-out folds' closed projects, the one set of all of
       them shared, so a fold holds no copy of its own (thousands of folds of tens of thousands of projects each).
       Read only; set operations give an ordinary set. It runs through the projects in sorted order (order, the
       folds' one sorted tuple, where given), so sorting it, as the tests do, is a single pass."""

    def __init__(self, every, but, order=None):
        self.every, self.but, self.order = every, but, order

    def __contains__(self, p):
        return p != self.but and p in self.every

    def __iter__(self):
        return (p for p in (self.order if self.order is not None else sorted(self.every)) if p != self.but)

    def __len__(self):
        return len(self.every) - (self.but in self.every)

    @classmethod
    def _from_iterable(cls, it):
        return set(it)


def settings(dataset_id):
    return business.dataset_info(dataset_id).get("preparation", {})


_timed = {}                                      # each trace's step times, by the trace they came from


def step_times(M):
    """{(project, step): (start, end)} as datetimes, read as the importer dates its records (M["records"], see
       importers.common.records_as): a record dated at its step's start ends its elapsed metric's value later, one
       dated at the end began that much before; a step's span from its earliest start to its latest end. Where the
       elapsed metric is not calendar time (working hours), or not recorded at the step, a record's date is both."""
    if id(M["trace"]) in _timed and _timed[id(M["trace"])][0] is M["trace"]:
        return _timed[id(M["trace"])][1]
    info = M.get("records") or {}
    dated, elapsed, per = info.get("dated", "start"), info.get("elapsed"), info.get("hours per unit")
    out = {}
    for r in M["trace"]:
        if not r.time:
            continue
        t = datetime.fromisoformat(str(r.time)[:19])
        s = e = t
        if per and r.metric == elapsed and isinstance(r.value, (int, float)):
            span = timedelta(hours=r.value * per)
            s, e = (t, t + span) if dated == "start" else (t - span, t)
        k = (r.project, r.step)
        a, b = out.get(k, (s, e))
        out[k] = (min(a, s), max(b, e))
    _timed[id(M["trace"])] = (M["trace"], out)
    return out


def filed(M):
    """Each project's filing date, when its first step began."""
    first = {}
    for (p, _), (s, _) in step_times(M).items():
        if p not in first or s.date() < first[p]:
            first[p] = s.date()
    return first


def ended(M, r):
    """The date record r's step ended, None where the record is undated: a record is known, with its value, only
       then."""
    times = step_times(M).get((r.project, r.step))
    return times[1].date() if times else None


def began(M, project, step):
    """When the step began, as a time string like a record's (its date and, where recorded, its hour), None where
       undated: a context of the step is read then, when it became ready, whatever the importer dates its records
       by (a record dated at its step's end read at its start)."""
    times = step_times(M).get((project, step))
    return times[0].isoformat(sep=" ") if times else None


def projects(M, given):
    """The projects tested, by id: those filed in the years set, all where none are."""
    years = given.get("years")
    if not years:
        return sorted(M["selections"])
    first = filed(M)
    return sorted(i for i, d in first.items() if years[0] <= d.year <= years[1])


def fold_of(M, given, i):
    """The fold project i is tested in, as given. Where it is in none (filed outside the years, or in the
       first block, history only), a fold of its own: in time, on the records dated before it was filed;
       otherwise on every other project's."""
    if given.get("folds", {}).get("kind", "others") == "time":
        found = next((f for f in folds(M, given) if i in f.tested), None)
        if found:
            return found
        start = filed(M)[i]
        before = [r for r in M["trace"] if r.project != i and (ended(M, r) or start) < start]   # ended by then
        return Fold(i, [i], before, set())
    if given.get("folds", {}).get("kind") == "order":
        found = next((f for f in folds(M, given) if i in f.tested), None)
        if found:
            return found
        rank = ranked(M, given)
        below = {p for p, v in rank.items() if v < rank.get(i, float("-inf"))}
        return Fold(i, [i], [r for r in M["trace"] if r.project in below], below)
    return Fold(i, [i], M["trace"], AllBut(frozenset(M["selections"]), i))


def ranked(M, given):
    """Each project's value of the descriptor the folds of "order" go by ("node.name"), those binding it."""
    node, name = given["folds"]["descriptor"].split(".", 1)
    return {i: x.values[name] for i, s in M["selections"].items() for x in s.instances.values()
            if x.node == node and name in x.values}


def history(M, given, first, kept):
    """The projects filed in their group's first months, history only (given "history": {"descriptor": "node.name",
       "months": n}): a dataset of several groups starting at different times (the blueprint projects) gives each
       its own first block, as the dataset's first block is for all. In the past like any other, never tested."""
    h = given.get("history")
    if not h:
        return set()
    node, name = h["descriptor"].split(".", 1)
    group = {i: next((x.values.get(name) for x in M["selections"][i].instances.values() if x.node == node), None)
             for i in kept}
    start = {}
    for i in kept:
        start[group[i]] = min(start.get(group[i], first[i]), first[i])
    months = h.get("months", 1)
    until = lambda d: date(d.year + (d.month - 1 + months) // 12, (d.month - 1 + months) % 12 + 1, 1)
    return {i for i in kept if first[i] < until(start[group[i]])}


_cut = {}                                        # folds already cut, by the trace and preparation they came from


def folds(M, given):
    """The folds, as given (see the module): each its projects tested and the records they draw on.
       Kept while the model's trace is the same object (see business.load_model)."""
    key = (id(M["trace"]), json.dumps(given, sort_keys=True))
    if key in _cut and _cut[key][0] is M["trace"]:
        return _cut[key][1]
    out = _folds(M, given)
    _cut[key] = (M["trace"], out)
    return out


def _folds(M, given):
    kept = projects(M, given)
    kind = given.get("folds", {}).get("kind", "others")
    if kind == "others":
        n = given.get("sample")
        tested = kept if not n or len(kept) <= n else [kept[k * len(kept) // n] for k in range(n)]
        every, order = frozenset(kept), tuple(sorted(kept))
        return [Fold(i, [i], M["trace"], AllBut(every, i, order)) for i in tested]
    if kind == "order":                                  # each value tested on the records of the values below it
        rank = {i: v for i, v in ranked(M, given).items() if i in set(kept)}
        values = sorted(set(rank.values()))
        out = []
        for v in values[1:]:
            below = {i for i, w in rank.items() if w < v}
            out.append(Fold(f"{v:g}", sorted(i for i, w in rank.items() if w == v),
                            [r for r in M["trace"] if r.project in below], below))
        return out
    if kind != "time":
        raise ValueError(f"preparation: unknown kind of folds {kind!r}")
    months, span = given["folds"].get("months", 6), given["folds"].get("days")
    first = filed(M)
    start = min(first[i] for i in kept)
    if given["folds"].get("from") and not span:          # months counted from a set month, at or before the first
        start = min(start, date(*map(int, given["folds"]["from"].split("-")), 1))
    if span:                                             # blocks of days, from the first filing
        begin = lambda k: start + timedelta(days=k * span)
    else:
        begin = lambda k: date(start.year + (start.month - 1 + k * months) // 12, (start.month - 1 + k * months) % 12 + 1, 1)
    kept_set = set(kept)
    # the records of the projects tested, in the order their steps ended, so each past is a prefix: a record is
    # known, with its value, only once its step has ended, not when it began (step_times)
    dated = sorted(((ended(M, r), n, r) for n, r in enumerate(M["trace"])
                    if r.project in kept_set and ended(M, r)), key=lambda t: (t[0], t[1]))
    days = [d for d, _, _ in dated]
    last = {}                                            # when each project was whole, its last step ended
    for d, _, r in dated:
        last[r.project] = max(last.get(r.project, d), d)
    young = history(M, given, first, kept)
    out, k = [], 1
    while begin(k) <= max(first[i] for i in kept):
        a, b = begin(k), begin(k + 1)
        tested = [i for i in kept if a <= first[i] < b and i not in young]
        past = [r for _, _, r in dated[:bisect_left(days, a)]]
        closed = {i for i in kept if last[i] < a}
        name = a.isoformat() if span else f"{a.year} {'H' if months == 6 else 'M'}{(a.month - 1) // months + 1}"
        out.append(Fold(name, tested, past, closed))
        k += 1
    return out
