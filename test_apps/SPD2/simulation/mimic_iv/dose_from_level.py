"""A material's quantity set by the product's state: the dose ordered forecast through the model from the level read
before the order (a metric depending on another at the step), leave-one-out, with the patient's age and weight;
against the dose forecast without the level and the plain median dose. Insulin is dosed on a sliding scale from the
glucose; potassium and magnesium repletion by protocol from the level. The orders and levels as in
simulation.mimic_iv.responses_model.

   py -m simulation.mimic_iv.dose_from_level [stays]    writes data/mimic-iv/prospectingclaude/dose-from-level.txt"""

import statistics as st
import sys

import business
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.analysis.trace import Record
from simulation import results
from simulation.mimic_iv.responses_model import MATERIALS, STEP, SAMPLES, cases, levels
from simulation.progress import Progress
from simulation.scoring import beyond, others_median

OUT = results("mimic-iv") / "dose-from-level.txt"
WANTED = ("insulin (Humalog)", "potassium chloride", "magnesium sulfate")


def main(limit=1000):
    M = business.load_model("mimic-iv")
    stays = {int(p.rsplit("-", 1)[1]): p for p in {r.project for r in M["trace"] if r.step == STEP}}
    base = {("patient", "age"), ("patient", "weight")}
    all_levels = levels()
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    for name, label, unit, per, level, kind, *_ in MATERIALS:
        if name not in WANTED:
            continue
        o = cases(label, unit, per, level, kind, all_levels, stays)
        dose, lv = f"{name} dose", f"{level} before"
        trace = []
        for r in o.iter_rows(named=True):
            p, t = stays[r["hadm_id"]], str(r["time"])
            trace += [Record(p, STEP, t, None, None, None, dose, r["units"]),
                      Record(p, STEP, t, None, None, None, lv, r["before"])]
        rows = list(o.iter_rows(named=True))
        tested = rows if len(rows) <= limit else [rows[k * len(rows) // limit] for k in range(limit)]
        memo, out = {}, []
        args = lambda i: (STEP, dose, i, trace, M["selections"], M["mu"], M["T"])
        bar = Progress(name, len(tested))
        for r in tested:
            bar.step()
            i = stays[r["hadm_id"]]
            at = distribution(*args(i), uses=base | {(DEPENDS, lv)}, depends=lv, at=r["before"], samples=SAMPLES,
                              memo=memo)
            plain = distribution(*args(i), uses=base, samples=SAMPLES, memo=memo)
            if at and plain:
                out.append((r["units"], r["before"], at, plain))
        doses = [u for u, *_ in out]
        med = st.median(doses)
        err = lambda fs: st.median(abs(a - f) for a, f in zip(doses, fs))
        over = lambda fs: sum(beyond(a, f) for a, f in zip(doses, fs)) / len(doses)
        say(f"== {name} from the {level}: {len(out)} orders tested; median dose {med:.1f} units of {per:g} {unit}, "
            f"{len(set(round(u, 1) for u in doses))} distinct doses")
        say(f"  median absolute error, dose units: from the level {err([percentile(f, 0.5) for *_, f, _ in out]):.2f} "
            f"(over at r 0.8 {over([percentile(f, 0.8) for *_, f, _ in out]):.2f}) | without it "
            f"{err([percentile(f, 0.5) for *_, f in out]):.2f} ({over([percentile(f, 0.8) for *_, f in out]):.2f}) "
            f"| plain median {err(others_median(doses)):.2f} (each order's own left out)")
        bands = sorted(out, key=lambda x: x[1])
        cells = []
        for k in range(4):
            b = bands[k * len(bands) // 4:(k + 1) * len(bands) // 4]
            cells.append(f"{level} {b[0][1]:g}-{b[-1][1]:g}: dose {st.median(u for u, *_ in b):.1f}, forecast "
                         f"{st.median(percentile(f, 0.5) for *_, f, _ in b):.1f}")
        say("  by quarter of the level: " + " | ".join(cells))
        say()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:2]))
