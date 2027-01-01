"""Revisions as variants (2026-12-29, data/llm/llm-training/SNN.md 99; data/llm/CLAIMS.md 60): a model evaluated by the
leaderboard at two revisions of its repository (config.model_revision in the result files), at the same precision. A
revision is a new variant of the product where its scores move beyond what the questions' noise moves them: each
pair of consecutive revisions, the change on each score against the floor of a difference, 0.674 times the root of
the two standard errors squared summed; the median change in floors, and the shares that fall or rise by more than
twice it (a regression the record would catch, an improvement).

Pass mark, fixed before its run: the median change twice its floor or more on 4 or more of the six scores.

   py -m testing.forecasting.revisions     writes data/llm/llm-training/prospectingclaude/revisions.txt"""

import glob
import json
import math
import sys
from collections import defaultdict

from simulation.progress import Progress
from simulation.scoring import median
from testing.checks.noise_floor import KEYS, SOURCE, Z


def main():
    files = sorted(glob.glob(str(SOURCE / "leaderboard-results" / "*" / "*" / "*.json")))
    seen = defaultdict(dict)                             # (model, dtype): {revision: (date, {score: (value, se)})}
    bar = Progress("result files", len(files))
    for f in files:
        bar.step()
        parts = f.replace("\\", "/").split("/")
        d = json.loads(open(f, encoding="utf-8").read())
        c, r = d.get("config") or {}, d.get("results") or {}
        rev, when = c.get("model_revision"), d.get("date", 0)
        if not rev:
            continue
        scores = {}
        for s, (group, key) in KEYS.items():
            g = r.get(group) or {}
            v, se = g.get(key.replace("_stderr", "")), g.get(key)
            if isinstance(v, (int, float)) and isinstance(se, (int, float)):
                scores[s] = (v, se)
        k = (f"{parts[-3]}/{parts[-2]}", c.get("model_dtype"))
        if rev not in seen[k] or when < seen[k][rev][0]:
            seen[k][rev] = (when, scores)
    pairs = []
    for revs in seen.values():
        ordered = sorted(revs.values(), key=lambda x: x[0])
        pairs += [(a[1], b[1]) for a, b in zip(ordered, ordered[1:])]
    print(f"{len(seen)} models at a precision, {len(pairs)} pairs of consecutive revisions")
    passed = 0
    for s in KEYS:
        ratios = []
        for a, b in pairs:
            if s in a and s in b:
                floor = Z * math.sqrt(a[s][1] ** 2 + b[s][1] ** 2)
                if floor > 0:
                    ratios.append((b[s][0] - a[s][0]) / floor)
        if len(ratios) < 20:
            print(f"  {s}: {len(ratios)} pairs, too few")
            continue
        m = median([abs(x) for x in ratios])
        passed += m >= 2
        print(f"  {s} (n {len(ratios)}): the median change {m:.1f} floors; unchanged {sum(x == 0 for x in ratios) / len(ratios):.2f}, "
              f"fell by more than two {sum(x < -2 for x in ratios) / len(ratios):.2f}, rose by more than two "
              f"{sum(x > 2 for x in ratios) / len(ratios):.2f}")
    print(f"pass mark twice the floor or more on 4 or more of six: {'passed' if passed >= 4 else 'not passed'} ({passed})")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
    (results("llm-training") / "revisions.txt").write_text(out.getvalue(), encoding="utf-8")
