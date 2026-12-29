"""Benchmark data named (2026-12-23, a review, data/llm-training/SNN.md 24): whether projects whose records name data
from a benchmark's source gain more on that benchmark over their bases than the others of their method that name
data. A project's gain is its score less its bases' mean (the bases all scored); the named data the descriptor
"names <benchmark> data" (yes or no, where any dataset is named). For each benchmark: the median gain of the naming
against the rest, the difference with its 95% interval resampling the projects, within each method pooled (each
gain less its method's median among the rest). Pass mark, fixed before its first run (SNN.md 24): 1 point or more,
the interval above zero, on 2 or more benchmarks with LEAST or more naming.

   py -m testing.forecasting.leakage <dataset>     writes the dataset's section of data/prospectingclaude/leakage.txt"""

import statistics as st
import sys

import business
from simulation import across
from simulation.outcomes import described
from simulation.scoring import interval, median

SOURCES = {"llm-training": {"scores": ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO"), "base": "base",
                            "named": "model.names {} data", "methods": ("finetuning", "merge", "scratch", "continued")}}
LEAST = 20


def run(M, c, say):
    own = {}
    for r in M["trace"]:
        if r.metric in c["scores"] and isinstance(r.value, (int, float)):
            own.setdefault(r.project, {})[r.metric] = r.value
    passed = []
    for s in c["scores"]:
        rows = []                                          # (method, named, gain)
        for i, sel in M["selections"].items():
            named = described(M, i, c["named"].format(s))
            bases = [x.values.get(s) for x in sel.instances.values() if x.node == c["base"]]
            if named is None or s not in own.get(i, {}) or not bases or \
                    not all(isinstance(b, (int, float)) for b in bases):
                continue
            method = next((x.node for x in sel.instances.values() if x.node in c["methods"]), "none")
            rows.append((method, named == "yes", own[i][s] - st.fmean(bases)))
        rest = {m: median([g for mm, n, g in rows if mm == m and not n]) for m in {r[0] for r in rows}}
        cases = [(n, g - rest[m]) for m, n, g in rows if rest[m] is not None]
        k = sum(n for n, _ in cases)
        if k < 2 or k == len(cases):
            say(f"  {s}: {k} naming its data of {len(cases)}, too few")
            continue
        gap = lambda cs: (median([g for n, g in cs if n]) or 0) - (median([g for n, g in cs if not n]) or 0) \
            if any(n for n, _ in cs) and not all(n for n, _ in cs) else None
        low, high = interval(cases, gap) or (float("nan"),) * 2
        say(f"  {s}: {k} of {len(cases)} naming its data; the gain over the bases, each less its method's median "
            f"among the rest, naming less the rest {gap(cases):+.2f} points ({low:+.2f} to {high:+.2f})")
        if k >= LEAST:
            passed.append(gap(cases) >= 1 and low > 0)
    say(f"pass mark 1 point or more, the interval above zero, on 2 or more benchmarks with {LEAST} or more naming: "
        f"{'passed' if sum(passed) >= 2 else 'not passed'} ({sum(passed)} of {len(passed)} readable)")


def main(dataset):
    if dataset not in SOURCES:
        sys.exit(f"leakage: one of {', '.join(SOURCES)}")
    M = business.load_model(dataset)
    with across("leakage.txt", dataset, list(SOURCES)):
        run(M, SOURCES[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
