"""The parties trade off (2026-12-24, the SNN paper's LLM example, its Figure 9: data/llm-training/SNN.md 27): whether
plans that score well for one party score less well for the other.

   energy    on each benchmark (the model's corpus) with LEAST or more runs, the rank correlation of a step's minutes
             with its energy, and the runs on the front (none other both faster and using less). Pass mark, fixed
             before its first run: −0.3 or less, each such benchmark.
   scores    on the hub, IFEval against the mean of the other five scores, the rank correlation within each method and
             size band with GROUP or more models. Pass mark: the median −0.1 or less.
   choice    the runs of the benchmark with the most, chosen from their forecasts for weights from time alone to
             energy alone (SNN.md 32). Pass mark: the choice on the actual front at 8 or more of the 11 weights, its
             mean regret under half a random choice's.

   py -m simulation.tradeoff <dataset> energy|scores|choice     writes its section of data/prospectingclaude/tradeoff.txt"""

import math
import statistics as st
import sys
from collections import Counter

import business
import preparation
from business.analysis.forecasting import distribution, percentile
from simulation import across
from simulation.hooks import backed_off
from simulation.lineage import links
from simulation.progress import Progress
from simulation.lineage import SOURCES as LINEAGE
from simulation.outcomes import cut, described
from simulation.scoring import interval, median, spearman

SOURCES = {"llm-training": {"step": "train", "minutes": "minutes", "energy": "energy kWh", "plan": "model.corpus",
                            "scale": "model.accelerators", "aligned": "IFEval",
                            "capable": ("BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO"),
                            "size": "model.parameters", "bands": (3, 8, 14, 33, 70)}}
LEAST, GROUP, WEIGHTS, K = 20, 30, 11, 20


def energy(M, c, say):
    got = {}
    for r in M["trace"]:
        if r.step == c["step"] and r.metric in (c["minutes"], c["energy"]) and isinstance(r.value, (int, float)):
            got.setdefault(r.project, {})[r.metric] = r.value
    runs = {i: v for i, v in got.items() if len(v) == 2}
    plans = {}
    for i in runs:
        plans.setdefault(described(M, i, c["plan"]), []).append(i)
    say(f"{len(runs)} runs with {c['step']}'s minutes and energy; by benchmark, the rank correlation of minutes with "
        f"energy (95% interval), and the runs on the front:")
    held = []
    for plan, ids in sorted(plans.items(), key=lambda kv: -len(kv[1])):
        pairs = [(runs[i][c["minutes"]], runs[i][c["energy"]]) for i in ids]
        rho = spearman(*zip(*pairs)) if len(pairs) >= 3 else None
        span = interval(pairs, lambda ps: spearman(*zip(*ps))) if len(pairs) >= 10 else None
        front = sorted((m, e, described(M, i, c["scale"])) for i, (m, e) in zip(ids, pairs)
                       if not any(m2 <= m and e2 <= e and (m2, e2) != (m, e) for m2, e2 in pairs))
        say(f"  {plan} ({len(ids)} runs): {'-' if rho is None else f'{rho:+.2f}'}"
            + (f" ({span[0]:+.2f} to {span[1]:+.2f})" if span else "")
            + f"; front {len(front)}: " + ", ".join(f"{m:.1f} min {e:.1f} kWh ({s:g})" for m, e, s in front))
        scales = {}
        for i in ids:
            scales.setdefault(described(M, i, c["scale"]), []).append(runs[i])
        say("    by accelerators, median minutes, energy kWh: " + "; ".join(
            f"{s:g} ({len(v)}) {median([x[c['minutes']] for x in v]):.1f}, {median([x[c['energy']] for x in v]):.1f}"
            for s, v in sorted(scales.items())))
        if len(ids) >= LEAST:
            held.append(rho is not None and rho <= -0.3)
    say(f"pass mark -0.3 or less, each benchmark with {LEAST} or more runs: "
        f"{'not readable' if not held else 'passed' if all(held) else 'not passed'}")


def scores(M, c, say):
    own = {}
    for r in M["trace"]:
        if r.metric in (c["aligned"],) + c["capable"] and isinstance(r.value, (int, float)):
            own.setdefault(r.project, {})[r.metric] = r.value
    methods = {i: m for i, (_, _, m) in links(M, LINEAGE[c["dataset"]]).items()}
    groups = {}
    for i, v in own.items():
        if c["aligned"] in v and all(s in v for s in c["capable"]):
            key = (methods.get(i, "none"), cut(described(M, i, c["size"]), c["bands"]))
            groups.setdefault(key, []).append((st.fmean(v[s] for s in c["capable"]), v[c["aligned"]]))
    every = [p for ps in groups.values() for p in ps]
    say(f"{len(every)} models scored on all six; IFEval against the others' mean, rank correlation over all "
        f"{spearman(*zip(*every)):+.2f}; within each method and size band with {GROUP} or more:")
    rhos = []
    for key, ps in sorted(groups.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        if len(ps) >= GROUP and (rho := spearman(*zip(*ps))) is not None:
            rhos.append(rho)
            say(f"  {key[0]}, size {key[1]} ({len(ps)}): {rho:+.2f}")
    m = median(rhos)
    say(f"median {'-' if m is None else f'{m:+.2f}'} over {len(rhos)} groups; pass mark -0.1 or less: "
        f"{'not readable' if m is None else 'passed' if m <= -0.1 else 'not passed'}")


def choice(M, c, say, others=False):
    """Each run of the largest benchmark forecast from its fold's past (its step's median, both measures); for WEIGHTS
       from time alone to energy alone the run the forecasts score best, each measure's log standardised over the
       actuals; its regret against the best actual, and whether it is on the actual front. Beside, the same choice by
       the past median of the runs with as many accelerators (the rule), and a random choice's mean regret. With
       others (2026-12-24, not predicted: the time folds' past holds no energy for most runs), each run forecast from
       every other submission's records (a submission: the run's system and month), backing off to K like cases."""
    given = preparation.settings(c["dataset"])
    forecast = backed_off(K)(distribution) if others else distribution
    if others:
        system = {}
        for r in M["trace"]:
            if r.time and r.tools:
                system.setdefault(r.project, (tuple(sorted(r.tools)), r.time[:7]))
    got = {}
    for r in M["trace"]:
        if r.step == c["step"] and r.metric in (c["minutes"], c["energy"]) and isinstance(r.value, (int, float)):
            got.setdefault(r.project, {})[r.metric] = r.value
    runs = {i: v for i, v in got.items() if len(v) == 2 and v[c["minutes"]] > 0 and v[c["energy"]] > 0}
    plan = Counter(described(M, i, c["plan"]) for i in runs).most_common(1)[0][0]
    ids = sorted(i for i in runs if described(M, i, c["plan"]) == plan)
    metrics = (c["minutes"], c["energy"])
    scale = lambda i: described(M, i, c["scale"])
    model, rule = {}, {}
    bar = Progress("choice", len(ids))
    for i in ids:
        bar.step()
        if others:
            past = [r for r in M["trace"] if r.project != i and system.get(r.project) != system.get(i)]
        else:
            past = preparation.fold_of(M, given, i).past
        fs = [forecast(c["step"], m, i, past, M["selections"], M["mu"], M["T"], uses=M["uses"].get(m))
              for m in metrics]
        if all(fs):
            model[i] = tuple(percentile(f, 0.5) for f in fs)
        before = {r.project for r in past}
        alike = [runs[j] for j in ids if j in before and j != i and scale(j) == scale(i)]
        if alike:
            rule[i] = tuple(median([v[m] for v in alike]) for m in metrics)
    chosen = sorted(set(model) & set(rule))
    say(f"{plan}: {len(ids)} runs, {len(chosen)} forecast by the model and the rule from their folds' past")
    if len(chosen) < 10:
        say("pass mark: not readable")
        return
    logs = {m: [math.log(runs[i][m]) for i in chosen] for m in metrics}
    centre = {m: (st.fmean(v), st.pstdev(v) or 1) for m, v in logs.items()}
    z = lambda m, x: (math.log(max(x, 1e-9)) - centre[m][0]) / centre[m][1]
    front = {i for i in chosen if not any(all(runs[j][m] <= runs[i][m] for m in metrics)
                                          and any(runs[j][m] < runs[i][m] for m in metrics) for j in chosen)}
    say(f"  {len(front)} runs on the actual front")
    rows, on, regrets, rule_regrets, chance = [], 0, [], [], []
    for k in range(WEIGHTS):
        w = k / (WEIGHTS - 1)                              # the weight on time
        score = lambda vals: w * z(c["minutes"], vals[0]) + (1 - w) * z(c["energy"], vals[1])
        actual = {i: score((runs[i][c["minutes"]], runs[i][c["energy"]])) for i in chosen}
        best = min(actual.values())
        pick = min(chosen, key=lambda i: score(model[i]))
        by_rule = min(chosen, key=lambda i: score(rule[i]))
        on += pick in front
        regrets.append(actual[pick] - best)
        rule_regrets.append(actual[by_rule] - best)
        chance.append(st.fmean(actual.values()) - best)
        say(f"  weight on time {w:.1f}: the model's choice {runs[pick][c['minutes']]:.1f} min "
            f"{runs[pick][c['energy']]:.1f} kWh ({scale(pick):g}), regret {regrets[-1]:.2f}"
            f"{', on the front' if pick in front else ''}; the rule's regret {rule_regrets[-1]:.2f}; "
            f"random {chance[-1]:.2f}")
    say(f"mean regret: the model {st.fmean(regrets):.2f}, the rule {st.fmean(rule_regrets):.2f}, random "
        f"{st.fmean(chance):.2f}; the model's choice on the front at {on} of {WEIGHTS} weights")
    passed = on >= 8 and st.fmean(regrets) < st.fmean(chance) / 2
    say(f"pass mark on the front at 8 or more and under half random's regret: {'passed' if passed else 'not passed'}")


MODES = {"energy": energy, "scores": scores, "choice": choice}
WAYS = {"others": lambda M, c, say: choice(M, c, say, others=True)}          # choice's variant


def main(dataset, mode, how=None):
    if dataset not in SOURCES or mode not in MODES or (how and (how not in WAYS or mode != "choice")):
        sys.exit(f"tradeoff: one of {', '.join(SOURCES)}, then {' or '.join(MODES)}, and choice's "
                 f"{' or '.join(WAYS)} or nothing")
    M = business.load_model(dataset)
    with across("tradeoff.txt", f"{dataset} {mode}" + (f" {how}" if how else ""),
                [f"{d} {k}" for d in SOURCES for k in MODES]):
        (WAYS[how] if how else MODES[mode])(M, {**SOURCES[dataset], "dataset": dataset},
                                            lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
