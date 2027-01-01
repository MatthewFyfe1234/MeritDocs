"""An agent's risk measured around the model's own forecast, so the descriptors of their work are taken out, and what
it changes. Each project step forecast as in the evaluation (testing.forecasting.claims.collect: each project from the past its
fold allows) and recorded with one agent gives a log ratio of the record to the forecast's median; halves by the
step's date (random halves of the projects where the dates are shifted, MIMIC-IV).

   persistence   agents with at least MIN such steps in each half: the rank correlation between halves of their
                 spread (interquartile range of their log ratios), against that of their level (their median)
   mixed         the second half forecast through the model in the agent's context (simulation.agent_view): its own
                 records alone, and mixed with everyone's at the model's weighting h / (h + K), against everyone's
                 alone: the share over r 0.8, for the steadiest and most erratic thirds (2026-12-07; before, the
                 agent's level and spread mixed here by hand), and how often the agent's own records gave no
                 forecast, so "own" was everyone's (no past project there, or none matching the project's
                 descriptors)
   commitment    at each step, agents of a like level (within LIKE of each other's median): how far apart their r 0.8
                 values sit (the most erratic over the steadiest, first half), and whether the second half bears it out

   The floor on performance it read before 2026-12-07 is testing.agents.floors' level and r 0.8 criteria, through the
   model.

   "submission" (2026-12-30, a review): where ids are "<submission>--<run>" (MLPerf), the mixed reading's past keeps
   one run a submission and its second half is read once a submission.

   py -m testing.agents.risk_model <dataset>|all [submission]
                                    writes the dataset's section of data/prospectingclaude/risk-model.txt"""

import math
import statistics as st
import sys

from business.analysis.forecasting import distribution, percentile
from business.analysis.exposure import executed
from business.implementation.contexts import context_of
from simulation import across, each, group, hashed
from simulation.agent_view import View, read
from testing.forecasting.claims import collect
from simulation.descriptors import RUNS
from testing.agents.risk import iqr, relative
from simulation.scoring import beyond, q, shown
from testing.checks.trust import spearman

MIN, K, LIKE = 10, 20, 0.15
AGENTS = ("levy", "lade", "hot", "msha", "sf-buildings", "bpic2012", "moodle", "scales", "wahis", "taipei",
          "cincinnati-fleet", "llm-training")                                # the last two 2026-12-23


def own_found(view, i, steps, a):
    """Whether the agent's own records gave a forecast at every one of the steps, as business.implementation.contexts.agent_samples
       reads them: no past project of the agent at a step, or none matching project i's descriptors there, and the
       model draws on everyone's alone (2026-12-07)."""
    M, m = view.M, view.metric
    for s in steps:
        if not executed(s, view.past, view.memo).get(a, set()) - {i}:
            return False
        context = context_of(view.memo, ("agent", a), lambda rec, a=a: bool(rec.agents and a in rec.agents), None)
        if distribution(s, m, i, view.past, M["selections"], M["mu"], M["T"], context, memo=view.memo,
                        uses=M["uses"].get(m)) is None:
            return False
    return True


def run(dataset, metric, per_fold, say, submission=False):
    M, rows = collect(dataset, metric, per_fold, cap=None, medians=True)   # every record, as following agents needs;
                                                                           # each step's median the only part read
    who = {}
    for r in M["trace"]:
        if r.metric == metric and r.agents and len(r.agents) == 1:
            who.setdefault((r.project, r.step), (next(iter(r.agents)), r.time))
    points = []                                          # (agent, step, time or project, log ratio)
    for row in rows:
        for s, y in row["recorded"].items():
            m = percentile(row["steps"][s], 0.5)
            if (row["project"], s) in who and y > 0 and m > 0:
                a, t = who[(row["project"], s)]
                points.append((a, s, t, row["project"], math.log(y / m)))
    if dataset == "mimic-iv-hospital":
        first = lambda p: hashed(p[3]) == 0
    else:
        times = sorted(p[2] for p in points if p[2])
        cut = times[len(times) // 2] if times else None
        first = lambda p: p[2] is not None and p[2] < cut
    by = {}
    for p in points:
        by.setdefault((p[1], p[0]), ([], []))[0 if first(p) else 1].append(p[4])
    both = {k: v for k, v in by.items() if len(v[0]) >= MIN and len(v[1]) >= MIN}
    say(f"{dataset} {metric}: {len(points)} project steps with one agent, around the model's forecast; {len(both)} "
        f"agents at a step with {MIN}+ in each half")
    if len(both) < 10:
        say("  too few")
        return
    r0, r1 = relative(both, 0), relative(both, 1)
    say(f"  persistence: rank correlation between halves, spread against the step's typical "
        f"{shown(spearman([r0[k] for k in both], [r1[k] for k in both]))}, "
        f"level {shown(spearman([st.median(v[0]) for v in both.values()], [st.median(v[1]) for v in both.values()]))}")
    # mixed, through the model (2026-12-07; before, the agent's level and spread mixed by hand): each agent's
    # second-half steps forecast from the past at the cut with everyone's records, in the agent's context alone (its
    # records only, k 0), and in its context weighted at h / (h + K), the model's own mix (simulation.agent_view);
    # the thirds by each agent's first-half spread around the model's forecast, as above
    fitted = {k: v for k, v in by.items() if len(v[0]) >= MIN and v[1]}
    rel = relative({k: (v[0], v[0]) for k, v in fitted.items()}, 0)
    ranked = sorted(fitted, key=lambda k: rel[k])
    third = max(1, len(ranked) // 3)
    view = View(dataset, metric, cap=4000)
    if submission:
        # (2026-12-30, after a review: own records made the most erratic third's limits worse, 0.35 to 0.48 over; a
        # submission's runs are near copies, so an agent's own past read as many projects of one spread) the past
        # keeps each submission's first run alone, and the second half is read once a submission, its first run
        firsts = {}
        for p in sorted({r.project for r in view.past} | {w[0] for w in view.work}):
            firsts.setdefault(group(p), p)
        once = set(firsts.values())
        view.past = [r for r in view.past if r.project in once]
        view.work = [w for w in view.work if w[0] in once]
        view.memo = {}
        say(f"  by submission: the past {len({r.project for r in view.past})} runs, one a submission; "
            f"{len(view.work)} second-half submissions")
    cells = []
    for name, keys in (("steadiest third", set(ranked[:third])), ("most erratic third", set(ranked[-third:]))):
        over = {"everyone's": [], "own": [], "mixed": []}
        fell = []                                        # whether the agent's own records gave no forecast
        for i, steps, a, y in view.work:
            if (steps[0], a) not in keys:
                continue
            arms = {"everyone's": view.forecast(i, steps), "own": view.forecast(i, steps, a, 0),
                    "mixed": view.forecast(i, steps, a, K)}
            if all(f is not None for f in arms.values()):
                for kind, f in arms.items():
                    over[kind].append(beyond(y, read(f, 0.8)))
                fell.append(not own_found(view, i, steps, a))
        if all(over.values()):
            cells.append(f"{name}: " + ", ".join(f"{k} {st.mean(v):.2f}" for k, v in over.items())
                         + f" (n {len(fell)}; own fell back to everyone's in {st.mean(fell):.0%})")
    say("  mixed, over r 0.8 (nominal 0.20): " + (" | ".join(cells) or "too few"))
    # commitment
    gaps, borne = [], []
    steps = {}
    for (s, a), v in both.items():
        steps.setdefault(s, []).append(v)
    for s, vs in steps.items():
        vs = sorted(vs, key=lambda v: st.median(v[0]))
        seen = set()                                     # each pair once: agents of one like group share theirs
        for i in range(len(vs)):
            like = [v for v in vs if abs(st.median(v[0]) - st.median(vs[i][0])) <= LIKE]
            if len(like) >= 2:
                steady = min(like, key=lambda v: q(v[0], 0.8))
                erratic = max(like, key=lambda v: q(v[0], 0.8))
                if steady is not erratic and (id(steady), id(erratic)) not in seen:
                    seen.add((id(steady), id(erratic)))
                    gaps.append(q(erratic[0], 0.8) - q(steady[0], 0.8))
                    borne.append(q(erratic[1], 0.8) - q(steady[1], 0.8))
    if gaps:
        say(f"  commitment: agents of a like level ({len(gaps)} comparisons): the most erratic's r 0.8 "
            f"{math.exp(st.median(gaps)):.2f} times the steadiest's in the first half, "
            f"{math.exp(st.median(borne)):.2f} times in the second; borne out in {st.mean(g > 0 for g in borne):.0%}")
    # the floor on performance, read here by hand before 2026-12-07, is testing.agents.floors' level and r 0.8
    # criteria, through the model


def main(which, *how):
    submission = "submission" in how
    def act(item):
        dataset, metric, per_fold = item
        with across("risk-model.txt", dataset + (" by submission" if submission else ""), list(AGENTS)):
            run(dataset, metric, per_fold, lambda s="": print(s, flush=True), submission)
    each([r for r in RUNS if r[0] in AGENTS and which in ("all", r[0])], act)


if __name__ == "__main__":
    main(*sys.argv[1:])
