"""DSLIB construction: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting housing-...)."""

import statistics as st

import business
from business.analysis.forecasting import percentile
from simulation import unfolding
from simulation.scoring import error


def periods():
    """The final cost forecast at each of Vanhoucke's own tracking periods (each workbook's Tracking Overview, its
       status dates), against the final actual cost (the last period's AC):
          model      the actual cost so far, plus each step's forecast (business.offer, every other house's records)
                     times the share of its planned cost not yet earned (from the period's sheet, EV over the
                     baseline cost of the step's activities)
          EVM        the workbook's own: EAC at PF = 1 (AC + BAC - EV), PF = CPI, PF = SCI(t), PF = 0.8 CPI + 0.2 SPI(t)
       Typical error as a share of the final cost, by period, and the houses where the model is the closer; then the
       model and the reference class pooled over every period (unfolding.at_periods)."""
    import re
    from importers.import_dslib_construction import PROJECTS, SOURCE, norm, step_of
    from importers.xlsx import workbook
    M = business.load_model("dslib-construction")
    names = {"PF=1": "EAC (PF=1)", "CPI": "EAC (PF=CPI)", "SCI(t)": "EAC (PF=SCI(t))",
             "0.8 CPI + 0.2 SPI(t)": "EAC (PF=0.8*CPI+0.2*SPI(t))"}
    by_period, unforecast = {}, []
    for code in PROJECTS:
        i = next(p for p in M["selections"] if p.startswith(code) or code in p)
        sheets, rows = workbook(next(SOURCE.glob(f"{code}*.xlsx")))
        schedule = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None and r[2]]
        codes = [str(r[2]) for r in schedule]
        phase = {str(r[2]): norm(r[1]) for r in schedule if str(r[2]).count(".") == 1}
        step = {str(r[0]): step_of(norm(r[1]), phase.get(".".join(str(r[2]).split(".")[:2])))
                for r in schedule if not any(c.startswith(str(r[2]) + ".") for c in codes)}
        overview = [r for r in rows("Tracking Overview")[2:] if r and r[0]]
        head = rows("Tracking Overview")[1]
        tps = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)]
        final = float(rows(tps[-1])[3][18])
        past = {**M, "trace": [r for r in M["trace"] if r.project != i]}
        offered = business.offer(past, M["selections"], i, 0.5)
        forecast = {s: v.get("cost") for s, v in offered.step_samples.items() if v.get("cost")}
        if not forecast:                                 # no step forecast from the others (2026-12-02): not scored
            unforecast.append(code)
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
            left = [ac + sum(forecast[s][j] * max(0.0, 1 - earned.get(s, 0) / planned[s])
                             for s in forecast if planned.get(s)) for j in range(n)]
            evm = {name: float(row[head.index(col)]) for name, col in names.items()}
            by_period.setdefault(k + 1, []).append((final, percentile(left, 0.5), evm, percentile(left, 0.8), i, ac))
    print("Final cost forecast at each tracking period: typical error as a share of the final cost; model closer than "
          "EAC (PF=CPI) / that closer; over at r 0.8"
          + (f"; no step forecast, not scored: {', '.join(unforecast)}" if unforecast else ""))
    for k, xs in sorted(by_period.items()):
        err = lambda f: st.median(abs(a - f(x)) / a for x in xs for a in [x[0]])
        cells = [f"model {err(lambda x: x[1]):.1%}"] + [f"{n} {err(lambda x, n=n: x[2][n]):.1%}" for n in names]
        wins = sum(abs(x[0] - x[1]) < abs(x[0] - x[2]["CPI"]) for x in xs)
        over = sum(x[0] > x[3] for x in xs) / len(xs)
        print(f"  period {k} ({len(xs)} houses): " + " | ".join(cells) + f"; {wins} / {len(xs) - wins}; over {over:.2f}")
    # pooled over the periods, with the reference class beside (2026-12-02; unfolding.at_periods)
    print("\n".join(unfolding.at_periods(M, "cost", [(x[4], k, x[0], x[1], x[3], x[5])
                                                     for k, xs in sorted(by_period.items()) for x in xs])))


def earned_schedule_planned():
    """earned_schedule with the plan: each step's planned duration informing its duration forecast, as its planned
       cost does (the importer's "planned duration" descriptors, kept out of dataset.json's uses)."""
    earned_schedule(planned=True)


def earned_schedule(planned=False, dataset="dslib-construction"):
    """dataset: DSLIB construction, or DSLIB IT likewise (2026-12-05; simulation.dslib_it.prospecting.earned_schedule),
       its activities mapped to steps as its importer maps them.

       The final duration forecast at each of Vanhoucke's own tracking periods (each workbook's Tracking Overview,
       its status dates), against the final actual duration (the project's actual duration at the last period),
       in the workbooks' working days:
          model      the working days elapsed, plus the longest path through the derived process of each step's
                     remaining duration: its forecast (business.offer, every other project's records) times the
                     share of its activities' baseline duration not yet completed (the period's sheet)
          ES         the workbook's own earned schedule forecasts, EAC(t)-ES at PF = 1, PF = SPI(t), PF = SCI(t),
                     each a date, taken as the working days elapsed plus the weekdays from the status date to it
       Typical error as a share of the final duration, by period; the projects where the model is the closer
       than each; over at r 0.8."""
    import re
    from datetime import date, timedelta
    from business.analysis.accumulation import accumulate, add_job_orders, product_values
    from business.analysis.forecasting import product_value
    from importers.import_dslib import HOURS_A_DAY, hours
    from importers.xlsx import workbook
    if dataset == "dslib-construction":
        from importers.import_dslib_construction import PROJECTS, SOURCE, norm, step_of

        def steps_of(schedule, code, M):
            codes = [str(r[2]) for r in schedule]
            phase = {str(r[2]): norm(r[1]) for r in schedule if str(r[2]).count(".") == 1}
            return {str(r[0]): step_of(norm(r[1]), phase.get(".".join(str(r[2]).split(".")[:2])))
                    for r in schedule if not any(c.startswith(str(r[2]) + ".") for c in codes)}
    else:
        from importers.import_dslib import PROJECTS, SOURCE, classify, slug

        def steps_of(schedule, code, M):                 # as simulation.dslib_it.prospecting.periods maps them
            recorded = {r.step for r in M["trace"] if r.project == code}
            step = {str(r[0]): slug(classify(r[1])[0]) for r in schedule if str(r[2]).count(".") >= 2}
            return {a: s for a, s in step.items() if s in recorded}
    from simulation.progress import Progress

    def weekdays(a, b):                                  # Excel serials, a's day to b's, Monday to Friday
        d, end, n = date(1899, 12, 30) + timedelta(days=int(float(a))), \
            date(1899, 12, 30) + timedelta(days=int(float(b))), 0
        while d < end:
            d += timedelta(days=1)
            n += d.weekday() < 5
        return n

    M = business.load_model(dataset)
    if planned:
        plan = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors
                if d.name.startswith("planned duration")}
        if not plan:
            raise ValueError("no planned duration descriptors: reimport dslib-construction")
        M["uses"] = {**M["uses"], "duration": set(M["uses"]["duration"]) | plan}
        print(f"with the plan: {len(plan)} planned duration descriptors informing duration")
    ops = M["operators"]["duration"]
    names = {"PF=1": "EAC(t)-ES (PF=1)", "SPI(t)": "EAC(t)-ES (PF=SPI(t))", "SCI(t)": "EAC(t)-ES (PF=SCI(t))"}
    by_period, unforecast = {}, []
    # the plan inside the model (2026-12-05): each step's ratio of actual to planned duration in the other projects
    # (the trace's hours over the step's planned duration bound on its node, simulation.plans), to scale the dated
    # plan's remaining time as earned schedule does, waits and calendar included. Drawn here from the other projects'
    # ratios, as the model's resampling would draw a ratio metric, but no ratio is a metric of the trace, so it is a
    # gap computed in the test, not the model's forecast (IMPLEMENTATION.md, Gaps the tests report)
    import random
    from simulation.plans import step_plans
    rng = random.Random(0)
    took_all, plan_all = {}, {}
    for r in M["trace"]:
        if r.metric == "duration" and isinstance(r.value, (int, float)):
            took_all[(r.project, r.step)] = took_all.get((r.project, r.step), 0) + r.value
    for p, sel in M["selections"].items():
        for s, v in (step_plans(sel, M["T"], M["mu"], "planned duration") or {}).items():
            if v:
                plan_all[(p, s)] = v
    ratio_of = {}
    for (p, s), v in plan_all.items():
        if took_all.get((p, s)):
            ratio_of.setdefault(s, []).append((p, took_all[(p, s)] / v))
    bar = Progress("projects", len(PROJECTS))
    for code in PROJECTS:
        bar.step()
        i = next((p for p in M["selections"] if p.startswith(code) or code in p), None)
        if i is None:
            continue
        sheets, rows = workbook(next(SOURCE.glob(f"{code}*.xlsx")))
        planned_end = rows("Baseline Schedule")[2][6]   # the root's baseline end
        ratios = {s: [x for q_, x in v if q_ != i] for s, v in ratio_of.items()}
        schedule = [r for r in rows("Baseline Schedule")[2:] if r and r[0] is not None and r[2]]
        step = steps_of(schedule, i, M)
        overview = [r for r in rows("Tracking Overview")[2:] if r and r[0]]
        head = rows("Tracking Overview")[1]
        tps = [s for s in sheets if s.startswith("Project Control") or re.fullmatch(r"TP\d+", s)]
        final = hours(rows(tps[-1])[3][12]) / HOURS_A_DAY
        past = {**M, "trace": [r for r in M["trace"] if r.project != i]}
        offered = business.offer(past, M["selections"], i, 0.5)
        process = offered.process
        forecast = {s: v.get("duration") for s, v in offered.step_samples.items()}
        if not final or not all(forecast.get(s) for s in process.steps):
            unforecast.append(code)                      # a step with no forecast from the others: not scored
            continue
        products = product_values(process, M["G"], "duration", ops,
                                  lambda e: product_value(e, "duration", i, M["selections"], M["mu"]))
        ordered = add_job_orders(process, M["G"])
        for k, (tp, row) in enumerate(zip(tps[:-1], overview)):        # the last period is the outcome
            acts = [r for r in rows(tp)[3:] if r and r[0] is not None and str(r[0]) in step]
            planned, done, took = {}, {}, {}
            for r in acts:
                s, d = step[str(r[0])], hours(r[4])
                planned[s] = planned.get(s, 0) + d
                done[s] = done.get(s, 0) + d * float(r[20] or 0)
                took[s] = took.get(s, 0) + (hours(r[12]) if r[12] else 0)
            left = {s: [y * max(0.0, 1 - done.get(s, 0) / planned[s]) if planned.get(s) else y for y in ys]
                    for s, ys in forecast.items() if s in process.steps}
            runs = accumulate(ordered, left, products, ops)[1]
            elapsed = hours(rows(tp)[3][12]) / HOURS_A_DAY
            model = [elapsed + x / HOURS_A_DAY for x in runs]
            # the project's own record so far (2026-12-05): its finished steps' actual hours over their forecasts'
            # medians, the median ratio scaling what is left, as earned schedule's PF = SPI(t) scales by the pace
            own = [took[s] / percentile(forecast[s], 0.5) for s in process.steps
                   if planned.get(s) and done.get(s, 0) >= planned[s] and took.get(s) and percentile(forecast[s], 0.5) > 0]
            factor = st.median(own) if own else 1.0
            adjusted = [elapsed + factor * x / HOURS_A_DAY for x in runs]
            status = row[head.index("Status date")]
            es = {n: elapsed + weekdays(status, row[head.index(col)]) for n, col in names.items()}
            # the plan inside: the dated plan's working days from the earned schedule to the planned finish (PD - ES,
            # what PF = 1 adds), times the remaining work's ratio of actual to planned, sampled step by step from the
            # other projects and weighted by each step's planned hours not yet done; a step with no ratio taken at 1
            earned = row[head.index("Earned Schedule (ES)")]
            plan_left = weekdays(earned, planned_end) if float(earned) < float(planned_end) else 0
            weight = {s: planned[s] - done.get(s, 0) for s in planned if planned[s] - done.get(s, 0) > 0}
            total = sum(weight.values())
            draws = []
            for _ in range(400):
                draws.append(sum(w * (rng.choice(ratios[s]) if ratios.get(s) else 1.0) for s, w in weight.items())
                             / total if total else 1.0)
            inside = [elapsed + plan_left * x for x in draws]
            # one ratio (2026-12-05): the same plan scaled by a ratio drawn from every step's pooled, not step by
            # step, so the steps' part in the gain is read apart from scaling the plan at all
            pooled = [x for ys in ratios.values() for x in ys]
            one = [elapsed + plan_left * rng.choice(pooled) for _ in range(400)] if pooled else inside
            # earned schedule's date with the model's spread: PF = 1's time left times the model's r 0.8 over r 0.5
            spread = percentile(runs, 0.8) / percentile(runs, 0.5) if percentile(runs, 0.5) > 0 else 1.0
            es80 = elapsed + (es["PF=1"] - elapsed) * spread
            by_period.setdefault(k + 1, []).append((final, percentile(model, 0.5), es, percentile(model, 0.8),
                                                    percentile(adjusted, 0.5), percentile(adjusted, 0.8),
                                                    percentile(inside, 0.5), percentile(inside, 0.8), es80,
                                                    percentile(one, 0.5), percentile(one, 0.8)))
    print("Final duration forecast at each tracking period, working days: typical error as a share of the final "
          "duration; projects where the model is closer than EAC(t)-ES at PF = 1, SPI(t), SCI(t); over at r 0.8"
          + (f"; no step forecast, not scored: {', '.join(unforecast)}" if unforecast else ""))
    for k, xs in sorted(by_period.items()):
        err = lambda f: st.median(abs(x[0] - f(x)) / x[0] for x in xs)
        cells = [f"model {err(lambda x: x[1]):.1%}", f"adjusted by its own record {err(lambda x: x[4]):.1%}"] \
            + [f"{n} {err(lambda x, n=n: x[2][n]):.1%}" for n in names]
        wins = [sum(abs(x[0] - x[1]) < abs(x[0] - x[2][n]) for x in xs) for n in names]
        over = sum(x[0] > x[3] for x in xs) / len(xs)
        over_adj = sum(x[0] > x[5] for x in xs) / len(xs)
        print(f"  period {k} ({len(xs)} projects): " + " | ".join(cells)
              + f"; closer {' / '.join(map(str, wins))} of {len(xs)}; over {over:.2f}, adjusted {over_adj:.2f}")
        inside_closer = sum(abs(x[0] - x[6]) < abs(x[0] - x[2]["PF=1"]) for x in xs)
        inside_further = sum(abs(x[0] - x[6]) > abs(x[0] - x[2]["PF=1"]) for x in xs)
        print(f"      the plan inside the model {err(lambda x: x[6]):.1%} (over at r 0.8 "
              f"{sum(x[0] > x[7] for x in xs) / len(xs):.2f}) against PF = 1 {err(lambda x: x[2]['PF=1']):.1%}: closer "
              f"in {inside_closer}, further in {inside_further}; PF = 1 over its own date "
              f"{sum(x[0] > x[2]['PF=1'] for x in xs) / len(xs):.2f}, over with the model's spread "
              f"{sum(x[0] > x[8] for x in xs) / len(xs):.2f}")
        steps_closer = sum(abs(x[0] - x[6]) < abs(x[0] - x[9]) for x in xs)
        steps_further = sum(abs(x[0] - x[6]) > abs(x[0] - x[9]) for x in xs)
        print(f"      one ratio pooled over the steps {err(lambda x: x[9]):.1%} (over at r 0.8 "
              f"{sum(x[0] > x[10] for x in xs) / len(xs):.2f}); step by step closer in {steps_closer}, further in "
              f"{steps_further}")


def evm():
    """The model's forecast during progress against earned value management's (simulation.unfolding's
       checkpoints, after k activities done): the cost still to come forecast
          model      from the activities still to do (business.offer's step samples, summed)
          plan       the planned cost still to do, BAC - EV
          EVM        the planned cost still to do over the cost performance so far, (BAC - EV) / CPI, CPI = EV / AC
       with the planned cost of each activity as the import binds it (simulation.plans), EV the planned cost
       of the activities done and AC their actual cost. Typical error, and the houses where each is the closer."""
    M = business.load_model("dslib-construction")
    from simulation.plans import step_plans
    planned = {i: step_plans(sel, M["T"], M["mu"], "planned cost") for i, sel in M["selections"].items()}
    rows = unfolding.unfolding("dslib-construction", "cost")
    # each house's steps in the order done and their actual costs, to rebuild EV and AC at each checkpoint
    done = {}
    for r in M["trace"]:
        if r.metric == "cost":
            done.setdefault(r.project, {}).setdefault(r.step, [r.time, 0.0])
            done[r.project][r.step][1] += r.value
            done[r.project][r.step][0] = min(done[r.project][r.step][0], r.time)
    scored = {}
    for k, actual, f, i, *_ in rows:
        if i not in planned or not f.get("model"):
            continue
        order = sorted(done[i], key=lambda s: (done[i][s][0], s))
        first = order[:k]
        ev = sum(planned[i].get(s, 0) for s in first)
        ac = sum(done[i][s][1] for s in first)
        bac = sum(planned[i].values())
        if ev <= 0 or ac <= 0 or bac <= ev:
            continue
        cpi = ev / ac
        scored.setdefault(k, []).append((actual, percentile(f["model"], 0.5), bac - ev, (bac - ev) / cpi))
    print("Activities done (houses): typical error of the cost still to come, model | plan | EVM; houses where the model "
          "is closer than EVM / EVM closer")
    for k, xs in sorted(scored.items()):
        err = lambda j: st.median(error(x[0], x[j]) for x in xs)                  # 0 or less a miss
        wins = sum(abs(x[0] - x[1]) < abs(x[0] - x[3]) for x in xs)
        losses = sum(abs(x[0] - x[1]) > abs(x[0] - x[3]) for x in xs)
        print(f"  {k} ({len(xs)}): {err(1):.0%} | {err(2):.0%} | {err(3):.0%}; {wins} / {losses}")
