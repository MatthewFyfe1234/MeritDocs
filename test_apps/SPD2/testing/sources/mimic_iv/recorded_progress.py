"""Forecasting during progress over the recorded steps, in mimic-iv-hospital (2026-12-05). No admission records every
step its selection derives, so the whole admission cannot be scored (REPORT); the time still to come across an
admission's recorded steps can. Its recorded steps in the order they began; after each k done, the time still to
come over the rest of them, forecast two ways, leave-one-out (every other admission's records):

   steps    the remaining recorded steps' forecasts, summed sample by sample: knowing which steps remain
   whole    the recorded steps' summed forecast from the start, read given the time spent: its samples beyond the
            time spent, less it (none beyond: nothing left, a miss), as the whole-project forecast is read in
            simulation.unfolding

The time still to come is the remaining steps' recorded values summed: right where the steps run one after another,
so an admission whose recorded steps overlap in time is left out and counted, as unfolding leaves out overlapping
projects. Duration, the dataset's uses, contexts off; at most CAP admissions, evenly spaced. Typical error at r 0.5
(a share of the forecast) and in hours, the share over at r 0.8, and the checkpoints where the steps are closer than
the whole, with the sign test.

   py -m testing.sources.mimic_iv.recorded_progress      writes data/mimic-iv-hospital/prospectingclaude/recorded-progress.txt"""

import statistics as st

import business
import preparation
from business.analysis.forecasting import distribution, percentile, recorded_value
from simulation import results
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, error, sign_test

DATASET, METRIC, CAP, CHECKPOINTS = "mimic-iv-hospital", "duration", 500, (1, 2, 3, 4)


def main():
    M = business.load_model(DATASET)
    S, mu, T = M["selections"], M["mu"], M["T"]
    uses = M["uses"].get(METRIC)
    own = records_by_project(M["trace"])
    times = preparation.step_times(M)
    ids = sorted(i for i in S if i in own)
    if len(ids) > CAP:
        ids = [ids[j * len(ids) // CAP] for j in range(CAP)]
    memo = Memo().of(M["trace"])
    rows = {k: [] for k in CHECKPOINTS}                  # (actual left, steps samples, whole samples left)
    overlapping = short = 0
    bar = Progress("admissions", len(ids))
    for i in ids:
        bar.step()
        steps = sorted({r.step for r in own[i] if r.metric == METRIC and (i, r.step) in times},
                       key=lambda s: times[(i, s)][0])
        if len(steps) < 2:
            short += 1
            continue
        if any(times[(i, b)][0] < times[(i, a)][1] for a, b in zip(steps, steps[1:])):
            overlapping += 1                             # a later step begun before the one before ended
            continue
        values = {s: recorded_value(own[i], s, i, METRIC) for s in steps}
        forecast = {s: distribution(s, METRIC, i, M["trace"], S, mu, T, uses=uses, memo=memo) for s in steps}
        if any(v is None for v in values.values()) or any(f is None for f in forecast.values()):
            continue
        n = min(len(f) for f in forecast.values())
        total = [sum(forecast[s][j] for s in steps) for j in range(n)]
        for k in CHECKPOINTS:
            if k >= len(steps):
                break
            spent = sum(values[s] for s in steps[:k])
            left = sum(values[s] for s in steps[k:])
            ahead = [sum(forecast[s][j] for s in steps[k:]) for j in range(n)]
            whole = [x - spent for x in total if x > spent] or [0.0]
            rows[k].append((left, ahead, whole))
    lines = [f"{DATASET} {METRIC}, the time still to come over an admission's recorded steps after k done, leave-one-out: "
             f"the steps still ahead summed against the recorded steps' whole forecast given the time spent; typical "
             f"error (a share of the forecast; in hours), over at r 0.8, closer / further",
             f"  {len(ids)} admissions: left out {overlapping} whose recorded steps overlap, {short} with one step"]
    for k in CHECKPOINTS:
        rs = rows[k]
        if len(rs) < 10:
            continue
        cells = []
        for label, at in (("steps", 1), ("whole", 2)):
            m5 = [(r[0], percentile(r[at], 0.5)) for r in rs]
            m8 = [(r[0], percentile(r[at], 0.8)) for r in rs]
            cells.append(f"{label} {st.median(error(a, f) for a, f in m5):.0%} "
                         f"({st.median(abs(a - f) for a, f in m5):.1f} h), over {st.mean(beyond(a, f) for a, f in m8):.2f}")
        closer = sum(abs(r[0] - percentile(r[1], 0.5)) < abs(r[0] - percentile(r[2], 0.5)) for r in rs)
        further = sum(abs(r[0] - percentile(r[1], 0.5)) > abs(r[0] - percentile(r[2], 0.5)) for r in rs)
        lines.append(f"  after {k} (n {len(rs)}): " + " | ".join(cells)
                     + f"; steps closer {closer}, further {further} (p {sign_test(closer, further):.3g})")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(DATASET) / "recorded-progress.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
