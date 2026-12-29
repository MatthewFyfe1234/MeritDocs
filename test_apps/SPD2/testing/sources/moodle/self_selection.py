"""Self-selection in Moodle (2026-11-30): a developer either takes an issue (assigns it to themselves) or is given it
(assigned by someone else). The change log records each assignment, its new assignee and who made it, so an issue's
development is self-assigned where the developer who moved it into progress was assigned it, last before that, by
themselves, and assigned where by another; issues with neither stay out. Choice is tested elsewhere (workers.py
selection). Here:

   outcome   whether self-assigned issues run closer to their forecast than assigned ones, within like issues (the same
             type and priority): from the main forward run on every issue (evaluation-turnaround-every.json), the
             whole issue's share over its r 0.8 forecast and its median ratio of actual to forecast median, by group,
             and the difference within each stratum, weighted by the assigned issues in it
   bias      whether self-assigned records make the trace look faster than the work, so that forecasts from them run
             short for assigned work: the assigned issues forecast, contexts off, from the past as it is, from the
             self-assigned issues' records alone, and from a random draw of the past as large as the self-assigned
             one (so the thinning is told apart from the selection); each scored on the same assigned issues

   py -m testing.sources.moodle.self_selection          writes data/moodle/prospectingclaude/self-selection.txt
   py -m testing.sources.moodle.self_selection score    the same, the bias arms scored from their saved runs"""

import contextlib
import dataclasses
import json
import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
import preparation
from importers.common import cached
from importers.import_tawos import CACHE, SOURCE, extract, rows
from simulation import results
from simulation.prospecting import evaluate
from simulation.scoring import beyond

DATASET = "moodle"
OUT = results(DATASET) / "self-selection.txt"
PER_FOLD = 200                                   # as the main evaluation


def assignments():
    """{issue key: [(date, new assignee, who made the change)]}, from the change log, read from the dump once."""
    issues, _ = extract()
    key_of = {i: r["key"] for i, r in issues.items()}

    def read():
        out = defaultdict(list)
        for r in rows("Change_Log", lambda r: r[1] == "assignee" and r[9] in issues):
            out[key_of[r[9]]].append((r[7], r[5], r[8]))
        return out
    held = cached(CACHE.with_name("moodle-assignments.json"), [SOURCE], read)    # an unassigning change has no assignee
    return {k: sorted(v, key=lambda c: tuple(x or "" for x in c)) for k, v in held.items()}


def groups(M):
    """{issue: "self" | "assigned"}: the development's agent, and who assigned the issue to them last before it."""
    made = assignments()
    dev = {r.project: (str(r.time), next(iter(r.agents))[1:]) for r in M["trace"]
           if r.step == "develop" and r.metric == "turnaround" and r.agents}
    out = {}
    for i, (start, who) in dev.items():
        to_them = [by for when, to, by in made.get(i, []) if to == who and when <= start]
        if to_them:
            out[i] = "self" if to_them[-1] == who else "assigned"
    return out


def stratum(M, i):
    """The issue's type and priority."""
    v = next(x.values for x in M["selections"][i].instances.values() if x.node == "issue")
    return v.get("type"), v.get("priority")


def outcome(M, group, say):
    e = json.loads((results(DATASET) / "evaluation-turnaround-every.json").read_text(encoding="utf-8"))
    rows_ = [(p["project"], p["actual"], p["model"]) for p in e["projects"]
             if p["project"] in group and p["model"].get("0.5")]
    by = defaultdict(list)
    for i, y, f in rows_:
        by[group[i]].append((y, f))
    say("outcome, the whole issue against its forecast (main forward run, every issue):")
    for g in ("self", "assigned"):
        v = by[g]
        over = sum(beyond(y, f["0.8"]) for y, f in v) / len(v)
        ratio = st.median(math.log(max(y, 1e-9) / max(f["0.5"], 1e-9)) for y, f in v)
        say(f"  {g:8} {len(v):6} issues: over at r 0.8 {over:.2f}; median actual / forecast {math.exp(ratio):.2f}")
    strata = defaultdict(lambda: {"self": [], "assigned": []})
    for i, y, f in rows_:
        strata[stratum(M, i)][group[i]].append(beyond(y, f["0.8"]))
    used = [(s, c) for s, c in strata.items() if len(c["self"]) >= 5 and len(c["assigned"]) >= 5]
    w = sum(len(c["assigned"]) for _, c in used)
    diff = sum(len(c["assigned"]) * (st.mean(c["self"]) - st.mean(c["assigned"])) for _, c in used) / w if w else None
    say(f"  within like issues (type and priority; {len(used)} strata with 5 or more of each, {w} assigned issues): "
        f"self-assigned less assigned, over at r 0.8 {'-' if diff is None else f'{diff:+.3f}'}")


@contextlib.contextmanager
def past_of(keep, tested):
    """preparation.folds with only the tested issues tested and each fold's past cut to the issues keep holds."""
    original = preparation.folds

    def cut(M, given):
        out = []
        for f in original(M, given):
            mine = [i for i in f.tested if i in tested]
            past = [r for r in f.past if keep is None or r.project in keep]
            out.append(dataclasses.replace(f, tested=mine, past=past,
                                           closed=set(f.closed) if keep is None else set(f.closed) & keep))
        return out
    preparation.folds = cut
    try:
        yield
    finally:
        preparation.folds = original


def bias(M, group, say):
    assigned = {i for i, g in group.items() if g == "assigned"}
    selfs = {i for i, g in group.items() if g == "self"}
    # drawn from every issue, as the full past is, so it differs from it in size alone (2026-12-16; before, from the
    # issues not assigned, four in five of them self-assigned, so it could not tell thinning from selection)
    every = sorted(M["selections"])
    draw = set(random.Random(0).sample(every, min(len(selfs), len(every))))
    for name, keep in [("all", None), ("self-assigned only", selfs), ("a random past as large", draw)]:
        with past_of(keep, assigned):
            evaluate(DATASET, f"self-selection-{name.split()[0]}", "turnaround", PER_FOLD, contexts=False)
    scored(say)


ARMS = ["all", "self-assigned only", "a random past as large"]


def scored(say):
    """The bias arms scored from their saved runs (the saved files' keys are text)."""
    runs = {name: json.loads((results(DATASET) / f"self-selection-{name.split()[0]}.json").read_text(encoding="utf-8"))
            for name in ARMS}
    common =set.intersection(*({p["project"] for p in e["projects"] if p["model"].get("0.5")} for e in runs.values()))
    say(f"bias, the assigned issues forecast from each past (contexts off; on the {len(common)} every arm forecast):")
    for name, e in runs.items():
        v = [(p["actual"], p["model"]) for p in e["projects"] if p["project"] in common]
        if not v:
            continue
        over = sum(beyond(y, f["0.8"]) for y, f in v) / len(v)
        ratio = math.exp(st.median(math.log(max(y, 1e-9) / max(f["0.5"], 1e-9)) for y, f in v))
        err = st.median(abs(y - f["0.5"]) / f["0.5"] for y, f in v if f["0.5"])
        say(f"  {name:24} typical error {err:.0%}, over at r 0.8 {over:.2f}, median actual / forecast {ratio:.2f}")


def main(rescore=False):
    M = business.load_model(DATASET)
    group = groups(M)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    n = defaultdict(int)
    for g in group.values():
        n[g] += 1
    say(f"moodle: developments with a recorded assignment to their developer: self-assigned {n['self']}, assigned "
        f"{n['assigned']} (of {sum(1 for r in M['trace'] if r.step == 'develop' and r.metric == 'turnaround')})")
    outcome(M, group, say)
    (scored if rescore else lambda say: bias(M, group, say))(say)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(rescore=sys.argv[1:] == ["score"])
