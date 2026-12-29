"""How much changing of partners it takes for credit to land on the right one (2026-12-20), for SNN's two confectioners, one
quicker only for the baker before until the shifts are swapped.

   made     AGENTS receivers and as many givers (testing.planted.linkage), each effect SPREAD in log, the noise the source's
            own at the later step, EACH records a receiver: each has a usual giver, and a share of its work (SWAPS)
            comes from another at random. The rank correlation of the receivers' estimates with their true effects,
            reading giver and receiver together and the receiver alone, and the leak, the estimates' correlation with
            their givers' effects, 0 where told apart
   real     the receivers whose usual giver gave them USUAL pieces or more and others FEW or more: each is read on half
            the usual giver's pieces, and the best quarter taken. How much of their lead is left on the other half of
            the usual giver's pieces, and on the others' pieces; the second less the first, with its 95% interval over
            the receivers, is the lead that belonged to the giver

   py -m testing.planted.partner_swap <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/partner-swap.txt"""

import statistics as st
import sys
from collections import Counter

from simulation import across
from simulation.dated import centred, dated
from simulation.handovers import PAIRS, handed
from testing.planted.linkage import AGENTS, SPREAD, worlds
from simulation.scoring import interval, shown

EACH, SWAPS, USUAL, FEW = (20, 100), (0.0, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0), 6, 3


def design(swap, each):
    return lambda rng: [(a, rng.randrange(AGENTS) if rng.random() < swap else a) for a in range(AGENTS)
                        for _ in range(each)]


def run(dataset, say):
    M, rows = dated(dataset, PAIRS[dataset][0])
    say(f"{dataset}, {PAIRS[dataset][0]}: each effect {SPREAD} in log")
    for (u, v), later in handed(dataset, centred(rows), M).items():
        if len(later) < 200:
            say(f"  {u} to {v}: {len(later)} handed on, too few")
            continue
        noise = [r[4] for r in later]
        say(f"  {u} to {v}: {len(later)} handed on, the noise {st.pstdev(noise):.2f}")
        for each in EACH:
            cells = []
            for swap in SWAPS:
                got = worlds(design(swap, each), noise, label=f"{dataset} {u} {v} {each} {swap}")
                cells.append(f"{swap:.0%} {shown(got.get('together'))}, {shown(got.get('plain'))}, {shown(got.get('leak'))}")
            say(f"    made, {each} records each, the share swapped: together, alone, leak: " + "; ".join(cells))
        by = {}
        for _, _, giver, who, e in later:
            by.setdefault(who, []).append((giver, e))
        read = {}
        for who, v in sorted(by.items()):
            usual = Counter(g for g, _ in v).most_common(1)[0][0]
            mine, others = [e for g, e in v if g == usual], [e for g, e in v if g != usual]
            if len(mine) >= USUAL and len(others) >= FEW:
                read[who] = (st.fmean(mine[::2]), st.fmean(mine[1::2]), st.fmean(others))
        usual = [Counter(g for g, _ in v).most_common(1)[0][1] / len(v) for v in by.values() if len(v) >= USUAL]
        if usual:
            say(f"    real: receivers take a median of {st.median(usual):.0%} of their work from one giver")
        if len(read) < 12:
            say(f"    real: {len(read)} receivers with both, too few")
            continue
        mean = [st.fmean(x[k] for x in read.values()) for k in range(3)]
        less = {who: tuple(a - b for a, b in zip(x, mean)) for who, x in read.items()}
        top = sorted(less, key=lambda w: less[w][0])[:max(3, len(less) // 4)]
        of = lambda k: st.fmean(less[w][k] for w in top)
        low, high = interval(top, lambda ws: st.fmean(less[w][2] - less[w][1] for w in ws))
        say(f"    real: {len(read)} receivers, the best {len(top)} with their usual giver {of(0):+.2f}; on its other pieces "
            f"{of(1):+.2f}, on others' {of(2):+.2f}; lost with the giver {of(2) - of(1):+.2f} ({low:+.2f} to {high:+.2f})")


def main(which):
    if which not in ("all", *PAIRS):
        sys.exit(f"partner_swap: {which} is not one of {', '.join(PAIRS)}")
    for dataset in PAIRS:
        if which in ("all", dataset):
            with across("partner-swap.txt", dataset, list(PAIRS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
