"""Imports the Moodle dataset: reads the TAWOS MySQL dump, as published, and writes the model's JSON files.

Each Moodle issue that went through integration and testing is a project on one shared master process, its
steps the stages of Moodle's workflow as its tracker records them in statuses (STAGES): development, peer
review, integration review and testing. Each stage but development has a "waiting for" status before its
"in progress" one, so the time waiting and the time in progress are recorded apart, and their sum, the
stage's turnaround, accumulates along the process. The first pass through each stage is taken; an issue
that loops back (rework after review, a failed test) has its later passes left out, the loop recorded as the review
or test failed. Who did a stage is
the author of the change into its "in progress" status.

Usage:
    py -m importers.import_tawos        (re)import data/moodle/ from data/moodle/source/TAWOS.sql.gz, the dump gzipped
"""

import gzip
from collections import Counter, defaultdict

from business import DATA
from importers.common import (build, cached, hours, instance, moves, process_from_moves, record, records_as,
                              specification)

DATASET_ID = "moodle"
RECORDS = records_as("start", "turnaround", 1)         # dated when the stage began, in hours
SOURCE = DATA / DATASET_ID / "source" / "TAWOS.sql.gz"
CACHE = SOURCE.parent / "moodle-extract.json"    # the rows read, so a re-import need not parse the dump again
PROJECT = "MDL"
FROM_YEAR = 2011                                 # the workflow's statuses begin in 2011

JOBS = [("DV", "Developer"), ("PR", "Peer reviewer"), ("IN", "Integrator"), ("TS", "Tester")]

# The stages, each a step in its job, in the workflow's order: (step, name, job, waiting status, in-progress status)
STAGES = [
    ("develop", "Development", "DV", None, "Development in progress"),
    ("peer-review", "Peer review", "PR", "Waiting for peer review", "Peer review in progress"),
    ("integrate", "Integration review", "IN", "Waiting for integration review", "Integration review in progress"),
    ("test", "Testing", "TS", "Waiting for testing", "Testing in progress"),
]
ORDER = [s for s, *_ in STAGES]
REQUIRED = {"integrate", "test"}                 # every code change is integrated and tested

# The product each stage passes on, and what comes in and goes out
PRODUCT = {None: "Issue", "develop": "Patch", "peer-review": "Reviewed patch", "integrate": "Integrated change",
           "test": "Tested change"}

# What an issue takes on: (id, name, steps, descriptors, children). Every issue is integrated and tested once, the
# whole change, so the issue brings both (2026-11-30; before, the components it lands in, each instance in the paper's
# terms bringing its own, though 26% of issues have two or more and the records one of each); the weekday it joins the integration and testing queues, which Moodle runs in weekly cycles, is read from the
# trace as context (dataset.json contexts). The planned size, the story points, on the issue, bound where it was
# estimated (901 of 16,400) and unbound elsewhere (2026-11-29, a descriptor may go unbound; before, on an optional
# node of its own), read at integration and testing as before. Its parts (2026-11-28): the code change, the patch, every issue's, with two optional parts beneath it,
# its development in the tracker and its peer review, each where the tracker records it (a patch reached review
# without development logged in 6,867 issues, and development went unreviewed in the records in 1,520; where
# development is not selected, the patch enters at peer review from outside the tracked work); and each component of
# Moodle the issue is filed against (the tracker's Issue_Component), one instance each, its name a descriptor, as the
# Lean modules are in the blueprint proofs, bringing no step (its name informed integration and testing before, and
# added nothing: 63-64% against 64% then, 64% each since, new-descriptors.txt). The patch's code is "Code", a part of what is made, not
# how it was logged (until 2026-11-30 "Written in the tracker").
SPECIFICATION = ("issue", "Change", ["integrate", "test"],
                 [{"name": "type", "kind": "categorical"}, {"name": "priority", "kind": "categorical"},
                  {"name": "story points", "kind": "numerical", "steps": ["integrate", "test"]},
                  {"name": "description words", "kind": "numerical"}, {"name": "code given", "kind": "numerical"}], [
    ("code-change", "Patch", [], [], [
        ("development", "Code", ["develop"], [], []),
        ("review", "Review", ["peer-review"], [], []),
    ]),
    ("component", "Component", [], [{"name": "component", "kind": "categorical"}], []),
])
NODE = {"develop": "development", "peer-review": "review"}
PARTS = SOURCE.parent / "moodle-parts.json"      # each issue's components and story points, read from the dump once
STORY_POINT, DESCRIPTION = 16, 5                 # the Issue table's columns
REPLACED = 4                                     # the Change_Log table's column of the text a change replaced
FILED = SOURCE.parent / "moodle-filed.json"      # each issue's description as first filed, read from the dump once

METRICS = [
    {"name": "turnaround", "kind": "numerical"},                    # hours, waiting and in progress
    {"name": "work", "kind": "numerical"},                          # hours in progress
    {"name": "wait", "kind": "numerical"},                          # hours waiting for the stage
    # 1 where the issue went back to an earlier stage after this one's first pass, the review or test failed
    # (2026-12-22, for the agents' outcome tests), at the stages that pass or fail the work
    {"name": "failed", "kind": "numerical", "steps": ["peer-review", "test"]},
]
CHECKS = ("peer-review", "test")                 # the stages that pass the work on or send it back

# The columns read, by position in the dump's tables
ISSUE = {"id": 0, "key": 2, "type": 8, "priority": 9, "created": 12, "project": 28}
CHANGE = {"field": 1, "to": 5, "date": 7, "author": 8, "issue": 9}
ESC = {"0": "\0", "n": "\n", "r": "\r", "t": "\t", "Z": "\x1a"}


def rows(table, keep=None):
    """The table's rows from the dump's INSERT statements, each a list of strings, NULL as None; keep(row),
       if given, says which to keep."""
    head = f"INSERT INTO `{table}` VALUES "
    with gzip.open(SOURCE, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith(head):
                continue
            i, n = len(head), len(line)
            row, field, inq, quoted = [], [], False, False
            while i < n:
                c = line[i]
                if inq:
                    if c == "\\":
                        field.append(ESC.get(line[i + 1], line[i + 1]))
                        i += 2
                        continue
                    if c == "'":
                        inq = False
                    else:
                        field.append(c)
                elif c == "'":
                    inq = quoted = True
                elif c == "(":
                    row, field, quoted = [], [], False
                elif c in ",)":
                    v = "".join(field)
                    row.append(v if quoted else (None if v == "NULL" else v))
                    field, quoted = [], False
                    if c == ")":
                        if keep is None or keep(row):
                            yield row
                        i += 1
                        while i < n and line[i] in ",;\n":
                            i += 1
                        continue
                else:
                    field.append(c)
                i += 1


def stages(changes, dropped):
    """An issue's stages, {step: (start, waiting, work start, end, agent)}, each its first pass, from its
       status changes in time order [(date, status, author)]. A stage first entered only after a later
       stage began is rework, its first pass not logged (development after review, typically), and is
       left out (counted)."""
    found = {}
    for step, _, _, waiting, progress in STAGES:
        k = next((n for n, (_, s, _) in enumerate(changes) if s == progress), None)
        if k is None or k + 1 >= len(changes):
            continue                                     # never in progress, or still in it
        work, agent = changes[k][0], changes[k][2]
        end = changes[k + 1][0]
        w = next((d for d, s, _ in reversed(changes[:k]) if s == waiting), None) if waiting else None
        found[step] = (w or work, w, work, end, agent)
    kept, after = {}, None
    for step in reversed(ORDER):
        if step not in found:
            continue
        if after is not None and found[step][2] > kept[after][0]:
            dropped[step] += 1                           # in progress only after a later stage began: rework
            continue
        kept[step], after = found[step], step
    return kept


def extract():
    """The project's issues, {id: row}, and their status changes, {id: [(date, status, author)]}, read from
       the dump once (see cached)."""
    def read():
        project = next(r[0] for r in rows("Project") if r[1] == PROJECT)
        issues = {r[ISSUE["id"]]: {k: r[c] for k, c in ISSUE.items()}
                  for r in rows("Issue", lambda r: r[ISSUE["project"]] == project
                                and r[ISSUE["created"]] and r[ISSUE["created"]][:4] >= str(FROM_YEAR))}
        changes = defaultdict(list)
        for r in rows("Change_Log", lambda r: r[CHANGE["field"]] == "status" and r[CHANGE["issue"]] in issues):
            changes[r[CHANGE["issue"]]].append((r[CHANGE["date"]], r[CHANGE["to"]], r[CHANGE["author"]]))
        return [issues, changes]
    issues, changes = cached(CACHE, [SOURCE], read)
    return issues, {i: [tuple(c) for c in cs] for i, cs in changes.items()}


def parts():
    """{issue key: {"components": [names], "story points": number or None}} for the project's issues, read from the
       dump once (see cached): the Issue table's story points, Issue_Component's links, Component's names."""
    def read():
        project = next(r[0] for r in rows("Project") if r[1] == PROJECT)
        issues = {r[ISSUE["id"]]: (r[ISSUE["key"]], r[STORY_POINT])
                  for r in rows("Issue", lambda r: r[ISSUE["project"]] == project)}
        names = {r[0]: r[2] for r in rows("Component", lambda r: r[4] == project)}
        linked = defaultdict(list)
        for r in rows("Issue_Component", lambda r: r[0] in issues):
            if r[1] in names:
                linked[r[0]].append(names[r[1]])
        return {key: {"components": sorted(set(linked.get(i, []))),
                      "story points": float(sp) if sp not in (None, "") else None} for i, (key, sp) in issues.items()}
    return cached(PARTS, [SOURCE], read)


def filed():
    """{issue key: {"description words": number, "code given": 1 or 0}}: the issue's description as first filed
       (2026-12-15), its length and whether it quotes code or a trace ({code} or {noformat}), read from the dump once
       (see cached). Descriptions are edited later, so where one was, the text its first edit replaced."""
    def read():
        project = next(r[0] for r in rows("Project") if r[1] == PROJECT)
        issues = {r[ISSUE["id"]]: (r[ISSUE["key"]], r[DESCRIPTION] or "")
                  for r in rows("Issue", lambda r: r[ISSUE["project"]] == project)}
        first = {}
        for r in rows("Change_Log", lambda r: r[CHANGE["field"]] == "description" and r[CHANGE["issue"]] in issues):
            i = r[CHANGE["issue"]]
            if i not in first or r[CHANGE["date"]] < first[i][0]:
                first[i] = (r[CHANGE["date"]], r[REPLACED] or "")
        texts = {key: first[i][1] if i in first else text for i, (key, text) in issues.items()}
        return {key: {"description words": len(text.split()), "code given": int("{code" in text or "{noformat" in text)}
                for key, text in texts.items()}
    return cached(FILED, [SOURCE], read)


def failed(changes, kept):
    """{check stage: 1 where the issue entered an earlier stage's statuses after the stage's first pass began, else
       0}, for the CHECKS kept."""
    out = {}
    for n, (step, _, _, _, progress) in enumerate(STAGES):
        if step in CHECKS and step in kept:
            earlier = {s for _, _, _, w, p in STAGES[:n] for s in (w, p) if s}
            k = next(j for j, (_, s, _) in enumerate(changes) if s == progress)
            out[step] = int(any(s in earlier for _, s, _ in changes[k + 1:]))
    return out


def read_issues():
    issues, changes = extract()
    dropped, cases = Counter(), {}
    for i, cs in changes.items():
        st = stages(sorted(cs), dropped)
        if REQUIRED <= st.keys():
            r = issues[i]
            cases[r["key"]] = {"stages": st, "type": r["type"] or "None", "priority": r["priority"] or "None",
                               "failed": failed(sorted(cs), st)}
    fails = Counter((s, v) for c in cases.values() for s, v in c["failed"].items())
    print(f"{len(cases)} issues; stages dropped as rework: {dict(dropped)}; failed: {dict(fails)}")
    return cases


def derive():
    """The process, an arc for each move between stages the issues make; each issue, its type and priority and the
       optional stages it reached; three records per stage reached, dated by its start and naming its agent: its
       turnaround, from waiting to leaving, its work, in progress, and its wait, all in hours."""
    cases = read_issues()
    made = moves([s for s in ORDER if s in c["stages"]] for c in cases.values())
    part = parts()
    print(f"components on {sum(1 for i in cases if part.get(i, {}).get('components'))} of {len(cases)} issues, story"
          f" points on {sum(1 for i in cases if part.get(i, {}).get('story points') is not None)}")
    change = lambda i, c: instance(i, "code-change", children=[instance(i, NODE[s]) for s in ORDER
                                                                if s in c["stages"] and s in NODE])
    children = lambda i, c: ([change(i, c)] + [instance(i, "component", {"component": n}, key=f"component-{k}")
                                               for k, n in enumerate(part.get(i, {}).get("components", []))])
    points = lambda i: part.get(i, {}).get("story points")
    text = filed()
    values = lambda i, c: {"type": c["type"], "priority": c["priority"], **text[i],
                           **({"story points": points(i)} if points(i) is not None else {})}
    job_name = dict(JOBS)
    trace = []
    for i, c in cases.items():
        for s in ORDER:
            if s in c["stages"]:
                start, waiting, work, end, agent = c["stages"][s]
                who = [f"u{agent}"] if agent else None
                trace += [record(i, s, start, "turnaround", hours(start, end, 2), who),
                          record(i, s, start, "work", hours(work, end, 2), who),
                          record(i, s, start, "wait", hours(waiting, work, 2) if waiting else 0, who)]
                if s in c["failed"]:
                    trace.append(record(i, s, start, "failed", c["failed"][s], who))
    process = process_from_moves([(s, name, j, job_name[j]) for s, name, j, _, _ in STAGES], made, PRODUCT, METRICS)
    for a in process["arcs"]:                    # what comes in past development is a patch, not the issue (2026-11-30)
        if a["src"] is None and a["tgt"] != "develop":
            a["product"] = PRODUCT["develop"]
    build(DATASET_ID, process,
          specification(SPECIFICATION),
          {i: instance(i, "issue", values(i, c), children(i, c)) for i, c in cases.items()},
          trace,
          lambda a: f"Moodle user {a[1:]}", records=RECORDS)


if __name__ == "__main__":
    derive()
