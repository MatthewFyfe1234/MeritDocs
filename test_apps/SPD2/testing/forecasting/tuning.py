"""The fine-tuning work as its card records it (2026-12-29, data/llm/llm-training/SNN.md 78 and 79; data/llm/CLAIMS.md
19 and 20): the training settings and the loss table the trainer writes into a card (source/hub/<owner>__<model>.md,
"- learning_rate: ...", "- num_epochs: ...", "### Training results"), read against the fine-tune's change on each
leaderboard score over its one base's (the leaderboard's contents, the base its Base Model). Whether the work's own
record bears on what the step changes: the rank correlation, 95% interval over the models.

   settings    the learning rate (its log) and the epochs (SNN.md 78)
   loss        the last validation loss in the table (SNN.md 79)

Pass marks, fixed before their runs: on IFEval, the setting's or the loss's correlation with the change, its
interval clear of zero (either setting, for settings).

   py -m testing.forecasting.tuning settings|loss     writes data/llm/llm-training/prospectingclaude/tuning-<mode>.txt"""

import json
import math
import sys

from business import DATA
from importers.cards import training_record
from simulation.scoring import interval, spearman

SOURCE = DATA / "llm" / "llm-training" / "source"
SCORES = ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO")


def main(mode):
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    scored = {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        scored.setdefault(r["fullname"].lower(), (r, {s: r[s] for s in SCORES if isinstance(r.get(s), (int, float))}))
    cases = []
    for name, (r, own) in scored.items():
        base = (r.get("Base Model") or "").strip().lower()
        card = SOURCE / "hub" / (r["fullname"].replace("/", "__") + ".md")
        if not base or base == name or base not in scored or not card.is_file():
            continue
        if "merge" in (r.get("Type") or "").lower() or r.get("Merged"):
            continue
        got = training_record(card.read_text(encoding="utf-8", errors="replace"))
        cases.append((got, own, scored[base][1]))
    keys = ("learning rate", "epochs") if mode == "settings" else ("loss",)
    print(f"llm-training {mode}: {len(cases)} fine-tunes with one base on the leaderboard and a card")
    passed = False
    for key in keys:
        for score in SCORES:
            pairs = [(math.log(g[key]) if key == "learning rate" and g[key] > 0 else g[key], own[score] - base[score])
                     for g, own, base in cases if g[key] is not None and score in own and score in base]
            if len(pairs) < 20:
                print(f"  {key}, {score}: {len(pairs)} models, too few")
                continue
            rho = spearman([x for x, _ in pairs], [y for _, y in pairs])
            ci = interval(pairs, lambda ps: spearman([x for x, _ in ps], [y for _, y in ps]))
            if rho is None or ci is None:
                print(f"  {key}, {score}: one value only")
                continue
            clear = ci[0] > 0 or ci[1] < 0
            passed |= clear and score == "IFEval"
            print(f"  {key}, {score} (n {len(pairs)}): rank correlation with the change {rho:+.2f} "
                  f"({ci[0]:+.2f} to {ci[1]:+.2f}){'; clear of zero' if clear else ''}")
    print(f"pass mark on IFEval, clear of zero: {'passed' if passed else 'not passed'}")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main(sys.argv[1])
    (results("llm-training") / f"tuning-{sys.argv[1]}.txt").write_text(out.getvalue(), encoding="utf-8")
