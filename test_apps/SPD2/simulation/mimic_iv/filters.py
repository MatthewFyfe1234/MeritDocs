"""A tool's exposure, its wear, and what the wear does to the step: CRRT filters (MIMIC-IV, ICU).

A filter starts at the start of a CRRT run, or where a filter change is charted (its reason, or the procedure), and
ends at the next or the run's end; its exposure is the hours since it started. Its wear is the transmembrane pressure
(TMP) and the pressure drop across it, charted hourly. What the wear does:

   wear       TMP and pressure drop by the filter's age: does exposure wear it?
   delivery   the ultrafiltrate output against what was prescribed (replacement, pre-filter replacement, dialysate
              and fluid removal), by age: does a worn filter deliver less?
   clearance  urea's fall per hour between two labs within one filter, by the filter's age between them
   life       each stay's first filter's hours until it was changed, through the model (simulation.responses.forward,
              leave-one-out, the patient's age and weight as descriptors), depending on its early wear (TMP 2-6 hours
              in, and its rise to 6-12 hours), the anticoagulant (citrate charted or not) and the blood flow; given it
              was changed, a filter whose run ended first being censored (its life at least its hours), which the
              forecast cannot take; the filters' median life over all by Kaplan-Meier
   urea       the clearance forecast through the model, depending on the filter's age and TMP, against neither

   py -m simulation.mimic_iv.filters      writes data/mimic-iv/prospectingclaude/filters.txt (streams chartevents once)"""

import statistics as st
import sys
from datetime import timedelta

import polars as pl

from simulation import results
from simulation.mimic_iv.source import SOURCE, more_labs, read, stream
from simulation.responses import forward, mimic

ITEMS = {"225956": "change reason", "229247": "TMP", "229248": "pressure drop", "224150": "filter pressure",
         "224144": "blood flow", "226457": "ultrafiltrate", "224153": "replacement", "228005": "prefilter",
         "224154": "dialysate", "224191": "removal", "228004": "citrate", "224145": "heparin"}
AGES = [(0, 6), (6, 12), (12, 24), (24, 48), (48, 1000)]
H = timedelta(hours=1)
MERGE = timedelta(minutes=30)                         # filter changes this close together, one change charted twice


def charted():
    def convert(v):
        h, i, t, x = v
        return (int(h), ITEMS[i], t, x) if h and x else None
    df = stream("crrt", SOURCE / "icu/chartevents.csv.gz", set(ITEMS), "itemid",
                ["hadm_id", "itemid", "charttime", "value"], convert)
    return df.with_columns(pl.col("time").str.to_datetime().cast(pl.Datetime("us")),
                           pl.col("value").cast(pl.Float64, strict=False).alias("number"))


def filters(ch):
    """{hadm: [(start, end, reason at the end)]}"""
    pe = read("icu/procedureevents", ["stay_id", "itemid", "starttime", "endtime"])
    stays = read("icu/icustays", ["hadm_id", "stay_id"])
    runs = (pe.filter(pl.col("itemid") == 225802).join(stays, on="stay_id")
            .select(pl.col("hadm_id").cast(pl.Int64), pl.col("starttime").str.to_datetime().cast(pl.Datetime("us")),
                    pl.col("endtime").str.to_datetime().cast(pl.Datetime("us"))))
    changes = (pe.filter(pl.col("itemid") == 225436).join(stays, on="stay_id")
               .select(pl.col("hadm_id").cast(pl.Int64), pl.col("starttime").str.to_datetime().cast(pl.Datetime("us"))))
    reasons = ch.filter(pl.col("name") == "change reason").select("hadm_id", "time", "value")
    cut = {}
    for h, t in changes.iter_rows():
        cut.setdefault(h, []).append((t, ""))
    for h, t, v in reasons.iter_rows():
        cut.setdefault(h, []).append((t, v))
    out = {}
    for h, a, b in runs.iter_rows():
        found = sorted((t, v) for t, v in cut.get(h, []) if a < t < b)
        # one change charted twice (the procedure and its reason, minutes apart) merged: changes within MERGE of the
        # one before are the same, its reason kept, so no filter lasts a few minutes by double charting
        inside = []
        for t, v in found:
            if inside and t - inside[-1][0] <= MERGE:
                inside[-1] = (inside[-1][0], inside[-1][1] or v)
            else:
                inside.append((t, v))
        starts, ends = [a] + [t for t, _ in inside], [t for t, _ in inside] + [b]
        why = [v for _, v in inside] + ["run ended"]
        out.setdefault(h, []).extend(zip(starts, ends, why))
    return out


def age_at(fs, h, t):
    for a, b, _ in fs.get(h, []):
        if a <= t <= b:
            return (t - a).total_seconds() / 3600, a, b
    return None


def band(x):
    return next(f"{lo}-{hi if hi < 1000 else ''}h" for lo, hi in AGES if lo <= x < hi)


def km_median(lives):
    """The Kaplan-Meier median of [(hours, ended by a change)], a filter whose run ended first censored at its hours:
       its life was at least that. None where the curve stays above a half."""
    alive, n = 1.0, len(lives)
    for k, (h, changed) in enumerate(sorted(lives, key=lambda x: (x[0], not x[1]))):
        if changed:
            alive *= 1 - 1 / (n - k)
            if alive <= 0.5:
                return h
    return None


def main():
    ch = charted()
    fs = filters(ch)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    lives = [((b - a).total_seconds() / 3600, w != "run ended") for v in fs.values() for a, b, w in v]
    clotted = sum(1 for v in fs.values() for *_, w in v if "clot" in w.lower())
    km = km_median(lives)
    say(f"CRRT filters: {len(lives)} in {len(fs)} admissions, {sum(not c for _, c in lives)} ended with their run "
        f"before any change (censored); median life {'beyond the data' if km is None else f'{km:.0f} hours'} "
        f"(Kaplan-Meier), {st.median(h for h, c in lives if c):.0f} among those changed; {clotted} changed as clotted")
    num = ch.filter(pl.col("number").is_not_null())

    def by_age(name):
        vals = {}
        for h, t, x in num.filter(pl.col("name") == name).select("hadm_id", "time", "number").iter_rows():
            a = age_at(fs, h, t)
            if a:
                vals.setdefault(band(a[0]), []).append(x)
        return vals

    for name in ("TMP", "pressure drop"):
        v = by_age(name)
        say(f"  wear, {name} by the filter's age (median, n): " + ", ".join(
            f"{k} {st.median(v[k]):.0f} ({len(v[k])})" for k in [band(lo) for lo, _ in AGES] if k in v))
    # delivery: ultrafiltrate against the prescription charted in the same hour
    hourly = {}
    for h, n, t, x in num.filter(pl.col("name").is_in(["ultrafiltrate", "replacement", "prefilter", "dialysate",
                                                         "removal"])).select("hadm_id", "name", "time", "number").iter_rows():
        hourly.setdefault((h, t.replace(minute=0, second=0, microsecond=0)), {})[n] = x
    ratio = {}
    for (h, t), d in hourly.items():
        given = sum(d.get(k, 0) for k in ("replacement", "prefilter", "dialysate", "removal"))
        if "ultrafiltrate" in d and given > 0:
            a = age_at(fs, h, t)
            if a:
                ratio.setdefault(band(a[0]), []).append(d["ultrafiltrate"] / given)
    say("  delivery, ultrafiltrate over the prescribed rates, by age (median, n): " + ", ".join(
        f"{k} {st.median(ratio[k]):.2f} ({len(ratio[k])})" for k in [band(lo) for lo, _ in AGES] if k in ratio))
    # clearance: urea's fall per hour between consecutive labs within one filter
    urea = (more_labs().filter(pl.col("name") == "urea")
            .select("hadm_id", pl.col("time").str.to_datetime().cast(pl.Datetime("us")), "value").sort("time"))
    tmp = {}
    for h, t, x in num.filter(pl.col("name") == "TMP").select("hadm_id", "time", "number").iter_rows():
        tmp.setdefault(h, []).append((t, x))
    clear, cases = {}, []
    M, stays, base = mimic()
    prev = {}
    for h, t, x in urea.filter(pl.col("hadm_id").is_in(list(fs))).iter_rows():
        if h in prev:
            t0, x0 = prev[h]
            a0, a1 = age_at(fs, h, t0), age_at(fs, h, t)
            hours = (t - t0).total_seconds() / 3600
            if a0 and a1 and a0[1] == a1[1] and 2 <= hours <= 24 and x0 > 0:
                mid = (a0[0] + a1[0]) / 2
                per = (x0 - x) / hours / x0 * 100              # percent of the urea cleared per hour
                clear.setdefault(band(mid), []).append(per)
                ts = [v for u, v in tmp.get(h, []) if t0 <= u <= t]
                if ts and h in stays and not any(c[0] == stays[h] for c in cases):
                    cases.append((stays[h], "icu", str(t0), {"filter age": mid, "TMP": st.median(ts)}, per))
        prev[h] = (t, x)
    say("  clearance, urea's fall in % an hour within one filter, by its age (median, n): " + ", ".join(
        f"{k} {st.median(clear[k]):.2f} ({len(clear[k])})" for k in [band(lo) for lo, _ in AGES] if k in clear))
    say()
    say("== urea clearance (% an hour) through the model, the stay's first pair of labs within a filter")
    forward(M, cases, "urea clearance", base, [(), ("filter age",), ("TMP",), ("filter age", "TMP")], 2000, say)
    # life of each stay's first filter
    first_num = {}
    for h, n, t, x in num.filter(pl.col("name").is_in(["TMP", "blood flow", "citrate", "heparin"])).select(
            "hadm_id", "name", "time", "number").iter_rows():
        first_num.setdefault(h, []).append((t, n, x))
    life, censored = [], 0
    for h, v in fs.items():
        if h not in stays:
            continue
        a, b, why = min(v)
        if why == "run ended":
            censored += 1                                  # stopped, not changed: its life at least this, which the
            continue                                       # model's forecast cannot take, so it forecasts the changed
        ev = [(t, n, x) for t, n, x in first_num.get(h, []) if a <= t <= b]
        early = [x for t, n, x in ev if n == "TMP" and a + 2 * H <= t <= a + 6 * H]
        later = [x for t, n, x in ev if n == "TMP" and a + 6 * H < t <= a + 12 * H]
        flow = [x for t, n, x in ev if n == "blood flow"]
        if early and later and flow:
            citrate = 1.0 if any(n == "citrate" for _, n, _ in ev) else 0.0
            life.append((stays[h], "icu", str(a), {"TMP early": early[0], "TMP rise": later[-1] - early[0],
                                                   "citrate": citrate, "blood flow": st.median(flow)},
                         (b - a).total_seconds() / 3600))
    say(f"== the first filter's life (hours to its change), {len(life)} stays with early TMP, given it was changed "
        f"({censored} stays' first filters ended with the run, left out: the lives forecast run short of all "
        f"filters'); citrate on "
        f"{sum(1 for c in life if c[3]['citrate'])}, median life with citrate "
        f"{st.median([c[4] for c in life if c[3]['citrate']] or [0]):.0f}, without "
        f"{st.median([c[4] for c in life if not c[3]['citrate']] or [0]):.0f}")
    forward(M, life, "filter life", base, [(), ("citrate",), ("TMP early", "TMP rise"),
                                            ("TMP early", "TMP rise", "citrate", "blood flow")], 2000, say)
    (results("mimic-iv") / "filters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def matched():
    """A fresh filter against an old one at the same point in a run: for each pair of urea labs within one filter,
       the filter's age and the run's hours at their midpoint; within bands of the run's hours, the clearance and the
       TMP where the filter is under 12 hours old against 24 or more; and the clearance fitted on the filter's age,
       the run's hours and the urea before (least squares), intervals from 300 resamples of admissions."""
    import random
    from business.analysis.forecasting import least_squares
    ch = charted()
    fs = filters(ch)
    runs = {}                                            # each filter's run start: the first filter's start in it
    for h, v in fs.items():
        start = None
        for a, b, why in sorted(v):
            start = a if start is None or prev_end != a else start
            runs[(h, a)] = start
            prev_end = b
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    urea = (more_labs().filter(pl.col("name") == "urea")
            .select("hadm_id", pl.col("time").str.to_datetime().cast(pl.Datetime("us")), "value").sort("time"))
    tmp = {}
    for h, t, x in ch.filter((pl.col("name") == "TMP") & pl.col("number").is_not_null()).select(
            "hadm_id", "time", "number").iter_rows():
        tmp.setdefault(h, []).append((t, x))
    rows, prev = [], {}
    for h, t, x in urea.filter(pl.col("hadm_id").is_in(list(fs))).iter_rows():
        if h in prev:
            t0, x0 = prev[h]
            a0, a1 = age_at(fs, h, t0), age_at(fs, h, t)
            hours = (t - t0).total_seconds() / 3600
            if a0 and a1 and a0[1] == a1[1] and 2 <= hours <= 24 and x0 > 0:
                mid = t0 + (t - t0) / 2
                age = (mid - a0[1]).total_seconds() / 3600
                run = (mid - runs[(h, a0[1])]).total_seconds() / 3600
                ts = [v for u, v in tmp.get(h, []) if t0 <= u <= t]
                rows.append((h, age, run, x0, (x0 - x) / hours / x0 * 100, st.median(ts) if ts else None))
        prev[h] = (t, x)
    changed = {h for h, age, run, *_ in rows if run - age > 1}
    say(f"Fresh against old filters at the same point in a run: {len(rows)} pairs of urea labs within one filter, "
        f"{len(changed)} admissions with a pair on a filter fitted after the run began")
    say("  run's hours: clearance % an hour, filter under 12 h | 24 h or more (n); TMP likewise")
    for lo, hi in ((24, 48), (48, 96), (96, 1000)):
        cell = [r for r in rows if lo <= r[2] < hi]
        fresh, old = [r for r in cell if r[1] < 12], [r for r in cell if r[1] >= 24]
        if len(fresh) >= 20 and len(old) >= 20:
            tf, to = [r[5] for r in fresh if r[5]], [r[5] for r in old if r[5]]
            say(f"  {lo}-{hi if hi < 1000 else ''} h: {st.median(r[4] for r in fresh):.2f} ({len(fresh)}) | "
                f"{st.median(r[4] for r in old):.2f} ({len(old)}); TMP {st.median(tf) if tf else float('nan'):.0f} | "
                f"{st.median(to) if to else float('nan'):.0f}")

    def fit(rs):
        b = least_squares([[1, r[1], r[2], r[3]] for r in rs], [r[4] for r in rs])
        return b and (b[1], b[2])

    b = fit(rows)
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(r)
    who, rng = list(by), random.Random(0)
    boot = [x for x in (fit([r for _ in who for r in by[rng.choice(who)]]) for _ in range(300)) if x]
    q = lambda k, p: sorted(x[k] for x in boot)[int(p * len(boot))]
    say(f"  fitted, clearance % an hour per 24 hours: of the filter's age {24 * b[0]:+.2f} ({24 * q(0, 0.025):+.2f} to "
        f"{24 * q(0, 0.975):+.2f}), of the run's {24 * b[1]:+.2f} ({24 * q(1, 0.025):+.2f} to {24 * q(1, 0.975):+.2f}),"
        f" the urea before held")
    (results("mimic-iv") / "filters-matched.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def telemetry():
    """Telemetry toward a tool's end: each CRRT segment (a run, or a filter within it where a change is charted, few
       are), at 6, 12 and 24 hours in if still running, its hours left until it ended, by a change, a clot or the run's
       end, forecast through the model from the other segments at the same checkpoint, knowing only its age (the base
       descriptors), then also its TMP in the two hours before, and how far the TMP has risen since its first
       reading."""
    ch = charted()
    fs = filters(ch)
    M, stays, base = mimic()
    tmp = {}
    for h, t, x in ch.filter((pl.col("name") == "TMP") & pl.col("number").is_not_null()).select(
            "hadm_id", "time", "number").iter_rows():
        tmp.setdefault(h, []).append((t, x))
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    changed = [(h, a, b) for h, v in fs.items() if h in stays for a, b, why in v]
    say(f"== CRRT segments in the cohort's stays: {len(changed)}; the hours left at each checkpoint")
    for c in (6, 12, 24):
        cases = []
        for h, a, b in changed:
            life = (b - a).total_seconds() / 3600
            if life <= c:
                continue
            at = a + c * H
            seen = [(t, x) for t, x in tmp.get(h, []) if a <= t <= at]
            now = [x for t, x in seen if t > at - 2 * H]
            if not now or len(seen) < 2:
                continue
            cases.append((stays[h], "icu", str(a), {"TMP": now[-1], "TMP rise": now[-1] - seen[0][1]}, life - c))
        say(f"-- {c} hours in: {len(cases)} filters still running with TMP charted")
        if len(cases) >= 30:
            forward(M, cases, "filter hours left", base, [(), ("TMP",), ("TMP rise",), ("TMP", "TMP rise")], 1000,
                    say)
    (results("mimic-iv") / "filters-telemetry.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    matched() if arg == "matched" else telemetry() if arg == "telemetry" else main()
