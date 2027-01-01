"""A tool against another within one agent's like work (2026-12-30, after two_agents tool=accelerator: by submission
too few organisations and chips had 10 or more to read the chip's effect between halves). A paired reading needing
no such counts: each project step's residual (simulation.outcomes residuals, by submission where ids are grouped) in
cells of the step's agent and the keys given (the band, descriptors, "node.name"; simulation.outcomes described),
the tool the project's descriptor names; the cells holding two or more tools. Each residual less its cell's mean;
per tool, the mean of those over its cells, the cells, and how many it ran quicker than its cell. The statistic,
the residuals' variance carried by the tools within cells, against the tools shuffled within each cell (SHUFFLES).

"less=<node.name>,..." (2026-12-30, a review) the forecast blind to those descriptors (simulation.outcomes blind), so
the tool's effect is not taken out before the cells read it.

   py -m testing.agents.tool_cells <dataset> <step> <descriptor> <key>[+<key>...] [less=<node.name>,...]
                                         writes the section "<dataset> <step> <descriptor>" of
                                         data/prospectingclaude/tool-cells.txt"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

from simulation import across
from simulation.outcomes import MEASURED, band, blind, described, load, residuals
from simulation.scoring import sign_test

SHUFFLES = 1000


def carried(rows):
    """rows [(cell, tool, residual)]: the share of the within-cell variance the tools' within-cell means carry."""
    by_cell, by_tool = defaultdict(list), defaultdict(list)
    for c, t, e in rows:
        by_cell[c].append(e)
    mid = {c: st.mean(v) for c, v in by_cell.items()}
    dev = [(c, t, e - mid[c]) for c, t, e in rows]
    for c, t, d in dev:
        by_tool[(c, t)].append(d)
    total = sum(d * d for _, _, d in dev)
    held = sum(len(v) * st.mean(v) ** 2 for v in by_tool.values())
    return held / total if total else 0.0, dev


def run(dataset, step, descriptor, keys, say, less=None):
    M = blind(load(dataset), less)
    one = lambda k: (lambda p: band(M, dataset, p)) if k == "band" else (lambda p: described(M, p, k))
    parts = [one(k) for k in keys.split("+")]
    rows = []
    for p, s, who, e in residuals(M, dataset):
        tool = described(M, p, descriptor)
        if s == step and tool is not None:
            rows.append(((who,) + tuple(f(p) for f in parts), tool, e))
    tools = defaultdict(set)
    for c, t, _ in rows:
        tools[c].add(t)
    rows = [r for r in rows if len(tools[r[0]]) >= 2]
    cells = {r[0] for r in rows}
    if len(cells) < 5:
        say(f"{dataset} {step}: {len(cells)} cells of agent and {keys} with two or more {descriptor}s, too few")
        return
    real, dev = carried(rows)
    say(f"{dataset} {step}, {descriptor} within cells of the agent and {keys}: {len(cells)} cells holding two or "
        f"more, {len(rows)} units, {len({r[1] for r in rows})} {descriptor}s; the {descriptor} carries {real:.1%} of "
        f"the residual's variance within cells")
    rng, beat, chance = random.Random(0), 0, []
    by_cell = defaultdict(list)
    for i, (c, _, _) in enumerate(rows):
        by_cell[c].append(i)
    for n in range(SHUFFLES):
        moved = list(rows)
        for idx in by_cell.values():
            ts = [rows[i][1] for i in idx]
            rng.shuffle(ts)
            for i, t in zip(idx, ts):
                moved[i] = (rows[i][0], t, rows[i][2])
        x, _ = carried(moved)
        chance.append(x)
        beat += x >= real
    say(f"  by chance, the tools shuffled within each cell: a median {st.median(chance):.1%}; as high in {beat} of "
        f"{SHUFFLES}, p {(beat + 1) / (SHUFFLES + 1):.3f}")
    per = defaultdict(lambda: defaultdict(list))
    for c, t, d in dev:
        per[t][c].append(d)
    say(f"  each {descriptor}: times its cells' mean (the mean over cells), cells, quicker in / slower in, sign test")
    for t, cs in sorted(per.items(), key=lambda kv: -len(kv[1])):
        means = [st.mean(v) for v in cs.values()]
        q, s = sum(m < 0 for m in means), sum(m > 0 for m in means)
        say(f"    {t}: {math.exp(st.mean(means)):.2f}, {len(cs)} cells, {q} / {s}, p {sign_test(q, s):.3f}")


def main(dataset, step, descriptor, keys, *how):
    if dataset not in MEASURED:
        sys.exit(f"tool_cells: {dataset} is not in simulation.outcomes MEASURED")
    less = next((h.split("=", 1)[1] for h in how if h.startswith("less=")), None)
    key = f"{dataset} {step} {descriptor} {keys}" + (f" less {less}" if less else "")
    with across("tool-cells.txt", key, list(MEASURED)):
        run(dataset, step, descriptor, keys, lambda s="": print(s, flush=True), less)


if __name__ == "__main__":
    main(*sys.argv[1:])
