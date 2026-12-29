"""Allocation from the trace, read back from the records (2026-12-05): would the trace's pick for a job have done it
better than whoever did? The dates cut in half, each second-half job of a project done by one agent alone (every
record at its steps naming the same one agent), read through the model at the cut (simulation.agent_view,
2026-12-07; before, the job's earlier values and each agent's log ratios to like cases, counted here):

   eligible   the agents with MIN or more executions of each of the job's steps at the cut, the model's count
   forecast   each eligible agent's forecast for the job, the model's in that agent's context (its records mixed
              with everyone's, the model's weighting), summed over the job's steps
   top pick   the eligible agent with the lowest forecast at r 0.5; the risk-aware pick, at r 0.8
   placebo    an eligible agent drawn at random as the "top" pick

Scored where the agent who did the job was eligible and at least two were: the jobs the trace's top pick did against
those someone else did, and the same split by the placebo, each against the job's forecast with everyone's records
(the model's, read at r 0.5 and r 0.8): the typical error (median |actual - forecast| / forecast), the share over at
r 0.8 (nominal 0.20), and the actual against the forecast (median ratio). Within each job (the model's forecast
already reads the categorical descriptors, so like cases): the difference of the median log ratios, the median over
jobs and how many favour the top pick, with the sign test. An association: who did a job was not assigned by the
trace, so a top pick doing the work may also mark an easier case than the descriptors tell.

Two checks on the split (2026-12-05):
   case      whether the top pick doing a job marks an easier case: the same project's other jobs, done by other
             agents, each as its log ratio to its like cases when it was done; their median by the split, and within
             like cases. If the case is easy, its other jobs run quick too.
   chosen    Moodle's development alone, split by whether the developer took the issue or was given it
             (testing.sources.moodle.self_selection.groups): the top pick's advantage where someone else chose.

   py -m testing.agents.allocation <dataset>|all     writes the dataset's section of data/prospectingclaude/allocation.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import View, read
from simulation.outcomes import PAPERWORK
from simulation.progress import Progress
from simulation.scoring import beyond, error, sign_test

MIN, DRAWS, CAP = 5, 50, 1500
RUNS = {"moodle": "work", "levy": "hours", "etp": "work",   # etp: the work read from commits, at the draft
        # every source with agents across projects (2026-12-05)
        "hot": "work", "lade": "minutes", "msha": "hours", "sf-buildings": "days", "bpic2012": "work",
        "scales": "duration", "wahis": "days", "taipei": "days",
        "washington": "days",                            # not MIMIC: its dates are shifted by patient
        "nyc-trees": "days",                             # 2026-12-22
        "cincinnati-fleet": "downtime hours", "llm-training": "minutes"}           # 2026-12-23


def run(dataset, metric, say):
    view = View(dataset, metric, job=True, cap=CAP)
    # the office's paperwork, no agent's work, left out (2026-12-18; before, Washington's agencies and office read too)
    view.work = [w for w in view.work if not set(w[1]) & set(PAPERWORK.get(dataset, ()))]
    M, G = view.M, view.M["G"]
    rng = random.Random(0)
    scored = []                       # (top did it, placebo top did it, actual, f50, f80, job, project, job, agent, ...)
    done = {}                                            # project: [(job, agent, log ratio to the model's forecast)]
    bar = Progress(f"{dataset} {metric} jobs", len(view.work))
    for i, steps, a, y in view.work:
        bar.step()
        j = G.steps[steps[0]].job
        every = view.forecast(i, steps)
        f50, f80 = read(every, 0.5), read(every, 0.8)
        if not f50 or f50 <= 0:
            continue
        done.setdefault(i, []).append((j, a, math.log(y / f50)))
        eligible = sorted(b for b in view.agents(steps) if view.exposure(b, steps) >= MIN)
        if a not in eligible or len(eligible) < 2:
            continue
        theirs = {b: view.forecast(i, steps, b) for b in eligible}
        theirs = {b: f for b, f in theirs.items() if f is not None}
        if a not in theirs or len(theirs) < 2:
            continue
        top = min(theirs, key=lambda b: read(theirs[b], 0.5))
        risk = min(theirs, key=lambda b: read(theirs[b], 0.8))          # the pick read at r 0.8
        pool = sorted(theirs)
        scored.append((top == a, rng.choice(pool) == a, y, f50, f80, j, i, j, a, len(pool), risk == a,
                       [rng.choice(pool) == a for _ in range(DRAWS)]))
    say(f"{dataset} {metric}: {len(view.work)} second-half jobs done by one agent alone, {len(scored)} scored (the "
        f"doer eligible, two or more eligible; eligible: {MIN}+ executions of each step at the cut, the model's count)")
    if not scored:
        return
    # chance (2026-12-05): the effect within like cases, the median over groups of the top pick's median log ratio
    # less the others'; against DRAWS placebo picks, each a random eligible agent for every job, how many do as well;
    # and an interval resampling the agents who did the work, not the jobs, so a few prolific ones cannot carry it
    def effect(flags):
        groups = {}
        for x, f in zip(scored, flags):
            groups.setdefault(x[5], ([], []))[0 if f else 1].append(math.log(x[2] / x[3]))
        d = [st.median(t) - st.median(o) for t, o in groups.values() if t and o]
        return st.median(d) if d else None
    observed = effect([x[0] for x in scored])
    if observed is not None:
        placebo = [effect([x[11][d] for x in scored]) for d in range(DRAWS)]
        placebo = [p for p in placebo if p is not None]
        by_agent = {}
        for x in scored:
            by_agent.setdefault(x[8], []).append(x)
        agents, boot = sorted(by_agent), []
        for _ in range(200):
            pick = [x for a in (rng.choice(agents) for _ in agents) for x in by_agent[a]]
            groups = {}
            for x in pick:
                groups.setdefault(x[5], ([], []))[0 if x[0] else 1].append(math.log(x[2] / x[3]))
            d = [st.median(t) - st.median(o) for t, o in groups.values() if t and o]
            if d:
                boot.append(st.median(d))
        boot.sort()
        say(f"  chance: top pick / others within like cases {math.exp(observed):.2f} times; placebo picks as quick "
            f"{sum(p <= observed for p in placebo)} of {len(placebo)}; 95% resampling agents ({len(agents)}) "
            + (f"{math.exp(boot[int(0.025 * len(boot))]):.2f} to {math.exp(boot[int(0.975 * len(boot)) - 1]):.2f}"
               if boot else "none"))
    for name, at in (("trace", 0), ("placebo", 1)):
        cells = []
        for label, flag in (("top pick did it", True), ("someone else", False)):
            xs = [x for x in scored if x[at] == flag]
            if not xs:
                continue
            cells.append(f"{label} (n {len(xs)}): typical error {st.median(error(x[2], x[3]) for x in xs):.0%}, over "
                         f"r 0.8 {st.mean(beyond(x[2], x[4]) for x in xs):.2f}, actual / forecast "
                         f"{math.exp(st.median(math.log(x[2] / x[3]) for x in xs)):.2f}")
        groups = {}
        for x in scored:
            groups.setdefault(x[5], ([], []))[0 if x[at] else 1].append(math.log(x[2] / x[3]))
        diffs = [st.median(t) - st.median(o) for t, o in groups.values() if t and o]
        if diffs:
            wins, losses = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
            cells.append(f"within like cases ({len(diffs)} groups both ways): top pick / others "
                         f"{math.exp(st.median(diffs)):.2f} times, quicker in {wins}, slower in {losses} "
                         f"(sign test p {sign_test(wins, losses):.3f})")
        say(f"  {name}: " + " | ".join(cells))
    # sensitivity (2026-12-05): the top pick read at r 0.8, the contract's risk, rather than the median; and the
    # median pick split by how many agents were eligible, the top pick doing the work likelier in a small pool
    def within(xs, at):
        groups = {}
        for x in xs:
            groups.setdefault(x[5], ([], []))[0 if x[at] else 1].append(math.log(x[2] / x[3]))
        d = [st.median(t) - st.median(o) for t, o in groups.values() if t and o]
        if not d:
            return "no group both ways"
        w, l = sum(v < 0 for v in d), sum(v > 0 for v in d)
        return f"{math.exp(st.median(d)):.2f} times in {len(d)} groups, quicker in {w}, slower in {l} (p {sign_test(w, l):.3f})"
    did = [x for x in scored if x[10]]
    if did:
        say(f"  risk-aware pick (r 0.8) did it (n {len(did)}): actual / forecast "
            f"{math.exp(st.median(math.log(x[2] / x[3]) for x in did)):.2f}, over r 0.8 "
            f"{st.mean(beyond(x[2], x[4]) for x in did):.2f}; within like cases {within(scored, 10)}")
    cut = st.median(x[9] for x in scored)
    for label, xs in ((f"pools of {cut:.0f} or fewer", [x for x in scored if x[9] <= cut]),
                      (f"pools over {cut:.0f}", [x for x in scored if x[9] > cut])):
        tops = sum(x[0] for x in xs)
        say(f"  {label} (n {len(xs)}, top pick did {tops}): within like cases {within(xs, 0)}")
    # the case: the same project's other jobs, by other agents
    other = lambda x: [r for jj, b, r in done.get(x[6], []) if jj != x[7] and b != x[8]]
    cells, groups = [], {}
    for label, flag in (("top pick did it", True), ("someone else", False)):
        rs = [r for x in scored if x[0] == flag for r in other(x)]
        if rs:
            cells.append(f"{label}: the project's other jobs (n {len(rs)}) {math.exp(st.median(rs)):.2f} times like cases")
    for x in scored:
        rs = other(x)
        if rs:
            groups.setdefault(x[5], ([], []))[0 if x[0] else 1].append(st.median(rs))
    diffs = [st.median(t) - st.median(o) for t, o in groups.values() if t and o]
    if diffs:
        wins, losses = sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)
        cells.append(f"within like cases ({len(diffs)} groups): {math.exp(st.median(diffs)):.2f} times, quicker in "
                     f"{wins}, slower in {losses} (p {sign_test(wins, losses):.3f})")
    say("  case (the other jobs of the same projects, by others): " + (" | ".join(cells) or "none"))
    # chosen: Moodle's development, by who chose the developer
    if dataset == "moodle":
        from testing.sources.moodle.self_selection import groups as chosen
        made = chosen(M)
        dv = next(j for j, v in M["G"].jobs.items() if v.name == "Developer")
        for how in ("self", "assigned"):
            xs = [x for x in scored if x[7] == dv and made.get(x[6]) == how]
            parts = []
            for label, flag in (("top pick did it", True), ("someone else", False)):
                ys = [x for x in xs if x[0] == flag]
                if ys:
                    parts.append(f"{label} (n {len(ys)}) actual / forecast "
                                 f"{math.exp(st.median(math.log(x[2] / x[3]) for x in ys)):.2f}, over r 0.8 "
                                 f"{st.mean(beyond(x[2], x[4]) for x in ys):.2f}")
            say(f"  chosen, development {'self-assigned' if how == 'self' else 'assigned by another'}: "
                + (" | ".join(parts) or "none"))


def main(which):
    for dataset, metric in RUNS.items():
        if which in ("all", dataset):
            with across("allocation.txt", dataset, list(RUNS)):
                run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
