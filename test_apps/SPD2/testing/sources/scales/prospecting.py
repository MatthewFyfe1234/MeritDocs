"""The courts: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting scales-...)."""

from datetime import timedelta

import preparation
from testing.handovers import added_downstream, downstream
from simulation.prospecting import evaluate, model


def reference():
    """The whole-case baseline matched on the case type alone, on what is known at filing (the case type, origin,
       jury demand and whether the plaintiff is pro se), on the nodes selected (the motions, answer and conference,
       read back from the docket as the case unfolds), and on both; the baseline column is the test."""
    filing = {("resolution", d) for d in ("case type", "origin", "jury demand", "pro se plaintiff")}
    runs = {"type": lambda M: {"duration": {("resolution", "case type")}},
            "filing": lambda M: {"duration": filing},
            "nodes": lambda M: {"duration": set(M["T"].nodes)},
            "nodes and descriptors": lambda M: {"duration": set(M["T"].nodes) | filing}}
    for name, uses in runs.items():
        with model(uses=uses):
            evaluate("scales", f"evaluation-duration-reference-{name.replace(' ', '-')}", "duration", 300,
                     contexts=False)


def answer_due():
    """The answer's due date as the docket states it (testing.sources.scales.deadlines: the "answer due" in the entry
       returning a summons or waiver, one in the case), as a descriptor of the notice, read only at the Answer: the
       days from the service to it, 21 under a summons, 60 under a waiver, else as the court set it; unbound where
       the docket gives none (2026-12-16). Known once the return is docketed, before the answer, so fair for the
       Answer's forecast. The Answer's steps scored with it and without, in typical error and over at r 0.8."""
    import copy
    import statistics as st
    from datetime import date
    import business
    from business.structure.specification import Descriptor
    from simulation import evaluation
    from testing.sources.scales import deadlines
    from simulation.scoring import beyond, error
    M = business.load_model("scales")
    deadlines.answers(M, False)                          # the dockets, read once into deadlines._read
    served = {r.project: date.fromisoformat(str(r.time)[:10]) for r in M["trace"] if r.step == "serve" and r.time}
    due = {}
    for p, entries in deadlines._read.items():
        dates = {date(int(m[3]), int(m[1]), int(m[2])) for e in entries if e["labels"] & {"summons", "waiver"}
                 and (m := deadlines.DUE.search(e["text"]))}
        if len(dates) == 1 and p in served:
            due[p] = (next(iter(dates)) - served[p]).days
    print(f"{len(due)} of {len(served)} cases served with one answer due date; days from service to it, median "
          f"{st.median(due.values())}, quartiles {st.quantiles(due.values(), n=4)}")
    T = copy.deepcopy(M["T"])
    T.nodes["notice"].descriptors.append(Descriptor("answer due days", "numerical", steps=frozenset({"answer"})))
    selections = copy.deepcopy(M["selections"])
    for i, sel in selections.items():
        for x in sel.instances.values():
            if x.node == "notice" and i in due:
                x.values["answer due days"] = due[i]
    reads = lambda M: {**M["uses"], "duration": set(M["uses"]["duration"]) | {("notice", "answer due days")}}
    captured, by_step = [], evaluation.by_step
    evaluation.by_step = lambda tested, rs: (captured.append(tested), by_step(tested, rs))[1]
    try:
        for label, change in (("without the due date", {}),
                              ("with the due date", {"T": T, "selections": selections, "uses": reads})):
            captured.clear()
            with model(**change):
                evaluation.evaluation("scales", per_fold=300, metric="duration")
            ts = [t for t in captured[-1] if t["step"] == "answer" and t["model"][0.5] is not None]
            print(f"  the Answer, {label}: n {len(ts)}, typical error "
                  f"{st.median(error(t['actual'], t['model'][0.5]) for t in ts):.0%}, over at r 0.8 "
                  f"{sum(beyond(t['actual'], t['model'][0.8]) for t in ts) / len(ts):.2f}", flush=True)
    finally:
        evaluation.by_step = by_step


def contexts():
    """Load, time elapsed and US holidays as contexts, and the last 90 days (simulation.contexting)."""
    from simulation.contexting import explore
    explore("scales", "duration", "days", 300, "evaluation-duration.json", ["load", "elapsed", "holiday-us"], days=90)


def magistrates():
    """The judge entities that act as a referral judge in any case: the magistrate judges, assigned a case only where
       the parties consent, so not at random."""
    import csv
    import business
    found = set()
    for path in business.dataset_dir("scales").glob("ilnd-*/judges.csv"):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["role"] == "Referred Judge" and r["judge_entity"]:
                    found.add(r["judge_entity"].split("/")[-1])
    return found


def reassigned():
    """The cases an order reassigns ("Case reassigned to the Honorable ...", a motion to reassign not counted unless
       an order follows): the source names one assigned judge per case, the last, so for these the judge at filing
       is not known, and reassignment is not random (it goes with long cases). The judge tests keep the cases never
       reassigned, whose judge held from filing. Whether a case is reassigned is known only once it ends, and those
       kept run shorter than the rest: the comparisons within them are fair, both forecasts scored on the same cases,
       but their figures hold for cases never reassigned, not all."""
    import csv
    import re
    import business
    found = set()
    # "Case reassigned to", or "reassigned to" in an entry naming no motion or denial (the committee's orders, a
    # consent to a magistrate, a multidistrict transfer), so a motion to reassign that is denied does not count
    order = re.compile(r"\bcase (?:is )?(?:hereby )?reassigned to\b", re.I)
    wider, refused = re.compile(r"\breassigned to\b", re.I), re.compile(r"\bmotion\b|\bdenied\b|\bdeny\b", re.I)
    for path in business.dataset_dir("scales").glob("ilnd-*/docket_entries.csv"):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                t = r["text"] or ""
                if order.search(t) or (wider.search(t) and not refused.search(t)):
                    found.add(r["case"].split(":", 1)[-1])
    return found


def district():
    """The judges test (judges, above) on the cases closed by a district judge only, the magistrates' consented cases
       left out: there the assignment is random, so a difference between judges is the judge's; and the cases never
       reassigned only, so the judge is the one assigned at filing (reassigned)."""
    import business
    mj, moved = magistrates(), reassigned()
    M = business.load_model("scales")
    closer = {r.project: next(iter(r.agents)) for r in M["trace"] if r.step == "close" and r.agents}
    keep = {i for i, a in closer.items() if a not in mj and i not in moved}
    print(f"magistrate judges: {len(mj)}; cases closed by one, or reassigned, left out: {len(closer) - len(keep)} of "
          f"{len(closer)}")
    with model(selections=lambda M: {i: s for i, s in M["selections"].items() if i in keep},
               trace=lambda M: [r for r in M["trace"] if r.project in keep]):
        judges()


def judge_forecast(per_fold=300, least=20):
    """The judge in the forecast, on district judges' cases only (assigned at random), the same cases throughout: the
       case's duration and each step's with no descriptors and no judge, the judge alone (as context at every step,
       with the fallback where fewer than 20 past cases share the judge), the descriptors alone, and both; the
       rulings, granted or denied, the same four ways, Brier score against the step's base rate. The judge is the one
       assigned, on the cases never reassigned (reassigned), so the judge at filing, known at every step."""
    import statistics as st
    import business
    from business.analysis.forecasting import distribution, recorded_value
    from simulation.contexting import explore
    from simulation.descriptors import Nothing
    from simulation.progress import Memo, Progress, plan, records_by_project
    mj, moved = magistrates(), reassigned()
    M = business.load_model("scales")
    closer = {r.project: next(iter(r.agents)) for r in M["trace"] if r.step == "close" and r.agents}
    keep = {i for i, a in closer.items() if a not in mj and i not in moved}
    print(f"district judges' cases never reassigned: {len(keep)} of {len(closer)} ({len(moved & set(closer))} "
          f"reassigned); judges {len({closer[i] for i in keep})}")
    labels = {(r.project, r.step): closer[r.project] for r in M["trace"] if r.project in keep}
    only = dict(selections=lambda M: {i: s for i, s in M["selections"].items() if i in keep},
                trace=lambda M: [r for r in M["trace"] if r.project in keep])
    with model(**only):
        evaluate("scales", "evaluation-duration-district", "duration", per_fold, contexts=False)
        explore("scales", "duration", "days", per_fold, "evaluation-duration-district.json", [],
                labels={"judge": labels})
        with model(uses=Nothing()):
            evaluate("scales", "evaluation-duration-district-nodesc", "duration", per_fold, contexts=False)
            explore("scales", "duration", "days", per_fold, "evaluation-duration-district-nodesc.json", [],
                    labels={"judge-nodesc": labels})
        from simulation.prospecting import common
        common("scales", {"none": "evaluation-duration-district-nodesc.json",
                          "judge": "evaluation-duration-judge-nodesc.json",
                          "descriptors": "evaluation-duration-district.json",
                          "both": "evaluation-duration-judge.json"})
        # the rulings
        Mk = business.load_model("scales")
        S, mu, T = Mk["selections"], Mk["mu"], Mk["T"]
        own = records_by_project(Mk["trace"])
        steps = {"mtd-ruling": "granted", "sj-ruling": "granted"}
        actual = {(i, s): recorded_value(rs, s, i, "ruling") for i, rs in own.items() for s in steps
                  if any(r.metric == "ruling" and r.step == s for r in rs)}
        planned = plan(preparation.folds(Mk, preparation.settings("scales")),
                       lambda i: any((i, s) in actual for s in steps))
        bar = Progress("rulings", sum(len(c) for _, c in planned))
        rows = {s: [] for s in steps}
        descriptors = Mk["uses"].get("ruling")
        for fold, chosen in planned:
            past = {s: [r.value for r in fold.past if r.metric == "ruling" and r.step == s] for s in steps}
            seen = {s: {} for s in steps}
            for r in fold.past:
                if r.metric == "ruling" and r.step in steps:
                    seen[r.step][closer.get(r.project)] = seen[r.step].get(closer.get(r.project), 0) + 1
            memos = {k: Memo() for k in ("none", "judge", "descriptors", "both")}
            for i in chosen:
                bar.step()
                for s, value in steps.items():
                    if (i, s) not in actual or not past[s]:
                        continue
                    judged = seen[s].get(closer[i], 0) >= least
                    ctx = (lambda r, j=closer[i]: closer.get(r.project) == j) if judged else None
                    f = {}
                    for k, uses, c in (("none", set(), None), ("judge", set(), ctx), ("descriptors", descriptors, None),
                                       ("both", descriptors, ctx)):
                        samples = distribution(s, "ruling", i, fold.past, S, mu, T, uses=uses, context=c,
                                               memo=memos[k].of(fold.past))
                        if samples is None and c is not None:
                            samples = distribution(s, "ruling", i, fold.past, S, mu, T, uses=uses,
                                                   memo=memos[k].of(fold.past))
                        f[k] = samples
                    if all(f.values()):
                        rows[s].append(({k: v.count(value) / len(v) for k, v in f.items()},
                                        past[s].count(value) / len(past[s]), actual[(i, s)] == value, judged))
        print("\nRulings, granted: Brier score, base rate | none | judge | descriptors | both (skill against the base rate)")
        for s, rs in rows.items():
            if not rs:
                print(f"  {s}: no forecast")
                continue
            base = st.mean((b - y) ** 2 for _, b, y, _ in rs)
            cells = " | ".join(f"{k} {st.mean((f[k] - y) ** 2 for f, _, y, _ in rs):.3f} "
                               f"({1 - st.mean((f[k] - y) ** 2 for f, _, y, _ in rs) / base:+.2f})"
                               for k in ("none", "judge", "descriptors", "both"))
            print(f"  {s} ({len(rs)} cases, {st.mean(y for *_, y, _ in rs):.0%} granted, the judge with 20+ past "
                  f"rulings in {sum(j for *_, j in rs)}): base {base:.3f} | {cells}")


def history(window=182):
    """Whether the courts' overrun is the short history: every block forecast only from the cases filed in the window
       of days before it, as the first block was, so its past holds only cases that finished quickly, as the first
       block's did. Where the overrun returns in the later blocks, the short history explains it."""
    folds = preparation.folds

    def short(M, given):
        first, out = preparation.filed(M), []
        for f in folds(M, given):
            if not f.tested:
                out.append(f)
                continue
            start = min(first[i] for i in f.tested)
            keep = {i for i, d in first.items() if start - timedelta(days=window) <= d < start}
            out.append(preparation.Fold(f.name, f.tested, [r for r in f.past if r.project in keep], f.closed & keep))
        return out

    preparation.folds = short
    try:
        e = evaluate("scales", "evaluation-duration-short-history", "duration", 300)
    finally:
        preparation.folds = folds
    print("\nOver at r 0.8 by block, learning from the last half-year only (model / baseline, cases closed):")
    for f in e["folds"]:
        print(f"  {f['name']}: {f['summary'][0.8]['model']:.2f} / {f['summary'][0.8]['baseline']:.2f} ({f['closed']})")


def judges():
    """The judge's effect on the rest of the case. District judges are assigned at random, so where the judge
       differs, so on average do nothing else about the cases: a difference between judges is the judge's doing, not
       the cases'. The judge is the agent closing the case (the judge then assigned; a magistrate where the parties
       consented, not random), on the cases never reassigned (reassigned), so the judge assigned at filing. What a
       case goes on to include (testing.handovers.added_downstream) and how long the later steps take, the judge's own
       rulings and the lawyers' filings (testing.handovers.downstream)."""
    moved = reassigned()
    with model(selections=lambda M: {i: s for i, s in M["selections"].items() if i not in moved},
               trace=lambda M: [r for r in M["trace"] if r.project not in moved]):
        for outcome in ("node:dismissal-motion", "node:judgment-motion", "node:conference", "steps"):
            added_downstream.main("scales", "duration", "close", outcome, False)
        for steps in (["answer"], ["mtd-response"], ["mtd-ruling"], ["sj-ruling"], ["settlement"], ["close"]):
            downstream.main("scales", "duration", "close", steps, False, None, False)
