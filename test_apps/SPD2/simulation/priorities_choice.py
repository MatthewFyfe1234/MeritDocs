"""Whether priorities direct a choice of agents, and the choice delivers them (2026-12-18). Each step's agents are read on
two things at once (TWO: the metric and a second metric, or the project's outcome), on the same project steps: the
residuals against the model's forecast (simulation.outcomes), the outcome less its expected value among like cases.
On the first random half of the projects each agent's effect on either (the median residual, the mean outcome), shrunk
towards none by PULL, is set against the step's other agents and scaled; w the weight on the metric, 1 - w on the
second, the best quarter of the step's agents is chosen, at steps with LEAST agents or more.

   together     the rank correlation across agents of the effect on the metric in one half with that on the second in
                the other: above zero the best at one are the best at both, below it they trade off, near zero the
                priorities choose between them freely
   delivered    in the second half, the chosen agents' effects less all the ranked agents' at their steps, on the
                metric and on the second thing, for each w, with what the first half forecast
   directed     what choosing by the metric alone delivers on it over choosing by the second alone, and the other way

Agents with MIN project steps or more in the first half and MIN // 2 in the second; 95% intervals over the agents
resampled, the choice held. What agents did, not what reassigning work would do. "own" and "splits=<n>" (2026-12-22,
after a review) as in simulation.effects_hold: the agents' own pull on the forecast taken out in each half, and
together and directed on n random halves with the median and range. Pass mark for both: together and directed keep
their signs where the plain run's interval is clear of zero.

   py -m simulation.priorities_choice <dataset>|all [own] [splits=<n>]     writes the dataset's section (with the
                                                        variant named) of data/prospectingclaude/priorities-choice.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.matching_gain import PULL
from simulation.outcomes import (MEASURED, MIN, expected_outcome, half, load, options, outcome, own_pulls, residuals,
                                 salted, spread_of, variant)
from simulation.scoring import interval, shown, spearman

WEIGHTS, LEAST, BOOT = (1.0, 0.75, 0.5, 0.25, 0.0), 4, 1000
OUTCOME = "outcome"
TWO = {"washington": "labour hours", "nyc-trees": "cost", "sf-buildings": OUTCOME, "scales": OUTCOME,
       "taipei": OUTCOME, "mimic-iv-hospital": OUTCOME,
       "msha": OUTCOME, "hot": OUTCOME, "moodle": OUTCOME,      # their outcomes from 2026-12-22
       # (2026-12-23) the comeback; LLM production its low scores (before the hub's models, MLPerf's evaluation
       # rounds at Train)
       "cincinnati-fleet": OUTCOME, "llm-training": OUTCOME}


def effects_of(rows, second_mean, split=half):
    """{(step, agent): ((metric, second) in the first half, (metric, second) in the second half)}, rows
       [(project, step, agent, metric's residual, second's)]."""
    by = {}
    for p, s, who, a, b in rows:
        by.setdefault((s, who), ([], []))[0 if split(p) else 1].append((a, b))
    mid = st.mean if second_mean else st.median
    read = lambda v: (st.median(x[0] for x in v), mid([x[1] for x in v]))
    out = {}
    for k, (one, two) in sorted(by.items()):
        if len(one) >= MIN and len(two) >= MIN // 2:
            pull = len(one) / (len(one) + PULL)
            out[k] = (tuple(pull * x for x in read(one)), read(two))
    steps = {}
    for s, who in out:
        steps.setdefault(s, []).append(who)
    out = {k: v for k, v in out.items() if len(steps[k[0]]) >= LEAST}
    # each less its step's mean over the ranked agents, in both halves
    mean = {s: [[st.mean(out[(s, w)][h][m] for w in who) for m in (0, 1)] for h in (0, 1)]
            for s, who in steps.items() if len(who) >= LEAST}
    return {k: tuple(tuple(v[h][m] - mean[k[0]][h][m] for m in (0, 1)) for h in (0, 1)) for k, v in out.items()}


def chosen(eff, w):
    """The best quarter of each step's agents at weight w on the metric, {(step, agent)}."""
    scale = [st.pstdev([v[0][m] for v in eff.values()]) or 1.0 for m in (0, 1)]
    score = lambda k: w * eff[k][0][0] / scale[0] + (1 - w) * eff[k][0][1] / scale[1]
    steps = {}
    for k in eff:
        steps.setdefault(k[0], []).append(k)
    return {k for ks in steps.values() for k in sorted(ks, key=score)[:max(1, len(ks) // 4)]}


def rows_of(dataset):
    """[(project, step, agent, the metric's residual, the second's)] of a dataset."""
    M, second = load(dataset), TWO[dataset]
    res = residuals(M, dataset)
    if second == OUTCOME:
        out = outcome(M, dataset)
        exp = expected_outcome(M, dataset, out)
        rows = [(p, s, who, e, out[p] - exp[p]) for p, s, who, e in res if p in out]
    else:
        other = {(p, s, who): e for p, s, who, e in residuals(M, dataset, f"{dataset} {second}", metric=second)}
        rows = [(*x, other[tuple(x[:3])]) for x in res if tuple(x[:3]) in other]
    return rows


def own_rows(rows, split, both):
    """rows with the agents' own pull on the forecast taken out in each half (simulation.outcomes own_pulls), of the
       metric's residual and, where both, the second's too; a row left out where either is."""
    pulls = []                                           # [{(first half, step, agent): pull}] for each residual moved
    for k in ((3, 4) if both else (3,)):
        got = {}
        for h, keep in ((True, split), (False, lambda p: not split(p))):
            got.update({(h, *key): v for key, v in own_pulls([(r[0], r[1], r[2], r[k]) for r in rows], keep).items()})
        pulls.append(got)
    out = []
    for p, s, who, a, b in rows:
        moved = [f.get((split(p), s, who)) for f in pulls]
        if None not in moved:
            out.append((p, s, who, a + moved[0], b + moved[1] if both else b))
    return out


def headline(eff):
    """(together, the metric directed by it over by the second, the second directed by it over by the metric)."""
    ks = list(eff)
    together = None if len(ks) < 10 else (
        (spearman([eff[k][0][0] for k in ks], [eff[k][1][1] for k in ks]) or 0)
        + (spearman([eff[k][1][0] for k in ks], [eff[k][0][1] for k in ks]) or 0)) / 2
    by, other = chosen(eff, 1.0), chosen(eff, 0.0)
    mean = lambda pick, m: sum(eff[k][1][m] for k in pick) / len(pick)
    return together, mean(by, 0) - mean(other, 0), mean(other, 1) - mean(by, 1)


def run(dataset, say, own=False, splits=1):
    rows, second = rows_of(dataset), TWO[dataset]
    report(dataset, own_rows(rows, half, second != OUTCOME) if own else rows, MEASURED[dataset]["metric"], second,
           say, own)
    if splits > 1:
        got = []
        for k in range(splits):
            print(f"  split {k + 1} of {splits}", flush=True)
            split = salted(k)
            eff = effects_of(own_rows(rows, split, second != OUTCOME) if own else rows, second == OUTCOME, split)
            got.append(headline(eff) if len(eff) >= 2 * MIN else (None, None, None))
        parts = [spread_of(g[i] for g in got) for i in range(3)]
        text = lambda v, f: f"{f(v[0])} ({f(v[1])} to {f(v[2])})" if v else "-"
        say(f"  over {splits} random halves, median (range): together {text(parts[0], shown)}; directed, the metric "
            f"{text(parts[1], lambda x: f'{x:+.3f}')}, the second {text(parts[2], lambda x: f'{x:+.3f}')} (in its "
            f"units, below zero the choice by it better)")


def report(dataset, rows, metric, second, say, own=False):
    eff = effects_of(rows, second == OUTCOME)
    if len(eff) < 2 * MIN:
        say(f"{dataset}: {len(eff)} agents at a step with {MIN}+ and {MIN // 2}+ in the halves, too few")
        return
    tell = (lambda m, x: f"{math.exp(x) - 1:+.0%}" if m == 0 or second != OUTCOME else f"{100 * x:+.1f} points")
    by = {}                                              # agent: its (step, agent)s
    for k in eff:
        by.setdefault(k[1], []).append(k)
    cases = [by[a] for a in sorted(by)]
    flat = lambda cs: [k for c in cs for k in c]

    def given(pick, m, h=1):
        """A measure: the picked agents' mean effect on m, read in half h."""
        return lambda cs: (lambda v: sum(v) / len(v) if v else None)([eff[k][h][m] for k in flat(cs) if k in pick])

    def told(m, measure):
        span = interval(cases, measure, draws=BOOT)
        return f"{tell(m, measure(cases))} ({tell(m, span[0])} to {tell(m, span[1])})"
    together = lambda cs: (lambda ks: None if len(ks) < 10 else (
        (spearman([eff[k][0][0] for k in ks], [eff[k][1][1] for k in ks]) or 0)
        + (spearman([eff[k][1][0] for k in ks], [eff[k][0][1] for k in ks]) or 0)) / 2)(flat(cs))
    span = interval(cases, together, draws=BOOT)
    say(f"{dataset}{', own pull taken out' if own else ''}: {len(eff)} agents at a step ({len(by)} agents, "
        f"{len({k[0] for k in eff})} steps), {metric} and "
        f"{second}; lower is better on both, 95% intervals")
    say(f"  together: {metric} in one half against {second} in the other {shown(together(cases))} ({shown(span[0])} to "
        f"{shown(span[1])})")
    picks = {w: chosen(eff, w) for w in WEIGHTS}
    for w in WEIGHTS:
        kept = len(picks[w] & picks[0.5]) / len(picks[w])
        say(f"  weight {w:.2f} on {metric}: delivered " + "; ".join(
            f"{name} {told(m, given(picks[w], m))}, forecast {tell(m, given(picks[w], m, 0)(cases))}"
            for m, name in ((0, metric), (1, second))) + f"; {kept:.0%} of them chosen at even weights too")

    def gap(m, a, b):
        one, two = given(picks[a], m), given(picks[b], m)
        return lambda cs: None if None in (one(cs), two(cs)) else one(cs) - two(cs)
    say(f"  directed: {metric} when chosen by it over when chosen by {second} {told(0, gap(0, 1.0, 0.0))}; {second} when "
        f"chosen by it over when chosen by {metric} {told(1, gap(1, 0.0, 1.0))}")


def main(which, *how):
    if which not in ("all", *TWO):
        sys.exit(f"priorities_choice: {which} is not one of {', '.join(TWO)}")
    own, splits = options(how)
    for dataset in TWO:
        if which in ("all", dataset):
            with across("priorities-choice.txt", f"{dataset} {variant(own, splits)}".strip(), list(TWO)):
                run(dataset, lambda s="": print(s, flush=True), own, splits)


if __name__ == "__main__":
    main(*sys.argv[1:])
