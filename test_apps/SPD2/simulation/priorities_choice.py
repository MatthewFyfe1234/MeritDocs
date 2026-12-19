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
resampled, the choice held. What agents did, not what reassigning work would do.

   py -m simulation.priorities_choice <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/priorities-choice.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.matching_gain import PULL
from simulation.outcomes import MEASURED, MIN, expected_outcome, half, load, outcome, residuals
from simulation.scoring import interval, shown, spearman

WEIGHTS, LEAST, BOOT = (1.0, 0.75, 0.5, 0.25, 0.0), 4, 1000
OUTCOME = "outcome"
TWO = {"washington": "labour hours", "nyc-trees": "cost", "sf-buildings": OUTCOME, "scales": OUTCOME,
       "taipei": OUTCOME, "mimic-iv-hospital": OUTCOME}


def effects_of(rows, second_mean):
    """{(step, agent): ((metric, second) in the first half, (metric, second) in the second half)}, rows
       [(project, step, agent, metric's residual, second's)]."""
    by = {}
    for p, s, who, a, b in rows:
        by.setdefault((s, who), ([], []))[0 if half(p) else 1].append((a, b))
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


def run(dataset, say):
    M, second = load(dataset), TWO[dataset]
    res = residuals(M, dataset)
    if second == OUTCOME:
        out = outcome(M, dataset)
        exp = expected_outcome(M, dataset, out)
        rows = [(p, s, who, e, out[p] - exp[p]) for p, s, who, e in res if p in out]
    else:
        other = {(p, s, who): e for p, s, who, e in residuals(M, dataset, f"{dataset} {second}", metric=second)}
        rows = [(*x, other[tuple(x[:3])]) for x in res if tuple(x[:3]) in other]
    report(dataset, rows, MEASURED[dataset]["metric"], second, say)


def report(dataset, rows, metric, second, say):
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
    say(f"{dataset}: {len(eff)} agents at a step ({len(by)} agents, {len({k[0] for k in eff})} steps), {metric} and "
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


def main(which):
    if which not in ("all", *TWO):
        sys.exit(f"priorities_choice: {which} is not one of {', '.join(TWO)}")
    for dataset in TWO:
        if which in ("all", dataset):
            with across("priorities-choice.txt", dataset, list(TWO)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
