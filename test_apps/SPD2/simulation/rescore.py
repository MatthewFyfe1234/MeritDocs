"""The main evaluations rescored by the ratio error (2026-11-29): the typical error divides by the forecast, so a forecast
above the actual is at most 100% off and one below any amount, favouring forecasts that run high; the ratio error,
exp(median |log(actual / forecast)|) - 1, treats over and under alike (simulation.scoring.ratio_error). Read from
each dataset's saved evaluation-<metric>.json and evaluation-<metric>-nocontext.json, which keep every project's
actual and forecasts, so nothing is rerun; scored as the evaluation scores, on the projects both forecast.

   py -m simulation.rescore      writes data/prospectingclaude/rescore.txt"""

import json
import re

from business import DATA
from simulation import results
from simulation.scoring import error, ratio_error

MAIN = re.compile(r"^evaluation-[a-z]+(-nocontext)?\.json$")


def median(values):
    v, n = sorted(values), len(values)
    return None if not n else v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def rescored(path):
    e = json.loads(path.read_text(encoding="utf-8"))
    has = lambda p, kind: p[kind].get("0.5") is not None
    projects = e["projects"]
    both = [p for p in projects if has(p, "model") and has(p, "baseline")]
    scored = both if any(has(p, "baseline") for p in projects) else [p for p in projects if has(p, "model")]
    out = {"n": len(scored), "tested": len(projects)}
    for kind in ("model", "baseline"):
        pairs = [(p["actual"], p[kind]["0.5"]) for p in scored if has(p, kind)]
        out[kind] = (median([error(a, f) for a, f in pairs]), median([ratio_error(a, f) for a, f in pairs]),
                     sum(f > a for a, f in pairs) / len(pairs) if pairs else None)
    return out


def main():
    pct = lambda x: "-" if x is None else "miss" if x == float("inf") else f"{100 * x:.0f}%"
    lines = ["The main evaluations, typical error and ratio error (over and under alike), model and baseline on the",
             "projects both forecast; high: the share of forecasts above the actual at r 0.5.",
             "", f"{'dataset':20} {'run':28} {'n':>4}  {'typical m / b':>13}  {'ratio m / b':>13}  {'high m / b':>11}"]
    for folder in sorted(p for p in DATA.iterdir() if (p / "prospectingclaude").is_dir()):
        for path in sorted(p for p in (folder / "prospectingclaude").iterdir() if MAIN.match(p.name)):
            r = rescored(path)
            m, b = r["model"], r["baseline"]
            share = lambda x: "-" if x is None else f"{x:.2f}"
            lines.append(f"{folder.name:20} {path.stem[11:]:28} {r['n']:>4}  {pct(m[0]):>5} / {pct(b[0]):<5}  "
                         f"{pct(m[1]):>5} / {pct(b[1]):<5}  {share(m[2]):>4} / {share(b[2]):<4}")
            print(lines[-1], flush=True)
    (results(None) / "rescore.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
