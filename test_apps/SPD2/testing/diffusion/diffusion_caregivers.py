"""Diffusion across agents: an adopted practice (simulation.fluids: the balanced fluid, at its step, by the agent
giving it) spreading through the agents who share projects. Each giver's share of balanced in each year band
(simulation.outcomes band), givers with STAYS or more projects in the band; the high adopters of a band, those whose
share is HIGH or more. A giver is exposed in a band where a project of theirs names an agent (a physician, say) who in
that band also shares a project given by a high adopter other than them. Over the givers with a share in a band and
the next: the change in their share, exposed against not, against the exposure labels shuffled among them (SHUFFLES
times), the share of shuffles with a gap as large (p).

The contacts are read by contacts(), the bottleneck test's too.

   py -m testing.diffusion.diffusion_caregivers <dataset>|all     writes the dataset's section of
                                                           data/prospectingclaude/diffusion-caregivers.txt"""

import random
import sys

from simulation import across
from simulation.fluids import FLUIDS, given, giver
from simulation.outcomes import band, load

STAYS, HIGH, SHUFFLES = 3, 0.5, 1000


def contacts(M, dataset, practice=None):
    """The givers' shares and their contacts by band: (bands, share {giver: {band: share}}, exposed {giver: {band:
       bool}}, neighbours {giver: {band: set of agents}}). practice: {project: 1 adopted, 0 not}, the balanced fluid
       where none is given (testing.diffusion.transfusion's restrictive threshold, say)."""
    fluid, who = practice if practice is not None else given(M, dataset), giver(M, dataset)
    named = {}                                           # project: every agent its records name
    for r in M["trace"]:
        if r.agents:
            named.setdefault(r.project, set()).update(r.agents)
    of = {p: band(M, dataset, p) for p in fluid if p in who and band(M, dataset, p)}
    bands = sorted(set(of.values()))
    stays = {}                                           # giver: band: [adopted]
    for p, b in of.items():
        stays.setdefault(who[p], {}).setdefault(b, []).append(fluid[p])
    share = {a: {b: sum(v) / len(v) for b, v in bs.items() if len(v) >= STAYS} for a, bs in stays.items()}
    high = {b: {a for a in share if share[a].get(b, 0) >= HIGH} for b in bands}
    by_agent = {}                                        # band: agent: the givers of its projects
    neighbours = {}
    for p, b in of.items():
        for n in named.get(p, ()) - {who[p]}:
            by_agent.setdefault(b, {}).setdefault(n, set()).add(who[p])
            neighbours.setdefault(who[p], {}).setdefault(b, set()).add(n)
    exposed = {a: {b: any((by_agent[b].get(n, set()) & high[b]) - {a} for n in neighbours.get(a, {}).get(b, ()))
                   for b in bands} for a in share}
    return bands, share, exposed, neighbours


def run(dataset, say, practice=None, one=None):
    """practice and its name (see contacts): the balanced fluid where none is given."""
    M = load(dataset)
    bands, share, exposed, _ = contacts(M, dataset, practice(M, dataset) if practice else None)
    rows = [(exposed[a][b], share[a][c] - share[a][b]) for a in share for b, c in zip(bands, bands[1:])
            if b in share[a] and c in share[a]]
    one = one or FLUIDS[dataset]["names"][0]
    if sum(e for e, _ in rows) < 3 or sum(not e for e, _ in rows) < 3:
        say(f"{dataset}: {len(rows)} givers with {STAYS}+ projects in a band and the next, {sum(e for e, _ in rows)} "
            f"exposed: too few")
        return
    gap = lambda rs: (lambda a, b: sum(a) / len(a) - sum(b) / len(b))([d for e, d in rs if e], [d for e, d in rs if not e])
    real, labels, rng, beat = gap(rows), [e for e, _ in rows], random.Random(0), 0
    for _ in range(SHUFFLES):
        rng.shuffle(labels)
        beat += gap(list(zip(labels, [d for _, d in rows]))) >= real
    say(f"{dataset}: {len(rows)} giver-bands with {STAYS}+ projects in a band and the next ({sum(labels)} exposed to a "
        f"high adopter, {one} share {HIGH:.0%}+); change in {one} share by the next band, exposed less not, "
        f"{real:+.3f}; shuffled exposure as large in {beat} of {SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f})")


def main(which):
    for dataset in FLUIDS:
        if which in ("all", dataset):
            with across("diffusion-caregivers.txt", dataset, list(FLUIDS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
