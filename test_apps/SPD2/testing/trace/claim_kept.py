"""Whether keeping to what was claimed is the agent's own, and carries between clients (2026-12-19), for TBP's demonstrable
value: a record of claims kept is worth having only if it says how the next will be.

Each project's actual against what was claimed for it beforehand (testing.trace.claim_or_record CLAIMS), the log ratio less
the median of its year's:

   halves      an agent's median ratio in one random half of its projects against the other, MIN or more in each, the
               rank correlation
   transfer    its ratio with its other clients against its main client's (testing.trace.identification transfer, MIN or
               more of each): Washington's agencies, Taipei's districts

both against the ratios shuffled among the agents. Then with more held than the year (2026-12-19, later), so a firm whose
kind of work always runs over, or whose claims are short and so overrun by more in proportion, is not read as one that
overclaims: the kind of work (KIND, numerical ones in thirds), and the kind and the length claimed, in fifths. Each is
held by its mean, all together (testing.agents.left_waiting within).

   py -m testing.trace.claim_kept <dataset>|all     writes the dataset's section of data/prospectingclaude/claim-kept.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import units
from testing.trace.claim_or_record import CLAIMS
from testing.trace.identification import CLIENT, SHUFFLES, halves, transfer
from testing.agents.left_waiting import within
from simulation.outcomes import MIN, first, load, root
from simulation.scoring import shown, spearman

KIND = {"washington": ("agency category", "contract type", "federally funded", "contract amount"),
        "taipei": ("kind", "main use", "structure", "building area")}


def parts(xs, n):
    """Each of xs's place among n equal parts of them, a category kept as it is, None where unbound."""
    v = sorted(x for x in xs if isinstance(x, (int, float)))
    if not v:
        return xs
    cuts = [v[k * len(v) // n] for k in range(1, n)]
    return [None if x is None else sum(x >= c for c in cuts) for x in xs]


def run(dataset, say):
    M = load(dataset)
    step, of, what = CLAIMS[dataset]
    claims, time = of(M), first(M)
    name, make = CLIENT[dataset]
    client, rows = make(M), []
    for p, _, who, _, v in units(M, "days", steps={step}):
        if p in claims and v > claims[p][1] and client(p) is not None:
            rows.append((p, who, time[p][:4], math.log(v / max(claims[p][0], claims[p][1] + 1))))
    years = {}
    for _, _, y, e in rows:
        years.setdefault(y, []).append(e)
    mid = {y: st.median(v) for y, v in years.items()}
    say(f"{dataset}: {len(rows)} projects against {what}, {len({w for _, w, _, _ in rows})} agents")
    read([(p, who, e - mid[y]) for p, who, y, e in rows], client, name, say, "the year held")
    keys = [[y for _, _, y, _ in rows]] + [parts([root(M, p).get(d) for p, *_ in rows], 3) for d in KIND[dataset]]
    length = parts([max(claims[p][0], claims[p][1] + 1) for p, *_ in rows], 5)
    for label, held in ((f"the year and {', '.join(KIND[dataset])}", keys),
                        ("those and the length claimed", [*keys, length])):
        left = within([e for *_, e in rows], *held)
        read([(p, who, e) for (p, who, _, _), e in zip(rows, left)], client, name, say, label)


def read(rows, client, name, say, label):
    """The agents' overruns between halves, and between clients."""
    both = list(halves(rows).values())
    say(f"  {label}:")
    if len(both) >= 10:
        xs, ys = (list(v) for v in zip(*both))
        rho, rng, beat = spearman(xs, ys), random.Random(0), 0
        for _ in range(SHUFFLES):
            rng.shuffle(ys)
            beat += spearman(xs, ys) >= rho
        say(f"  halves: {shown(rho)} on {len(both)} agents with {MIN}+ in each, shuffled as high in {beat} of {SHUFFLES} "
            f"(p {(beat + 1) / (SHUFFLES + 1):.3f})")
    else:
        say(f"  halves: {len(both)} agents with {MIN}+ in each, too few")
    by = {}
    for p, who, e in rows:
        by.setdefault(who, {}).setdefault(client(p), []).append((p, who, e))
    transfer(by, {w: max(cs, key=lambda c: len(cs[c])) for w, cs in by.items()}, say, f"its {name}s")


def main(which):
    if which not in ("all", *CLAIMS):
        sys.exit(f"claim_kept: {which} is not one of {', '.join(CLAIMS)}")
    for dataset in CLAIMS:
        if which in ("all", dataset):
            with across("claim-kept.txt", dataset, list(CLAIMS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
