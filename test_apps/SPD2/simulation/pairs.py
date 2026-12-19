"""Whether particular pairs of agents do better or worse together than their separate records give (2026-12-18). Each
project step's residual (simulation.outcomes) by an agent working with a partner, the agent of the step PARTNERS names
(Washington: the trade's firm and the prime; Taipei: the contractor and the designer; the courts: the judge and the
plaintiff's attorney), the two differing. Fitted together and taken out (simulation.learning apart): the agent's level
at the step, its level in the year, the partner's level, the step's level in the year and, where one is recorded, the
client's level. What is left is read between projects of the same pair:

   share    the part of what is left that the pair's projects have in common, the mean product of two different
            projects of a pair over the variance, pairs with two projects or more
   chance   the same with what is left dealt afresh among each step's records, the fit added back and fitted again
            (SHUFFLES times), as the fit alone pulls the share below zero; p, the shuffles reading as high
   spread   the pairs' standard deviation that the share beyond chance amounts to, in % of the metric
   found    the share of PLANTS worlds, dealt afresh with a pair spread of each of PLANTED added, read above 95% of
            the shuffles: what the test would have caught

   py -m simulation.pairs <dataset>|all     writes the dataset's section of data/prospectingclaude/pairs.txt"""

import math
import sys

import numpy as np

from simulation import across
from simulation.learning import apart, clipped, coded
from simulation.outcomes import at_step, first, load, residuals
from simulation.progress import Progress

SHUFFLES, PLANTS, PLANTED = 200, 40, (0.05, 0.1, 0.2)
# the partner's step, the steps read (None, every other) and the client's step, if any
PARTNERS = {"washington": ("start", None, "bid"), "taipei": ("apply", ("build",), None),
            "scales": ("complaint", ("mtd-ruling", "sj-ruling", "close"), None)}


class Pairs:
    """rows: [(project, step, agent, partner, year, client, residual)]."""

    def __init__(self, rows):
        self.y = np.array(clipped([r[-1] for r in rows]))
        step, self.steps = coded([r[1] for r in rows]), {}
        for k, s in enumerate(step.tolist()):
            self.steps.setdefault(s, []).append(k)
        self.steps = [np.array(v) for v in self.steps.values()]
        self.groups = [coded([key(r) for r in rows]) for key in (
            lambda r: (r[2], r[1]), lambda r: (r[2], r[4]), lambda r: r[3], lambda r: (r[1], r[4]), lambda r: r[5])]
        names = [(r[2], r[3]) for r in rows]
        self.pair = coded(names)
        both = {}                                        # (pair, project) -> the pair
        for k, r in zip(self.pair.tolist(), rows):
            both.setdefault((k, r[0]), k)
        self.unit, self.of = coded([(k, r[0]) for k, r in zip(self.pair.tolist(), rows)]), np.array(list(both.values()))
        self.left = apart(self.y, *self.groups)
        self.fit = self.y - self.left
        self.n = np.bincount(self.pair).astype(float)
        self.cross = self.n ** 2 - np.bincount(self.of, weights=np.bincount(self.unit).astype(float) ** 2)
        self.repeated = int((self.cross > 0).sum())

    def share(self, left):
        """The covariance between two projects of a pair, each pair weighed by its records, over the variance."""
        total = np.bincount(self.pair, weights=left) ** 2
        own = np.bincount(self.of, weights=np.bincount(self.unit, weights=left) ** 2)
        return float(((total - own) / self.n).sum() / (self.cross / self.n).sum() / left.var())

    def dealt(self, rng, spread=0.0):
        """The share with what is left dealt afresh within each step, a pair spread added where one is planted."""
        left = self.left.copy()
        for at in self.steps:
            left[at] = left[rng.permutation(at)]
        if spread:
            left = left + rng.normal(0, spread, len(self.n))[self.pair]
        return self.share(apart(self.fit + left, *self.groups))


def read(rows, shuffles=SHUFFLES, plants=0, label="pairs"):
    """(the Pairs, its share, the shuffled shares in order, p, {planted spread: how often found})."""
    P, rng = Pairs(rows), np.random.default_rng(0)
    real, bar = P.share(P.left), Progress(label, shuffles + plants * len(PLANTED))
    null = []
    for _ in range(shuffles):
        bar.step()
        null.append(P.dealt(rng))
    null.sort()
    p, high = (sum(x >= real for x in null) + 1) / (shuffles + 1), null[min(shuffles - 1, int(0.95 * shuffles))]
    found = {}
    for spread in PLANTED if plants else ():
        hits = 0
        for _ in range(plants):
            bar.step()
            hits += P.dealt(rng, spread) > high
        found[spread] = hits / plants
    return P, real, null, p, found


def run(dataset, say):
    M = load(dataset)
    step, kept, by = PARTNERS[dataset]
    partner, client, time = at_step(M, step), at_step(M, by) if by else {}, first(M)
    rows = [(p, s, who, partner[p], time[p][:4], client.get(p), e) for p, s, who, e in residuals(M, dataset)
            if s != step and (kept is None or s in kept) and p in time and p in partner and partner[p] != who]
    P, real, null, p, found = read(rows, plants=PLANTS, label=f"{dataset} pairs")
    chance = sum(null) / len(null)
    spread = math.sqrt(max(0.0, real - chance) * float(P.left.var()))
    say(f"{dataset}: {len(rows)} project steps by an agent with {step}'s agent, {len(P.n)} pairs, {P.repeated} with two "
        f"projects or more")
    say(f"  the pair's share of what their separate records leave: {real:+.3f}, by chance {chance:+.3f} "
        f"({null[int(0.025 * len(null))]:+.3f} to {null[int(0.975 * len(null)) - 1]:+.3f}), p {p:.3f}; a spread between "
        f"pairs of {math.exp(spread) - 1:.0%}")
    say("  would have been found, had pairs differed by " + ", ".join(
        f"{math.exp(s) - 1:.0%}: {x:.0%} of the time" for s, x in found.items()))


def main(which):
    if which not in ("all", *PARTNERS):
        sys.exit(f"pairs: no partner set for {which}; one of {', '.join(PARTNERS)}")
    for dataset in PARTNERS:
        if which in ("all", dataset):
            with across("pairs.txt", dataset, list(PARTNERS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
