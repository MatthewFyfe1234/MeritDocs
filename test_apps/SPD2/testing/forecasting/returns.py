"""Retention on real returns (2026-12-21), for SNN's "new learning leaves the old untouched": a unit of work that fell out
of use and came back, forecast from its old records, kept, against a forecast that pruned them and starts again from
the rest. testing.forecasting.forgetting tests the same on planted shifts in the mix of work; here the returns are the source's
own.

A unit is a categorical descriptor's value the model reads (UNITS: WAHIS's country at the outbreak). A return is a
project filed GAP days or more after its unit's last, with OLD or more of the unit's projects before it. Each is forecast
whole, from its fold's past (preparation.fold_of: the records ended before its block), two ways, both with the whole
step taken where nothing matches (fit_trials STEP_FALLBACK), so neither goes unforecast:

   kept      the past as it is: the unit's old records match it, however old
   pruned    the past without the unit's projects: the unit starts again from the others' records

and the same on as many continuing projects (filed within NEAR days of their unit's last, OLD or more before), evenly
spaced, to see whether a gap wears down what the old records give. Ratio error at r 0.5, project by project, and the
sign test with the units as the cases' clusters (scoring.fold_sign_test).

Pass mark, fixed before the first run: on the returns, kept closer than pruned on more projects, by-unit p below 0.05,
and kept's median ratio error at least 5 points below pruned's. It fails if the old records forecast no better than
starting again.

   py -m testing.forecasting.returns <dataset>      wahis; writes data/<dataset>/prospectingclaude/returns.txt"""

import sys
from datetime import timedelta

import business
import preparation
from simulation import evenly, fit_trials, results
from simulation.progress import Progress, records_by_project
from simulation.scoring import fold_sign_test, median, ratio_error, sign_test, win

UNITS = {"wahis": ("outbreak", "country", "days")}      # dataset: (node, descriptor, metric)
GAP, NEAR, OLD, MARK = 365, 90, 5, 0.05


def main(dataset):
    if dataset not in UNITS:
        sys.exit(f"returns: {dataset} names no unit (UNITS)")
    node, name, metric = UNITS[dataset]
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    filed = preparation.filed(M)
    unit = {}
    for p, S in M["selections"].items():
        v = next((x.values.get(name) for x in S.instances.values() if x.node == node), None)
        if v is not None and p in filed:
            unit[p] = v
    own = records_by_project(M["trace"])
    whole = {}
    for p in unit:
        d = business.delivered({**M, "trace": own.get(p, [])}, p)
        if d.complete and metric in d.value:
            whole[p] = d.value[metric]
    by_unit = {}
    for p in sorted(unit, key=lambda p: (filed[p], p)):
        by_unit.setdefault(unit[p], []).append(p)
    returns, continuing = [], []
    for ps in by_unit.values():
        for k, p in enumerate(ps):
            if k < OLD or p not in whole:
                continue
            gap = filed[p] - filed[ps[k - 1]]
            if gap >= timedelta(days=GAP):
                returns.append(p)
            elif gap <= timedelta(days=NEAR):
                continuing.append(p)
    continuing = evenly(continuing, len(returns))
    lines = [f"{dataset} {metric}: units by {node} {name}; {len(returns)} returns ({GAP}+ days after the unit's last, "
             f"{OLD}+ before), {len(continuing)} continuing (within {NEAR} days), each forecast whole from its fold's past"]
    bar = Progress(f"{dataset} returns", 2 * (len(returns) + len(continuing)))
    got = {}
    with fit_trials.trial(STEP_FALLBACK=True):
        for p in returns + continuing:
            past = preparation.fold_of(M, given, p).past
            pruned = [r for r in past if unit.get(r.project) != unit[p]]
            for arm, trace in (("kept", past), ("pruned", pruned)):
                bar.step()
                samples = business.offer({**M, "trace": trace}, M["selections"], p, 0.5).samples.get(metric)
                got[(p, arm)] = None if not samples else sorted(samples)[len(samples) // 2]

    def read(label, ps):
        both = [p for p in ps if got.get((p, "kept")) is not None and got.get((p, "pruned")) is not None]
        if not both:
            lines.append(f"  {label}: none both forecast")
            return None
        err = {arm: [ratio_error(whole[p], got[(p, arm)]) for p in both] for arm in ("kept", "pruned")}
        signs = [(unit[p], win(a, b)) for p, a, b in zip(both, err["kept"], err["pruned"])]
        w, l = sum(s > 0 for _, s in signs), sum(s < 0 for _, s in signs)
        k, q = median(err["kept"]), median(err["pruned"])
        p_unit = fold_sign_test(signs)
        lines.append(f"  {label} ({len(both)} of {len(ps)} both forecast, {len({unit[p] for p in both})} units): ratio "
                     f"error kept {k:.0%}, pruned {q:.0%}; kept closer on {w}, further on {l}, sign test p "
                     f"{sign_test(w, l):.3f}, by unit p {p_unit:.3f}")
        return w, l, k, q, p_unit

    found = read("returns", returns)
    read("continuing", continuing)
    passed = found is not None and found[0] > found[1] and found[4] < 0.05 and found[3] - found[2] >= MARK
    lines.append(f"  pass mark (on the returns, kept closer on more, by-unit p below 0.05, kept at least {MARK:.0%} "
                 f"below pruned): {'passed' if passed else 'not passed'}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "returns.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
