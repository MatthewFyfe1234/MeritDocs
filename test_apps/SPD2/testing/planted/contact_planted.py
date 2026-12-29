"""Spread through contact planted in a dataset's real network of clients and firms (2026-12-22): what the contact tests'
nulls could have caught (testing.diffusion.contract_spread in Washington; the hospital's caregivers, too few pairs). Each
project's client (the agent of the client's step) and its firms (every other step's agents), in order of the projects'
first records, as contract_spread reads them; the real links, so the real number of contacts. A made-up way is
planted: a client not yet using it takes it up at a project with the chance BASE, and BASE plus each of LIFTS where
it is exposed (a firm of its earlier projects having worked on the way for another client), and keeps to it after.

Read as contract_spread reads it: taken up exposed against not, within strata of the year, the client's kind and its
earlier projects, against each project's firms dealt among the year's projects (SHUFFLES times). Over WORLDS worlds of
each lift: the share of clients who took the way up, the difference read, and the share of worlds where p is 0.05 or
under.

Pass mark, fixed before the first run: with no lift the spread found in 10% of worlds or fewer; the lift found in 80%
or more of worlds is the smallest the real nulls rule out.

   py -m testing.planted.contact_planted <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/contact-planted.txt"""

import random
import statistics as st
import sys

from simulation import across
from testing.diffusion.contract_spread import difference, exposures
from simulation.outcomes import at_step, described, first, load
from simulation.progress import Progress

WORLDS, SHUFFLES, BASE = 20, 100, 0.01
LIFTS = (0.0, 0.02, 0.05, 0.10, 0.20)
WAY = "planted"
# (the client's step; the client's kind, a root descriptor or None; the client's own steps)
CONTACT = {"washington": ("bid", "agency category", ("bid", "close")),
           "taipei": ("apply", None, ("apply",)),           # the designer, and the contractors it worked with
           # the hub's uploader, and the bases' makers at its method's step (2026-12-23); not the leaderboard's one
           # scorer, who meets every model
           "llm-training": ("upload", None, ("upload", "leaderboard"))}


def plant(projects, firms, lift, rng):
    """The projects with the way planted, [(project, year, client, kind, way or None)], exposure kept as
       contract_spread.exposures keeps it."""
    used, met, has, of, exposed, out = set(), {}, {}, {}, set(), []
    for p, year, c, kind in projects:                    # exposed by its earlier projects' firms, as read
        if c not in used and rng.random() < BASE + (lift if c in exposed else 0.0):
            used.add(c)
        for f in firms.get(p, ()):
            if f not in has.setdefault(c, set()):
                has[c].add(f)
                of.setdefault(f, set()).add(c)
                if met.get(f, set()) - {c}:
                    exposed.add(c)
        w = WAY if c in used else None
        if w:
            for f in firms.get(p, ()):
                if c not in met.setdefault(f, set()):
                    met[f].add(c)
                    exposed.update(a for a in of[f] if a != c and a not in used)
        out.append((p, year, c, kind, w))
    return out


def run(dataset, say):
    M = load(dataset)
    step, kind, own = CONTACT[dataset]
    client, time = at_step(M, step), first(M)
    firms = {}
    for r in M["trace"]:
        if r.agents and r.step not in own and r.project in client:
            firms.setdefault(r.project, set()).update(a for a in r.agents if a != client[r.project])
    projects = [x[1:] for x in sorted((time[p], p, time[p][:4], c, described(M, p, kind) if kind else None)
                                      for p, c in client.items() if p in time)]
    years = {}
    for p, y, *_ in projects:
        years.setdefault(y, []).append(p)
    links = sum(len(v) for v in firms.values())
    say(f"{dataset}: {len(projects)} projects of {len({x[2] for x in projects})} clients, {links} links to "
        f"{len({f for v in firms.values() for f in v})} firms; a way taken up at {BASE:.0%} a project, more where "
        f"exposed; {WORLDS} worlds each, {SHUFFLES} shuffles")
    bar = Progress(f"{dataset} worlds", len(LIFTS) * WORLDS)
    found = {}
    for lift in LIFTS:
        reads, hits, took = [], [], []
        for w in range(WORLDS):
            bar.step()
            rng = random.Random(f"{dataset} {lift} {w}")
            made = plant(projects, firms, lift, rng)
            real, _ = difference(exposures(made, firms, WAY))
            if real is None:
                continue
            far = 0
            for _ in range(SHUFFLES):
                dealt = {}
                for ps in years.values():
                    sets = [firms.get(p, set()) for p in ps]
                    rng.shuffle(sets)
                    dealt.update(zip(ps, sets))
                got, _ = difference(exposures(made, dealt, WAY))
                far += got is not None and abs(got) >= abs(real)
            reads.append(real)
            hits.append((far + 1) / (SHUFFLES + 1) <= 0.05)
            took.append(len({c for _, _, c, _, x in made if x}) / len({x[2] for x in made}))
        found[lift] = sum(hits) / len(hits) if hits else None
        say(f"  {100 * lift:.0f} points more where exposed: {100 * st.fmean(took):.0f}% of clients took it up; read "
            f"{st.fmean(reads):+.1f} points; found (p 0.05 or under) in {found[lift]:.0%} of {len(hits)} worlds"
            if hits else f"  {100 * lift:.0f} points: nothing to read")
    smallest = next((lift for lift in LIFTS[1:] if (found.get(lift) or 0) >= 0.8), None)
    ok = found.get(0.0) is not None and found[0.0] <= 0.10
    say(f"  pass mark (no lift found in 10% of worlds or fewer): {'passed' if ok else 'not passed'}; the smallest lift "
        f"found in 80%+: {'none tried' if smallest is None else f'{100 * smallest:.0f} points'}")


def main(which):
    if which not in ("all", *CONTACT):
        sys.exit(f"contact_planted: {which} is not one of {', '.join(CONTACT)}")
    for dataset in CONTACT:
        if which in ("all", dataset):
            with across("contact-planted.txt", dataset, list(CONTACT)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
