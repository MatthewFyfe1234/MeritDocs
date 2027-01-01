"""A merge forecast from its recipe (2026-12-29, data/llm/llm-training/SNN.md 77; data/llm/CLAIMS.md 17, 18): the
mergekit recipe its card states (source/hub/<owner>__<model>.md: its models, their weights, its base, its method and
slerp's t) read as the arithmetic the method does, applied to the parents' leaderboard scores, against the plain mean
of the parents, the rule 65 found best. Read from the leaderboard's contents and the cards directly, no forecast:
whether the recipe carries information the parents' mean lacks.

   slerp                    (1 - t) the base's score + t the other's, t the mean of the recipe's t values
   linear, della_linear,    the parents' mean weighted by the recipe (equal where unweighted)
   dare_linear
   ties, dare_ties, della,  the base's score plus each other model's difference from it, weighted (the weights summed
   task_arithmetic,         to one where the recipe normalises, as ties and its kin do by default, task_arithmetic
   breadcrumbs              not)
   any other (model_stock,  the plain mean, so it counts alike in both
   sce, passthrough, ...)

On the merges whose every model in the recipe is on the leaderboard with the score, the merge too; each score's
median |actual - forecast| of each, and the recipe's less the mean's, paired, with its 95% interval; by method beside.

Pass mark, fixed before its run (SNN.md 77): the recipe below the mean, its interval below zero, on 4 or more of the
six scores. With "differing" (SNN.md 80), only the merges whose recipe forecast differs from the mean by a tenth of a
point or more: in 77 most recipes gave the mean itself, so the paired median was zero whatever the rest showed.

With "adoption" (SNN.md 104), a method's record in a quarter against its take-up the next (see adoption).

   py -m testing.forecasting.recipes [differing|adoption]    writes data/llm/llm-training/prospectingclaude/recipes[-differing].txt"""

import json
import statistics as st
from collections import Counter, defaultdict

from business import DATA
from importers.cards import DIFF, MEAN, recipe
from simulation.scoring import interval, median

SOURCE = DATA / "llm" / "llm-training" / "source"
SCORES = ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO")


def forecast(r, score):
    """The recipe's forecast and the parents' plain mean, None where the recipe cannot be read on the score."""
    names = [n for n, _ in r["models"]]
    if r["base"] and r["base"] not in names:
        names.append(r["base"])
    if len(names) < 2 or any(score not in r["scores"].get(n, {}) for n in names):
        return None
    s = lambda n: r["scores"][n][score]
    mean = st.mean(s(n) for n in names)
    m = r["method"]
    if m == "slerp" and r["base"] and r["t"] is not None and len(names) == 2:
        other = next(n for n in names if n != r["base"])
        return (1 - r["t"]) * s(r["base"]) + r["t"] * s(other), mean
    if m in MEAN:
        ws = [(n, w if w is not None else 1.0) for n, w in r["models"] if n in names]
        total = sum(w for _, w in ws)
        return (sum(w * s(n) for n, w in ws) / total if total else mean), mean
    if m in DIFF and r["base"]:
        others = [(n, w if w is not None else 1.0) for n, w in r["models"] if n != r["base"]]
        if not others:
            return None
        total = sum(w for _, w in others) if r["normalize"] else 1.0
        return s(r["base"]) + sum(w * (s(n) - s(r["base"])) for n, w in others) / (total or 1.0), mean
    return mean, mean


def adoption():
    """(2026-12-29, SNN.md 104; data/llm/CLAIMS.md 58) a merge method's record in a quarter, its merges' median gain on
       the six scores' mean over their parents' mean, against the change in its share of the merges from that quarter
       to the next; methods with 5 or more merges in the quarter, by rank."""
    from simulation.scoring import spearman
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    avg = {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        if all(isinstance(r.get(s), (int, float)) for s in SCORES):
            avg.setdefault(r["fullname"].lower(), (r.get("Submission Date") or "", st.mean(r[s] for s in SCORES)))
    by = defaultdict(lambda: defaultdict(list))         # quarter: method: [gain]
    for r in rows:
        card = SOURCE / "hub" / (r["fullname"].replace("/", "__") + ".md")
        name = r["fullname"].lower()
        if name not in avg or not card.is_file():
            continue
        got = recipe(card.read_text(encoding="utf-8", errors="replace"))
        if not got:
            continue
        when = avg[name][0]
        q = f"{when[:4]} Q{(int(when[5:7]) - 1) // 3 + 1}" if len(when) >= 7 else None
        parents = [n.lower() for n, _ in got["models"]] + ([got["base"].lower()] if got["base"] else [])
        gain = (avg[name][1] - st.mean(avg[p][1] for p in set(parents))) if parents and all(
            p in avg for p in parents) else None
        if q:
            by[q][got["method"]].append(gain)
    quarters = sorted(by)
    pairs = []
    for q, nxt in zip(quarters, quarters[1:]):
        total, total_next = sum(map(len, by[q].values())), sum(map(len, by[nxt].values()))
        for m, gains in by[q].items():
            known = [g for g in gains if g is not None]
            if len(known) >= 5:
                pairs.append((median(known), len(by[nxt].get(m, [])) / total_next - len(gains) / total))
    print("merges with a recipe by quarter: " + "; ".join(f"{q} {sum(map(len, by[q].values()))}" for q in quarters))
    if len(pairs) < 10:
        print(f"  {len(pairs)} methods and quarters with 5 or more merges scored with their parents, too few")
        return
    rho = lambda ps: spearman([a for a, _ in ps], [b for _, b in ps])
    ci = interval(pairs, rho)
    print(f"  {len(pairs)} methods and quarters: the median gain over the parents against the change in share the "
          f"quarter after, {rho(pairs):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


def main(differing=False):
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    scored = {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        scored.setdefault(r["fullname"].lower(), {s: r[s] for s in SCORES if isinstance(r.get(s), (int, float))})
    found, methods = [], Counter()
    for r in rows:
        card = SOURCE / "hub" / (r["fullname"].replace("/", "__") + ".md")
        if not card.is_file():
            continue
        got = recipe(card.read_text(encoding="utf-8", errors="replace"))
        if not got:
            continue
        methods[got["method"]] += 1
        got["name"] = r["fullname"].lower()
        names = [n for n, _ in got["models"]] + ([got["base"]] if got["base"] else [])
        got["scores"] = {n: scored.get(n.lower(), {}) for n in names}
        found.append(got)
    print(f"{len(found)} merges with a recipe on their card; by method {dict(methods.most_common())}")
    passed = 0
    for score in SCORES:
        pairs, by = [], defaultdict(list)
        for g in found:
            f = forecast(g, score)
            y = scored.get(g["name"], {}).get(score)
            if f is None or y is None or (differing and abs(f[0] - f[1]) < 0.1):
                continue
            pairs.append((abs(y - f[0]), abs(y - f[1])))
            by[g["method"] if g["method"] in (DIFF | MEAN | {"slerp"}) else "other (the mean)"].append(pairs[-1])
        if not pairs:
            print(f"  {score}: none readable")
            continue
        d = [a - b for a, b in pairs]
        ci = interval(d, median)
        below = ci[1] < 0
        passed += below
        print(f"  {score} (n {len(pairs)}): the recipe {median([a for a, _ in pairs]):.2f}, the parents' mean "
              f"{median([b for _, b in pairs]):.2f}; less it {median(d):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); "
              f"below with its interval: {'yes' if below else 'no'}")
        print("    by method: " + "; ".join(f"{m} {median([a for a, _ in v]):.2f} | {median([b for _, b in v]):.2f} "
                                         f"(n {len(v)})" for m, v in sorted(by.items())))
    print(f"pass mark below on 4 or more of six: {'passed' if passed >= 4 else 'not passed'} ({passed})")


if __name__ == "__main__":
    import contextlib
    import io
    import sys
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    differing, adopting = sys.argv[1:] == ["differing"], sys.argv[1:] == ["adoption"]
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        adoption() if adopting else main(differing)
    name = "recipes-adoption.txt" if adopting else "recipes-differing.txt" if differing else "recipes.txt"
    (results("llm-training") / name).write_text(out.getvalue(), encoding="utf-8")
