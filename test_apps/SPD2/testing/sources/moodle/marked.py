"""Moodle issues marked in their history by something the model does not read (2026-12-30, data/moodle/testing-ideas.md),
each against the model's forecast of its steps: whether the mark goes with an issue running over its forecast.

   fix-version   Contract: Contracts re-issued with a new date. The fix version is the release the change is promised
                 to; a version taken off an issue (a Fix Version change with a value replaced, in the change log) is
                 the promise re-set. Issues never given one, given one never taken off, taken off only before the
                 issue's first stage began (re-planned), and taken off while its stages ran (re-issued during the
                 work)
   restated      Products and descriptors: The specification re-stated. The Issue table's flags of a title,
                 description or story points changed after estimation: any of them, against none, on the issues
                 estimated (with story points), the only ones the flags can mark

Each issue's steps (its stages kept by the importer), their values summed, against the model's forecast of the same
steps' total (simulation.agent_view expected_totals: each step leave-one-out, summed sample by sample, its median; the
forecast knows no mark): by group, the median ratio of actual to forecast and the share over it (nominal 0.50); and
within like issues (type and priority), each group's share over less that of the reference group (never moved, or
none changed), weighted by the group's issues in each stratum with 5 or more of each.

The marks are read from the TAWOS dump once and kept beside it (importers.common.cached).

   py -m testing.sources.moodle.marked moodle fix-version|restated [metric]
                       writes data/moodle/prospectingclaude/marked-<test>-<metric>.txt (metric turnaround by default)"""

import math
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime

import business
import preparation
from importers.common import cached
from importers.import_tawos import CHANGE, ISSUE, PROJECT, SOURCE, parts, rows
from simulation import results
from simulation.agent_view import expected_totals

DATASET = "moodle"
CHANGED = {"title": 21, "description": 22, "story points": 23}  # the Issue table's flags, by position
FROM_VALUE, TO_VALUE = 2, 3                              # the Change_Log columns of the values (ids), before and after
LEAST = 5                                                # issues of each group in a stratum


def project_id():
    return next(r[0] for r in rows("Project") if r[1] == PROJECT)


def fix_versions():
    """{issue key: [(date, value replaced, new value)]}: the issue's Fix Version changes, read from the dump once."""
    def read():
        project = project_id()
        key_of = {r[ISSUE["id"]]: r[ISSUE["key"]] for r in rows("Issue", lambda r: r[ISSUE["project"]] == project)}
        out = defaultdict(list)
        for r in rows("Change_Log", lambda r: r[CHANGE["field"]] == "Fix Version" and r[CHANGE["issue"]] in key_of):
            out[key_of[r[CHANGE["issue"]]]].append((r[CHANGE["date"]], r[FROM_VALUE], r[TO_VALUE]))
        return out
    print("reading the Fix Version changes (from the dump the first time)", file=sys.stderr, flush=True)
    return cached(SOURCE.with_name("moodle-fix-versions.json"), [SOURCE], read)


def restatements():
    """{issue key: [the flags set]}: what the Issue table marks as changed after estimation, read from the dump once."""
    def read():
        project = project_id()
        return {r[ISSUE["key"]]: [name for name, c in CHANGED.items() if r[c] == "1"]
                for r in rows("Issue", lambda r: r[ISSUE["project"]] == project)}
    print("reading the Issue table's flags (from the dump the first time)", file=sys.stderr, flush=True)
    return cached(SOURCE.with_name("moodle-restated.json"), [SOURCE], read)


def moved(M):
    """{issue: group} by its fix versions and when one was taken off, against its stages' span."""
    times = preparation.step_times(M)
    span = defaultdict(lambda: [datetime.max, datetime.min])
    for (i, _), (a, b) in times.items():
        span[i] = [min(span[i][0], a), max(span[i][1], b)]
    changes = fix_versions()
    out = {}
    for i in M["selections"]:
        cs = changes.get(i, [])
        off = [datetime.fromisoformat(d) for d, was, _ in cs if was]
        if not cs:
            out[i] = "none given"
        elif not off:
            out[i] = "never moved"
        elif any(span[i][0] <= t <= span[i][1] for t in off):
            out[i] = "moved during the work"
        elif all(t < span[i][0] for t in off):
            out[i] = "moved before the work"
        else:
            out[i] = "moved after the work"
    return out, "never moved"


def restated(M):
    """The flags exist only where the issue was estimated, so both groups are the issues with story points
       (importers.import_tawos parts)."""
    flags, sized = restatements(), parts()
    return {i: ("restated" if flags.get(i) else "none changed") for i in M["selections"]
            if i in flags and sized.get(i, {}).get("story points") is not None}, "none changed"


TESTS = {"fix-version": moved, "restated": restated}


def stratum(M, i):
    v = next(x.values for x in M["selections"][i].instances.values() if x.node == "issue")
    return v.get("type"), v.get("priority")


def main(test, metric="turnaround"):
    M = business.load_model(DATASET)
    group, reference = TESTS[test](M)
    value, steps = defaultdict(float), defaultdict(set)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)) and r.project in group:
            value[r.project] += r.value
            steps[r.project].add(r.step)
    by_steps = defaultdict(list)                         # the forecast asked once for each set of steps
    for i, ss in steps.items():
        by_steps[tuple(sorted(ss))].append(i)
    forecast = {}
    for ss, issues in by_steps.items():
        forecast.update(expected_totals(M, metric, issues, list(ss), f"{DATASET} {metric} {'+'.join(ss)}"))
    rows_ = [(i, group[i], value[i], forecast[i]) for i in forecast if value[i] > 0 and forecast[i] > 0]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"moodle {metric}, {test}: each issue's steps against the model's forecast of their total (its median), "
        f"{len(rows_)} issues")
    groups = sorted({g for _, g, _, _ in rows_})
    for g in groups:
        v = [(y, f) for _, h, y, f in rows_ if h == g]
        if len(v) < 20:
            say(f"  {g}: {len(v)}, too few")
            continue
        ratio = math.exp(st.median(math.log(y / f) for y, f in v))
        say(f"  {g} ({len(v)}): median actual / forecast {ratio:.2f}, over the median {sum(y > f for y, f in v) / len(v):.2f}")
    strata = defaultdict(lambda: defaultdict(list))
    for i, g, y, f in rows_:
        strata[stratum(M, i)][g].append(y > f)
    for g in groups:
        if g == reference:
            continue
        used = [c for c in strata.values() if len(c[g]) >= LEAST and len(c[reference]) >= LEAST]
        w = sum(len(c[g]) for c in used)
        diff = sum(len(c[g]) * (st.mean(c[g]) - st.mean(c[reference])) for c in used) / w if w else None
        say(f"  within like issues, {g} less {reference}: over the median {'-' if diff is None else f'{diff:+.3f}'} "
            f"({len(used)} strata with {LEAST}+ of each, {w} issues)")
    (results(DATASET) / f"marked-{test}-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
