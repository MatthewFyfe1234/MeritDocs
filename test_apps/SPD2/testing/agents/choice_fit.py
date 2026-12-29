"""Whether agents move to the work they are good at (2026-12-19), for TBP's self-selection. None of the sources shows its
agents such a record, so this reads what choice does unaided, the room the trace has.

The work put in kinds (KINDS: the step, and the size or type of the work), the dates cut in half. In the first half, an
agent's strength at a kind: the median residual of its other work less that of the kind (simulation.dated), so above
zero where it is better there than elsewhere, LEAST or more of each. Its move: the kind's share of its work (log odds)
in the second half less in the first, less the median move of that kind over the agents, what there was to do having
changed for all; MIN or more pieces in the second half.

   moves    the rank correlation of strength and move, against the strengths shuffled among each kind's agents (p)
   lasts    the rank correlation of an agent's strength at a kind in the first half and in the second: where strengths do
            not last, there is nothing to move towards

HOT's volunteers pick their tasks freely and Moodle's developers largely so; the loans' staff are handed theirs; in
Washington a firm goes where it bids.

   py -m testing.agents.choice_fit <dataset>|all     writes the dataset's section of
                                                 data/prospectingclaude/choice-fit.txt"""

import math
import random
import statistics as st
import sys

from simulation import across
from simulation.dated import centred, dated
from simulation.outcomes import MIN, root
from simulation.scoring import shown, spearman

LEAST, SHUFFLES = 5, 1000


def third(name):
    def make(M):
        v = sorted(x for p in M["selections"] if (x := root(M, p).get(name)) is not None)
        a, b = v[len(v) // 3], v[2 * len(v) // 3]
        return lambda p: None if (x := root(M, p).get(name)) is None else (x >= a) + (x >= b)
    return make


KINDS = {"hot": ("step and the task's size", third("area")),
         "moodle": ("step and the issue's type", lambda M: lambda p: root(M, p).get("type")),
         "bpic2012": ("step and the loan's size", third("amount")),
         "washington": ("component", lambda M: lambda p: "any")}


def strengths(rows):
    """{(agent, kind): strength}."""
    by = {}
    for who, kind, e in rows:
        by.setdefault(who, {}).setdefault(kind, []).append(e)
    out = {}
    for who, kinds in by.items():
        for kind, v in kinds.items():
            rest = [e for k, x in kinds.items() if k != kind for e in x]
            if len(v) >= LEAST and len(rest) >= LEAST:
                out[(who, kind)] = st.median(rest) - st.median(v)
    return out


def counts(rows):
    out = {}
    for who, kind, _ in rows:
        c = out.setdefault(who, {})
        c[kind] = c.get(kind, 0) + 1
    return out


def run(dataset, say):
    M, rows = dated(dataset)
    name, make = KINDS[dataset]
    of = make(M)
    rows = [(who, (s, of(p)), e) for p, s, who, _, e in centred(rows) if of(p) is not None]      # in order of time
    first, second = rows[:len(rows) // 2], rows[len(rows) // 2:]
    good, after = strengths(first), strengths(second)
    n, m = counts(first), counts(second)
    odds = lambda c, kind: math.log((c.get(kind, 0) + 0.5) / (sum(c.values()) - c.get(kind, 0) + 0.5))
    moves = {(who, kind): odds(m[who], kind) - odds(n[who], kind) for who, kind in good
             if sum(m.get(who, {}).values()) >= MIN}
    by = {}
    for (who, kind), x in moves.items():
        by.setdefault(kind, []).append((good[(who, kind)], x))
    by = {k: v for k, v in by.items() if len(v) >= 3}
    xs, ys, groups = [], [], []
    for v in by.values():
        mid = st.median(y for _, y in v)
        groups.append((len(xs), len(xs) + len(v)))
        xs += [x for x, _ in v]
        ys += [y - mid for _, y in v]
    say(f"{dataset}: {len(rows)} pieces of work, kinds by the {name}")
    if len(xs) < 20:
        say(f"  moves: {len(xs)} of an agent at a kind, too few")
    else:
        rho, rng, beat = spearman(xs, ys), random.Random(0), 0
        for _ in range(SHUFFLES):
            mixed = xs[:]
            for a, b in groups:
                part = mixed[a:b]
                rng.shuffle(part)
                mixed[a:b] = part
            beat += spearman(mixed, ys) >= rho
        say(f"  moves: {shown(rho)} between strength and the move, {len(xs)} of an agent at a kind, "
            f"{len({w for w, k in moves if k in by})} agents, {len(by)} kinds; shuffled as high in {beat} of {SHUFFLES} "
            f"(p {(beat + 1) / (SHUFFLES + 1):.3f})")
    both = [k for k in good if k in after]
    say(f"  lasts: {shown(spearman([good[k] for k in both], [after[k] for k in both])) if len(both) >= 10 else '-'} "
        f"between the halves, {len(both)} of an agent at a kind")


def main(which):
    if which not in ("all", *KINDS):
        sys.exit(f"choice_fit: {which} is not one of {', '.join(KINDS)}")
    for dataset in KINDS:
        if which in ("all", dataset):
            with across("choice-fit.txt", dataset, list(KINDS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
