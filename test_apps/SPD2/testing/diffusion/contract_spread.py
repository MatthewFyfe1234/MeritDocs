"""Spread through contact (2026-12-18): whether a client takes up a way of contracting after working with firms that
used it for other clients. Each project's way (SPREAD: Washington's contract type), its client (the agent of the
client's step) and its firms (the agents of every other step but the client's own). In order of the projects' first
records, a client not yet using a way is exposed at a project where a firm of its earlier projects had already worked
on that way for another client. Whether it uses the way then, exposed against not, the difference within strata of
the year, the client's kind (a root descriptor) and its earlier projects (1 to 2, 3 to 9, 10 or more), weighted by
their projects; against each project's firms dealt among the year's projects (SHUFFLES times), p the shuffles as far
from zero. Ways used by too few clients (under LEAST) and the commonest, which nearly every client uses from the start,
are not read. Firms that work together may share a market; the strata hold the year, the kind and the size only.

   py -m testing.diffusion.contract_spread <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/contract-spread.txt"""

import random
import sys

from simulation import across
from simulation.outcomes import at_step, described, first, load
from simulation.progress import Progress

SHUFFLES, LEAST = 200, 20
# (the way, a descriptor; the client's step; the client's kind; the client's own steps)
SPREAD = {"washington": ("contract type", "bid", "agency category", ("bid", "close"))}


def exposures(projects, firms, way):
    """[(stratum, exposed, used)] over the projects at risk, projects [(project, year, client, kind, its way)] in order,
       firms {project: its firms}."""
    used, met, has, of, count, out = set(), {}, {}, {}, {}, []
    exposed = set()                                      # clients exposed to the way
    for p, year, c, kind, w in projects:
        n = count.get(c, 0)
        if c not in used and n:
            out.append(((year, kind, 0 if n < 3 else 1 if n < 10 else 2), c in exposed, w == way))
        for f in firms.get(p, ()):                       # the client's firms, and what each brings
            if f not in has.setdefault(c, set()):
                has[c].add(f)
                of.setdefault(f, set()).add(c)
                if met.get(f, set()) - {c}:
                    exposed.add(c)
        if w == way:
            used.add(c)
            for f in firms.get(p, ()):
                if c not in met.setdefault(f, set()):
                    met[f].add(c)
                    exposed.update(a for a in of[f] if a != c and a not in used)
        count[c] = n + 1
    return out


def difference(rows):
    """The exposed less the unexposed rate within strata, weighted by the stratum's projects, in points; and counts."""
    cells = {}
    for k, e, u in rows:
        cells.setdefault(k, {True: [], False: []})[e].append(u)
    both = [(len(v[True]) + len(v[False]), sum(v[True]) / len(v[True]) - sum(v[False]) / len(v[False]))
            for v in cells.values() if v[True] and v[False]]
    n = sum(w for w, _ in both)
    return (100 * sum(w * d for w, d in both) / n if n else None), n


def run(dataset, say):
    M = load(dataset)
    name, step, kind, own = SPREAD[dataset]
    client, time = at_step(M, step), first(M)
    firms = {}
    for r in M["trace"]:
        if r.agents and r.step not in own and r.project in client:
            firms.setdefault(r.project, set()).update(a for a in r.agents if a != client[r.project])
    projects = sorted((time[p], p, time[p][:4], c, described(M, p, kind), described(M, p, name))
                      for p, c in client.items() if p in time and described(M, p, name))
    projects = [x[1:] for x in projects]
    clients = {}
    for p, _, c, _, w in projects:
        clients.setdefault(w, set()).add(c)
    common = max(clients, key=lambda w: len(clients[w]))
    ways = sorted((w for w in clients if w != common and len(clients[w]) >= LEAST), key=lambda w: -len(clients[w]))
    say(f"{dataset}: {len(projects)} projects of {len({x[2] for x in projects})} clients; {name} taken up after "
        f"working with firms that used it for another client, within the year, the {kind} and the client's earlier "
        f"projects; {common} ({len(clients[common])} clients) not read")
    years = {}
    for p, y, *_ in projects:
        years.setdefault(y, []).append(p)
    rng, bar = random.Random(0), Progress(f"{dataset} shuffles", SHUFFLES * len(ways))
    for w in ways:
        rows = exposures(projects, firms, w)
        real, n = difference(rows)
        if real is None:
            say(f"  {w}: no stratum with clients both exposed and not")
            continue
        far = 0
        for _ in range(SHUFFLES):
            bar.step()
            dealt = {}
            for ps in years.values():
                sets = [firms.get(p, set()) for p in ps]
                rng.shuffle(sets)
                dealt.update(zip(ps, sets))
            got, _ = difference(exposures(projects, dealt, w))
            far += got is not None and abs(got) >= abs(real)
        exposed = [u for _, e, u in rows if e]
        plain = [u for _, e, u in rows if not e]
        say(f"  {w} ({len(clients[w])} clients): {len(rows)} projects at risk, {len(exposed)} exposed; taken up "
            f"{100 * sum(exposed) / max(1, len(exposed)):.1f}% exposed, {100 * sum(plain) / max(1, len(plain)):.1f}% "
            f"not; within strata {real:+.1f} points ({n} projects), p {(far + 1) / (SHUFFLES + 1):.3f}")


def main(which):
    if which not in ("all", *SPREAD):
        sys.exit(f"contract_spread: {which} is not one of {', '.join(SPREAD)}")
    for dataset in SPREAD:
        if which in ("all", dataset):
            with across("contract-spread.txt", dataset, list(SPREAD)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
