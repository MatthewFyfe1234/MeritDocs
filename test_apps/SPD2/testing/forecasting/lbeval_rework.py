"""Rework on the leaderboard's queue, in time (2026-12-31, data/llm/lb-evaluation/SNN.md 11; after 10, where the time
folds' base rate and the model's like cases left "failed before" unused): every request in order of submission (its
queue record's date), forecast from the requests whose evaluation had ended by then (its start plus its minutes, or
its start where it has none):

   the period's rate    the share failing among those submitted in the WINDOW days before, or every earlier one
                        where fewer than FEW
   with rework          for a request whose model failed before (model.failed before once or more), the share failing
                        among earlier such requests, held towards the period's rate as if HOLD more; the period's
                        rate for the rest
   the past's rate      the share failing over all earlier requests, beside

No folds. Brier scores, the difference's 95% interval resampling the requests.

Pass mark, fixed before its run: with rework below the period's rate alone, its interval below zero.

   py -m testing.forecasting.lbeval_rework     writes data/llm/lb-evaluation/prospectingclaude/lbeval-rework.txt"""

import bisect
import statistics as st
from datetime import datetime, timedelta

import business
from simulation.scoring import interval

DATASET, WINDOW, FEW, HOLD, FIRST = "lb-evaluation", 30, 20, 5, 30


def requests():
    """[(submitted, known, failed, failed before)] in order of submission."""
    M = business.load_model(DATASET)
    sub, start, mins, failed = {}, {}, {}, {}
    for r in M["trace"]:
        if r.step == "queue" and r.time:
            sub[r.project] = min(sub.get(r.project, r.time), r.time)
        elif r.step == "evaluation" and r.metric == "failed":
            failed[r.project], start[r.project] = r.value == "yes", r.time
        elif r.step == "evaluation" and r.metric == "minutes" and isinstance(r.value, (int, float)):
            mins.setdefault(r.project, r.value)
    out = []
    for p, f in failed.items():
        sel = M["selections"][p]
        before = next((x.values.get("failed before") for x in sel.instances.values() if x.node == "model"), "none")
        t0 = datetime.fromisoformat(sub.get(p) or start[p])
        known = datetime.fromisoformat(start[p] or sub[p]) + timedelta(minutes=mins.get(p, 0))
        out.append((t0, max(known, t0), f, before not in (None, "none")))
    return sorted(out)


def main():
    rows = requests()
    first = rows[0][0] + timedelta(days=FIRST)           # a month's past before the first forecast
    ended = sorted((k, s, f, b) for s, k, f, b in rows)  # by when the outcome was known
    cases = []                                           # (period, with rework, the past's, failed, failed before)
    for s, _, f, b in rows:
        if s < first:
            continue
        known = ended[:bisect.bisect_left(ended, (s,))]
        if not known:
            continue
        past = [x[2] for x in known]
        recent = [x[2] for x in known if x[1] >= s - timedelta(days=WINDOW)]
        period = st.mean(recent) if len(recent) >= FEW else st.mean(past)
        rework = period
        if b:
            again = [x[2] for x in known if x[3]]
            rework = (sum(again) + HOLD * period) / (len(again) + HOLD)
        cases.append((period, rework, st.mean(past), float(f), b))
    brier = lambda cs, k: st.mean((c[k] - c[3]) ** 2 for c in cs)
    n_b = sum(c[4] for c in cases)
    print(f"{DATASET}: {len(cases)} requests forecast in order, {sum(c[3] for c in cases):.0f} failed; "
          f"{n_b} whose model failed before, {sum(c[3] for c in cases if c[4]):.0f} of them failing")
    print(f"  Brier: the past's rate {brier(cases, 2):.4f}, the period's ({WINDOW} days) {brier(cases, 0):.4f}, "
          f"with rework {brier(cases, 1):.4f}")
    diff = lambda cs: brier(cs, 1) - brier(cs, 0)
    ci = interval(cases, diff, draws=500)
    beside = lambda cs: brier(cs, 0) - brier(cs, 2)
    cb = interval(cases, beside, draws=500)
    print(f"  with rework less the period's {diff(cases):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f}); beside, the period's "
          f"less the past's {beside(cases):+.4f} ({cb[0]:+.4f} to {cb[1]:+.4f})")
    part = [c for c in cases if c[4]]
    if part:
        print(f"  on the {len(part)} whose model failed before: the period's {brier(part, 0):.4f}, with rework "
              f"{brier(part, 1):.4f}; they failed {st.mean(c[3] for c in part):.0%}, forecast "
              f"{st.mean(c[1] for c in part):.0%} with rework")
    print(f"  pass mark below the period's, its interval below zero: {'passed' if ci[1] < 0 else 'not passed'}")


if __name__ == "__main__":
    import contextlib
    import io
    import sys
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
    (results(DATASET) / "lbeval-rework.txt").write_text(out.getvalue(), encoding="utf-8")
