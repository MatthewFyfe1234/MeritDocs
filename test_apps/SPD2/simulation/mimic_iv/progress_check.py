"""A check on forecasting during progress in MIMIC (simulation.unfolding): why the whole stay given the hours spent
jumps from about 41% off after one step to 93-97% after two, almost never exceeded, on the rerun of 2026-11-26.

On STAYS stays evenly spaced, through unfolding's own checkpoints: at each, the steps done (the commonest sets), the
hours spent and still to come (medians), the baseline's forecast of what is left (its median) and how many of its
1,000 draws reached the hours spent (the baseline keeps only those, less the hours spent), and the model's median
beside them. A baseline far too long with few draws left says its tail given the hours spent is thin: the stays
at least that long are mostly the longest.

   py -m simulation.mimic_iv.progress_check     writes data/mimic-iv/prospectingclaude/progress-check.txt"""

import statistics as st
from collections import Counter, defaultdict

import business
from business.analysis.forecasting import percentile
from simulation import results, unfolding

STAYS = 300


def main():
    rows = unfolding.unfolding("mimic-iv", "duration", STAYS)
    M = business.load_model("mimic-iv")
    first = defaultdict(dict)                            # each stay's steps by when they began, as unfolding orders them
    for r in M["trace"]:
        if r.metric == "duration" and r.time:
            first[r.project][r.step] = min(first[r.project].get(r.step, str(r.time)), str(r.time))
    by_k = defaultdict(list)
    for k, actual, forecasts, i, *_ in rows:
        by_k[k].append((actual, forecasts, i))
    lines = [f"mimic-iv duration, forecasting during progress on {STAYS} stays: at each checkpoint, the steps done,"
             " hours spent and still to come (medians), the model's and the baseline's median for what is left, and"
             " the baseline's draws that reached the hours spent (of 1,000)"]
    for k in sorted(by_k):
        part = by_k[k]
        done = Counter(" > ".join(sorted(first[i], key=lambda s: (first[i][s], s))[:k]) for _, _, i in part)
        base = [f["baseline"] for _, f, _ in part if f.get("baseline")]
        model = [percentile(f["model"], 0.5) for _, f, _ in part if f.get("model")]
        lines.append(f"\n  after {k} done (n {len(part)}): still to come {st.median(a for a, _, _ in part):.0f} h; model"
                     f" {st.median(model):.0f} h; baseline {st.median(percentile(b, 0.5) for b in base):.0f} h, its"
                     f" draws left {st.median(len(b) for b in base):.0f} (of 1,000), no draws left in"
                     f" {len(part) - len(base)}")
        for steps, n in done.most_common(4):
            lines.append(f"    {n} with {steps} done")
    text = "\n".join(lines)
    print(text)
    (results("mimic-iv") / "progress-check.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
