"""A pilot of whether agents' strengths hold (testing.agents.effects_hold), on a sample, to decide whether the full run is
worth its time. The tests ranking agents rest on this one: where strengths do not hold, they have nothing to rank.

A number of agents drawn at random from those with EACH or more projects, EACH projects of each; every step an agent
did on them forecast from the full history, as in the full run, and its effect compared between two halves of its
projects. The rank correlation between halves, with its 95% interval over the agents, is read by a rule set before
looking, small the least worth pursuing:

   drop       the whole interval below small
   pursue     the whole interval above zero
   not clear  otherwise: the agents doubled, the first ones kept, up to the last of SIZES, and if still not clear,
              or too few agents to tell, run in full: only a clear drop is dropped

   So few projects of each agent understate the correlation (the courts' +0.58 reads +0.39), so a pilot decides
   whether to run in full and its figure is not reported as the finding.

   py -m testing.agents.pilot <dataset> [small=0.3]        writes the dataset's section of data/prospectingclaude/pilot.txt
   py -m testing.agents.pilot check <dataset> [small=0.3]  the pilot tried DRAWS times on a dataset whose full run is
        done, as it is and with the agents shuffled among each step's work, so no strength is left: how often it says
        each; writes its section of data/prospectingclaude/pilot-check.txt"""

import math
import random
import sys

from simulation import across
from testing.agents.effects_hold import held, shuffled
from simulation.outcomes import OUTCOMES, expected_outcome, load, outcome, residuals
from simulation.progress import Progress
from simulation.scoring import q, shown

EACH, SIZES, DRAWS = 30, (40, 80, 160), 200


def projects_of(units):
    """{agent: its projects} over units (project, step, agent, ...), the agents with EACH or more."""
    of = {}
    for p, _, who, *_ in units:
        of.setdefault(who, set()).add(p)
    return {a: sorted(ps) for a, ps in of.items() if len(ps) >= EACH}


def draw(units, seed):
    """The agents with enough projects in a random order, and EACH projects of each: a larger sample holds the
       smaller."""
    rng, of = random.Random(seed), projects_of(units)
    agents = sorted(of)
    rng.shuffle(agents)
    return agents, {a: set(rng.sample(of[a], EACH)) for a in agents}


def sample(units, agents, chosen):
    """The units the agents did on the projects chosen for them."""
    agents = set(agents)
    return [u for u in units if u[2] in agents and u[0] in chosen[u[2]]]


def interval(rho, n):
    """The 95% interval of a rank correlation over n agents (Fisher's, widened for ranks)."""
    z, half = math.atanh(max(-0.999, min(0.999, rho))), 1.96 * 1.03 / math.sqrt(n - 3)
    return math.tanh(z - half), math.tanh(z + half)


def verdict(rho, n, small):
    if rho is None:
        return "too few"
    low, high = interval(rho, n)
    return "drop" if high < small else "pursue" if low > 0 else "not clear"


def run(dataset, small, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    names = (OUTCOMES[dataset]["metric"], "outcome")
    decided = {}
    for size in SIZES:
        counted = {}

        def keep(units):
            agents, chosen = draw(units, 0)
            counted["all"] = len(agents)
            return sample(units, agents[:size], chosen)

        res = residuals(M, dataset, f"{dataset} pilot, {size} agents", keep=keep)
        say(f"{dataset}: {min(size, counted['all'])} of the {counted['all']} agents with {EACH}+ projects, "
            f"{len(res)} project steps; small {small}")
        for name, (rho, n) in zip(names, held(res, out, exp)):
            says = verdict(rho, n, small)
            bounds = "" if rho is None else " ({:+.2f} to {:+.2f})".format(*interval(rho, n))
            say(f"  {name}: rank correlation between halves {shown(rho)}{bounds} over {n} agents: {says}")
            if says in ("pursue", "drop"):
                decided.setdefault(name, says)           # the first clear answer stands
        if len(decided) == len(names) or size >= counted["all"]:
            break
    for name in names:
        say(f"  {name}: " + ("dropped" if decided.get(name) == "drop" else "run in full"))


def check(dataset, small, say):
    M = load(dataset)
    out = outcome(M, dataset)
    exp = expected_outcome(M, dataset, out)
    res = residuals(M, dataset)
    names = (OUTCOMES[dataset]["metric"], "outcome")
    full = held(res, out, exp)
    count = len(projects_of(res))
    say(f"{dataset}: {count} agents with {EACH}+ projects; full run, rank correlation between halves: " +
        ", ".join(f"{name} {shown(rho)} over {n}" for name, (rho, n) in zip(names, full)))
    sizes = [s for s in SIZES if s < count] + [count]
    bar = Progress(f"{dataset} pilots", 2 * len(sizes) * DRAWS)
    for label, strength in (("as it is", True), ("agents shuffled, no strength left", False)):
        got = {}
        for d in range(DRAWS):
            work = res if strength else shuffled(res, random.Random(f"shuffle {d}"))
            agents, chosen = draw(work, d)
            for size in sizes:
                for name, (rho, n) in zip(names, held(sample(work, agents[:size], chosen), out, exp)):
                    got.setdefault((size, name), []).append((rho, verdict(rho, n, small)))
                bar.step()
        say(f"  {label}, {DRAWS} pilots of each size, {EACH} projects an agent, small {small}")
        for (size, name), v in sorted(got.items()):
            rhos = [r for r, _ in v if r is not None]
            spread = f"median {q(rhos, 0.5):+.2f}, 80% between {q(rhos, 0.1):+.2f} and {q(rhos, 0.9):+.2f}" if rhos else "-"
            said = ", ".join(f"{k} {100 * sum(x == k for _, x in v) / len(v):.0f}%"
                             for k in ("pursue", "not clear", "drop", "too few") if any(x == k for _, x in v))
            say(f"    {size:>3} agents, {name}: {spread}; {said}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("small=")]
    least = next((float(a[6:]) for a in sys.argv[1:] if a.startswith("small=")), 0.3)
    which, name = (check, "pilot-check.txt") if args[0] == "check" else (run, "pilot.txt")
    with across(name, args[-1], list(OUTCOMES)):
        which(args[-1], least, lambda s="": print(s, flush=True))
