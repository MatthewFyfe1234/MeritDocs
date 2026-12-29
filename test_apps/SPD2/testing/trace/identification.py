"""Identification grows with the commons (2026-12-18), for TBP's conditions: how many agents can be rated, and how
closely, from one client's records alone against every client's pooled. Each project step's residual against the
model's forecast (simulation.outcomes residuals); an agent's effect the median of its residuals, as in
simulation.outcomes effects, read two ways:

   one client   from the records of the client it worked for most alone, as that client could rate it
   pooled       from all its records, every client's

For each way: the agents with MIN or more records (rated), the median 95% half-width of their effect (1.96 times the
residuals' spread over the square root of their number, in log, given as a factor) over the agents rated both ways,
and the rank correlation of the effects between random halves of the projects (simulation.outcomes half), how far a
rating holds, on the same agents both ways (2026-12-18; before, each way's own agents, so a wider spread of agents
pooled could lift it alone).

Transfer (2026-12-18), what portable records rely on: for each agent working for two clients or more, its effect from
its other clients' records alone against its effect at its main client, MIN or more of each; the rank correlation
over the agents, against the main client's ratings shuffled among them (SHUFFLES times), the share as high (p). Again
with the residuals centred by step, and by step and client, so a step's forecast running high or low, leaning an
agent mostly at that step alike at every client, is not read as the agent's. The clients (CLIENT): Washington's
agencies, Taipei's districts, the hospital's units, the courts' case types.

   py -m testing.trace.identification <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/identification.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from testing.diffusion.diffusion_units import UNIT
from simulation.outcomes import MIN, at_step, categorical, described, half, load, residuals
from simulation.scoring import shown, spearman

SHUFFLES = 200
CLIENT = {"washington": ("agency", lambda M: (lambda m: m.get)(at_step(M, "bid"))),
          "taipei": ("district", lambda M: lambda p: described(M, p, "district")),
          "mimic-iv-hospital": ("unit", lambda M: (lambda m: m.get)(categorical(M, UNIT["mimic-iv-hospital"]))),
          "scales": ("case type", lambda M: lambda p: described(M, p, "case type")),
          # 2026-12-23: the department whose vehicle it is; MLPerf's benchmark, read by its corpus
          "cincinnati-fleet": ("department", lambda M: lambda p: described(M, p, "department")),
          "llm-training": ("corpus", lambda M: lambda p: described(M, p, "model.corpus"))}


def width(v):
    return math.exp(1.96 * st.stdev(v) / math.sqrt(len(v)))


def halves(rows):
    """{agent: (its effect in one random half, in the other)}, agents with MIN or more in each."""
    a, b = {}, {}
    for p, who, e in rows:
        (a if half(p) else b).setdefault(who, []).append(e)
    return {w: (st.median(a[w]), st.median(b[w])) for w in a if len(a[w]) >= MIN and len(b.get(w, ())) >= MIN}


def transfer(by, main, say, label="as forecast"):
    """Each agent's effect from its other clients against its effect at its main client."""
    pairs = []
    for w, cs in by.items():
        rest = [e for c, v in cs.items() if c != main[w] for _, _, e in v]
        if len(rest) >= MIN and len(cs[main[w]]) >= MIN:
            pairs.append((st.median(rest), st.median(e for _, _, e in cs[main[w]])))
    if len(pairs) < 10:
        say(f"  transfer, {label}: {len(pairs)} agents with {MIN}+ steps both at their main client and elsewhere, "
            f"too few")
        return
    xs, ys = zip(*pairs)
    rho, rng = spearman(xs, ys), random.Random(0)
    shuffled = list(ys)
    beat = 0
    for _ in range(SHUFFLES):
        rng.shuffle(shuffled)
        beat += spearman(xs, shuffled) >= rho
    say(f"  transfer, {label}: {len(pairs)} agents rated from their other clients against their main client's work, rank "
        f"correlation {shown(rho)}, shuffled as high in {beat} of {SHUFFLES} (p {(beat + 1) / (SHUFFLES + 1):.3f})")


def run(dataset, say):
    M = load(dataset)
    name, of = CLIENT[dataset]
    client = of(M)
    full = [x for x in residuals(M, dataset) if x[2] is not None and client(x[0]) is not None]
    res = [(p, who, e) for p, s, who, e in full]
    by = {}                                              # agent: client: its residuals
    for p, who, e in res:
        by.setdefault(who, {}).setdefault(client(p), []).append((p, who, e))
    main = {w: max(cs, key=lambda c: len(cs[c])) for w, cs in by.items()}
    one = [x for w, cs in by.items() for x in cs[main[w]]]
    pooled = [x for cs in by.values() for v in cs.values() for x in v]
    spread = sum(len(cs) > 1 for cs in by.values())
    say(f"{dataset}: {len(by)} agents over {len({client(p) for p, _, _ in res})} {name}s, {spread} of them working for "
        f"more than one; {len(res)} steps")
    rated = {}
    for label, rows in (("one client", one), ("pooled", pooled)):
        at = {}
        for p, who, e in rows:
            at.setdefault(who, []).append(e)
        rated[label] = {w: v for w, v in at.items() if len(v) >= MIN}
    both = [w for w in rated["pooled"] if w in rated["one client"]]
    split = {label: halves(rows) for label, rows in (("one client", one), ("pooled", pooled))}
    same = [w for w in split["one client"] if w in split["pooled"]]
    for label in ("one client", "pooled"):
        h = split[label]
        rho = spearman([h[w][0] for w in same], [h[w][1] for w in same]) if len(same) >= 10 else None
        widths = [width(rated[label][w]) for w in both]
        say(f"  {label}: {len(rated[label])} agents rated ({MIN}+ steps); on the {len(both)} rated both ways, the "
            f"median 95% half-width a factor of {st.median(widths) if widths else float('nan'):.2f}; between halves "
            f"{shown(rho)} on the {len(same)} agents read both ways ({len(h)} read this way)")
    gained = [w for w in rated["pooled"] if w not in rated["one client"]]
    if both:
        say(f"  rated only when pooled: {len(gained)} agents; those rated both ways a median "
            f"{st.median(len(rated['one client'][w]) for w in both):.0f} steps from one client, "
            f"{st.median(len(rated['pooled'][w]) for w in both):.0f} pooled")
    transfer(by, main, say)
    # the residuals centred by step, and by step and client, before the agents are compared (2026-12-18): a firm
    # mostly at one step whose forecast runs high or low leans alike at every client, a correlation with no agent in it
    for label, key in (("centred by step", lambda p, s: s),
                       ("centred by step and client", lambda p, s: (s, client(p)))):
        cells = {}
        for p, s, who, e in full:
            cells.setdefault(key(p, s), []).append(e)
        mid = {k: st.median(v) for k, v in cells.items()}
        moved = {}
        for p, s, who, e in full:
            moved.setdefault(who, {}).setdefault(client(p), []).append((p, who, e - mid[key(p, s)]))
        transfer(moved, main, say, label)


def main(which):
    if which not in ("all", *CLIENT):
        sys.exit(f"identification: {which} is not one of {', '.join(CLIENT)}")
    for dataset in CLIENT:
        if which in ("all", dataset):
            with across("identification.txt", dataset, list(CLIENT)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
