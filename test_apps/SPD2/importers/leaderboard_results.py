"""The Open LLM Leaderboard's result files (data/llm/llm-training/source/leaderboard-results/<owner>/<model>/
results_*.json): BBH, GPQA, MATH Lvl 5 and MUSR scored by their subtasks (24, 3, 7 and 3), each model's earliest
file kept (2026-12-29, data/llm/llm-training/SNN.md 81, 107), read by the importer and the tests alike.

   scored()    {model, lower-cased: {benchmark: (whole, {subtask: score})}}, scores as the files give them, 0 to 1"""

import glob
import json

from business import DATA

SOURCE = DATA / "llm" / "llm-training" / "source" / "leaderboard-results"
GROUPS = {"BBH": ("leaderboard_bbh", "acc_norm,none"), "GPQA": ("leaderboard_gpqa", "acc_norm,none"),
          "MATH Lvl 5": ("leaderboard_math_hard", "exact_match,none"), "MUSR": ("leaderboard_musr", "acc_norm,none")}


def scored(progress=None):
    """Each model's earliest result file's benchmarks by subtask; progress, where given, a Progress-like step()."""
    files = sorted(glob.glob(str(SOURCE / "*" / "*" / "*.json")))
    earliest = {}
    for f in files:
        parts = f.replace("\\", "/").split("/")
        model = f"{parts[-3]}/{parts[-2]}".lower()
        if progress:
            progress.step()
        d = json.loads(open(f, encoding="utf-8").read())
        if model in earliest and d.get("date", 0) >= earliest[model][0]:
            continue
        r = d.get("results") or {}
        got = {}
        for name, (group, key) in GROUPS.items():
            whole = (r.get(group) or {}).get(key)
            stem = group.removesuffix("_hard") + "_"     # MATH's subtasks are leaderboard_math_<part>_hard
            subs = {k: v[key] for k, v in r.items() if k.startswith(stem) and k != group
                    and isinstance(v.get(key), (int, float))}
            if isinstance(whole, (int, float)) and subs:
                got[name] = (whole, subs)
        earliest[model] = (d.get("date", 0), got)
    return {m: g for m, (_, g) in earliest.items()}


def count():
    """How many result files, for a progress bar."""
    return len(glob.glob(str(SOURCE / "*" / "*" / "*.json")))
