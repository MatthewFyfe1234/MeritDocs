"""Whether an agent's strength is its own or its partner's (2026-12-18): each project step's agent and the project's
partner, the agent of the step PARTNER names (Washington: the prime; Taipei: the designer), where the two differ, every
such step pooled (simulation.outcomes residuals). Each agent's partners are dealt into two sides, no partner on both,
and its effect (the median residual) read on each; the rank correlation across agents, agents with MIN // 2 or more on
each side. Beside it the same agents with their projects dealt at random into sides of the same sizes, partners shared:
the most a strength of its own could show. As high: the strength goes with the agent to other partners. Lower: part
of it was the partner's. Then the same the other way about, the partner's effect on the other agents' steps, across
different agents. Each the mean of SPLITS deals, with its 95% interval and the difference's over the agents
resampled. "within=<by>" takes each residual within its step's group first (simulation.outcomes within);
"within=client" within the client (testing.agents.caseload CLIENT: Washington's agency), so a prime's effect is not its
agencies'.

   py -m testing.agents.across_partners <dataset>|all [within=<by>]    writes the dataset's section (with the variant
                                                    named) of data/prospectingclaude/across-partners.txt"""

import random
import statistics as st
import sys

from simulation import across
from testing.agents.caseload import CLIENT
from simulation.outcomes import MIN, at_step, load, residuals, within
from simulation.progress import Progress
from simulation.scoring import shown, spearman

SPLITS, BOOT = 20, 200
PARTNER = {"washington": "start", "taipei": "apply"}     # the partner's step


def deal(rows, rng):
    """One agent's rows [(project, partner, residual)] dealt by partner, then at random by project with as many on
       each side: ((effect, effect), (effect, effect)), None where a side has too few."""
    def side(key, sizes=None):
        groups = {}
        for x in rows:
            groups.setdefault(x[key], []).append(x[2])
        keys = sorted(groups)
        rng.shuffle(keys)
        a, b = [], []
        for k in keys:                                   # each to the shorter side, or to fill the first's size
            (a if (len(a) <= len(b) if sizes is None else len(a) < sizes) else b).extend(groups[k])
        return (a, b) if min(len(a), len(b)) >= MIN // 2 else None
    apart = side(1)
    mixed = side(0, len(apart[0])) if apart else None
    return (tuple(map(st.median, apart)), tuple(map(st.median, mixed))) if mixed else None


def read(by, label, say):
    """by: {agent: [(project, partner, residual)]}."""
    rng, dealt = random.Random(0), []
    for _ in range(SPLITS):
        dealt.append({a: d for a, rows in sorted(by.items()) if (d := deal(rows, rng))})
    keys = sorted(set.intersection(*(set(d) for d in dealt)))
    if len(keys) < 10:
        say(f"  {label}: {len(keys)} with {MIN // 2}+ on each side, too few")
        return

    def rho(who, kind):
        got = [spearman([d[a][kind][0] for a in who], [d[a][kind][1] for a in who]) for d in dealt]
        return st.mean(g for g in got if g is not None)
    real = [rho(keys, k) for k in (0, 1)]
    bar, boot = Progress(f"{label}, resampled", BOOT), []
    for _ in range(BOOT):
        bar.step()
        who = [rng.choice(keys) for _ in keys]
        a, b = rho(who, 0), rho(who, 1)
        boot.append((a, b, a - b))
    span = lambda k: (lambda v: f"{shown(v[int(0.025 * BOOT)])} to {shown(v[int(0.975 * BOOT) - 1])}")(
        sorted(x[k] for x in boot))
    say(f"  {label} ({len(keys)} read): on different partners {shown(real[0])} ({span(0)}); partners shared "
        f"{shown(real[1])} ({span(1)}); the difference {shown(real[0] - real[1])} ({span(2)})")


def run(dataset, say, by=None):
    M = load(dataset)
    step = PARTNER[dataset]
    res = residuals(M, dataset)
    if by == "client":                                   # the client's agent (testing.agents.caseload CLIENT), as primes
        client = at_step(M, CLIENT[dataset])             # keep to agencies (2026-12-18)
        res = within(M, dataset, [x for x in res if x[0] in client], client.get)
    elif by:
        res = within(M, dataset, res, by)
    partner = at_step(M, step)
    rows = [(p, who, partner[p], e) for p, s, who, e in res if s != step and p in partner and partner[p] != who]
    say(f"{dataset}{f', within {by}' if by else ''}: {len(rows)} project steps by an agent other than {step}'s; "
        f"effects between two sides of each one's projects, 95% intervals")
    for k, label in ((1, "the step's agent"), (2, f"{step}'s agent")):
        groups = {}
        for x in rows:
            groups.setdefault(x[k], []).append((x[0], x[3 - k], x[3]))
        read({a: v for a, v in groups.items() if len(v) >= MIN and len({x[1] for x in v}) >= 2}, label, say)


def main(which, *how):
    by = next((h.split("=", 1)[1] for h in how if h.startswith("within=")), None)
    if which not in ("all", *PARTNER):
        sys.exit(f"across_partners: no partner set for {which}; one of {', '.join(PARTNER)}")
    for dataset in PARTNER:
        if which in ("all", dataset):
            with across("across-partners.txt", f"{dataset} within {by}" if by else dataset, list(PARTNER)):
                run(dataset, lambda s="": print(s, flush=True), by)


if __name__ == "__main__":
    main(*sys.argv[1:])
