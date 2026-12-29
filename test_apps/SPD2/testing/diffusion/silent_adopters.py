"""Whether a break in an agent's own work gives away that it took up a practice without declaring it (2026-12-20), for
TBP's undeclared adopters, at larger gains than testing.planted.credit_planted tried (18% of the time).

The same step and planting as there: the variant recorded once 40% of the step's records are in, half the active agents
adopting it, each at a date of its own over the next 30%, a third of them silent; an adopter's work takes each of GAINS
less (in log) from then on. Every agent who declares nothing is read, less the period's level among work without the
variant, two ways:

   at the recording   the t of its work after the variant was recorded against its work before
   at any date        the largest such t over every date from the recording on with LEAST records each side

An agent is flagged beyond the value that flags 5% of those who never adopted, over all the worlds, so an agent's usual
drift is allowed for. The share of silent adopters flagged then, 5% by chance; and of the agents flagged, the share who
had adopted, with one silent adopter to about three who never did.

   py -m testing.diffusion.silent_adopters <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/silent-adopters.txt"""

import math
import random
import sys

from simulation import across
from testing.planted.credit_planted import DATASETS, PERIODS, busiest
from simulation.progress import Progress

WORLDS, GAINS, LEAST, RATE = 300, (0.18, 0.3, 0.5, 0.7), 5, 0.05      # GAINS as shares of the time


def breaks(v, start):
    """(the t at the recording, the largest t at any date from it on), positive where the later work is quicker; v
       [(place, value)] in order."""
    total, squares = [0.0], [0.0]
    for _, x in v:
        total.append(total[-1] + x)
        squares.append(squares[-1] + x * x)
    n = len(v)

    def t(k):
        a, b = total[k] / k, (total[n] - total[k]) / (n - k)
        va = (squares[k] - k * a * a) / (k - 1)
        vb = (squares[n] - squares[k] - (n - k) * b * b) / (n - k - 1)
        se = math.sqrt(max(va / k + vb / (n - k), 1e-12))
        return (a - b) / se
    first = sum(k < start for k, _ in v)
    return t(first), max(t(k) for k in range(first, n - LEAST + 1))


def run(dataset, say):
    s, at, active, start = busiest(dataset)
    if len(active) < 10:
        say(f"{dataset}: {len(active)} agents across the dates at {s}, too few")
        return
    n, mine = len(at), {}
    for k, (who, _) in enumerate(at):
        mine.setdefault(who, []).append(k)
    say(f"{dataset}, {s}: {n} records, {len(active)} active agents, {len(active) // 2} adopting, "
        f"{len(active) // 2 // 3} of them silent; {WORLDS} worlds for each gain")
    bar = Progress(f"{dataset} worlds", len(GAINS) * WORLDS)
    for share in GAINS:
        gain, found = math.log(1 - share), {True: [], False: []}
        for w in range(WORLDS):
            bar.step()
            rng = random.Random(f"silent {w}")
            adopt = rng.sample(active, len(active) // 2)
            when = {a: start + rng.random() * 0.3 * n for a in adopt}
            silent = set(adopt[:len(adopt) // 3])
            y = [e + (gain if who in when and k >= when[who] else 0.0) for k, (who, e) in enumerate(at)]
            sums = [[0.0, 0] for _ in range(PERIODS)]
            for k, (who, _) in enumerate(at):
                if not (who in when and who not in silent and k >= when[who]):       # not declared as the variant's
                    one = sums[k * PERIODS // n]
                    one[0] += y[k]
                    one[1] += 1
            level = [a / b if b else 0.0 for a, b in sums]
            for a in active:
                if a not in when or a in silent:
                    found[a in silent].append(breaks([(k, y[k] - level[k * PERIODS // n]) for k in mine[a]], start))
        cells = []
        for j, name in enumerate(("at the recording", "at any date")):
            never = sorted(x[j] for x in found[False])
            limit = never[min(len(never) - 1, math.ceil((1 - RATE) * len(never)))]
            hit, miss = (sum(x[j] > limit for x in found[k]) for k in (True, False))
            cells.append(f"{name} {hit / len(found[True]):.0%} of silent adopters flagged, "
                         f"{hit / (hit + miss) if hit + miss else 0:.0%} of those flagged had adopted")
        say(f"  a gain of {share:.0%} of the time: " + "; ".join(cells))


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"silent_adopters: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("silent-adopters.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
