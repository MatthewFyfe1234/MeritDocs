"""Contention under self-selection in Moodle (2026-12-05): several developers taking the same issue, whoever holds it
last before the work starts doing it. The change log records each assignment, its new assignee and who made it
(testing.sources.moodle.self_selection.assignments). An issue's development is contested where two or more developers
assigned it to themselves before it moved into progress, and uncontested where only its developer did. A takeover,
one developer self-assigning an issue another held, may be an agreed handover rather than a contest: the log cannot
tell them apart.

Each issue's development work (hours) against the model's forecast of it, leave-one-out (simulation.agent_view
readings; 2026-12-07, before, against earlier like issues' median and r 0.8, the test's own):

   outcome   contested against uncontested: the median ratio of actual to the forecast's median, the share over its
             r 0.8, and within like issues (type and priority) the difference of the medians, with the sign test
   winner    on contested issues after the cut (simulation.agent_view.View, the dates halved), the developer who did
             the work against the other claimants, each by the model's forecast in their own context from the past
             at the cut, those with MIN or more executions of development there (allocation's ranking): how often
             the winner is the better ranked (chance 50% with two ranked), and how the issue went where the winner
             was, against where they were not

   before    whether the issue was hard before the contest (2026-12-05): its story points, estimated at planning, against
             like issues', contested against uncontested, within like issues; and after it, the issue's other jobs
             (review, integration, testing) by others than the developer against the model's forecast (a reading of
             the case)

   py -m testing.sources.moodle.contention       writes data/moodle/prospectingclaude/contention.txt"""

import math
import statistics as st

import business
from simulation import results
from simulation.agent_view import View, expected, read, readings, units
from testing.sources.moodle.self_selection import assignments
from simulation.progress import Progress
from simulation.scoring import beyond, sign_test

MIN, LIKE = 5, 5


def main():
    M = business.load_model("moodle")
    S = M["selections"]
    made = assignments()
    issue = lambda i: next(x.values for x in S[i].instances.values() if x.node == "issue")
    comps = lambda i: tuple(sorted(str(x.values.get("component")) for x in S[i].instances.values()
                                   if x.node == "component"))         # an issue may touch several
    full = lambda i: (issue(i).get("type"), issue(i).get("priority"), comps(i))
    every = units(M, "work")
    dev = {p: (t, a[1:], v) for p, s, a, t, v in every if s == "develop" and t}   # issue: (start, developer id
    rows = sorted((t, i, who, y) for i, (t, who, y) in dev.items() if i in S)     # without its "u", work)
    f = readings(M, "work", [(i, "develop") for _, i, _, _ in rows], (0.5, 0.8), "developments, the model's forecast")
    view = View("moodle", "work")                        # the claimants ranked as of the cut (allocation's ranking)
    out = []
    lines = []
    say = lambda s: (print(s, flush=True), lines.append(s))
    bar = Progress("developments, claimants", len(rows))
    for t, i, who, y in rows:
        bar.step()
        selves = []
        for when, to, by in made.get(i, []):
            if to and to == by and when <= t and to not in selves:
                selves.append(to)
        if (i, "develop") not in f or who not in selves:
            continue
        others = [b for b in selves if b != who]
        rank = {}
        if others and not view.first(i):                 # each claimant's forecast in its own context, from the
            for b in selves:                             # past at the cut, with MIN or more executions there
                if view.exposure("u" + b, ("develop",)) >= MIN:
                    rank[b] = read(view.forecast(i, ("develop",), agent="u" + b), 0.5)
            rank = {b: v for b, v in rank.items() if v is not None}
        median, high = f[(i, "develop")]
        out.append({"contested": bool(others), "key": full(i)[:2], "ratio": math.log(y / median),
                    "over": beyond(y, high), "winner": who, "others": others, "rank": rank})
    say(f"Moodle development work: {len(rows)} developments, {len(out)} with the model's forecast and the developer "
        f"among those who self-assigned; contested (2+ self-assigned before the start) {sum(x['contested'] for x in out)}")
    for label, flag in (("contested", True), ("uncontested", False)):
        xs = [x for x in out if x["contested"] == flag]
        if xs:
            say(f"  {label} (n {len(xs)}): actual / the model's forecast median "
                f"{math.exp(st.median(x['ratio'] for x in xs)):.2f}, over its r 0.8 {st.mean(x['over'] for x in xs):.2f}")
    groups = {}
    for x in out:
        groups.setdefault(x["key"], ([], []))[0 if x["contested"] else 1].append(x["ratio"])
    diffs = [st.median(c) - st.median(u) for c, u in groups.values() if len(c) >= 3 and len(u) >= 3]
    if diffs:
        w, l = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        say(f"  within like issues (type and priority, {len(diffs)} groups with 3+ each way): contested / uncontested "
            f"{math.exp(st.median(diffs)):.2f} times, quicker in {w}, slower in {l} (p {sign_test(w, l):.3f})")
    ranked = [x for x in out if x["contested"] and x["winner"] in x["rank"] and any(b in x["rank"] for b in x["others"])]
    if ranked:
        better = [x for x in ranked if x["rank"][x["winner"]] < min(x["rank"][b] for b in x["others"] if b in x["rank"])]
        worse = [x for x in ranked if x not in better]
        say(f"  winner against the other claimants, where both have the model's forecast in their context (n "
            f"{len(ranked)}): the winner the better ranked in {len(better)} ({len(better) / len(ranked):.0%}; chance "
            f"about 50%)")
        for label, xs in (("winner better ranked", better), ("winner worse ranked", worse)):
            if xs:
                say(f"    {label} (n {len(xs)}): actual / the model's forecast median "
                    f"{math.exp(st.median(x['ratio'] for x in xs)):.2f}, over r 0.8 {st.mean(x['over'] for x in xs):.2f}")
    # before the contest (2026-12-05): whether the issue was hard before its second claim. Development is the issue's
    # first job, so no job precedes the claims; what is known of the issue before them is its estimate, the story
    # points given at planning, against like issues' (type and priority), within like issues
    pts = {i: next((x.values.get("story points") for x in S[i].instances.values() if x.node == "issue"
                    and x.values.get("story points") is not None), None) for i in dev}
    by_key = {}
    for i, p in pts.items():
        if p is not None and float(p) > 0:
            by_key.setdefault(full(i)[:2], []).append(float(p))
    flags = {}
    for t, i, who, y in rows:
        selves = {to for when, to, by in made.get(i, []) if to and to == by and when <= t}
        if who in selves and pts.get(i) is not None and float(pts[i]) > 0 and len(by_key[full(i)[:2]]) >= LIKE:
            flags[i] = (len(selves) > 1, math.log(float(pts[i]) / st.median(by_key[full(i)[:2]])))
    for label, flag in (("contested", True), ("uncontested", False)):
        xs = [v for c, v in flags.values() if c == flag]
        if xs:
            say(f"  before the contest, story points against like issues', {label} (n {len(xs)}): "
                f"{math.exp(st.median(xs)):.2f} times (mean {math.exp(st.mean(xs)):.2f})")
    groups = {}
    for i, (c, v) in flags.items():
        groups.setdefault(full(i)[:2], ([], []))[0 if c else 1].append(v)
    diffs = [st.mean(c) - st.mean(u) for c, u in groups.values() if len(c) >= 3 and len(u) >= 3]
    if diffs:
        w, l = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        say(f"  before the contest, within like issues ({len(diffs)} groups): contested / uncontested story points "
            f"{math.exp(st.median(diffs)):.2f} times, lower in {w}, higher in {l} (p {sign_test(w, l):.3f})")
    # after the contest: whether a contested issue is a hard one. Its other jobs (peer review, integration,
    # testing), done by others than the developer, each against the model's forecast of it (2026-12-07; before, its
    # step's median for like issues); slow there too, the issue is hard
    later = [(p, s, v) for p, s, a, t, v in every if s != "develop" and p in dev and a[1:] != dev[p][1]]
    exp = expected(M, "work", [(p, s) for p, s, _ in later], "other jobs, the model's forecast")
    others = {}
    for p, s, y in later:
        if (p, s) in exp:
            others.setdefault(p, []).append(math.log(y / exp[(p, s)]))
    flagged = {}
    for t, i, who, y in rows:
        selves = {to for when, to, by in made.get(i, []) if to and to == by and when <= t}
        if who in selves:
            flagged[i] = len(selves) > 1
    case = {i: st.median(rs) for i, rs in others.items() if i in flagged}
    for label, flag in (("contested", True), ("uncontested", False)):
        xs = [v for i, v in case.items() if flagged[i] == flag]
        if xs:
            say(f"  case: the issue's other jobs by others, {label} (n {len(xs)}): {math.exp(st.median(xs)):.2f} times "
                f"the model's forecast")
    groups = {}
    for i, v in case.items():
        groups.setdefault(full(i)[:2], ([], []))[0 if flagged[i] else 1].append(v)
    diffs = [st.median(c) - st.median(u) for c, u in groups.values() if len(c) >= 3 and len(u) >= 3]
    if diffs:
        w, l = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        say(f"  case, within like issues ({len(diffs)} groups): contested / uncontested {math.exp(st.median(diffs)):.2f} "
            f"times, quicker in {w}, slower in {l} (p {sign_test(w, l):.3f})")
    (results("moodle") / "contention.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
