"""Whether recorded times follow the periods the rules set (2026-12-16): a check of a master built from a law or a
protocol against its records, and no forecast. Each rule (RULES) sets a step, in the projects it governs, a period in
days: at least (a wait before the step may end), at most (a deadline) or exactly. For each, the share of the records
short of it, within NEAR days after it, and past that; and the commonest days, where a period the records keep to
shows as a heap. Where a rule covers many agents alike, the same for each with EACH or more records, as a rule can be
kept by some and not others.

A period broken is a finding about the practice or the records, never a reason to change the importer. The records
are timed as the importer times the step, so where that is not the moment the rule counts from, the rule's note says
how far it can be out.

   py -m testing.checks.rule_periods <dataset>|all     writes the dataset's section of data/prospectingclaude/rule-periods.txt"""

import statistics as st
import sys
from collections import Counter

import business
from simulation import across
from testing.sources.scales.deadlines import answers
from simulation.scoring import q

NEAR, EACH, HEAPS = 7, 100, 5
METRIC = {"scales": "duration"}                          # the days a step took, "days" elsewhere
# where the importer records a step dated before its start as 0 days (importers.import_msha elapsed: 480 contests
# decided after the final order, some hearings requested before the bill), a 0 is no time kept or broken: those are
# counted apart, not scored (2026-12-16; before, scored as 0 days); and what each dataset's steps are timed from
FLOORED = {"msha": "an inspection's steps timed from its last violation's dates, so a bill and a final order may be "
                   "different violations'"}
_filed = {}


def filed(M, p):
    """The day a case was filed, its complaint's."""
    if not _filed:
        _filed.update({r.project: str(r.time)[:10] for r in M["trace"] if r.step == "complaint" and r.time})
    return _filed.get(p, "")


def root(M, p):
    sel = M["selections"][p]
    return sel.instances[sel.roots[0]].values


def past_allowed(M):
    """[(days past the months the permit allows, its agents)] for each building, Build against them (a month 30.44
       days), where the permit states them."""
    out = []
    for r in M["trace"]:
        if r.step == "build" and r.metric == "days" and r.project in M["selections"]:
            months = root(M, r.project).get("months allowed")
            if isinstance(months, (int, float)) and months > 0:
                out.append((r.value - months * 30.44, set(r.agents or ())))
    return out


def protocol(name):
    return lambda M, p, steps: root(M, p).get("protocol") == name


# dataset: [(the rule, its step, or the days themselves from the model, [(days, agents)], "at least" | "at most" | "exactly", days, the projects it governs (model, project, its
# steps), split by agent, its source, how the step's timing departs from the rule's)]
RULES = {
    "msha": [
        ("uncontested penalty final", "finalise", "at least", 30, lambda M, p, steps: "contest" not in steps, False,
         "30 CFR 100.7(c), 30 days after receipt", "timed from the bill, so the mailing comes on top"),
        ("contested penalty final", "finalise", "at least", 40, lambda M, p, steps: "contest" in steps, False,
         "Mine Act 113(d)(1), 40 days after the judge's decision", "timed from the last decision"),
        ("hearing requested", "request", "at most", 30, lambda M, p, steps: True, False,
         "Mine Act 105(a), 30 days after receipt", "timed from the last bill, so the mailing allows a few days more")],
    "wahis": [
        ("EU zones lifted", "resolve", "at least", 30, protocol("EU"), True,
         "EU 2020/687 Art 39, 55, 21 days and 9 more", "timed from the outbreak's start, before the culling and "
         "cleaning the period runs from, so a shorter one cannot have kept to it"),
        ("Canadian zone revoked", "resolve", "at least", 28, protocol("Canada"), False,
         "CFIA, 28 days after cleaning", "as the EU's"),
        ("US quarantine released", "resolve", "at least", 14, protocol("USA"), False,
         "APHIS, 14 days after virus elimination", "as the EU's; the period from a search summary")],
    # Taiwan's Building Act (data/taipei/source/SOURCES.md; 2026-12-16): the occupancy permit's inspection (Art 70, 10
    # days) is left out, the step timing the owner's application and its corrections too
    "taipei": [
        ("work started", "start", "at most", 183, lambda M, p, steps: True, False,
         "Building Act Art 54, 6 months after the permit", "extended once by 3 months on application, so up to 274 "
         "days may be allowed; the extensions are not recorded"),
        ("built within the months allowed", past_allowed, "at most", 0, None, False,
         "Building Act Art 53, the months the permit allows", "days past them, 0 the last day; extended once by up "
         "to a year on application, not recorded")],
    # held against the due date the docket states, so days after it, 0 the day itself
    "scales": [
        ("defendant served", "serve", "at most", 90, lambda M, p, steps: filed(M, p) >= "2015-12-01", False,
         "FRCP 4(m), 90 days after the complaint", "cases filed from the amendment in effect 1 December 2015; only those "
         "whose service the docket dates, so none that failed for want of it"),
        ("answer by its due date, no more time asked", lambda M: answers(M, False), "at most", 0, None, False,
         "FRCP 12(a)(1)(A), the date on the docket", "days after the due date; one due date in the case, no motion to "
         "dismiss"),
        ("answer by its first due date, more time asked", lambda M: answers(M, True), "at most", 0, None, False,
         "FRCP 6(b), the date on the docket", "as above; the new date is not read")]}


def measured(values, kind, days):
    """The shares short of the period, within NEAR days after it and past that, and the commonest days."""
    n, short = len(values), sum(v < days for v in values)
    near = sum(days <= v < days + NEAR for v in values)
    heaps = Counter(round(v) for v in values).most_common(HEAPS)
    kept = {"at least": n - short, "at most": sum(v <= days for v in values), "exactly": near}[kind]
    return (f"kept {kept / n:.0%}; under {days} days {short / n:.0%}, {days} to {days + NEAR - 1} {near / n:.0%}, longer "
            f"{(n - short - near) / n:.0%}; median {st.median(values):.0f}, quartiles {q(values, 0.25):.0f} and "
            f"{q(values, 0.75):.0f}; commonest " + ", ".join(f"{d} ({k / n:.0%})" for d, k in heaps))


def run(dataset, say):
    M = business.load_model(dataset)
    steps, at = {}, {}                                   # project: its steps; (project, step): (days, agents)
    for r in M["trace"]:
        if r.project in M["selections"]:
            steps.setdefault(r.project, set()).add(r.step)
            if r.metric == METRIC.get(dataset, "days") and isinstance(r.value, (int, float)):
                v, who = at.get((r.project, r.step), (0, set()))
                at[(r.project, r.step)] = (v + r.value, who | set(r.agents or ()))
    for name, step, kind, days, governs, split, source, note in RULES[dataset]:
        rows = step(M) if callable(step) else \
            [(v, who) for (p, s), (v, who) in at.items() if s == step and governs(M, p, steps[p])]
        say(f"{dataset}, {name}: {kind} {days} days ({source}; {note})")
        if dataset in FLOORED:
            zero = sum(v == 0 for v, _ in rows)
            rows = [(v, who) for v, who in rows if v != 0]
            say(f"  {zero} at 0 days left out, dated before the step began and recorded as 0 by the importer, or done "
                f"the same day; {FLOORED[dataset]}")
        if not rows:
            say("  none recorded")
            continue
        say(f"  all {len(rows)}: {measured([v for v, _ in rows], kind, days)}")
        if split:
            by = {}
            for v, who in rows:
                if len(who) == 1:
                    by.setdefault(next(iter(who)), []).append(v)
            for a, vs in sorted(by.items(), key=lambda kv: -len(kv[1])):
                if len(vs) >= EACH:
                    say(f"    {a} ({len(vs)}): {measured(vs, kind, days)}")


def main(which):
    for dataset in RULES:
        if which in ("all", dataset):
            with across("rule-periods.txt", dataset, list(RULES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
