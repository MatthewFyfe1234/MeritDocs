"""What removing safeguards costs in scores (2026-12-23, a review): the hub's models flagged safeguards removed
   against the unflagged among like cases, each of the leaderboard's six scores, no forecast. Like cases share what is
   held (HOLDS): the base, the model's size band and the uploader, as the uploader goes with the flag (Cramér's V 0.50);
   then looser, to see how far the reading rests on few groups. In each group with both, the flagged models' median
   score less the unflagged's; the mean over the groups, in points, with its 95% interval, the groups resampled
   (scoring.interval). The flag is read from names and tags, a floor (RATIONALE.md).

   py -m testing.forecasting.safeguards_cost llm-training     writes its section of data/prospectingclaude/safeguards-cost.txt"""

import statistics as st
import sys

from simulation import across
from simulation.outcomes import SCORES, at_step, cut, described, load
from simulation.scoring import interval, median

SIZES = (3, 8, 14, 33, 70)                               # parameters, in billions
HOLDS = [("base, size, uploader", ("base", "size", "uploader")), ("base, size", ("base", "size")),
         ("size, uploader", ("size", "uploader")), ("size", ("size",))]


def run(dataset):
    M = load(dataset)
    who = at_step(M, "upload")
    score = {}
    for r in M["trace"]:
        if r.metric in SCORES and isinstance(r.value, (int, float)):
            score.setdefault(r.project, {})[r.metric] = r.value
    flag = {p: described(M, p, "model.safeguards removed") for p in score}
    keys = {p: {"base": described(M, p, "base.model"), "size": cut(described(M, p, "model.parameters"), SIZES),
                "uploader": who.get(p)} for p in score}
    print(f"{dataset}: {sum(v == 'yes' for v in flag.values())} of {len(flag)} scored models flagged safeguards "
          f"removed; each score flagged less unflagged within like cases, the mean over groups in points (95%)")
    for label, held in HOLDS:
        groups = {}
        for p, f in flag.items():
            k = tuple(keys[p][h] for h in held)
            if f in ("yes", "no") and None not in k:
                groups.setdefault(k, {"yes": [], "no": []})[f].append(p)
        both = [g for g in groups.values() if g["yes"] and g["no"]]
        n = sum(len(g["yes"]) for g in both)
        print(f"  held {label}: {len(both)} groups with both, {n} flagged models in them")
        if len(both) < 5:
            print("    too few")
            continue
        for s in SCORES:
            gaps = []
            for g in both:
                yes = [score[p][s] for p in g["yes"] if s in score[p]]
                no = [score[p][s] for p in g["no"] if s in score[p]]
                if yes and no:
                    gaps.append(median(yes) - median(no))
            if len(gaps) < 5:
                print(f"    {s}: too few")
                continue
            lo, hi = interval(gaps, st.mean)
            print(f"    {s}: {st.mean(gaps):+.2f} points ({lo:+.2f} to {hi:+.2f}), {len(gaps)} groups")


def main(which):
    with across("safeguards-cost.txt", which, ["llm-training"]):
        run(which)


if __name__ == "__main__":
    main(sys.argv[1])
