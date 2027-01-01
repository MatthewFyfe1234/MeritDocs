"""A benchmark's subtasks as metrics of their own (2026-12-29, data/llm/llm-training/SNN.md 81 and 82; data/llm/CLAIMS.md
21 and 22): the leaderboard's result files (source/leaderboard-results/<owner>/<model>/results_*.json, each model's
earliest) score BBH, GPQA, MATH Lvl 5 and MUSR by their subtasks (24, 3, 7 and 3). Whether the work's mark is read
finer than the benchmark, so the product is better described by its subtasks than by their sum:

   siblings    a fine-tune's change over its base on each subtask, forecast by its siblings' (the same base's
               other fine-tunes) median change on that subtask, against their median change on the whole benchmark
               laid on every subtask alike (SNN.md 81)
   forward     the same from the siblings submitted before it only, against the copy, the base's subtask scores
               unchanged (SNN.md 107: 81 drew on later siblings too)
   whole       107's subtask forecasts weighed into the benchmark, against the base's benchmark score (SNN.md 121)
   merges      a merge's score on each subtask, forecast by its parents' best on that subtask, against the
               parents' mean there; the parent best on the whole benchmark beside (SNN.md 82)

Each model's error the mean over the benchmark's subtasks of |actual - forecast|, in points; the paired difference,
its median and 95% interval over the models.

Pass marks, fixed before their runs: below, its interval below zero, on 3 or more of the four benchmarks.

   py -m testing.forecasting.subtasks siblings|forward|whole|merges    writes data/llm/llm-training/prospectingclaude/subtasks-<mode>.txt"""

import json
import statistics as st
import sys
from collections import defaultdict

from business import DATA
from importers import leaderboard_results
from importers.cards import recipe
from importers.leaderboard_results import GROUPS
from simulation.progress import Progress
from simulation.scoring import interval, median

SOURCE = DATA / "llm" / "llm-training" / "source"


def scored():
    """{model, lower-cased: {benchmark: (whole, {subtask: score})}} from each model's earliest result file."""
    return leaderboard_results.scored(Progress("result files", leaderboard_results.count()))


def report(name, diffs, a, b, labels):
    ci = interval(diffs, median)
    below = ci is not None and ci[1] < 0
    print(f"  {name} (n {len(diffs)}): {labels[0]} {median(a):.2f}, {labels[1]} {median(b):.2f} points; less it "
          f"{median(diffs):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); below with its interval: {'yes' if below else 'no'}")
    return below


def siblings(S, forward=False):
    """forward (SNN.md 107): only the siblings submitted before the fine-tune, as a forecast would have them, scored
       against the copy (the base's own subtask scores, no change) besides the whole benchmark's shift."""
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    children, sent = defaultdict(set), {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        name, base = r["fullname"].lower(), (r.get("Base Model") or "").strip().lower()
        sent.setdefault(name, r.get("Submission Date") or "9999")
        if base and base != name and not r.get("Merged") and name in S and base in S:
            children[base].add(name)
    children = {b: sorted(c) for b, c in children.items() if len(c) >= 2}
    print(f"{sum(len(c) for c in children.values())} fine-tunes under {len(children)} bases with 2 or more, all scored"
          + ("; each forecast from the siblings submitted before it" if forward else ""))
    passed = 0
    for bench in GROUPS:
        diffs, fine, whole, copy, to_copy = [], [], [], [], []
        for base, kids in children.items():
            if bench not in S[base]:
                continue
            bw, bs = S[base][bench]
            change = {k: (S[k][bench][0] - bw, {t: v - bs[t] for t, v in S[k][bench][1].items() if t in bs})
                      for k in kids if bench in S[k]}
            for k, (_, own) in change.items():
                others = [c for o, c in change.items() if o != k and (not forward or sent[o] < sent[k])]
                ts = [t for t in own if any(t in s for _, s in others)]
                if not others or not ts:
                    continue
                shift = median([w for w, _ in others])
                e_sub = st.mean(abs(own[t] - median([s[t] for _, s in others if t in s])) for t in ts) * 100
                e_whole = st.mean(abs(own[t] - shift) for t in ts) * 100
                e_copy = st.mean(abs(own[t]) for t in ts) * 100
                fine.append(e_sub)
                whole.append(e_whole)
                copy.append(e_copy)
                diffs.append(e_sub - e_whole)
                to_copy.append(e_sub - e_copy)
        if len(diffs) < 20:
            print(f"  {bench}: {len(diffs)} fine-tunes, too few")
            continue
        if forward:
            passed += report(bench, to_copy, fine, copy, ("siblings by subtask", "the copy"))
            report(bench + ", beside", diffs, fine, whole, ("siblings by subtask", "by the benchmark"))
        else:
            passed += report(bench, diffs, fine, whole, ("siblings by subtask", "by the benchmark"))
    print(f"pass mark below on 3 or more of four: {'passed' if passed >= 3 else 'not passed'} ({passed})")


def weights(S, bench):
    """{subtask: weight} that make the benchmark's whole from its subtasks over the result files, by least squares
       (the whole a mean of the subtasks weighed by their items, so near exact)."""
    import numpy as np
    rows = [(w, subs) for g in S.values() if bench in g for w, subs in [g[bench]]]
    ts = sorted({t for _, s in rows for t in s})
    full = [(w, s) for w, s in rows if all(t in s for t in ts)]
    A = np.array([[s[t] for t in ts] for _, s in full])
    b = np.array([w for w, _ in full])
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    return dict(zip(ts, x)), float(np.abs(A @ x - b).max()) * 100


def whole(S):
    """The benchmark from the subtasks, forward (2026-12-31, SNN.md 121): each fine-tune's benchmark score forecast as
       its base's subtask scores plus the median change of its siblings submitted before it, subtask by subtask,
       weighed into the benchmark (weights), against the copy, the base's own benchmark score; beside, the base's
       benchmark plus the siblings' median change on the whole. In the files' points (0 to 100, not normalised).
       Pass mark, fixed before its run: below the copy, its interval below zero, on 3 or more of the four."""
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    children, sent = defaultdict(set), {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        name, base = r["fullname"].lower(), (r.get("Base Model") or "").strip().lower()
        sent.setdefault(name, r.get("Submission Date") or "9999")
        if base and base != name and not r.get("Merged") and name in S and base in S:
            children[base].add(name)
    children = {b: sorted(c) for b, c in children.items() if len(c) >= 2}
    print(f"{sum(len(c) for c in children.values())} fine-tunes under {len(children)} bases with 2 or more, all "
          f"scored; each forecast from the siblings submitted before it")
    passed = 0
    for bench in GROUPS:
        W, worst = weights(S, bench)
        to_copy, to_whole, by_sub, copy = [], [], [], []
        for base, kids in children.items():
            if bench not in S[base]:
                continue
            bw, bs = S[base][bench]
            if not all(t in bs for t in W):
                continue
            for k in kids:
                if bench not in S[k]:
                    continue
                aw = S[k][bench][0]
                others = [o for o in kids if o != k and sent[o] < sent[k] and bench in S[o]
                          and all(t in S[o][bench][1] for t in W)]
                if not others:
                    continue
                sub = sum(W[t] * (bs[t] + median([S[o][bench][1][t] - bs[t] for o in others])) for t in W)
                shift = bw + median([S[o][bench][0] - bw for o in others])
                e_sub, e_copy, e_shift = abs(aw - sub) * 100, abs(aw - bw) * 100, abs(aw - shift) * 100
                by_sub.append(e_sub)
                copy.append(e_copy)
                to_copy.append(e_sub - e_copy)
                to_whole.append(e_sub - e_shift)
        if len(to_copy) < 20:
            print(f"  {bench}: {len(to_copy)} fine-tunes, too few")
            continue
        print(f"  {bench}: {len(W)} subtasks, weighed into the whole within {worst:.2f} points")
        passed += report(bench, to_copy, by_sub, copy, ("from the subtasks", "the copy"))
        report(bench + ", beside", to_whole, by_sub, [e - d for e, d in zip(by_sub, to_whole)],
               ("from the subtasks", "the siblings' change on the whole"))
    print(f"pass mark below on 3 or more of four: {'passed' if passed >= 3 else 'not passed'} ({passed})")


def merges(S):
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    found = []
    for r in rows:
        card = SOURCE / "hub" / (r["fullname"].replace("/", "__") + ".md")
        name = r["fullname"].lower()
        if name not in S or not card.is_file():
            continue
        got = recipe(card.read_text(encoding="utf-8", errors="replace"))
        if not got:
            continue
        parents = sorted({n.lower() for n, _ in got["models"]} | ({got["base"].lower()} if got["base"] else set()))
        if len(parents) >= 2 and all(p in S for p in parents):
            found.append((name, parents))
    print(f"{len(found)} merges with a recipe, the merge and every parent in the result files")
    passed = 0
    for bench in GROUPS:
        diffs, best, mean, overall = [], [], [], []
        for name, parents in found:
            if bench not in S[name] or any(bench not in S[p] for p in parents):
                continue
            subs = S[name][bench][1]
            top = max(parents, key=lambda p: S[p][bench][0])
            ts = [t for t in subs if all(t in S[p][bench][1] for p in parents)]
            if not ts:
                continue
            e_best = st.mean(abs(subs[t] - max(S[p][bench][1][t] for p in parents)) for t in ts) * 100
            e_mean = st.mean(abs(subs[t] - st.mean(S[p][bench][1][t] for p in parents)) for t in ts) * 100
            e_top = st.mean(abs(subs[t] - S[top][bench][1][t]) for t in ts) * 100
            best.append(e_best)
            mean.append(e_mean)
            overall.append(e_top)
            diffs.append(e_best - e_mean)
        if len(diffs) < 20:
            print(f"  {bench}: {len(diffs)} merges, too few")
            continue
        passed += report(bench, diffs, best, mean, ("best parent by subtask", "the parents' mean"))
        print(f"    the parent best on the whole benchmark {median(overall):.2f}")
    print(f"pass mark below on 3 or more of four: {'passed' if passed >= 3 else 'not passed'} ({passed})")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    mode = sys.argv[1]
    S = scored()
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        {"siblings": lambda: siblings(S), "forward": lambda: siblings(S, forward=True), "whole": lambda: whole(S),
         "merges": lambda: merges(S)}[mode]()
    (results("llm-training") / f"subtasks-{mode}.txt").write_text(out.getvalue(), encoding="utf-8")
