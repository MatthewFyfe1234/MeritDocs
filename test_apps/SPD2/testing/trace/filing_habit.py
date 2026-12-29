"""Whether the firms' filing habit forecasts a paperwork step the model reads without it (2026-12-18). Washington's last
affidavit waits on whichever firm files last, and a firm's lateness is its own (+0.86 between halves, RESULTS.md), but
the step's forecast reads the contract alone. The firm named at the step is the last to file, known only at the end,
so it is not used: each project's habit is the slowest, among the firms of its other steps (all named on their intents
at the start), of each one's median lag (HABIT: the metric of the lag, recorded at its steps) on its projects begun
SETTLED days or more before this one's, firms with FEW such records. The step's residual against the model's forecast
(simulation.outcomes, leave-one-out) by the habit's fifths: the fifths' medians on the earlier half of the projects by
date, taken off the later half's residuals, against the residuals as they are; the typical ratio error before and
after, with the difference's 95% interval over the later projects resampled; and the habit's rank correlation with the
residual there. A gain here is one the model could take by reading the firms known at the start. Since 2026-12-18 also
the prime's habit alone (PRIME), and the last filer's, known only at the end, as the most the habit could give; and
how often the last filer is among the firms known at the start.

   py -m testing.trace.filing_habit <dataset>|all     writes the dataset's section of data/prospectingclaude/filing-habit.txt"""

import bisect
import math
import statistics as st
import sys
from datetime import datetime

from simulation import across
from simulation.outcomes import PAPERWORK, at_step, early, first, load, residuals
from simulation.scoring import interval, shown, spearman

SETTLED, FEW = 365, 3
HABIT = {"washington": ("affidavits", "days to affidavit")}
PRIME = {"washington": "start"}                          # the prime's step


def run(dataset, say):
    M = load(dataset)
    step, lag = HABIT[dataset]
    time = first(M)
    day = {p: datetime.fromisoformat(t[:10]).toordinal() for p, t in time.items()}
    lags, firms = {}, {}                                 # firm: [(day begun, lag)]; project: its firms
    for r in M["trace"]:
        if r.project in day and r.agents and r.step not in PAPERWORK.get(dataset, ()):
            firms.setdefault(r.project, set()).update(r.agents)
            if r.metric == lag and isinstance(r.value, (int, float)):
                for f in r.agents:
                    lags.setdefault(f, []).append((day[r.project], r.value))
    for v in lags.values():
        v.sort()

    def known(f, p):
        v = lags.get(f, [])
        k = bisect.bisect_left(v, (day[p] - SETTLED, math.inf))
        return st.median(x for _, x in v[:k]) if k >= FEW else None

    def slowest(p):
        got = [h for f in firms.get(p, ()) if (h := known(f, p)) is not None]
        return max(got) if got else None
    prime = at_step(M, PRIME[dataset])
    res = {p: e for p, s, _, e in residuals(M, dataset, field=None) if s == step and p in day}
    # who filed last (2026-12-18): among the firms known at the start, and the prime, so the habits read the right firm
    last = at_step(M, step)
    named = [p for p in res if p in last]
    say(f"{dataset} {step}: {len(res)} projects; of the {len(named)} naming who filed last, that firm is among those of "
        f"the other steps on {sum(last[p] in firms.get(p, ()) for p in named) / len(named):.0%}, the prime on "
        f"{sum(last[p] == prime.get(p) for p in named) / len(named):.0%}. The residual is the leave-one-out forecast's, "
        f"its error the ratio's (e^|log| - 1), so not the evaluation's typical error at the step")
    for label, habit in (("the slowest of its firms", slowest),
                         ("the prime's", lambda p: known(prime[p], p) if p in prime else None),
                         ("the last filer's, known only at the end", lambda p: known(last[p], p) if p in last else None)):
        read(dataset, M, res, {p: h for p in res if (h := habit(p)) is not None}, label, say)


def read(dataset, M, res, have, label, say):
    """The habit's fifths fitted on the earlier half, taken off the later half's residuals."""
    split = early(M)
    before = sorted((p for p in have if split(p)), key=lambda p: have[p])
    after = [p for p in have if not split(p)]
    if min(len(before), len(after)) < 50:
        say(f"  {label}: {len(before)} and {len(after)} projects with a habit known, too few")
        return
    cuts = [have[before[k * len(before) // 5]] for k in range(1, 5)]
    fifth = lambda p: bisect.bisect_right(cuts, have[p])
    shift = {b: st.median(res[p] for p in before if fifth(p) == b) for b in range(5)}
    miss = lambda e: math.exp(abs(e)) - 1
    plain = lambda ps: st.median(miss(res[p]) for p in ps)
    taken = lambda ps: st.median(miss(res[p] - shift[fifth(p)]) for p in ps)
    low, high = interval(after, lambda ps: taken(ps) - plain(ps), draws=500)
    say(f"  {label}: {len(have)} projects with a habit known, fitted on {len(before)} earlier, read on {len(after)} "
        f"later; the fifths' median residual, earlier half: " + ", ".join(f"{shift[b]:+.2f}" for b in range(5))
        + f" (cuts {', '.join(f'{c:.0f}' for c in cuts)} days)")
    say(f"    later half: habit against the residual {shown(spearman([have[p] for p in after], [res[p] for p in after]))}; "
        f"typical ratio error {plain(after):.0%} as it is, {taken(after):.0%} with the habit, the difference "
        f"{100 * (taken(after) - plain(after)):+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})")


def main(which):
    if which not in ("all", *HABIT):
        sys.exit(f"filing_habit: {which} is not one of {', '.join(HABIT)}")
    for dataset in HABIT:
        if which in ("all", dataset):
            with across("filing-habit.txt", dataset, list(HABIT)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
