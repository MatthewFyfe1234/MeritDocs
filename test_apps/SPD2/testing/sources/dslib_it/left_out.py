"""The left-out DSLIB projects mapped onto the existing masters: whether operations recur across projects that were
   not used, activities as steps of the master, not forecasts.

   Declared 2026-12-02, before any activity was mapped, and not changed after:
     DSLIB IT: the 17 of DSLIB's 31 IT projects not among the 14 used (LEFT_OUT_IT). C2015-26, the SAP build (the
     Debt Collection System), is not expected to fit the master; it is mapped as the rest and reported on its own line.
     DSLIB construction: every residential building project outside the sixteen used, the contractor's apartment
     building (C2016-27 to 34) included, never having been mapped (NOTES.md); and the first five by code of each other
     construction subtype in the analysis sheet: commercial, civil, industrial, institutional (LEFT_OUT_CONSTRUCTION).
     Activities: the leaf rows of each project's baseline schedule (no other row's WBS code beneath theirs); milestones
     (no duration and no cost) are not work and are counted apart.
     Outcomes: an existing step of the dataset's master (dslib-it's 19, dslib-construction's 36), matched by name or by
     judgement; a new step, real work the master has no step for; not placed, a name that does not say what work it
     is. The masters are not changed.
   Recut 2026-12-02 on its findings: the apartment building, C2015-17 and C2015-26 added to the datasets (ADDED), so
   left out of the projects mapped from then; the run before is in data/<dataset>/before-recut/.

   The judgements are in data/<dataset>/left-out-mapping.csv (project, activity, outcome, step, reason), written by
   hand: an activity an exact name, or "re:" and a pattern covering several names as one judgement; project "*" for
   every project (see judge). This reads them and the schedules and writes the counts and shares of activities and
   planned cost, and every activity with its judgement (prospectingclaude/left-out-activities.csv).

   py -m testing.sources.dslib_it.left_out names <dataset>     the left-out projects' leaf activities, for mapping
   py -m testing.sources.dslib_it.left_out report <dataset>    the outcomes per project and summarised, from the CSV;
                                                          writes data/<dataset>/prospectingclaude/left-out-report.txt
   (for both DSLIB datasets; moved here from simulation/dslib_left_out.py, 2026-12-05)"""

import csv
import re
import sys
from collections import Counter, defaultdict

from business import DATA
from importers.import_dslib import hours
from importers.xlsx import workbook

LEFT_OUT_IT = ["C2011-05", "C2011-07", "C2011-09", "C2012-01", "C2012-09", "C2015-17", "C2015-26", "C2015-28",
               "C2016-08", "C2016-09", "C2016-43", "C2018-01", "C2018-07", "C2023-02", "C2023-03", "C2023-05",
               "C2024-03"]
SAP = "C2015-26"
RESIDENTIAL = ["C2011-02", "C2011-10", "C2012-17", "C2013-07", "C2013-08", "C2014-01", "C2014-05", "C2014-06",
               "C2014-07", "C2014-08", "C2015-04", "C2015-05", "C2015-06", "C2015-30", "C2015-31", "C2015-32",
               "C2015-35", *(f"C2016-{n}" for n in range(27, 35)), "C2016-36", "C2016-38", "C2016-39", "C2019-01",
               "C2019-02", "C2019-10", "C2019-12", "C2019-19", "C2023-01", "C2023-04", "C2023-07", "C2023-08",
               "C2023-14"]
OTHER_SUBTYPES = {"commercial": ["C2011-01", "C2011-12", "C2011-14", "C2012-06", "C2012-10"],
                  "civil": ["C2011-04", "C2011-08", "C2012-04", "C2012-05", "C2012-11"],
                  "industrial": ["C2011-13", "C2012-02", "C2012-07", "C2012-08", "C2012-16"],
                  "institutional": ["C2012-03", "C2013-03", "C2013-04", "C2013-06", "C2013-12"]}
LEFT_OUT_CONSTRUCTION = RESIDENTIAL + [p for ps in OTHER_SUBTYPES.values() for p in ps]
ADDED = {"C2015-17", SAP, *(f"C2016-{n}" for n in range(27, 35))}       # in the datasets since the recut
PROJECTS = {"dslib-it": [p for p in LEFT_OUT_IT if p not in ADDED],
            "dslib-construction": [p for p in LEFT_OUT_CONSTRUCTION if p not in ADDED]}


def subtype(code):
    return "residential" if code in RESIDENTIAL else next(s for s, ps in OTHER_SUBTYPES.items() if code in ps)


def leaves(dataset, code):
    """A project's leaf activities, [(name, planned cost, milestone)], the baseline schedule's rows with no row
       beneath them."""
    path = next((DATA / dataset / "source" / "Excel").glob(f"{code}*.xlsx"))
    sheets, rows = workbook(path)
    every = [r for r in rows(next(s for s in sheets if s.startswith("Baseline Schedule")))[2:]
             if r and r[0] is not None and str(r[0]).strip().isdigit()]
    cell = lambda r, k: r[k] if len(r) > k and r[k] not in (None, "", "None") else None

    def money(v):
        v = str(v or "").replace("$", "").replace("€", "").strip()
        v = v.replace(".", "").replace(",", ".") if "," in v else v
        try:
            return float(v)
        except ValueError:
            return 0.0

    def cost(r):                                         # the total, else the fixed and variable costs
        return money(cell(r, 13)) if cell(r, 13) is not None else money(cell(r, 10)) + money(cell(r, 12))

    def duration(r):                                     # "6d 4h", or "34 days" in the MS Project exports
        return hours(re.sub(r"\s*days?", "d", str(cell(r, 7) or "")))

    if any(cell(r, 2) for r in every[1:]):               # by WBS code: a leaf has no row beneath it
        schedule = [r for r in every if cell(r, 2)]
        codes = [str(r[2]) for r in schedule]
        picked = [r for r in schedule if str(r[2]).count(".") > 0
                  and not any(o.startswith(str(r[2]) + ".") for o in codes)]
    elif any(str(r[1]).startswith(" ") for r in every):  # by indentation: a leaf is not followed by a deeper row
        depth = lambda r: len(str(r[1])) - len(str(r[1]).lstrip(" "))
        picked = [r for k, r in enumerate(every[1:], 1)
                  if depth(r) > 0 and not (k + 1 < len(every) and depth(every[k + 1]) > depth(r))]
    else:                                                # a group row has no duration of its own
        picked = [r for r in every[1:] if cell(r, 7) is not None]
    return [(" ".join(str(r[1]).split()), cost(r), duration(r) == 0 and cost(r) == 0) for r in picked]


def names(dataset):
    """Writes data/<dataset>/prospectingclaude/left-out-names.txt: each project's leaf activities and planned cost."""
    with open(DATA / dataset / "prospectingclaude" / "left-out-names.txt", "w", encoding="utf-8") as f:
        for code in PROJECTS[dataset]:
            acts = leaves(dataset, code)
            f.write(f"## {code} ({len(acts)} leaves, {sum(m for _, _, m in acts)} milestones)\n")
            for n, c, m in acts:
                f.write(f"{n}\t{c:.0f}" + ("\tmilestone" if m else "") + "\n")


def judgements(dataset):
    """The CSV's rows, [(project, activity, outcome, step, reason)]: an activity an exact name, or "re:" and a pattern
       the whole name matches, one judgement for every name it covers; project "*" for every project."""
    with open(DATA / dataset / "left-out-mapping.csv", encoding="utf-8", newline="") as f:
        return [(r["project"], r["activity"], r["outcome"], r["step"], r["reason"]) for r in csv.DictReader(f)]


def judge(rows, code, name):
    """The row that judges an activity: an exact name before a pattern, the project's own before every project's,
       else None."""
    low = name.lower()
    for exact in (True, False):
        for scope in (code, "*"):
            for r in rows:
                if r[0] != scope:
                    continue
                if exact and not r[1].startswith("re:") and r[1].lower() == low:
                    return r
                if not exact and r[1].startswith("re:") and re.fullmatch(r[1][3:], name, re.I):
                    return r
    return None


def report(dataset):
    """Per project: activities in each outcome, counts and shares of activities and of planned cost; summarised by
       project (IT) or subtype (construction), the SAP project apart."""
    judged = judgements(dataset)
    outcomes = ("existing", "new", "not placed")
    rows, missing, every = {}, [], []
    for code in PROJECTS[dataset]:
        n, cost = Counter(), Counter()
        for name, c, milestone in leaves(dataset, code):
            if milestone:
                continue
            r = judge(judged, code, name)
            if r is None:
                missing.append((code, name))
                continue
            assert r[2] in outcomes, r
            every.append((code, name, f"{c:.0f}", r[2], r[3], r[4]))
            n[r[2]] += 1
            cost[r[2]] += c
        rows[code] = (n, cost)
    if missing:
        path = DATA / dataset / "prospectingclaude" / "left-out-unjudged.txt"
        path.write_text("".join(f"{c}\t{n}\n" for c, n in sorted(set(missing))), encoding="utf-8")
        print(f"{len(missing)} activities not judged ({len(set(n.lower() for _, n in missing))} names), in {path.name}")
        return
    # every activity with its judgement, the patterns expanded
    with open(DATA / dataset / "prospectingclaude" / "left-out-activities.csv", "w", encoding="utf-8",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["project", "activity", "planned cost", "outcome", "step", "reason"])
        w.writerows(every)
    share = lambda c, o: f"{c[o] / sum(c.values()):.0%}" if sum(c.values()) else "-"
    line = lambda label, n, cost: (f"| {label} | {sum(n.values())} | "
                                   + " | ".join(f"{n[o]} ({share(n, o)}, cost {share(cost, o)})" for o in outcomes)
                                   + " |")
    print("| Project | Activities | Existing step | New step | Not placed |")
    print("|---|---|---|---|---|")
    for code, (n, cost) in rows.items():
        print(line(code + (" (SAP)" if code == SAP else ""), n, cost))
    groups = defaultdict(lambda: (Counter(), Counter()))
    for code, (n, cost) in rows.items():
        g = "SAP" if code == SAP else ("the others" if dataset == "dslib-it" else subtype(code))
        groups[g][0].update(n)
        groups[g][1].update(cost)
    print()
    print("| Group | Activities | Existing step | New step | Not placed |")
    print("|---|---|---|---|---|")
    for g, (n, cost) in groups.items():
        print(line(g, n, cost))
    # pooled shares lean on the largest projects, so each group's median project too
    import statistics as st
    print()
    for g in groups:
        members = [c for c in rows if ("SAP" if c == SAP else ("the others" if dataset == "dslib-it" else subtype(c))) == g]
        acts = [rows[c][0]["existing"] / sum(rows[c][0].values()) for c in members if sum(rows[c][0].values())]
        costs = [rows[c][1]["existing"] / sum(rows[c][1].values()) for c in members if sum(rows[c][1].values())]
        print(f"{g}: median project on an existing step, {st.median(acts):.0%} of activities ({len(acts)} projects), "
              + (f"{st.median(costs):.0%} of planned cost ({len(costs)} with costs)" if costs else "no costs"))


if __name__ == "__main__":
    if sys.argv[1] == "report":                          # written to left-out-report.txt as well (2026-12-17;
        import contextlib                                # before, printed only, the file saved by hand)
        from simulation import results
        from simulation.prospecting import Tee
        with open(results(sys.argv[2]) / "left-out-report.txt", "w", encoding="utf-8") as out, \
                contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
            report(sys.argv[2])
    else:
        names(sys.argv[2])
