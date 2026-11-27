"""The disciplines a stay calls on, from its orders (hosp/poe): the consults by discipline and the doctor's discharge
   order, which marks a patient medically ready to leave.

   py -m simulation.mimic_iv.disciplines stream     reads the consult and ADT orders into the cache, once (long)
   py -m simulation.mimic_iv.disciplines consults   the ward's remaining hours after its first day, with and without
                                                    the disciplines consulted by then as context
   py -m simulation.mimic_iv.disciplines destination  where the patient goes, from the descriptors and with the
                                                    skillsets consulted in the ward's first 48 hours as context
                                                    (destination48.txt; destination48 the same)
   py -m simulation.mimic_iv.disciplines destination-to-order   the same with the consults up to the discharge
                                                    order, part of the decision itself (destination-to-order.txt)"""

import sys

from simulation.mimic_iv.source import SOURCE, stream
from simulation.scoring import beyond, error


def orders():
    """(hadm_id, order type, time, subtype) of every consult and admission, discharge or transfer order."""
    def convert(v):
        h, kind, t, sub = v
        return (int(h), kind, t, sub) if h and t else None
    return stream("poe_disciplines", SOURCE / "hosp/poe.csv.gz", {"Consults", "ADT orders"}, "order_type",
                  ["hadm_id", "order_type", "ordertime", "order_subtype"], convert)


# The consults by skillset; the follow-up appointment, booked for after discharge, left out
SKILLSETS = {
    "rehabilitation": {"Physical Therapy", "Occupational Therapy", "Speech/Swallowing", "Brace and DME Orders"},
    "social": {"Social Work", "Spiritual Care/Chaplaincy"},
    "palliative": {"Palliative Care/Ethics Support", "Palliative Care", "Ethics"},
    "nursing": {"Nursing", "Wound/Ostomy", "Diabetes Consult", "Lactation"},
}
FIRST = 24                                               # hours of the ward stay known when the forecast is made


def skillset(subtype):
    if subtype == "Discharge Followup Appointment":
        return None
    return next((k for k, v in SKILLSETS.items() if subtype in v), "specialist")


def consults(tested=500, least=20):
    """The ward's hours still to come after its first FIRST hours, for stays still on the ward then, forecast
       leave-one-out through the model's step distribution: from every such stay, and from those that called on
       the same skillsets in those hours (a stay's set, as rehabilitation+social), where 20 or more share it."""
    import statistics as st
    from dataclasses import replace
    from datetime import datetime, timedelta
    import polars as pl
    import business
    from business.analysis.forecasting import distribution, percentile
    from simulation.progress import Progress
    M = business.load_model("mimic-iv")
    ward = {}
    for r in M["trace"]:
        if r.step == "ward" and r.metric == "duration" and r.value > FIRST:
            ward[r.project] = replace(r, value=round(r.value - FIRST, 2))
    o = orders().filter(pl.col("name") == "Consults")
    by = {}
    for h, t, v in zip(o["hadm_id"], o["time"], o["value"]):
        by.setdefault(int(h), []).append((t, v))
    label = {}
    for p, r in ward.items():
        start = str(r.time)[:19]
        end = (datetime.fromisoformat(start) + timedelta(hours=FIRST)).isoformat(sep=" ")
        kinds = {skillset(v) for t, v in by.get(int(p.rsplit("-", 1)[1]), []) if start <= t[:19] < end} - {None}
        label[p] = "+".join(sorted(kinds)) or "none"
    counts = {}
    for v in label.values():
        counts[v] = counts.get(v, 0) + 1
    print(f"{len(ward)} ward stays over {FIRST} hours; skillsets called on in the first {FIRST}:")
    for v, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {v}: {n}")
    past = list(ward.values())
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get("duration")
    ids = sorted(ward)
    test = ids[:: max(1, len(ids) // tested)][:tested]
    rows, memo, bar = [], {}, Progress("ward after its first day", len(test))
    for i in test:
        y = ward[i].value
        pooled = distribution("ward", "duration", i, past, S, mu, T, uses=uses, memo=memo)
        same = counts[label[i]] - 1 >= least
        ctx = (distribution("ward", "duration", i, past, S, mu, T, uses=uses,
                            context=lambda r, v=label[i]: label.get(r.project) == v) if same else None) or pooled
        if pooled:
            rows.append((label[i], y, [percentile(f, q) for f in (pooled, ctx) for q in (0.5, 0.8)]))
        bar.step()
    err = lambda rs, k: st.median(error(y, f[k]) for _, y, f in rs)             # 0 or less a miss
    over = lambda rs, k: sum(beyond(y, f[k + 1]) for _, y, f in rs) / len(rs)
    print(f"\nHours still to come on the ward after its first {FIRST}, {len(rows)} stays: typical error (over at r 0.8)")
    print(f"  everyone's {err(rows, 0):.0%} ({over(rows, 0):.2f}); by the skillsets called on {err(rows, 2):.0%} "
          f"({over(rows, 2):.2f})")
    for v in sorted({v for v, *_ in rows}, key=lambda v: -counts[v]):
        rs = [r for r in rows if r[0] == v]
        if len(rs) >= 15:
            print(f"  {v} (n {len(rs)}): {err(rs, 0):.0%} against {err(rs, 2):.0%}, median actual "
                  f"{st.median(y for _, y, _ in rs):.0f} h, forecast {st.median(f[0] for *_, f in rs):.0f} / "
                  f"{st.median(f[2] for *_, f in rs):.0f} h")


def admit():
    """Whether the ED's admit order marks the decision or trails it: for ED stays with an admit order placed during
       them, the hours from arrival to the first order and from it to leaving (boarding), against the ED's length."""
    from datetime import datetime as D
    import polars as pl
    import business
    M = business.load_model("mimic-iv")
    o = orders().filter((pl.col("name") == "ADT orders") & (pl.col("value") == "Admit"))
    by = {}
    for h, t in zip(o["hadm_id"], o["time"]):
        by.setdefault(int(h), []).append(t[:19])
    before, after, whole = [], [], []
    for r in M["trace"]:
        if r.step != "ed" or r.metric != "duration":
            continue
        a = D.fromisoformat(str(r.time)[:19])
        end = a.timestamp() + r.value * 3600
        ts = sorted(t for t in by.get(int(r.project.rsplit("-", 1)[1]), []) if str(r.time)[:19] <= t
                    and D.fromisoformat(t).timestamp() <= end)
        if ts:
            t = D.fromisoformat(ts[0]).timestamp()
            before.append((t - a.timestamp()) / 3600)
            after.append((end - t) / 3600)
            whole.append(r.value)
    q = lambda v: f"median {sorted(v)[len(v) // 2]:.1f} h, quartiles {sorted(v)[len(v) // 4]:.1f} / " \
                  f"{sorted(v)[3 * len(v) // 4]:.1f} h"
    print(f"ED stays with an admit order during them: {len(whole)} of "
          f"{sum(r.step == 'ed' and r.metric == 'duration' for r in M['trace'])}")
    print(f"  the ED stay: {q(whole)}\n  arrival to the admit order: {q(before)}\n  the order to leaving: {q(after)}")
    print(f"  share of the ED stay after the order: {sum(after) / sum(whole):.0%}")


def destination(tested=500, least=20, within=48):
    """Where the patient goes, the discharge step's categorical metric, forecast leave-one-out through the model's
       distribution: from the descriptors, and with the skillsets consulted on the ward as context, where 20 or more
       share them. The consults those of the ward's first within hours (48 by default), for stays still on the ward
       then, a forecast made during the stay well before the decision; or, within None, those up to the discharge
       order, which include the consults that arrange the destination, so part of the decision itself. Both
       forecasts learn from the same stays, those tested on, so the skillsets' gain is not the narrower group's. For each
       common destination, the Brier score against the base rate, and calibration; and how often the likeliest
       destination is the one taken."""
    import statistics as st
    import polars as pl
    import business
    from business.analysis.forecasting import distribution
    from simulation.progress import Progress
    M = business.load_model("mimic-iv")
    goes = {r.project: r.value for r in M["trace"] if r.step == "discharge" and r.metric == "destination"}
    ward = {r.project: r for r in M["trace"] if r.step == "ward" and r.metric == "duration"}
    order = {r.project: str(r.time)[:19] for r in M["trace"] if r.step == "discharge" and r.metric == "duration"}
    o = orders().filter(pl.col("name") == "Consults")
    by = {}
    for h, t, v in zip(o["hadm_id"], o["time"], o["value"]):
        by.setdefault(int(h), []).append((t, v))
    from datetime import datetime, timedelta
    if within:                                           # stays still on the ward after its first within hours
        goes = {p: v for p, v in goes.items() if p in ward and ward[p].value > within}
    label = {}
    for p in goes:
        start = str(ward[p].time)[:19] if p in ward else ""
        end = ((datetime.fromisoformat(start) + timedelta(hours=within)).isoformat(sep=" ") if within
               else order[p])
        kinds = {skillset(v) for t, v in by.get(int(p.rsplit("-", 1)[1]), []) if start <= t[:19] < end} - {None}
        label[p] = "+".join(sorted(kinds)) or "none"
    print(f"consults {'in the first ' + str(within) + ' hours on the ward' if within else 'before the discharge order'}")
    counts, base = {}, {}
    for p, v in label.items():
        counts[v] = counts.get(v, 0) + 1
    for v in goes.values():
        base[v] = base.get(v, 0) + 1
    common = [v for v, n in sorted(base.items(), key=lambda kv: -kv[1]) if n >= 200]
    print(f"{len(goes)} stays with a destination: " + ", ".join(f"{v} {n}" for v, n in sorted(base.items(), key=lambda kv: -kv[1])))
    print("by the skillsets consulted on the ward, the share going home:")
    for v, n in sorted(counts.items(), key=lambda kv: -kv[1])[:8]:
        print(f"  {v} (n {n}): {sum(goes[p] == 'Home' for p in goes if label[p] == v) / n:.2f}, "
              f"skilled nursing {sum(goes[p] == 'Skilled nursing facility' for p in goes if label[p] == v) / n:.2f}")
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get("destination")
    ids = sorted(goes)
    test = ids[:: max(1, len(ids) // tested)][:tested]
    rows, memo, bar = [], {}, Progress("destination", len(test))
    n_all = len(goes)
    cohort = lambda r: r.project in goes                  # the stays tested on (still on the ward at within hours):
    for i in test:                                        # both forecasts learn from them alone
        plain = distribution("discharge", "destination", i, M["trace"], S, mu, T, uses=uses, memo=memo,
                             context=cohort)
        ctx = None
        if counts[label[i]] - 1 >= least:
            ctx = distribution("discharge", "destination", i, M["trace"], S, mu, T, uses=uses,
                               context=lambda r, v=label[i]: label.get(r.project) == v)
        if plain:
            rows.append((goes[i], plain, ctx or plain, {v: (base[v] - (goes[i] == v)) / (n_all - 1) for v in common}))
        bar.step()
    share = lambda f, v: f.count(v) / len(f)
    print(f"\n{len(rows)} stays forecast. Brier score: base rate | descriptors | descriptors and the skillsets consulted")
    for v in common:
        b = [((r[3][v] - (r[0] == v)) ** 2, (share(r[1], v) - (r[0] == v)) ** 2, (share(r[2], v) - (r[0] == v)) ** 2)
             for r in rows]
        m = [st.mean(x[k] for x in b) for k in range(3)]
        print(f"  {v} ({sum(r[0] == v for r in rows) / len(rows):.0%} took it): {m[0]:.3f} | {m[1]:.3f} "
              f"(skill {1 - m[1] / m[0]:+.2f}) | {m[2]:.3f} (skill {1 - m[2] / m[0]:+.2f})")
        if sum(r[0] == v for r in rows) >= 50:
            cells = []
            for lo, hi in zip((0, 0.1, 0.2, 0.3, 0.5), (0.1, 0.2, 0.3, 0.5, 1.01)):
                b = [r for r in rows if lo <= share(r[2], v) < hi]
                if len(b) >= 10:
                    cells.append(f"{lo:.1f}-{min(hi, 1):.1f}: forecast {st.mean(share(r[2], v) for r in b):.2f}, "
                                 f"took {st.mean(r[0] == v for r in b):.2f} (n {len(b)})")
            print("    calibration, with the skillsets: " + " | ".join(cells))
    top = lambda f: max(set(f), key=f.count)
    likeliest = max(base, key=base.get)
    print(f"  the likeliest destination taken: always {likeliest} {st.mean(r[0] == likeliest for r in rows):.0%} | "
          f"descriptors {st.mean(r[0] == top(r[1]) for r in rows):.0%} | with the skillsets "
          f"{st.mean(r[0] == top(r[2]) for r in rows):.0%}")


if __name__ == "__main__":
    if sys.argv[1] == "stream":
        o = orders()
        print(o.height, "orders")
        print(o.group_by("name", "value").len().sort("len", descending=True).head(40))
    elif sys.argv[1] in ("consults", "destination", "destination48", "destination-to-order", "admit"):
        from simulation import results
        from simulation.prospecting import Tee
        import contextlib
        name = "destination48" if sys.argv[1] == "destination" else sys.argv[1]   # the 48-hour run, the fair one
        with open(results("mimic-iv") / f"{name}.txt", "w", encoding="utf-8") as out, \
                contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
            {"consults": consults, "admit": admit, "destination48": lambda: destination(within=48),
             "destination-to-order": lambda: destination(within=None)}[name]()
