"""Numeric descriptors scaling a metric other than time. Each stay's first order of a weight-dosed drug (hosp/
prescriptions), its dose in mg a metric at the step it was ordered in, forecast through the model leave-one-out from
the patient's weight (a numeric descriptor, fitted by least squares), against no descriptor (the plain median):

   vancomycin, IV    a single dose about 15-20 mg/kg; the daily dose (dose x doses a day) also, with the creatinine
                     before the order as a dependent metric, the kidneys setting how often it is given
   enoxaparin        1 mg/kg twice a day for treatment, 40 mg fixed for prophylaxis

and age alone against no descriptor for the discharge destination, a numeric descriptor shifting a categorical metric.

   py -m simulation.mimic_iv.weight_dose stream     reads the orders from prescriptions into the cache, once (long)
   py -m simulation.mimic_iv.weight_dose            writes data/mimic-iv/prospectingclaude/weight-dose.txt"""

import statistics as st
import sys

import polars as pl

import business
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.analysis.trace import Record
from simulation import results
from simulation.mimic_iv.decisions import CEILING
from simulation.mimic_iv.source import SOURCE, read, stream
from simulation.progress import Progress

OUT = results("mimic-iv") / "weight-dose.txt"
DRUGS = {"Vancomycin": "vancomycin", "Enoxaparin Sodium": "enoxaparin"}
SAMPLES = 2000


def prescriptions():
    """(hadm_id, drug, start, "dose|doses a day|unit|route") of the drugs' orders."""
    def convert(v):
        h, d, t, dose, unit, per, route = v
        return (int(h), DRUGS[d], t, f"{dose}|{per}|{unit}|{route}") if h and t and dose else None
    return stream("prescriptions_weight", SOURCE / "hosp/prescriptions.csv.gz", set(DRUGS), "drug",
                  ["hadm_id", "drug", "starttime", "dose_val_rx", "dose_unit_rx", "doses_per_24_hrs", "route"], convert)


def number(x):
    try:
        return float(x)
    except ValueError:
        return None


def step_at(spans, project, time):
    """The step of the stay whose span holds the time, or None."""
    for s, a, b in spans.get(project, []):
        if a <= time <= b:
            return s
    return None


def main(limit=1000):
    from datetime import datetime, timedelta
    M = business.load_model("mimic-iv")
    S, mu, T = M["selections"], M["mu"], M["T"]
    spans = {}
    for r in M["trace"]:
        if r.metric == "duration" and r.time:
            a = datetime.fromisoformat(str(r.time)[:19])
            spans.setdefault(r.project, []).append((r.step, str(a), str(a + timedelta(hours=r.value))))
    stays = {int(p.rsplit("-", 1)[1]): p for p in S}
    rx = prescriptions().filter(pl.col("hadm_id").is_in(list(stays))).sort("time")
    from simulation.mimic_iv.responses_model import levels
    creat = levels().filter(pl.col("name") == "creatinine").select("hadm_id", "time", "value").sort("time")
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    weight = {i: x.values["weight"] for i, sel in S.items() for x in sel.instances.values() if x.node == "patient" and "weight" in x.values}
    for drug in ("vancomycin", "enoxaparin"):
        first = rx.filter(pl.col("name") == drug).group_by("hadm_id").agg(pl.all().sort_by("time").first())
        first = first.with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us"))).sort("time")
        first = first.join_asof(creat.rename({"time": "ct", "value": "creatinine"}), left_on="time", right_on="ct",
                                by="hadm_id", strategy="backward", tolerance=timedelta(hours=24))
        rows = []
        for r in first.iter_rows(named=True):
            dose, per, unit, route = r["value"].split("|")
            dose, per = number(dose), number(per)
            p = stays[r["hadm_id"]]
            s = step_at(spans, p, str(r["time"])[:19])
            if unit != "mg" or dose is None or s is None or p not in weight or (drug == "vancomycin" and route != "IV"):
                continue
            rows.append((p, s, str(r["time"]), dose, dose * per if per else None, r["creatinine"]))
        trace = []
        for p, s, t, dose, daily, c in rows:
            trace.append(Record(p, s, t, None, None, None, "dose", dose))
            if daily is not None and c is not None:
                trace += [Record(p, s, t, None, None, None, "daily dose", daily),
                          Record(p, s, t, None, None, None, "creatinine before", c)]
        tested = rows if len(rows) <= limit else [rows[k * len(rows) // limit] for k in range(limit)]
        memo = {}
        w = {("patient", "weight")}
        runs = [("dose", "no descriptor", dict(uses=set())), ("dose", "weight", dict(uses=w))]
        if drug == "vancomycin":
            runs += [("daily dose", "no descriptor", dict(uses=set())), ("daily dose", "weight", dict(uses=w)),
                     ("daily dose", "weight and creatinine",
                      dict(uses=w | {(DEPENDS, "creatinine before")}, depends="creatinine before"))]
        out = {k[:2]: [] for k in runs}
        bar = Progress(drug, len(tested))
        for p, s, t, dose, daily, c in tested:
            bar.step()
            for metric, label, kw in runs:
                actual = dose if metric == "dose" else daily
                if actual is None or (metric == "daily dose" and c is None):
                    continue
                extra = {"at": c} if "depends" in kw else {}
                f = distribution(s, metric, p, trace, S, mu, T, samples=SAMPLES,
                                 memo=memo.setdefault((metric, label), {}), **kw, **extra)
                if f:
                    out[(metric, label)].append((actual, percentile(f, 0.5), percentile(f, 0.8), weight[p]))
        doses = sorted(d for *_, d, _, _ in rows)
        say(f"== {drug}: {len(rows)} first orders in mg, {len(tested)} tested; median dose {st.median(doses):g} mg, "
            f"{len(set(doses))} distinct")
        for (metric, label), rs in out.items():
            if not rs:
                continue
            say(f"  {metric}, {label}: median absolute error {st.median(abs(a - m) for a, m, _, _ in rs):.0f} mg, "
                f"over at r 0.8 {sum(a > h for a, _, h, _ in rs) / len(rs):.2f} (n {len(rs)})")
        rs = sorted(out[("dose", "weight")], key=lambda x: x[3])
        cells = []
        for k in range(4):
            b = rs[k * len(rs) // 4:(k + 1) * len(rs) // 4]
            cells.append(f"{b[0][3]:.0f}-{b[-1][3]:.0f} kg: dose {st.median(a for a, *_ in b):g}, forecast "
                         f"{st.median(m for _, m, _, _ in b):.0f}")
        say("  by quarter of weight: " + " | ".join(cells))
        say()
    destination_by_age(M, say)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def destination_by_age(M, say, tested=500):
    """The discharge destination from age alone against no descriptor: the Brier skill for the common values."""
    S, mu, T = M["selections"], M["mu"], M["T"]
    goes = {r.project: r.value for r in M["trace"] if r.step == "discharge" and r.metric == "destination"}
    ids = sorted(goes)
    test = ids[:: max(1, len(ids) // tested)][:tested]
    common = ["Home health care", "Home", "Skilled nursing facility", "Hospice"]
    m0, m1, rows = {}, {}, []
    bar = Progress("destination by age", len(test))
    for i in test:
        bar.step()
        f0 = distribution("discharge", "destination", i, M["trace"], S, mu, T, uses=set(), memo=m0)
        f1 = distribution("discharge", "destination", i, M["trace"], S, mu, T, uses={("patient", "age")}, memo=m1)
        if f0 and f1:
            rows.append((goes[i], f0, f1))
    share = lambda f, v: f.count(v) / len(f)
    say(f"== destination by age alone, {len(rows)} stays: Brier, no descriptor | age")
    for v in common:
        b0 = st.mean((share(f0, v) - (a == v)) ** 2 for a, f0, _ in rows)
        b1 = st.mean((share(f1, v) - (a == v)) ** 2 for a, _, f1 in rows)
        say(f"  {v}: {b0:.3f} | {b1:.3f} (skill {1 - b1 / b0:+.2f})")


def heparin(limit=1000):
    """Heparin's infusion rate (units an hour) at the stay's first continuous heparin in the ICU, about 18 units/kg
       an hour by protocol, forecast from the weight against no descriptor; writes weight-dose-heparin.txt."""
    M = business.load_model("mimic-iv")
    S, mu, T = M["selections"], M["mu"], M["T"]
    stays = {int(p.rsplit("-", 1)[1]): p for p in S}
    icu = {r.project for r in M["trace"] if r.step == "icu"}
    items = read("icu/d_items", ["itemid", "label"])
    ids = items.filter(pl.col("label") == "Heparin Sodium")["itemid"].to_list()
    ev = read("icu/inputevents", ["hadm_id", "itemid", "starttime", "rate", "rateuom", "ordercategorydescription"])
    first = (ev.filter(pl.col("itemid").is_in(ids) & (pl.col("ordercategorydescription") == "Continuous Med")
                       & (pl.col("rateuom") == "units/hour"))
             .with_columns(pl.col("hadm_id").cast(pl.Int64), pl.col("rate").cast(pl.Float64))
             .filter((pl.col("rate") > 0) & (pl.col("rate") <= CEILING["Heparin Sodium"]))
             .sort("starttime").group_by("hadm_id").first())
    weight = {i: x.values["weight"] for i, sel in S.items() for x in sel.instances.values() if x.node == "patient" and "weight" in x.values}
    rows = [(stays[h], t, r) for h, t, r in zip(first["hadm_id"], first["starttime"], first["rate"])
            if h in stays and stays[h] in icu and stays[h] in weight]
    trace = [Record(p, "icu", t, None, None, None, "heparin rate", r) for p, t, r in rows]
    tested = rows if len(rows) <= limit else [rows[k * len(rows) // limit] for k in range(limit)]
    out = {"no descriptor": [], "weight": []}
    memo = {k: {} for k in out}
    bar = Progress("heparin rate", len(tested))
    for p, t, r in tested:
        bar.step()
        for label, uses in (("no descriptor", set()), ("weight", {("patient", "weight")})):
            f = distribution("icu", "heparin rate", p, trace, S, mu, T, uses=uses, samples=SAMPLES, memo=memo[label])
            if f:
                out[label].append((r, percentile(f, 0.5), percentile(f, 0.8), weight[p]))
    lines = [f"== heparin, first infusion rate in the ICU: {len(rows)} stays, {len(tested)} tested; median "
             f"{st.median(r for *_, r in rows):.0f} units an hour, {len(set(round(r) for *_, r in rows))} distinct"]
    for label, rs in out.items():
        lines.append(f"  {label}: median absolute error {st.median(abs(a - m) for a, m, _, _ in rs):.0f} units an hour, "
                     f"over at r 0.8 {sum(a > h for a, _, h, _ in rs) / len(rs):.2f} (n {len(rs)})")
    rs = sorted(out["weight"], key=lambda x: x[3])
    cells = []
    for k in range(4):
        b = rs[k * len(rs) // 4:(k + 1) * len(rs) // 4]
        cells.append(f"{b[0][3]:.0f}-{b[-1][3]:.0f} kg: rate {st.median(a for a, *_ in b):.0f}, forecast "
                     f"{st.median(m for _, m, _, _ in b):.0f}")
    lines.append("  by quarter of weight: " + " | ".join(cells))
    print("\n".join(lines))
    (results("mimic-iv") / "weight-dose-heparin.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["heparin"]:
        heparin()
    elif sys.argv[1:] == ["stream"]:
        o = prescriptions()
        print(o.height, "orders", o.group_by("name").len())
    else:
        main()
