"""Choosing for two parties' priorities from the forecasts (2026-12-29, data/llm/llm-training/SNN.md 100; data/llm/
CLAIMS.md 65): two scores of one dataset, each weighted by a party (on UGI, W/10 the public's willingness to be
answered, NatInt the developer's general knowledge). On the models both saved runs forecast (descriptors-on-<a>.json,
-<b>.json, r 0.5), each score scaled by its spread over them, for 11 weights from all on a to all on b: the model
the forecasts rank first, whether it is on the actual front (no model better on both), and its regret, the actual
best's weighted score less its own over the actual range; against a random choice's mean regret.

Pass mark, fixed before its run: on the front at 8 or more of the 11 weights, its mean regret under half a random
choice's (as llm-training SNN.md 32's).

   py -m testing.forecasting.choose_front <dataset> <a> <b>     writes data/<dataset>/prospectingclaude/choose-front.txt"""

import statistics as st
import sys

from simulation import Outdated, saved_runs
from simulation.descriptors import named

WEIGHTS = 11


def main(dataset, a, b):
    a, b = named(dataset, a), named(dataset, b)
    files = {m: f"descriptors-on-{m.replace('/', '-')}.json" for m in (a, b)}
    try:
        saved = saved_runs(dataset, list(files.values()))
    except (Outdated, KeyError, OSError) as e:
        print(f"{dataset}: not read, {e}")
        return
    got = {}
    for m, name in files.items():
        for p in saved[name]["projects"]:
            f = p["model"].get("0.5")
            if f is not None and isinstance(p["actual"], (int, float)):
                got.setdefault(p["project"], {})[m] = (p["actual"], f)
    rows = [v for v in got.values() if len(v) == 2]
    if len(rows) < 20:
        print(f"{dataset} {a} and {b}: {len(rows)} models both forecast, too few")
        return
    sd = {m: st.pstdev([r[m][0] for r in rows]) or 1.0 for m in (a, b)}
    front = [r for r in rows if not any(o[a][0] >= r[a][0] and o[b][0] >= r[b][0] and
                                        (o[a][0] > r[a][0] or o[b][0] > r[b][0]) for o in rows)]
    on, regrets, randoms = 0, [], []
    for k in range(WEIGHTS):
        w = k / (WEIGHTS - 1)
        actual = lambda r: w * r[a][0] / sd[a] + (1 - w) * r[b][0] / sd[b]
        forecast = lambda r: w * r[a][1] / sd[a] + (1 - w) * r[b][1] / sd[b]
        chosen = max(rows, key=forecast)
        best, worst = max(map(actual, rows)), min(map(actual, rows))
        span = (best - worst) or 1.0
        regrets.append((best - actual(chosen)) / span)
        randoms.append(st.mean((best - actual(r)) / span for r in rows))
        on += chosen in front
        print(f"  weight {w:.1f} on {a}: chosen {a} {chosen[a][0]:g}, {b} {chosen[b][0]:g}; regret {regrets[-1]:.2f} "
              f"(random {randoms[-1]:.2f}); on the front: {'yes' if chosen in front else 'no'}")
    print(f"{dataset} {a} and {b}: {len(rows)} models both forecast, {len(front)} on the actual front; the choice on it "
          f"at {on} of {WEIGHTS}, mean regret {st.mean(regrets):.2f} against random's {st.mean(randoms):.2f}")
    ok = on >= 8 and st.mean(regrets) < st.mean(randoms) / 2
    print(f"  pass mark on the front at 8 or more, regret under half random's: {'passed' if ok else 'not passed'}")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main(*sys.argv[1:4])
    (results(sys.argv[1]) / "choose-front.txt").write_text(out.getvalue(), encoding="utf-8")
