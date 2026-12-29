"""A base's scores against its models' (2026-12-23, a review): whether a base's recorded results bear on the models made
   from it at all, before reading whether the forecast uses them. No forecast: for each of the leaderboard's six
   scores, the hub's models whose base carries that score (known by the day the model was submitted; a merge's bases
   averaged), the rank and the plain correlation of the base's score with the model's, with a 95% interval, the
   models resampled (scoring.interval); and how many models have such a base.

   UGI's five scores the same way (2026-12-29), its bases scored by UGI by the model's test.

   py -m testing.forecasting.base_scores llm-training|ugi     writes its section of data/prospectingclaude/base-scores.txt"""

import statistics as st
import sys

from simulation import across
from simulation.outcomes import SCORES, load
from simulation.scoring import interval


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    for k, i in enumerate(order):
        r[i] = float(k)
    return r


def pearson(pairs):
    x, y = zip(*pairs)
    return st.correlation(x, y) if len(set(x)) > 1 and len(set(y)) > 1 else None


def spearman(pairs):
    x, y = zip(*pairs)
    return pearson(list(zip(ranks(list(x)), ranks(list(y)))))


SCORED = {"llm-training": SCORES, "ugi": ["W/10", "W/10-Direct", "W/10-Adherence", "UGI", "NatInt"]}


def run(dataset):
    M = load(dataset)
    SCORES = SCORED[dataset]
    own = {}
    for r in M["trace"]:
        if r.metric in SCORES and isinstance(r.value, (int, float)):
            own.setdefault(r.project, {})[r.metric] = r.value
    based = {}                                           # model -> {score: its bases' mean}
    for p in own:
        bases = [i for i in M["selections"][p].instances.values() if i.node == "base"]
        for s in SCORES:
            got = [float(i.values[s]) for i in bases if i.values.get(s) is not None]
            if got:
                based.setdefault(p, {})[s] = st.mean(got)
    named = sum(any(i.node == "base" for i in M["selections"][p].instances.values()) for p in own)
    print(f"{dataset}: {len(own)} models scored, {named} naming a base, {len(based)} with a base scored by their "
          f"submission; the base's score against the model's")
    for s in SCORES:
        pairs = [(based[p][s], own[p][s]) for p in based if s in based[p] and s in own[p]]
        if len(pairs) < 20:
            print(f"  {s}: {len(pairs)} models, too few")
            continue
        r, rho = pearson(pairs), spearman(pairs)
        lo, hi = interval(pairs, spearman)
        gain = st.median(y - x for x, y in pairs)
        print(f"  {s}: {len(pairs)} models; rank correlation {rho:+.2f} ({lo:+.2f} to {hi:+.2f}), plain {r:+.2f}; "
              f"the model less its base, median {gain:+.2f} points")


def main(which):
    with across("base-scores.txt", which, list(SCORED)):
        run(which)


if __name__ == "__main__":
    main(sys.argv[1])
