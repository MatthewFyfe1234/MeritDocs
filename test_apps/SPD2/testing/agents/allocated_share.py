"""How much allocated work is needed (2026-12-19), for TBP's separability: where agents choose their work on a difficulty
the record does not show, how large a share allocated at random brings their true effects back.

A dataset's own steps, dates and agents; its residuals (simulation.dated, centred by step) dealt afresh within each
step as the noise. Each agent is given an effect and each piece of work a hidden difficulty (SPREAD in log each). At
each step, in windows of WINDOW consecutive pieces, the window's own agents take its work: a share at random
(allocated), the rest by choice, the harder work to those with the greater taste for it.

   picking           tastes unrelated to the effects, choice following them closely (NOISE 1)
   faint picking     the same, choice following them loosely (NOISE 3)
   the slow pick easy   the slower the agent, the easier the work it takes, which hides its slowness

Rated for agents with MIN or more pieces, against their true effects (rank correlation), the mean over WORLDS worlds:

   all         the median of every piece, as if none were chosen
   allocated   the median of the allocated pieces alone, of agents with LEAST or more
   weighed     both, the chosen trusted less the more the two disagree across agents beyond chance, which the records
               show by themselves

"recorded" (later the same day) asks instead how much of the difficulty the record must hold: a share of its variance
(RECORDED) carried by a descriptor, the agents still choosing on the whole of it, none or ALSO allocated. What the
descriptor does is not given but learnt, from how each agent's own work varies with it, then taken out, and the agents
rated by the median of every piece.

   py -m testing.agents.allocated_share <dataset>|all [recorded]     writes the dataset's section of
                                                                 data/prospectingclaude/allocated-share.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.dated import centred, dated
from simulation.outcomes import MIN
from simulation.progress import Progress
from simulation.scoring import shown, spearman

SHARES, WORLDS, WINDOW, SPREAD, LEAST = (0, 0.02, 0.05, 0.1, 0.2, 0.5, 1), 20, 10, 0.3, 2
RECORDED, ALSO = (0, 0.25, 0.5, 0.75, 0.9, 1), 0.1
KINDS = {"picking": (1, False), "faint picking": (3, False), "the slow pick easy": (1, True)}
DATASETS = ("washington", "moodle", "hot", "bpic2012", "scales", "sf-buildings", "mimic-iv-hospital",
            "cincinnati-fleet", "llm-training")                    # the last two 2026-12-23


def world(windows, noise, share, kind, rng, recorded=None):
    """({agent: its true effect}, {agent: [(allocated, what is recorded)]}); with a share of the difficulty recorded,
       what its descriptor does already taken out (see described)."""
    loose, slow = KINDS[kind]
    true = {a: rng.gauss(0, SPREAD) for a in sorted({a for w in windows for _, a in w})}
    taste = {a: -e / SPREAD if slow else rng.gauss(0, 1) for a, e in true.items()}
    dealt = {}
    for s, v in noise.items():
        v = v[:]
        rng.shuffle(v)
        dealt[s] = iter(v)
    out = {}
    for w in windows:
        told = [rng.gauss(0, SPREAD) * math.sqrt(recorded or 0) for _ in w]
        hard = [x + rng.gauss(0, SPREAD) * math.sqrt(1 - (recorded or 0)) for x in told]
        who = [a for _, a in w]
        rng.shuffle(who)
        given = [rng.random() < share for _ in w]
        free = [k for k in range(len(w)) if not given[k]]
        pickers = sorted((who[k] for k in free), key=lambda a: taste[a] + rng.gauss(0, loose))
        for k, a in zip(sorted(free, key=lambda k: hard[k]), pickers):
            who[k] = a
        for k, (s, _) in enumerate(w):
            out.setdefault(who[k], []).append((given[k], true[who[k]] + hard[k] + next(dealt[s]), told[k]))
    return true, described(out) if recorded else {a: [(g, y) for g, y, _ in v] for a, v in out.items()}


def described(out):
    """The records less what their descriptor does, its slope learnt within each agent's own work."""
    top = low = 0.0
    for v in out.values():
        my, mx = st.fmean(y for _, y, _ in v), st.fmean(x for _, _, x in v)
        top += sum((y - my) * (x - mx) for _, y, x in v)
        low += sum((x - mx) ** 2 for _, _, x in v)
    slope = top / low if low else 0.0
    return {a: [(g, y - slope * x) for g, y, x in v] for a, v in out.items()}


def rated(out):
    """{way: {agent: rating}}."""
    spread = st.pstdev(x for v in out.values() for _, x in v)
    var = lambda n: 1.57 * spread ** 2 / n               # of a median of n, roughly
    ways = {"all": {}, "allocated": {}, "weighed": {}}
    both = {}
    for a, v in out.items():
        if len(v) >= MIN:
            ways["all"][a] = st.median(x for _, x in v)
            given, chosen = [x for g, x in v if g], [x for g, x in v if not g]
            if len(given) >= LEAST:
                ways["allocated"][a] = st.median(given)
                if len(chosen) >= LEAST:
                    both[a] = (st.median(given), len(given), st.median(chosen), len(chosen))
    # how far choice leans the chosen work, across agents, beyond what chance alone would part the two
    lean = max(0.0, st.mean((g - c) ** 2 - var(n) - var(m) for g, n, c, m in both.values())) if len(both) >= 10 else 0.0
    for a, x in ways["all"].items():
        ways["weighed"][a] = x
        if a in both:
            g, n, c, m = both[a]
            wg, wc = 1 / var(n), 1 / (var(m) + lean)
            ways["weighed"][a] = (wg * g + wc * c) / (wg + wc)
    return ways


def run(dataset, say, recorded=False):
    _, rows = dated(dataset)
    rows = centred(rows)
    steps, noise = {}, {}
    for _, s, who, _, e in rows:
        steps.setdefault(s, []).append((s, who))
        noise.setdefault(s, []).append(e)
    windows = [v[k:k + WINDOW] for v in steps.values() for k in range(0, len(v), WINDOW)]
    count = {}
    for _, _, who, _, _ in rows:
        count[who] = count.get(who, 0) + 1
    enough = [n for n in count.values() if n >= MIN]
    say(f"{dataset}: {len(rows)} project steps, {len(enough)} agents with {MIN}+, a median of {st.median(enough):.0f} "
        f"each; noise {st.pstdev(e for v in noise.values() for e in v):.2f} in log against effects and hidden "
        f"difficulty of {SPREAD}; rank correlation with the true effects")
    if recorded:
        bar = Progress(f"{dataset} worlds", len(KINDS) * len(RECORDED) * 2 * WORLDS)
        for kind in KINDS:
            say(f"  {kind}:")
            for part in RECORDED:
                cells = []
                for share in (0, ALSO):
                    found = []
                    for n in range(WORLDS):
                        bar.step()
                        true, out = world(windows, noise, share, kind, random.Random(f"{kind} {share} {n}"), part)
                        r = rated(out)["all"]
                        found.append(spearman([true[a] for a in r], list(r.values())))
                    cells.append(f"{shown(st.mean(found))} with {share:.0%} allocated")
                say(f"    {part:.0%} of the difficulty recorded: " + ", ".join(cells))
        return
    bar = Progress(f"{dataset} worlds", len(KINDS) * len(SHARES) * WORLDS)
    for kind in KINDS:
        say(f"  {kind}:")
        for share in SHARES:
            got = {}
            for n in range(WORLDS):
                bar.step()
                true, out = world(windows, noise, share, kind, random.Random(f"{kind} {share} {n}"))
                for way, r in rated(out).items():
                    got.setdefault(way, []).append(
                        (spearman([true[a] for a in r], list(r.values())) if len(r) >= 10 else None, len(r)))
            cells = []
            for way, v in got.items():
                found = [x for x, _ in v if x is not None]
                cells.append(f"{way} {shown(st.mean(found) if found else None)}"
                             + (f" (on {st.mean(n for _, n in v):.0f} agents)" if way == "allocated" and found else ""))
            say(f"    {share:.0%} allocated: " + ", ".join(cells))


def main(which, how=None):
    if which not in ("all", *DATASETS) or how not in (None, "recorded"):
        sys.exit(f"allocated_share: {which} {how or ''} is not one of {', '.join(DATASETS)}, with recorded or nothing")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("allocated-share.txt", f"{dataset} {how}" if how else dataset,
                        [k for d in DATASETS for k in (d, f"{d} recorded")]):
                run(dataset, lambda s="": print(s, flush=True), how == "recorded")


if __name__ == "__main__":
    main(*sys.argv[1:])
