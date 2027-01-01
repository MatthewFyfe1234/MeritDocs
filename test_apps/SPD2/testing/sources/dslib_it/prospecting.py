"""DSLIB IT: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting dslib-...)."""

import json
import math
import statistics as st
from collections import defaultdict
from datetime import datetime

from simulation import evaluation, results
from simulation.prospecting import pct, two
from simulation.scoring import beyond, error


def teams():
    """The team as planned (testing.agents.teams)."""
    from testing.agents.teams import main
    main("dslib-it", "duration", "hours", planned=True)


def earned_schedule():
    """The final duration in working days at each tracking period, the model against the workbooks' earned schedule
       EAC(t), as for the houses (testing.sources.dslib_construction.prospecting.earned_schedule, 2026-12-05): the days
       elapsed and the root's actual duration bridge the trace's working hours to the EAC(t)'s calendar finish."""
    from testing.sources.dslib_construction.prospecting import earned_schedule as run
    run(dataset="dslib-it")


def periods():
    """The final cost forecast at each of Vanhoucke's tracking periods (each workbook's Tracking Overview), against
       the final actual cost (the last period's AC), as for the houses (testing.sources.dslib_construction.periods):
          model   the actual cost so far, plus each step's cost forecast (business.offer, every other project's
                  records) times the share of its planned cost not yet earned (the period's EV over the step's
                  activities' baseline cost)
          EVM     the workbook's own EAC at PF = 1, CPI, SCI(t), 0.8 CPI + 0.2 SPI(t)
          own     the model scaled by the project's own record so far (see own_record)
       Then the model and the reference class pooled over every period (unfolding.at_periods).
       The projects whose actuals copy the plan (the final cost equal to the baseline's) scored apart. Duration is not
       compared: the trace holds working hours a step, the EAC(t) a calendar finish, with no calendar between them."""
    import re
    import business
    from business.analysis.forecasting import percentile
    from importers.import_dslib import PROJECTS, SOURCE, steps_of
    from importers.xlsx import workbook
    import preparation
    M = business.load_model("dslib-it")
    began = {}                                       # each project's first start and last end, for fitting on those
    for (p, _), (s, e) in preparation.step_times(M).items():     # finished before it began
        a, b = began.get(p, (s, e))
        began[p] = (min(a, s), max(b, e))
    names = {"PF=1": "EAC (PF=1)", "CPI": "EAC (PF=CPI)", "SCI(t)": "EAC (PF=SCI(t))",
             "0.8 CPI + 0.2 SPI(t)": "EAC (PF=0.8*CPI+0.2*SPI(t))"}
    by_period = {}
    for code in PROJECTS:
        if code not in M["selections"]:
            continue
        sheets, rows = workbook(next(SOURCE.glob(f"{code}*.xlsx")))
        schedule = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None]
        step = steps_of(schedule, code, {r.step for r in M["trace"] if r.project == code})
        overview = [r for r in rows("Tracking Overview")[2:] if r and r[0]]
        head = rows("Tracking Overview")[1]
        tps = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)]
        final = float(rows(tps[-1])[3][18])
        bac = float(rows(tps[-1])[3][10])
        copies = abs(final - bac) < 0.005 * bac
        past = {**M, "trace": [r for r in M["trace"] if r.project != code]}
        offered = business.offer(past, M["selections"], code, 0.5)
        forecast = {s: v.get("cost") for s, v in offered.step_samples.items() if v.get("cost")}
        if not forecast:
            continue
        for k, (tp, row) in enumerate(zip(tps[:-1], overview)):        # the last period is the outcome
            acts = {str(r[0]): r for r in rows(tp)[3:] if r and r[0] is not None and str(r[0]) in step}
            ac = float(row[head.index("Actual Cost (AC)")])
            planned, earned = {}, {}
            for a, r in acts.items():
                s = step[a]
                planned[s] = planned.get(s, 0) + float(r[10] or 0)
                earned[s] = earned.get(s, 0) + float(r[22] or 0)
            n = min(len(f) for f in forecast.values())
            rest = [sum(forecast[s][j] * max(0.0, 1 - earned.get(s, 0) / planned[s])
                        for s in forecast if planned.get(s)) for j in range(n)]
            left = [ac + x for x in rest]
            # the own record: the actual cost so far against the model's forecast of the work earned so far
            at_earned = sum(percentile(forecast[s], 0.5) * min(1.0, earned.get(s, 0) / planned[s])
                            for s in forecast if planned.get(s))
            record = max(-3.0, min(3.0, math.log(ac / at_earned))) if ac > 0 and at_earned > 0 else 0.0
            evm = {name: float(row[head.index(col)]) for name, col in names.items()}
            by_period.setdefault(k + 1, []).append((final, percentile(left, 0.5), evm, percentile(left, 0.8), copies,
                                                    code, ac, rest, record, began.get(code)))
    print("DSLIB IT, final cost forecast at each tracking period: typical error as a share of the final cost; model "
          "closer than EAC (PF=CPI) / that closer; over at r 0.8")
    for label, keep in (("all projects", lambda x: True), ("actuals not copying the plan", lambda x: not x[4])):
        print(f"\n{label}")
        for k, xs in sorted(by_period.items()):
            xs = [x for x in xs if keep(x)]
            if not xs:
                continue
            err = lambda f: st.median(abs(a - f(x)) / a for x in xs for a in [x[0]])
            cells = [f"model {err(lambda x: x[1]):.1%}"] + [f"{n} {err(lambda x, n=n: x[2][n]):.1%}" for n in names]
            wins = sum(abs(x[0] - x[1]) < abs(x[0] - x[2]["CPI"]) for x in xs)
            over = sum(x[0] > x[3] for x in xs) / len(xs)
            print(f"  period {k} ({len(xs)} projects): " + " | ".join(cells) + f"; {wins} / {len(xs) - wins}; "
                  f"over {over:.2f}")
            own_record(k, xs, percentile)
        # pooled over the periods, with the reference class beside (2026-12-02; unfolding.at_periods)
        from simulation import unfolding
        print("\n".join(unfolding.at_periods(M, "cost", [(x[5], k, x[0], x[1], x[3], x[6])
                                                         for k, xs in sorted(by_period.items())
                                                         for x in xs if keep(x)])))


FIT_LEAST = 3                                    # earlier projects at the period before b is fitted (13 in all)


def own_record(k, xs, percentile):
    """The model scaled by the project's own record (testing.forecasting.own_record): L the log of the actual cost so far over
       the model's forecast of the work earned, the rest times exp(L) (full), exp(b L) with b fitted on the projects
       finished before this one began, at the period, FIT_LEAST or more, else 0 (fitted), exp(L k / (k + 2))
       (evidence); and a placebo, fitted on another project's L at random."""
    import random
    y = [math.log(max(x[0] - x[6], 1e-9) / percentile(x[7], 0.5)) if percentile(x[7], 0.5) > 0 else 0.0 for x in xs]
    own = [x[8] for x in xs]
    placebo = own[:]
    random.Random(0).shuffle(placebo)

    def fit(L):
        def b(j):
            # finished before it began (2026-12-16; before, begun before it, some not yet finished)
            before = [i for i, x in enumerate(xs) if x[9] is not None and xs[j][9] is not None
                      and x[9][1] < xs[j][9][0]]
            sxx = sum(L[i] ** 2 for i in before)
            if len(before) < FIT_LEAST or sxx <= 1e-12:
                return 0.0
            return max(0.0, min(1.5, sum(L[i] * y[i] for i in before) / sxx))
        return b
    b = fit(own)
    cells = []
    for name, f, L in (("full", lambda j: 1.0, own), ("fitted", b, own), ("evidence", lambda j: k / (k + 2), own),
                       ("placebo fitted", fit(placebo), placebo)):
        fc = [(x[0], x[6] + percentile(x[7], 0.5) * math.exp(f(j) * L[j]),
               x[6] + percentile(x[7], 0.8) * math.exp(f(j) * L[j])) for j, x in enumerate(xs)]
        err = st.median(abs(a - m) / a for a, m, _ in fc)
        wins = sum(abs(a - m) < abs(a - x[2]["CPI"]) for (a, m, _), x in zip(fc, xs))
        cells.append(f"{name} {err:.1%}, over {sum(a > m8 for a, _, m8 in fc) / len(fc):.2f}, closer than CPI {wins}")
    print(f"    own record: " + " | ".join(cells) + f"; b {st.mean(b(j) for j in range(len(xs))):.2f}, fitted for "
          f"{sum(b(j) > 0 for j in range(len(xs)))}")


def level_of_effort():
    """Project management as level of effort (added 2026-11-28): since the rebuild it runs alongside the work, not
       ahead of it; if so its hours follow the work it accompanies. Per project, its hours against the other steps'
       hours summed, the project's span in days (first record to last) and the project's planned duration (the
       root's; project management has no plan of its own): rank correlations; and
       each project's project management forecast, leave-one-out, from the other projects as their median, as their
       median ratio to the other work times this project's, and to the span likewise. The other work and the span
       are known only at the end, so those two are bounds on what following them could give, not forecasts. All
       three are comparators: the model's metric dependencies are within a step (business.analysis.forecasting,
       depends), so a step scaled to other steps' work is not the model's to forecast."""
    import business
    import preparation
    from simulation.scoring import spearman
    M = business.load_model("dslib-it")
    hours, other = defaultdict(float), defaultdict(float)
    for r in M["trace"]:
        if r.metric == "duration":
            (hours if r.step == "project-management" else other)[r.project] += r.value
    times = preparation.step_times(M)
    span = {}
    for (p, _), (s, e) in times.items():
        a, b = span.get(p, (s, e))
        span[p] = (min(a, s), max(b, e))
    days = {p: max(1.0, (e - s).days) for p, (s, e) in span.items()}
    planned = {}
    for i, S in M["selections"].items():
        for x in S.instances.values():
            for k, v in x.values.items():
                if "planned duration" in k and x.node == M["T"].root:
                    planned[i] = float(v)
    ps = sorted(p for p in hours if other.get(p) and p in days)
    print(f"DSLIB IT project management as level of effort: {len(ps)} projects; its share of the hours median "
          f"{st.median(hours[p] / (hours[p] + other[p]) for p in ps):.0%}")
    pairs = {"the other work's hours": other, "the span in days": days, "the project's planned duration": planned}
    for name, x in pairs.items():
        qs = [p for p in ps if p in x]
        if len(qs) >= 5:
            print(f"  rank correlation with {name}: {spearman([hours[p] for p in qs], [x[p] for p in qs]):+.2f} "
                  f"({len(qs)} projects)")
    err = lambda a, f: abs(a - f) / f if f > 0 else float("inf")
    arms = {"median of the others": lambda p, rest: st.median(hours[q] for q in rest),
            "ratio to the other work (bound)": lambda p, rest: st.median(hours[q] / other[q] for q in rest) * other[p],
            "ratio to the span (bound)": lambda p, rest: st.median(hours[q] / days[q] for q in rest) * days[p]}
    for name, f in arms.items():
        e = [err(hours[p], f(p, [q for q in ps if q != p])) for p in ps]
        print(f"  {name}: typical error {st.median(e):.0%}")


def gates():
    """The steps begun before a step the derived process puts ahead of them, split three ways: by the arc ordering
       them (recorded in the schedules, reasoned by the importer, or bridged over a skipped step); by subsystem (out
       of order within one subsystem, only across subsystems, or at steps not split by subsystem); and by how far
       ahead (days between the two starts). Starts are the activities' actual starts; DSLIB records no product's
       delivery, so starts are compared with starts."""
    import business
    from business.structure.derivation import derive
    from importers import import_dslib as D
    M = business.load_model("dslib-it")
    basis = {(a["src"], a["tgt"]): a["basis"] for a in json.loads(
        (business.dataset_dir("dslib-it") / "master_process.json").read_text(encoding="utf-8"))["arcs"]}
    starts = {}                                           # (project, step): {subsystem or None: first start}
    for path in sorted(D.SOURCE.glob("*.xlsx")):
        project = path.stem.split(" ")[0]
        if project not in D.PROJECTS:
            continue
        for a in D.read_project(path):
            if a["milestone"] or a["name"] in D.EXCLUDED or a["start"] is None:
                continue
            at = starts.setdefault((project, D.slug(a["name"])), {})
            c = a.get("component")
            at[c] = min(at.get(c, a["start"]), a["start"])
    first = lambda k: min(starts[k].values())
    rows = []
    for i, sel in M["selections"].items():
        for u, v in derive(sel, M["mu"], M["G"]).precedence:
            if (i, u) not in starts or (i, v) not in starts or first((i, v)) >= first((i, u)):
                continue
            su, sv = starts[(i, u)], starts[(i, v)]
            shared = [c for c in su if c and c in sv]
            if not shared or None in su or None in sv:
                sub = "not split by subsystem"
            elif any(sv[c] < su[c] for c in shared):
                sub = "within a subsystem"
            else:
                sub = "only across subsystems"
            gap = (datetime.fromisoformat(first((i, u))) - datetime.fromisoformat(first((i, v)))).days
            rows.append((i, u, v, basis.get((u, v), "bridged"), sub, gap))
    print(f"{len(rows)} pairs, a step begun before one the derived process puts ahead of it")
    for name, k in (("by the arc", 3), ("by subsystem", 4)):
        counts = {}
        for r in rows:
            counts[r[k]] = counts.get(r[k], 0) + 1
        print(f"  {name}: {counts}")
    gaps = sorted(r[5] for r in rows)
    print(f"  days ahead: median {st.median(gaps)}, quartiles {st.quantiles(gaps, n=4)}, same day {sum(g == 0 for g in gaps)}")
    print("  each:")
    for r in sorted(rows):
        print(f"    {r[0]} {r[2]} began {r[5]} days before {r[1]} ({r[3]}, {r[4]})")


def order():
    """Each reasoned arc (u, v) against the records: the projects with both steps begun where u began first (agree),
       v first (against), or both in the same tracking week (level); and, for arcs within a job, how the schedules'
       own links between the two point (u to v, v to u), links the importer leaves out within a job. The rule, fixed
       before reading the counts: keep where the records agree at least twice as often as against; flip where against
       at least twice as often as agree; otherwise drop, the steps running alongside each other."""
    import business
    from importers import import_dslib as D
    arcs = json.loads((business.dataset_dir("dslib-it") / "master_process.json").read_text(encoding="utf-8"))["arcs"]
    projects = {p.stem.split(" ")[0]: D.read_project(p) for p in sorted(D.SOURCE.glob("*.xlsx"))
                if p.stem.split(" ")[0] in D.PROJECTS}
    start, linked = {}, defaultdict(int)
    for p, acts in projects.items():
        for a in acts:
            if not (a["milestone"] or a["name"] in D.EXCLUDED or a["start"] is None):
                k = (p, D.slug(a["name"]))
                start[k] = min(start.get(k, a["start"]), a["start"])
            for u in a["preds"]:
                linked[(D.slug(u), D.slug(a["name"]))] += 1
    within = {(D.slug(u), D.slug(v)) for job in D.JOB_ORDER for u, v in zip(job, job[1:])}
    print("Reasoned arc: agree / level / against (projects) | schedules' links u to v / v to u | the rule's decision")
    for a in arcs:
        u, v = a["src"], a["tgt"]
        if a["basis"] != "reasoned" or not u or not v:
            continue
        agree = level = against = 0
        for p in projects:
            if (p, u) in start and (p, v) in start:
                su, sv = start[(p, u)][:10], start[(p, v)][:10]
                agree, level, against = agree + (su < sv), level + (su == sv), against + (sv < su)
        rule = ("keep" if agree >= 2 * against else "flip" if against >= 2 * agree else "drop") if agree + against \
            else "no evidence"
        kind = "within a job" if (u, v) in within else "between phases or other"
        print(f"  {u} -> {v} ({kind}): {agree} / {level} / {against} | {linked[(u, v)]} / {linked[(v, u)]} | {rule}")


def plan():
    """The step forecasts of DSLIB IT's evaluation, scored apart where every activity's actual duration equals its
       planned one and where any differs. With them the plan as a rival (2026-12-30, data/dslib-it/testing-ideas.md,
       Actuals copied from the plan): the step's planned hours scaled by the other projects' median ratio of actual to
       planned at the step (as testing.forecasting.plan_paired takes it for the whole project), so whether the copied
       steps change the methods' ranking is read from the two sets side by side."""
    from importers import import_dslib as D
    copied, plan_of = {}, defaultdict(float)
    for path in sorted(D.SOURCE.glob("*.xlsx")):
        project = path.stem.split(" ")[0]
        if project not in D.PROJECTS:
            continue
        sheets, rows = D.workbook(path)
        planned = {r[0]: D.hours(r[7]) for r in rows("Baseline Schedule")[2:] if r and r[0] is not None}
        for a in D.read_project(path):
            if a["milestone"] or a["name"] in D.EXCLUDED or a["start"] is None:
                continue
            key = (project, D.slug(a["name"]))
            copied[key] = copied.get(key, True) and abs(planned.get(a["id"], -1) - a["hours"]) < 0.01
            plan_of[key] += planned.get(a["id"], 0.0)
    print(f"steps of a project: {len(copied)}, every activity's actual as planned in {sum(copied.values())}")
    captured = []
    by_step = evaluation.by_step
    evaluation.by_step = lambda tested, rs: (captured.append(tested), by_step(tested, rs))[1]
    try:
        e = evaluation.evaluation("dslib-it", metric="duration")
    finally:
        evaluation.by_step = by_step
    steps = captured[-1]
    (results("dslib-it") / "plan-steps.json").write_text(json.dumps(steps, indent=1, default=str), encoding="utf-8")
    for t in steps:                                      # the scaled plan, one forecast, read at each r alike
        k = (t["project"], t["step"])
        ratios = [u["actual"] / plan_of[(u["project"], u["step"])] for u in steps if u["step"] == t["step"]
                  and u["project"] != t["project"] and plan_of.get((u["project"], u["step"]))]
        f = plan_of[k] * st.median(ratios) if ratios and plan_of.get(k) else None
        t["plan"] = {0.5: f, 0.8: f}
    for label, keep in (("as planned", True), ("differs", False)):
        ts = [t for t in steps if copied.get((t["project"], t["step"])) == keep]
        for kind in ("model", "baseline", "plan"):
            errs = [error(t["actual"], t[kind][0.5]) for t in ts if t[kind][0.5] is not None]   # 0 or less a miss
            over = [beyond(t["actual"], t[kind][0.8]) for t in ts if t[kind][0.8] is not None]
            name = {"model": "model", "baseline": "plain", "plan": "scaled plan"}[kind]
            print(f"  {label}, {name}: n {len(errs)}, typical error "
                  f"{pct(st.median(errs) if errs else None)}, over at r 0.8 "
                  f"{two(sum(over) / len(over) if over else None)}")
    print(f"whole project: model {pct(e['typical']['model'])}, baseline {pct(e['typical']['baseline'])}")
