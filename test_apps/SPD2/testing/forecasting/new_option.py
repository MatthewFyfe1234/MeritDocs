"""A new option's risk, at more than 13 cases (2026-12-30, a review; data/llm/llm-training/SNN.md 115, after 103: MLPerf's
13 runs on systems not yet released ran four times as far from like runs). On the leaderboard's evaluation queue
(lb-evaluation), a model architecture's first FIRST requests against its later ones, the architectures first seen
after the log's first SETTLE days (so a first is new, not the log's start) with LATER or more later requests:

   failed    the share of requests whose evaluation failed, new against later, within each month (failures cluster by
             period), weighted by the month's new requests; its interval over 1,000 resamples of the requests
   minutes   of the evaluations that ran, the absolute log distance from the median of like requests (the same
             parameters band and month), new against later, the difference of medians with its interval

Pass mark, fixed before the run: new requests fail more often by 5 points or more, the interval above zero; minutes
reported beside.

   py -m testing.forecasting.new_option [dataset]     writes data/<dataset>/prospectingclaude/new-option.txt
                                                     (dataset lb-evaluation, the default)
   py -m testing.forecasting.new_option lb-evaluation first_tries     resubmissions of failed models left out (SNN.md
                                                     126; main), writes new-option-first-tries.txt"""

import math
import random
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime, timedelta

import business
from simulation import results

FIRST, LATER, SETTLE, DRAWS = 5, 5, 30, 1000
BANDS = (3, 10, 40)                                      # parameters, billions


def band(p):
    return "?" if not isinstance(p, (int, float)) else sum(p >= b for b in BANDS)


def main(dataset="lb-evaluation", *how):
    """first_tries (2026-12-31, a review of 115; SNN.md 126): the requests whose model failed before left out on both
       sides, as resubmissions of failed models, failing 65% to 78%, gather in the later."""
    tries = "first_tries" in how
    M = business.load_model(dataset)
    model = {}
    for i, sel in M["selections"].items():
        for x in sel.instances.values():
            if x.node == "model":
                model[i] = x.values
    when, failed, minutes = {}, {}, {}
    for r in M["trace"]:
        if r.step != "evaluation" or not r.time:
            continue
        t = datetime.fromisoformat(str(r.time)[:19])
        when[r.project] = min(when.get(r.project, t), t)
        if r.metric == "failed":
            failed[r.project] = r.value == "yes"
        elif r.metric == "minutes" and isinstance(r.value, (int, float)) and r.value > 0:
            minutes[r.project] = minutes.get(r.project, 0) + r.value
    start = min(when.values())
    arch = defaultdict(list)
    for i in when:
        a = (model.get(i) or {}).get("architecture")
        if tries and (model.get(i) or {}).get("failed before") not in (None, "none"):
            continue
        if a and a != "?" and i in failed:
            arch[a].append((when[i], i))
    rows = []                                            # (project, new, month)
    kept = 0
    for a, rs in arch.items():
        rs.sort()
        if rs[0][0] < start + timedelta(days=SETTLE) or len(rs) < FIRST + LATER:
            continue
        kept += 1
        rows += [(i, k < FIRST, t.strftime("%Y-%m")) for k, (t, i) in enumerate(rs)]
    lines = [f"{dataset}: {len(arch)} architectures, {kept} first seen after the log's first {SETTLE} days with "
             f"{FIRST + LATER} or more requests; {sum(n for _, n, _ in rows)} new requests (each one's first {FIRST}), "
             f"{sum(not n for _, n, _ in rows)} later" + ("; requests whose model failed before left out" if tries else "")]

    def weighted(rs):
        by = defaultdict(lambda: ([], []))
        for i, new, m in rs:
            by[m][0 if new else 1].append(failed[i])
        total = weight = 0.0
        for new, later in by.values():
            if new and later:
                total += len(new) * (st.mean(new) - st.mean(later))
                weight += len(new)
        return total / weight if weight else None
    rng = random.Random(0)
    if not rows:
        lines.append("  too few")
    else:
        d = weighted(rows)
        draws = sorted(x for x in (weighted([rng.choice(rows) for _ in rows]) for _ in range(DRAWS)) if x is not None)
        lo, hi = draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws)) - 1]
        lines.append(f"  failed: new {st.mean(failed[i] for i, n, _ in rows if n):.2f}, later "
                     f"{st.mean(failed[i] for i, n, _ in rows if not n):.2f}; within months, new less later "
                     f"{d * 100:+.1f} points ({lo * 100:+.1f} to {hi * 100:+.1f})")
        lines.append(f"  pass mark 5 points or more, the interval above zero: "
                     f"{'passed' if d >= 0.05 and lo > 0 else 'not passed'}")
        cell = defaultdict(list)
        for i in minutes:
            if not failed.get(i) and i in when:
                cell[(band((model.get(i) or {}).get("parameters")), when[i].strftime("%Y-%m"))].append(
                    math.log(minutes[i]))
        mid = {c: st.median(v) for c, v in cell.items() if len(v) >= 5}
        dist = {True: [], False: []}
        for i, new, m in rows:
            c = (band((model.get(i) or {}).get("parameters")), m)
            if i in minutes and not failed[i] and c in mid:
                dist[new].append(abs(math.log(minutes[i]) - mid[c]))
        if len(dist[True]) >= 20 and len(dist[False]) >= 20:
            gap = lambda a, b: st.median(a) - st.median(b)
            g = gap(dist[True], dist[False])
            boot = sorted(gap([rng.choice(dist[True]) for _ in dist[True]], [rng.choice(dist[False]) for _ in dist[False]])
                          for _ in range(DRAWS))
            lines.append(f"  minutes, the distance from like requests in log: new {st.median(dist[True]):.3f} "
                         f"(n {len(dist[True])}), later {st.median(dist[False]):.3f} (n {len(dist[False])}); "
                         f"{g:+.3f} ({boot[int(0.025 * DRAWS)]:+.3f} to {boot[int(0.975 * DRAWS) - 1]:+.3f})")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / ("new-option-first-tries.txt" if tries else "new-option.txt")).write_text(text + "\n",
                                                                                                encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
