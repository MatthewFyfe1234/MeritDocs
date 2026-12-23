"""Whether the record tells which of two firms to hire (2026-12-19), for TBP's demonstrable value: where a prime contractor
replaces one firm with another at the same component, whether the difference between their records with other primes
predicts the change in the time taken. Washington's public works, the one source naming who hired whom.

Each prime's jobs at each component in order, those one firm it hired did alone (simulation.hires), each two in a row by
different firms a switch. A firm's record is its days against the model's forecast on jobs any other prime hired it
for, ended before the second job started, at least LEAST of them, and its rating their mean shrunk at h / (h + k) as the
model weights an agent's own records. The change is the second job's days against the forecast less the first's, in log.

The rank correlation of the change with the difference in ratings; the slope, the change for a unit of difference, 1
where a rating carries over whole; and the change where the better-rated firm came in, against where the worse did.
95% intervals over the primes resampled. Then the same for jobs in a row by one firm, the change with no switch.

   py -m simulation.switching washington     writes data/prospectingclaude/switching.txt"""

import math
import statistics as st
import sys

from business.project import CONTEXT_K
from simulation import across
from simulation.hires import jobs
from simulation.scoring import interval, shown, spearman

LEASTS = (3, 10)


def slope(rows):
    top = sum(d * d for _, d, _ in rows)
    return sum(d * y for _, d, y in rows) / top if top else None


def parted(rows):
    """(the mean change where the better-rated came in, where the worse did); a lower rating is quicker."""
    better, worse = [y for _, d, y in rows if d < 0], [y for _, d, y in rows if d > 0]
    return (st.fmean(better), st.fmean(worse)) if better and worse else None


def run(say):
    every = jobs()
    record = {}                                          # firm: [(end, prime, residual)], on jobs it was hired for alone
    for j in every:
        if j.firm and j.residual is not None:
            record.setdefault(j.firm, []).append((j.end, j.prime, j.residual))
    rows, stayed, last = {n: [] for n in LEASTS}, [], {}
    pairs = 0
    for j in every:
        if not j.firm or j.residual is None:
            continue
        before = last.get((j.prime, j.component))
        last[j.prime, j.component] = j
        if before is None or before.project == j.project:
            continue
        change = j.residual - before.residual
        if before.firm == j.firm:
            stayed.append(change)
            continue
        pairs += 1
        had = [[e for end, prime, e in record[u] if end < j.start and prime != j.prime] for u in (before.firm, j.firm)]
        old, new = (sum(v) / (len(v) + CONTEXT_K) for v in had)
        for n in LEASTS:
            if min(map(len, had)) >= n:
                rows[n].append((j.prime, new - old, change))
    say(f"washington: {pairs} switches, one firm the prime hired following another at the same component, and "
        f"{len(stayed)} jobs in a row by the same firm, their change {math.exp(st.fmean(stayed)) - 1:+.0%} on average")
    for n, rs in rows.items():
        by = {}
        for r in rs:
            by.setdefault(r[0], []).append(r)
        cases = list(by.values())
        if len(rs) < 50 or len(cases) < 10:
            say(f"  both firms with {n}+ jobs for other primes before: {len(rs)} switches, {len(cases)} primes, too few")
            continue
        flat = lambda cs: [r for c in cs for r in c]
        say(f"  both firms with {n}+ jobs for other primes before: {len(rs)} switches, {len(cases)} primes")
        for label, of in (("rank correlation of the change with the difference in ratings",
                           lambda rs: spearman([d for _, d, _ in rs], [y for _, _, y in rs])),
                          ("slope, 1 where a rating carries over whole", slope),
                          ("change where the better-rated came in less where the worse did, in log",
                           lambda rs: None if (v := parted(rs)) is None else v[0] - v[1])):
            span = interval(cases, lambda cs: of(flat(cs)))
            say(f"    {label}: {shown(of(rs))} ({span[0]:+.2f} to {span[1]:+.2f})")
        if v := parted(rs):
            say(f"    the time taken after: the better-rated in {math.exp(v[0]) - 1:+.0%} "
                f"({sum(d < 0 for _, d, _ in rs)}), the worse-rated in {math.exp(v[1]) - 1:+.0%} "
                f"({sum(d > 0 for _, d, _ in rs)})")


def main(which):
    if which not in ("all", "washington"):
        sys.exit(f"switching: {which} is not washington, the one source naming who hired whom")
    with across("switching.txt", "washington", ["washington"]):
        run(lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
