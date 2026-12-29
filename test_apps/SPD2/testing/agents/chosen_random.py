"""Choosing on the trace where assignment is random (2026-12-21), the nearest the sources come to the trace used to decide.
The courts' district judges are drawn at random for each case (testing.agents.assignment_balance), so which judge a later case
gets is a coin toss, and the later cases of the judges the trace ranks best are like the rest in all but the judge: the
difference between them is what choosing by the trace would have bought, not an easier caseload.

Each case's time against the model's forecast: the mean over its steps of log(actual / forecast) (simulation.outcomes
residuals, every step, whoever did it), its judge the one assigned at ASSIGNED, kept even where the case was later
reassigned (the draw is what is random). Cases split at the median filing date. Judges with MIN or more earlier cases
ranked by the model from the earlier cases' records, each judge's rating at the steps naming it (simulation.outcomes
ratings, their mean; 2026-12-28, before, the earlier cases' mean residual shrunk by 10 cases); the best quarter chosen.

   gain      the chosen judges' later cases against the other ranked judges' later cases, the mean residual's
             difference as a percentage of time; p by permutation, the later cases' judges shuffled among them
             (PERMUTATIONS), valid as the draw made them exchangeable
   balance   the same split on the case type at filing: the total variation distance between the two groups' case
             types, against the same permutations; a p well above 0.05 says the split is as random as the draw

Pass mark, fixed before the first run: the chosen judges' later cases at least 3% quicker against the forecast, p below
0.05, with the balance p above 0.05. A gain without balance is not read as the judge's.

   py -m testing.agents.chosen_random <dataset>       scales; writes data/<dataset>/prospectingclaude/chosen-random.txt"""

import math
import random
import statistics as st
import sys

from simulation import results
from simulation.agent_view import units
from testing.agents.assignment_balance import ASSIGNED
from simulation.outcomes import MEASURED, at_step, load, over_steps, ratings, residuals, root

MIN, PERMUTATIONS, MARK = 20, 2000, 0.03


def main(dataset):
    if dataset not in ASSIGNED:
        sys.exit(f"chosen_random: {dataset} has no random assignment named (assignment_balance.ASSIGNED)")
    M = load(dataset)
    metric = MEASURED[dataset]["metric"]
    judge = at_step(M, ASSIGNED[dataset])
    filed = {}
    for p, _, _, t, _ in units(M, metric, field=None):
        if t:
            filed[p] = min(filed.get(p, t), t)
    by_case = {}
    for p, _, _, e in residuals(M, dataset, field=None):
        if p in judge and p in filed:
            by_case.setdefault(p, []).append(e)
    cases = sorted(by_case, key=lambda p: (filed[p], p))
    cut = filed[cases[len(cases) // 2]]
    early = [p for p in cases if filed[p] < cut]
    late = [p for p in cases if filed[p] >= cut]
    e = {p: st.fmean(v) for p, v in by_case.items()}
    record = {}
    for p in early:
        record.setdefault(judge[p], []).append(e[p])
    # the judges rated by the model on the earlier cases, at the steps naming them (simulation.outcomes ratings),
    # those with MIN or more earlier cases
    before = set(early)
    own = [(p, s, who, x) for p, s, who, x in residuals(M, dataset) if p in before and who == judge.get(p)]
    rated = over_steps(ratings(M, dataset, own, lambda p: p in before, MIN))
    ranked = {a: rated[a] for a, v in record.items() if len(v) >= MIN and a in rated}
    order = sorted(ranked, key=lambda a: (ranked[a], a))
    chosen = set(order[:max(1, len(order) // 4)])
    later = [p for p in late if judge[p] in ranked]
    say = []
    say.append(f"{dataset} {metric}: {len(cases)} cases with a judge drawn at {ASSIGNED[dataset]}, split at {cut[:10]}; "
               f"{len(ranked)} judges with {MIN}+ earlier cases, {len(chosen)} chosen; {len(later)} later cases of "
               f"ranked judges")
    if len(chosen) < 2 or len(later) < 50:
        say.append("  too few to read")
    else:
        labels = [judge[p] in chosen for p in later]
        values = [e[p] for p in later]
        kinds = [str(root(M, p).get("case type")) for p in later]

        def gain(flags):
            a = [v for v, f in zip(values, flags) if f]
            b = [v for v, f in zip(values, flags) if not f]
            return st.fmean(a) - st.fmean(b) if a and b else 0.0

        def tvd(flags):
            a = [k for k, f in zip(kinds, flags) if f]
            b = [k for k, f in zip(kinds, flags) if not f]
            return sum(abs(a.count(k) / len(a) - b.count(k) / len(b)) for k in set(kinds)) / 2 if a and b else 0.0

        seen, balance = gain(labels), tvd(labels)
        rng, g_hits, b_hits = random.Random(0), 0, 0
        shuffled = labels[:]
        for _ in range(PERMUTATIONS):
            rng.shuffle(shuffled)
            g_hits += abs(gain(shuffled)) >= abs(seen)
            b_hits += tvd(shuffled) >= balance
        p_gain, p_bal = (g_hits + 1) / (PERMUTATIONS + 1), (b_hits + 1) / (PERMUTATIONS + 1)
        n = sum(labels)
        quicker = 1 - math.exp(seen)
        say.append(f"  gain: the chosen judges' later cases (n {n}) {math.exp(seen) - 1:+.1%} against the forecast "
                   f"beside the other judges' (n {len(later) - n}); permutation p {p_gain:.3f}")
        say.append(f"  balance: case types differ by {balance:.3f} (total variation); permutation p {p_bal:.3f}")
        passed = quicker >= MARK and p_gain < 0.05 and p_bal > 0.05
        say.append(f"  pass mark (at least {MARK:.0%} quicker, p below 0.05, balance p above 0.05): "
                   f"{'passed' if passed else 'not passed'}")
    text = "\n".join(say)
    print(text, flush=True)
    (results(dataset) / "chosen-random.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
