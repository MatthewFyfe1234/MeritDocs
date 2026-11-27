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
       Typical error as a share of the final cost, by period, and the houses where the model is the closer."""
    import re
    from importers.import_dslib_construction import PROJECTS, SOURCE, norm, step_of
    from importers.xlsx import workbook
    M = business.load_model("dslib-construction")
    names = {"PF=1": "EAC (PF=1)", "CPI": "EAC (PF=CPI)", "SCI(t)": "EAC (PF=SCI(t))",
             "0.8 CPI + 0.2 SPI(t)": "EAC (PF=0.8*CPI+0.2*SPI(t))"}
    by_period = {}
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
            by_period.setdefault(k + 1, []).append((final, percentile(left, 0.5), evm, percentile(left, 0.8)))
    print("Final cost forecast at each tracking period: typical error as a share of the final cost; model closer than "
          "EAC (PF=CPI) / that closer; over at r 0.8")
    for k, xs in sorted(by_period.items()):
        err = lambda f: st.median(abs(a - f(x)) / a for x in xs for a in [x[0]])
        cells = [f"model {err(lambda x: x[1]):.1%}"] + [f"{n} {err(lambda x, n=n: x[2][n]):.1%}" for n in names]
        wins = sum(abs(x[0] - x[1]) < abs(x[0] - x[2]["CPI"]) for x in xs)
        over = sum(x[0] > x[3] for x in xs) / len(xs)
        print(f"  period {k} ({len(xs)} houses): " + " | ".join(cells) + f"; {wins} / {len(xs) - wins}; over {over:.2f}")


def evm():
    """The model's forecast during progress against earned value management's (simulation.unfolding's
       checkpoints, after k activities done): the cost still to come forecast
          model      from the activities still to do (business.offer's step samples, summed)
          plan       the planned cost still to do, BAC - EV
          EVM        the planned cost still to do over the cost performance so far, (BAC - EV) / CPI, CPI = EV / AC
       with the planned cost of each activity as the import binds it (its node's "planned cost"), EV the planned cost
       of the activities done and AC their actual cost. Typical error, and the houses where each is the closer."""
    M = business.load_model("dslib-construction")
    planned = {}
    for i, sel in M["selections"].items():
        for x in sel.instances.values():
            if x.node.endswith("-work") and "planned cost" in x.values:
                s = x.node[:-len("-work")]
                planned.setdefault(i, {})[s] = planned.get(i, {}).get(s, 0) + x.values["planned cost"]
    rows = unfolding.unfolding("dslib-construction", "cost")
    # each house's steps in the order done and their actual costs, to rebuild EV and AC at each checkpoint
    done = {}
    for r in M["trace"]:
        if r.metric == "cost":
            done.setdefault(r.project, {}).setdefault(r.step, [r.time, 0.0])
            done[r.project][r.step][1] += r.value
            done[r.project][r.step][0] = min(done[r.project][r.step][0], r.time)
    scored = {}
    for k, actual, f, i in rows:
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
