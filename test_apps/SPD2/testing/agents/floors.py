"""Criteria improving allocation: whether admitting only agents who meet a criterion at a step, set at the cut, gets
faster or steadier work in the second half than admitting everyone. The dates are cut in half (random halves of the
projects where the dates are shifted, MIMIC-IV), and everything is read through the model (simulation.agent_view,
2026-12-07; before, each record's log ratio to the step's first-half median, counted here):

   each second-half step done by one agent   forecast from the past at the cut with everyone's records (the model's
                                             forecast, its descriptors and context), and in the agent's own context
                                             (its records mixed with everyone's, the model's weighting)
   experience    the agent's executions of the step at the cut, the model's count, at or above the median of the agents
                 with any (newcomers, with none, excluded)
   level         of the agents with MIN or more executions, the agent's forecast at r 0.5 against everyone's, the median
                 over its second-half steps, at or below the median of those agents': performance as the model forecasts
                 it in the agent's context
   r 0.8         likewise the agent's forecast at r 0.8 against everyone's median: performance with its risk

The criteria are this test's, an implementation's choice; exposure, the forecasts and their weighting are the model's.

With the experience floor, two checks: read among the agents known at the cut alone (newcomers set aside, so the floor is
not merely the active against the new), and a placebo admitting as many agents at random (50 draws pooled). With the
level and r 0.8 floors, a placebo likewise.

For each criterion, the second-half steps of the admitted, the excluded and everyone: the typical value against the
model's forecast (exp of the median log ratio of the value to everyone's median), the share over everyone's r 0.8
forecast, and the spread (the interquartile range of the log ratios, as a ratio). Since the model's forecast already
reads the step's categorical descriptors, each value is taken against like cases. Each read again against the agent's
own forecast, its records mixed with everyone's (2026-12-08): a floor admitting agents everyone's forecast misses may
add nothing once the forecast knows the agent, so its gap there, with its placebo and interval, is what the floor adds
to that forecast; "like", kept for the files it names,
is the same run.

   py -m testing.agents.floors <dataset>|all [like]     writes the dataset's section of data/prospectingclaude/floors.txt
                                                    (floors-like.txt with like)
   py -m testing.agents.floors <dataset>|all bounded    the steps running at the cut in the past at least as long as they
                                                    had run (simulation.running_bound), floors-bounded.txt"""

import math
import random
import statistics as st
import sys

from simulation import across, each
from simulation.agent_view import View, read
from simulation.outcomes import PAPERWORK
from simulation.progress import Progress
from testing.agents.risk import iqr, q

MIN, FEW, DRAWS, CAP = 10, 4, 50, 4000
RUNS = [("levy", "hours"), ("lade", "minutes"), ("hot", "work"), ("msha", "hours"),
        ("sf-buildings", "days"), ("bpic2012", "work"), ("moodle", "work"), ("scales", "duration"), ("wahis", "days"),
        ("etp", "turnaround"),                           # the blueprint proofs, verified (2026-12-05)
        ("mimic-iv-hospital", "duration"), ("taipei", "days"), ("washington", "days"),
        ("cincinnati-fleet", "days"), ("llm-training", "minutes")]                     # 2026-12-23


def run(dataset, metric, say, like=False, bounded=False):
    view = View(dataset, metric, cap=CAP, bounded=bounded)
    # the office's paperwork, no agent's work, left out (2026-12-18; before, Washington's agencies and office read too)
    view.work = [w for w in view.work if not set(w[1]) & set(PAPERWORK.get(dataset, ()))]
    bar = Progress(f"{dataset} {metric}, second-half steps", len(view.work))
    by = {}                                              # step: agent: [(log ratio to everyone's median, over r 0.8,
                                                         #               agent's r 0.5 / everyone's, r 0.8 / everyone's)]
    for i, steps, a, y in view.work:
        bar.step()
        every = view.forecast(i, steps)
        mine = view.forecast(i, steps, a) if every is not None else None
        e50, e80 = read(every, 0.5), read(every, 0.8)
        if mine is None or not e50 or e50 <= 0:
            continue
        m50, m80 = read(mine, 0.5), read(mine, 0.8)
        by.setdefault(steps, {}).setdefault(a, []).append(
            (math.log(y / e50), y > e80, math.log(max(m50, 1e-9) / e50), math.log(max(m80, 1e-9) / e50),
             math.log(y / max(m50, 1e-9)), y > m80))
    out = {f: {"admitted": [], "excluded": [], "everyone": []}
           for f in ("experience", "experience, known before", "experience placebo", "level", "r 0.8",
                     "level placebo")}
    rng = random.Random(0)
    draws = {f: [{"admitted": [], "excluded": []} for _ in range(DRAWS)]
             for f in ("experience placebo", "level placebo", "r 0.8 placebo")}
    used = 0
    for steps, agents in by.items():
        exposure = {a: view.exposure(a, steps) for a in agents}
        known_at_cut = [n for n in (view.exposure(b, steps) for b in view.agents(steps)) if n]
        if len(known_at_cut) < FEW or len(agents) < FEW:
            continue
        used += 1
        tag = lambda xs, a: [(x[0], x[1], (steps, a), x[4], x[5]) for x in xs]
        cut_n = st.median(known_at_cut)
        for a, xs in agents.items():
            g = "admitted" if exposure[a] >= cut_n else "excluded"
            out["experience"][g] += tag(xs, a)
            out["experience"]["everyone"] += tag(xs, a)
            if exposure[a]:                              # known at the cut: newcomers set aside
                out["experience, known before"][g] += tag(xs, a)
                out["experience, known before"]["everyone"] += tag(xs, a)
        n_in = sum(exposure[a] >= cut_n for a in agents)
        for d in range(DRAWS):
            chosen = set(rng.sample(sorted(agents), n_in))
            for a, xs in agents.items():
                g = "admitted" if a in chosen else "excluded"
                out["experience placebo"][g] += tag(xs, a)
                out["experience placebo"]["everyone"] += tag(xs, a)
                draws["experience placebo"][d][g] += tag(xs, a)
        known = {a: xs for a, xs in agents.items() if exposure[a] >= MIN}
        if len(known) < FEW:
            continue
        level = {a: st.median(x[2] for x in xs) for a, xs in known.items()}
        risk = {a: st.median(x[3] for x in xs) for a, xs in known.items()}
        lv, rv = st.median(level.values()), st.median(risk.values())
        for a, xs in known.items():
            out["level"]["admitted" if level[a] <= lv else "excluded"] += tag(xs, a)
            out["r 0.8"]["admitted" if risk[a] <= rv else "excluded"] += tag(xs, a)
            out["level"]["everyone"] += tag(xs, a)
            out["r 0.8"]["everyone"] += tag(xs, a)
        n_lv, n_rv = sum(level[a] <= lv for a in known), sum(risk[a] <= rv for a in known)
        for d in range(DRAWS):
            for name, n_k in (("level placebo", n_lv), ("r 0.8 placebo", n_rv)):
                chosen = set(rng.sample(sorted(known), n_k))
                for a, xs in known.items():
                    g = "admitted" if a in chosen else "excluded"
                    if name == "level placebo":
                        out[name][g] += tag(xs, a)
                        out[name]["everyone"] += tag(xs, a)
                    draws[name][d][g] += tag(xs, a)
    say(f"{dataset} {metric}: {len(view.work)} second-half steps with one agent, forecast through the model; {used} "
        f"steps with {FEW}+ agents known at the cut and at work after it, each criterion set at the cut")
    if not used:
        return
    # each criterion read against two yardsticks: everyone's forecast (Y, O the positions of the log ratio and of over
    # r 0.8 in each tagged record), and the agent's own, the forecast that already knows the agent (2026-12-08): a
    # floor whose gap remains against the agent's forecast adds to what that forecast carries
    for title, Y, O in (("against everyone's forecast", 0, 1), ("against the agent's forecast", 3, 4)):
        say(f"  {title}:")
        for f, groups in out.items():
            if not groups["admitted"] or not groups["excluded"]:
                continue
            cells = []
            for g in ("admitted", "excluded", "everyone"):
                ys = [x[Y] for x in groups[g]]
                cells.append(f"{g} ({len(ys)}) typical {math.exp(st.median(ys)):.2f}, over r 0.8 "
                             f"{st.mean(x[O] for x in groups[g]):.2f}, spread {math.exp(iqr(ys)):.2f}")
            say(f"    {f}: " + " | ".join(cells))
        # chance: the criterion's gap, the excluded's share over r 0.8 less the admitted's; how many placebo draws
        # reach it; and an interval resampling agents, not records, so a few prolific agents cannot carry it
        gap = lambda gr, O=O: (st.mean(x[O] for x in gr["excluded"]) - st.mean(x[O] for x in gr["admitted"])
                               if gr["admitted"] and gr["excluded"] else None)

        def by_agent(gr, O=O):
            found = {}
            for g in ("admitted", "excluded"):
                per = {}
                for x in gr[g]:
                    per.setdefault(x[2], []).append(x[O])
                found[g] = list(per.values())
            return found

        for f, placebo in (("experience", "experience placebo"), ("level", "level placebo"),
                           ("r 0.8", "r 0.8 placebo")):
            g0 = gap(out[f])
            if g0 is None:
                continue
            reach = sum(1 for d in draws[placebo] if gap(d) is not None and gap(d) >= g0)
            agents = by_agent(out[f])
            boot = []
            for _ in range(200):
                pick = {g: [rng.choice(agents[g]) for _ in agents[g]] for g in agents}
                ad, ex = [o for a in pick["admitted"] for o in a], [o for a in pick["excluded"] for o in a]
                if ad and ex:
                    boot.append(st.mean(ex) - st.mean(ad))
            boot.sort()
            lo, hi = (boot[int(0.025 * len(boot))], boot[int(0.975 * len(boot)) - 1]) if boot else (None, None)
            say(f"    chance, {f}: gap over r 0.8 {g0:+.2f} (excluded less admitted); placebo draws reaching it "
                f"{reach} of {DRAWS}; 95% resampling agents ({len(agents['admitted'])} admitted, "
                f"{len(agents['excluded'])} excluded, agent-steps) {lo:+.2f} to {hi:+.2f}")


def main(which, like=False, bounded=False):
    names = [d for d, _ in RUNS]
    name = "floors-bounded.txt" if bounded else "floors-like.txt" if like else "floors.txt"

    def act(item):
        dataset, metric = item
        with across(name, dataset, names):
            run(dataset, metric, lambda s="": print(s, flush=True), like, bounded)
    each([r for r in RUNS if which in ("all", r[0])], act)


if __name__ == "__main__":
    main(sys.argv[1], "like" in sys.argv[2:], "bounded" in sys.argv[2:])
