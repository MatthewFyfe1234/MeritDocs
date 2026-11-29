"""Pre-operative workup: is its gain from the descriptors (48% against the plain median's 90%) the planned admission
sorting elective from urgent? The workup runs from admission, or leaving the ED, to leaving for theatre, mostly the
wait for a theatre slot, so an elective patient admitted the day of surgery waits hours and an urgent one days.

Leave-one-out on MIMIC's evaluation folds (1,500 admissions), each step forecast with what it reads limited four ways:
nothing, the admission (planned or not) alone, every descriptor but the admission, and every descriptor (as now).
Typical error and the share over at r 0.8 at the workup, and the whole stay; and the workup's median hours by
admission, planned or not.

   py -m simulation.mimic_iv.preop_planned       writes data/mimic-iv/prospectingclaude/preop-planned.txt"""

import statistics as st

import business
from simulation import evaluation, results
from simulation.prospecting import model, pct, two


def main():
    M = business.load_model("mimic-iv")
    every = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors} | set(M["T"].nodes)
    admission = ("patient", "admission")
    variants = {"nothing": set(), "the admission alone": {admission}, "every descriptor but the admission":
                every - {admission}, "every descriptor (as now)": every}
    lines = ["MIMIC-IV pre-operative workup, leave-one-out: typical error (share over at r 0.8), the plain median's "
             "beside"]
    for name, uses in variants.items():
        with model(uses=lambda M, u=uses: {**M["uses"], "duration": set(u)}):
            e = evaluation.evaluation("mimic-iv", metric="duration", contexts=False)
        s = e["steps"].get("pre-op")
        whole = f"whole stay {pct(e['typical'].get('model'))} ({two(e['summary'][0.8]['model'])})"
        step = (f"pre-op (n {s['n']}) {pct(s['typical'].get('model'))} ({two(s['summary'][0.8]['model'])}), plain "
                f"{pct(s['typical'].get('baseline'))}") if s else "pre-op not forecast"
        lines.append(f"  {name}: {step}; {whole}")
        print(lines[-1], flush=True)
    hours = {"Planned": [], "Unplanned": []}
    for r in M["trace"]:
        if r.step == "pre-op" and r.metric == "duration":
            root = M["selections"][r.project].instances
            kind = next((x.values.get("admission") for x in root.values() if x.node == "patient"), None)
            if kind in hours:
                hours[kind].append(r.value)
    lines.append("  the workup's hours by admission: " + "; ".join(
        f"{k} {len(v)} stays, median {st.median(v):.0f}" for k, v in hours.items() if v))
    text = "\n".join(lines)
    print(text)
    (results("mimic-iv") / "preop-planned.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
