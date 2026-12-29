"""Forward in time, coarsely, in mimic-iv-hospital (2026-12-05). MIMIC shifts each patient's dates, so its folds are
leave-one-out; but it keeps each patient's anchor year group, a three-year band of the real years (2008-2010 to
2017-2019). Each later band's admissions forecast from the earlier bands' records alone, step by step, every recorded
step against the plain median of the earlier bands' records at the step; beside it, the same admissions forecast
leave-one-out from every other admission, so the cost of forecasting forward is read on the same steps. Within a band
the admissions stay unordered, so this is forward between bands, not within them.

Duration, the dataset's uses, contexts off. At most CAP admissions a band, evenly spaced. Typical error (median
|actual - forecast| / forecast at r 0.5), the share over at r 0.8 (nominal 0.20), and the steps where the model is
closer than the plain median, with the sign test.

   py -m testing.sources.mimic_iv.forward [kind=categorical|numerical]      writes data/mimic-iv-hospital/prospectingclaude/
                                                                      forward-bands[-<kind>].txt"""

import statistics as st

import business
from business.analysis.forecasting import distribution, percentile, recorded_value
from simulation import results
from testing.sources.mimic_iv.roles_scope import table
from simulation.progress import Memo, Progress, records_by_project
from simulation.scoring import beyond, error, sign_test

DATASET, METRIC, CAP = "mimic-iv-hospital", "duration", 300


def bands(M):
    """{admission: anchor year group}, from the admissions and patients tables."""
    wanted = set(M["selections"])
    subject = {r["hadm_id"]: r["subject_id"] for r in table("hosp/admissions") if r["hadm_id"] in wanted}
    group = {r["subject_id"]: r["anchor_year_group"] for r in table("hosp/patients")}
    return {h: group[s] for h, s in subject.items() if s in group}


def score(rows):
    """rows: [(actual, model samples, plain median)] -> (typical model, plain, over model, closer, further, n)."""
    m = [(a, percentile(f, 0.5), percentile(f, 0.8), p) for a, f, p in rows]
    closer = sum(abs(a - f5) < abs(a - p) for a, f5, _, p in m)
    further = sum(abs(a - f5) > abs(a - p) for a, f5, _, p in m)
    return (st.median(error(a, f5) for a, f5, _, _ in m), st.median(error(a, p) for a, _, _, p in m),
            st.mean(beyond(a, f8) for a, _, f8, _ in m), closer, further, len(m))


def main(kind=None):
    """kind (2026-12-05): "categorical" or "numerical", the forecast reading only the descriptors of that kind
       (simulation.descriptors.of_kind); the dataset's uses where none."""
    M = business.load_model(DATASET)
    S, mu, T = M["selections"], M["mu"], M["T"]
    if kind:
        from simulation.descriptors import of_kind
        uses = of_kind(METRIC, kind)(M)[METRIC]
    else:
        uses = M["uses"].get(METRIC)
    band = bands(M)
    order = sorted(set(band.values()))
    own = records_by_project(M["trace"])
    lines = [f"{DATASET} {METRIC}{f', reading the {kind} descriptors only' if kind else ''}, forward between anchor "
             f"year groups: each later group's recorded steps forecast "
             f"from the earlier groups' records alone, beside leave-one-out on the same steps; typical error model / "
             f"plain median, over at r 0.8, closer / further than the plain",
             f"  admissions by group: " + ", ".join(f"{g} {sum(v == g for v in band.values())}" for g in order)]
    every = Memo()
    for k, g in enumerate(order[1:], 1):
        earlier = set(order[:k])
        tested = sorted(h for h, b in band.items() if b == g)
        if len(tested) > CAP:
            tested = [tested[j * len(tested) // CAP] for j in range(CAP)]
        past = [r for r in M["trace"] if band.get(r.project) in earlier]
        at_step = {}
        for r in past:
            if r.metric == METRIC:
                at_step.setdefault(r.step, {}).setdefault(r.project, 0)
                at_step[r.step][r.project] += r.value
        fwd, loo = [], []
        memo = Memo().of(past)
        whole = every.of(M["trace"])
        bar = Progress(f"group {g}", len(tested))
        for h in tested:
            bar.step()
            for s in sorted({r.step for r in own.get(h, []) if r.metric == METRIC}):
                a = recorded_value(own[h], s, h, METRIC)
                prior = list(at_step.get(s, {}).values())
                if a is None or a <= 0 or len(prior) < 5:
                    continue
                f = distribution(s, METRIC, h, past, S, mu, T, uses=uses, memo=memo)
                o = distribution(s, METRIC, h, M["trace"], S, mu, T, uses=uses, memo=whole)
                if f is None or o is None:
                    continue
                plain = st.median(prior)
                fwd.append((a, f, plain))
                loo.append((a, o, plain))
        if not fwd:
            lines.append(f"  {g} from {', '.join(sorted(earlier))}: no step forecast")
            continue
        for label, rows in (("forward", fwd), ("leave-one-out", loo)):
            t, p, o, c, f, n = score(rows)
            lines.append(f"  {g} from {len(earlier)} earlier group(s), {label} (n {n} steps, {len(tested)} admissions): "
                         f"{t:.0%} / plain {p:.0%}, over {o:.2f}, closer {c} / further {f} (p {sign_test(c, f):.3f})")
    text = "\n".join(lines)
    print(text, flush=True)
    name = f"forward-bands{f'-{kind}' if kind else ''}.txt"
    (results(DATASET) / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    main(next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("kind=")), None))
