"""The product against its specification (2026-12-30, data/taipei/testing-ideas.md, SPD: Metrics beyond time). The
floor area as built (the occupancy permit's floors) against the area the permit states (testing.sources.taipei.source):
a building more than DIFFER off it delivered other than specified, a quality outcome beside the days.

   agents    whether it is the agents': each designer's and contractor's share of buildings off their permit, in one
             random half of the buildings (simulation.outcomes salted) against the other, the rank correlation over
             those with LEAST or more in each half, against SHUFFLES worlds with the outcome dealt among the
             buildings of each year: the share of worlds as high (p)
   days      whether a building delivered off its permit is one that ran over: Build against its forecast, within
             the permit's area and off it (testing.sources.taipei.source compare)

   py -m testing.sources.taipei.as_built taipei     writes data/taipei/prospectingclaude/as-built.txt"""

import random
import sys
from collections import defaultdict

import business
from simulation import results
from simulation.outcomes import salted
from simulation.scoring import spearman
from testing.sources.taipei.source import compare, extras

DATASET = "taipei"
DIFFER = 0.05
LEAST = 5
SHUFFLES = 200


def persistence(off, agent):
    """The rank correlation between halves of the agents' shares off the permit, over agents with LEAST in each."""
    shares = defaultdict(lambda: ([], []))
    for p, a in agent.items():
        if p in off:
            shares[a][int(salted(0)(p))].append(off[p])
    kept = [(sum(x) / len(x), sum(y) / len(y)) for x, y in shares.values() if len(x) >= LEAST and len(y) >= LEAST]
    return (spearman([x for x, _ in kept], [y for _, y in kept]) if len(kept) >= 5 else None), len(kept)


def main(*_):
    M = business.load_model(DATASET)
    x = extras()
    off = {p: abs(v["built"] / v["permitted"] - 1) > DIFFER for p, v in x.items()
           if p in M["selections"] and v["permitted"] and v["built"]}
    agent = {"designer": {}, "contractor": {}}
    year = {}
    for r in M["trace"]:
        if r.project in off and r.agents:
            if r.step == "apply":
                agent["designer"][r.project] = next(iter(r.agents))
            elif r.step == "build":
                agent["contractor"][r.project] = next(iter(r.agents))
        if r.project in off and r.step == "start" and r.time:
            year[r.project] = str(r.time)[:4]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"taipei: floor area as built more than {DIFFER:.0%} off the permit's on {sum(off.values())} of {len(off)} "
        "buildings")
    by_year = defaultdict(list)
    for p in off:
        by_year[year.get(p)].append(p)
    rng = random.Random(0)
    for kind, who in agent.items():
        rho, n = persistence(off, who)
        if rho is None:
            say(f"  {kind}s: {n} with {LEAST}+ in each half, too few")
            continue
        high = 0
        for k in range(SHUFFLES):
            if k % 50 == 0:
                print(f"  {kind}s, world {k + 1} of {SHUFFLES}", file=sys.stderr, flush=True)
            fake = {}
            for ps in by_year.values():
                v = [off[p] for p in ps]
                rng.shuffle(v)
                fake.update(zip(ps, v))
            r, _ = persistence(fake, who)
            high += r is not None and r >= rho
        say(f"  {kind}s ({n} with {LEAST}+ in each half): their share off the permit, one half against the other, "
            f"rank correlation {rho:+.2f}; {high} of {SHUFFLES} worlds with the outcome dealt within years as high")
    compare(M, "build", {p: "off the permit" if o else "as permitted" for p, o in off.items()},
            ("as permitted", "off the permit"), say)
    (results(DATASET) / "as-built.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
