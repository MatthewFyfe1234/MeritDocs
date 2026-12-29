"""Whether good work is rehired as things stand (2026-12-19), for TBP's case that performance goes unseen: after a firm's
job for a prime contractor, whether the prime's next project with the same component, started after that job ended and
within YEARS years, uses the firm again, by how quick the job was. Washington's public works, the one source naming who
hired whom.

The jobs one hired firm did alone (simulation.hires), their days against the model's forecast, each compared with the
same prime's other jobs at the same component, so a prime or component that rehires more is not read as a reward for
quick work: the share rehired after the quicker half and after the slower, and its rank correlation with quickness, both
within prime and component, 95% intervals over the primes resampled. Then on the jobs where the prime had not hired the
firm before, when there is most to learn, and on jobs that ran over half as long again as forecast against the rest.

   py -m testing.trace.rehired washington     writes data/prospectingclaude/rehired.txt"""

import math
import statistics as st
import sys
from datetime import date, timedelta

from simulation import across
from simulation.hires import jobs
from simulation.scoring import interval, shown, spearman

YEARS, OVER = 2, math.log(1.5)


def within(rows, first=None):
    """[(prime, residual, rehired)] less the means of their prime and component, those compared with none left out;
       first, only a pair's first job for the prime."""
    by = {}
    for prime, c, e, again, new in rows:
        if new or not first:
            by.setdefault((prime, c), []).append((e, again))
    out = []
    for (prime, _), v in by.items():
        if len(v) > 1:
            a, b = st.fmean(e for e, _ in v), st.fmean(y for _, y in v)
            out += [(prime, e - a, y - b, e) for e, y in v]
    return out


def gap(rows, quick):
    """How much more often those quick picks are rehired than the rest, both within prime and component."""
    a, b = [r[2] for r in rows if quick(r)], [r[2] for r in rows if not quick(r)]
    return st.fmean(a) - st.fmean(b) if a and b else None


def run(say):
    every = jobs()
    at, known = {}, set()                                # (prime, component): its jobs in order of start
    for j in every:
        at.setdefault((j.prime, j.component), []).append(j)
    rows = []
    for j in every:
        new = (j.prime, j.firm) not in known
        for u, hirer in j.firms.items():
            if hirer == j.prime:
                known.add((j.prime, u))
        if not j.firm or j.residual is None:
            continue
        until = (date.fromisoformat(j.end) + timedelta(days=365 * YEARS)).isoformat()
        nxt = next((k for k in at[j.prime, j.component] if j.end < k.start <= until and k.project != j.project
                    and any(h == j.prime != u for u, h in k.firms.items())), None)      # one the prime hired for
        if nxt:
            rows.append((j.prime, j.component, j.residual, float(nxt.firms.get(j.firm) == j.prime), new))
    say(f"washington: {len(rows)} jobs after which the prime hired for the same component again within {YEARS} years; "
        f"the same firm hired in {st.fmean(r[3] for r in rows):.0%}")
    for label, first in (("every job", False), ("the firm's first job for the prime", True)):
        rs = within(rows, first)
        by = {}
        for r in rs:
            by.setdefault(r[0], []).append(r)
        cases = list(by.values())
        if len(rs) < 50 or len(cases) < 10:
            say(f"  {label}: {len(rs)} jobs, {len(cases)} primes, too few")
            continue
        flat = lambda cs: [r for c in cs for r in c]
        base = st.fmean(r[3] for r in rows if r[4] or not first)
        say(f"  {label}: {len(rs)} jobs with others of the prime and component to compare, {len(cases)} primes; rehired "
            f"{base:.0%}")
        for name, of in (("quicker half less slower", lambda rs: gap(rs, lambda r: r[1] < 0)),
                         ("not over by half less over by half", lambda rs: gap(rs, lambda r: r[3] <= OVER))):
            span = interval(cases, lambda cs: of(flat(cs)))
            say(f"    {name}: {100 * of(rs):+.1f} points ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})")
        rank = lambda rs: spearman([-r[1] for r in rs], [r[2] for r in rs])
        span = interval(cases, lambda cs: rank(flat(cs)))
        say(f"    rank correlation of being rehired with quickness: {shown(rank(rs))} ({span[0]:+.2f} to {span[1]:+.2f})")


def main(which):
    if which not in ("all", "washington"):
        sys.exit(f"rehired: {which} is not washington, the one source naming who hired whom")
    with across("rehired.txt", "washington", ["washington"]):
        run(lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
