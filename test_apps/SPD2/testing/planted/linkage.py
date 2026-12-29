"""When an agent's effect can be told from its tool's (2026-12-19), for TBP's separability: the effects of both planted,
then read back together as the sharing of tools varies.

"made" builds the sharing: AGENTS agents and as many tools, EACH records an agent whatever the sharing, so what changes
is the links alone, the noise the dataset's own residuals (simulation.dated, centred by step):

   own tool      each agent keeps to its own
   two, linked   each uses two, the next agent sharing one of them, a chain through every agent
   islands       groups of ISLAND agents share ISLAND tools, none shared between groups: every tool used by several
                 agents who use others too, yet no link from group to group
   everyone's    each record any tool at random

With every group's average the same, the order between groups reads well even where nothing links them, so GROUPS
repeats islands with half the groups' agents better by SPREAD, then with half the groups' tools better and the agents
alike, and everyone's with the same agents better: how much better the estimates read those groups' agents, against how
much they are. Where nothing links the groups the first two cannot be told apart.

"real" keeps the dataset's own records of who worked with what (SECOND: the machine shop's machines; elsewhere the
client stands for the tool, the second thing a record is shared with), agents with MIN or more.

Both effects (SPREAD in log) are estimated together, each net of the other and shrunk by its records, as a
hierarchical model does. Over WORLDS worlds: the rank correlation of the agents' estimates with their true effects,
together and from the agent's records alone (plain); the leak, the estimates' correlation with the effects of the tools
the agent used, 0 where told apart; and the pairs of agents put in the right order (0.50 by chance), for islands within
a group and between groups.

   py -m testing.planted.linkage <dataset>|all     writes the dataset's section of data/prospectingclaude/linkage.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import units
from simulation.dated import METRIC, centred, dated
from testing.trace.identification import CLIENT
from simulation.outcomes import MIN
from simulation.progress import Progress
from simulation.scoring import shown, spearman

AGENTS, EACH, ISLAND, WORLDS, SPREAD, ROUNDS = 24, 20, 4, 100, 0.3, 200
DESIGNS = ("own tool", "two, linked", "islands", "everyone's")
GROUPS = (("islands", "agents"), ("islands", "tools"), ("everyone's", "agents"))    # (the sharing, whose are better)
DATASETS = ("levy", "washington", "scales", "mimic-iv-hospital", "taipei",
            "cincinnati-fleet", "llm-training")                    # the last two 2026-12-23


def design(kind, rng):
    """[(agent, tool)], EACH an agent."""
    out = []
    for a in range(AGENTS):
        for k in range(EACH):
            g = {"own tool": a, "two, linked": (a + k % 2) % AGENTS,
                 "islands": a // ISLAND * ISLAND + k % ISLAND}.get(kind)
            out.append((a, rng.randrange(AGENTS) if g is None else g))
    return out


def together(rows, ratio):
    """{agent: effect}, the agents' and tools' estimated jointly, each the mean of what is left shrunk by ratio, the
       noise's variance over the effects'."""
    by, on = {}, {}
    for k, (a, g, _) in enumerate(rows):
        by.setdefault(a, []).append(k)
        on.setdefault(g, []).append(k)
    A, G = dict.fromkeys(by, 0.0), dict.fromkeys(on, 0.0)
    for _ in range(ROUNDS):
        moved = 0.0
        for a, ks in by.items():
            x = sum(rows[k][2] - G[rows[k][1]] for k in ks) / (len(ks) + ratio)
            moved, A[a] = max(moved, abs(x - A[a])), x
        for g, ks in on.items():
            x = sum(rows[k][2] - A[rows[k][0]] for k in ks) / (len(ks) + ratio)
            moved, G[g] = max(moved, abs(x - G[g])), x
        if moved < 1e-5:
            break
    return A


def ordered(est, true, pairs):
    """The share of the pairs of agents the estimates put in their true order."""
    return st.mean((est[a] > est[b]) == (true[a] > true[b]) for a, b in pairs) if pairs else None


def worlds(draw, noise, agents=None, group=None, label="", better=None):
    """The measures over WORLDS worlds; draw(rng) the records [(agent, tool)], agents those read; better, "agents" or
       "tools", whose effects are SPREAD lower, so quicker, in the even groups."""
    ahead = lambda kind, x: SPREAD if kind == better and group(x) % 2 == 0 else 0.0
    ratio, got, bar = st.pvariance(noise) / SPREAD ** 2, {}, Progress(label, WORLDS)
    for n in range(WORLDS):
        bar.step()
        rng = random.Random(f"{label} {n}")
        links = draw(rng)
        agent, tool = {}, {}
        rows = [(a, g, agent.setdefault(a, rng.gauss(0, SPREAD) - ahead("agents", a))
                 + tool.setdefault(g, rng.gauss(0, SPREAD) - ahead("tools", g)) + rng.choice(noise)) for a, g in links]
        used, all_of = {}, {}
        for a, g, y in rows:
            used.setdefault(a, []).append(tool[g])
            all_of.setdefault(a, []).append(y)
        read = sorted(agents or agent)
        est, true = together(rows, ratio), [agent[a] for a in read]
        one = [est[a] for a in read]
        add = lambda k, v: got.setdefault(k, []).append(v) if v is not None else None
        add("together", spearman(one, true))
        add("plain", spearman([st.mean(all_of[a]) for a in read], true))
        add("leak", spearman(one, [st.mean(used[a]) for a in read]))
        pairs = [(a, b) for i, a in enumerate(read) for b in read[:i]]
        if len(pairs) > 2000:
            pairs = rng.sample(pairs, 2000)
        if group:
            add("within", ordered(est, agent, [(a, b) for a, b in pairs if group(a) == group(b)]))
            add("between", ordered(est, agent, [(a, b) for a, b in pairs if group(a) != group(b)]))
        else:
            add("pairs", ordered(est, agent, pairs))
        if better:
            lead = lambda x: st.mean(x[a] for a in read if group(a) % 2) - st.mean(x[a] for a in read if not group(a) % 2)
            add("read", lead(est))
            add("true", lead(agent))
    return {k: st.mean(v) for k, v in got.items()}


def told(got):
    cells = [f"together {shown(got.get('together'))}, plain {shown(got.get('plain'))}, leak {shown(got.get('leak'))}"]
    if "within" in got:
        cells.append(f"pairs in order {got['within']:.2f} within a group, {got['between']:.2f} between groups")
    elif "pairs" in got:
        cells.append(f"pairs in order {got['pairs']:.2f}")
    if "read" in got:
        cells.append(f"those groups' agents read as better by {got['read']:+.2f}, truly {got['true']:+.2f}")
    return "; ".join(cells)


def linked(links):
    """{agent: its linked set}, agents joined by any chain of tools in common."""
    up = {}

    def top(x):
        while up.setdefault(x, x) != x:
            up[x] = up[up[x]]
            x = up[x]
        return x
    for a, g in links:
        up[top(("a", a))] = top(("g", g))
    return {a: top(("a", a)) for a, _ in links}


def run(dataset, say):
    M, rows = dated(dataset)
    rows = centred(rows)
    noise = [r[4] for r in rows]
    if dataset == "levy":
        name, of = "machine", {(p, s): g for p, s, g, *_ in units(M, METRIC[dataset], field="tools")}
        links = [(who, of[(p, s)]) for p, s, who, _, _ in rows if (p, s) in of]
    else:
        name, make = CLIENT[dataset]
        client = make(M)
        links = [(who, client(p)) for p, _, who, _, _ in rows if client(p) is not None]
    say(f"{dataset}: the noise {st.pstdev(noise):.2f} in log, each effect {SPREAD}; rank correlation of the agents' "
        f"estimates with their true effects")
    say(f"  made, {AGENTS} agents and tools, {EACH} records an agent:")
    for kind in DESIGNS:
        got = worlds(lambda rng: design(kind, rng), noise, group=(lambda a: a // ISLAND) if kind == "islands" else None,
                     label=f"{dataset} {kind}")
        say(f"    {kind}: {told(got)}")
    for kind, better in GROUPS:
        got = worlds(lambda rng: design(kind, rng), noise, group=lambda x: x // ISLAND,
                     label=f"{dataset} {kind} {better} better", better=better)
        say(f"    {kind}, half the groups' {better} better: {told(got)}")
    count = {}
    for a, _ in links:
        count[a] = count.get(a, 0) + 1
    read = [a for a, n in count.items() if n >= MIN]
    if len(read) < 10:
        say(f"  real, the {name}: {len(links)} steps, {len(read)} agents with {MIN}+, too few")
        return
    sets = linked(links)
    seconds = {}
    for a, g in links:
        seconds.setdefault(a, set()).add(g)
    biggest = max(st.multimode(sets[a] for a in read), key=str)
    got = worlds(lambda rng: links, noise, read, label=f"{dataset} real")
    say(f"  real, the {name}: {len(links)} steps, {len(read)} agents with {MIN}+ and {len({g for _, g in links})} "
        f"{name}s; {sum(len(seconds[a]) == 1 for a in read) / len(read):.0%} of them with one {name} only, "
        f"{sum(sets[a] == biggest for a in read) / len(read):.0%} in the largest linked set")
    say(f"    {told(got)}")


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"linkage: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("linkage.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
