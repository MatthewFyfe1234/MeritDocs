"""Deviations the records declare (2026-12-30, data/wahis/testing-ideas.md, A skip against a failure and The quantity
against its minimum). Derivation passes the product past a step an outbreak skips; WAHIS also says, on some
outbreaks, that a measure was not implemented (measuresNotImplemented in the outbreak's file, unread by the importer):
a skip the record calls a deviation, not the need's. And stamping out has a minimum, the whole flock: the birds lost
(deaths, killed and slaughtered) short of those at risk is a material quantity below it.

Each outbreak's days against the model's forecast of them (simulation.agent_view readings at the step resolving it,
where the outbreak's days are recorded, leave-one-out at r 0.5 and 0.8): the median ratio of actual to forecast and
the share over r 0.8 (nominal 0.20).

   declared   for each measure's step with DECLARED or more outbreaks declaring it not implemented: those declaring
              it against those silent on it (neither applying nor declaring it), and the difference in the share
              over r 0.8 within each protocol (the outbreak's protocol descriptor), weighted by the declaring ones
   short      outbreaks applying stamping out with the flock's numbers: the birds lost under SHORT of those at risk
              against the rest; few, read as tells

   countries  whether the declaring outbreaks are a few countries' reporting: by country and report, and declared
              against silent within countries, with the country declaring most left out

   first      whether the declaration was known at the outbreak's first report (see first)

   py -m testing.sources.wahis.deviations wahis declared|short|countries|first
                                    writes data/wahis/prospectingclaude/deviations-<test>.txt"""

import json
import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers.import_wahis import MEASURES, SOURCE, STEP_OF
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "wahis"
STEP = "resolve"
DECLARED = 20                                            # outbreaks declaring a step's measure not implemented
SHORT = 0.9                                              # the birds lost as a share of those at risk


def detail(ids):
    """{outbreak: its file}, for the outbreaks the model holds."""
    print("reading the outbreaks' files", file=sys.stderr, flush=True)
    out = {}
    for i in ids:
        path = SOURCE / "outbreaks" / f"{i}.json"
        if path.is_file():
            out[i] = json.loads(path.read_text(encoding="utf-8"))
    return out


def names(measures, status=None):
    """The steps of measures, each named as the importer maps it (STEP_OF); with status, only those with it."""
    return {STEP_OF[n] for m in measures or []
            if (status is None or (m.get("status") or {}).get("keyValue") == status)
            and (n := " ".join(((m.get("measure") or m).get("name") or "").split())) in STEP_OF}


def scored(M, ids):
    """{outbreak: (days, forecast at r 0.5, at r 0.8)} for those with a forecast."""
    days = {r.project: r.value for r in M["trace"] if r.step == STEP and r.metric == "days"
            and isinstance(r.value, (int, float))}
    f = readings(M, "days", [(i, STEP) for i in ids if i in days], (0.5, 0.8), f"{DATASET} {STEP} days")
    return {i: (days[i], *f[(i, STEP)]) for i in ids if (i, STEP) in f and f[(i, STEP)][0] > 0}


def summary(rows):
    ratio = math.exp(st.median(math.log(max(y, 0.5) / m) for y, m, _ in rows))
    over = sum(beyond(y, h) for y, _, h in rows) / len(rows)
    return f"median actual / forecast {ratio:.2f}, over at r 0.8 {over:.2f}"


def declared(M, files, s, say):
    protocol = {i: next(x.values for x in S.instances.values() if x.node == "outbreak").get("protocol")
                for i, S in M["selections"].items()}
    applied = {i: names(d.get("controlMeasures"), "applied") for i, d in files.items()}
    skipped = {i: names(d.get("measuresNotImplemented")) for i, d in files.items()}
    say(f"wahis: {sum(bool(v) for v in skipped.values())} outbreaks declare a measure not implemented")
    for step in MEASURES:
        mine = [i for i in s if step in skipped.get(i, ()) and step not in applied.get(i, ())]
        quiet = [i for i in s if step not in skipped.get(i, ()) and step not in applied.get(i, ())]
        if len(mine) < DECLARED:
            say(f"  {step}: {len(mine)} declaring it not implemented, too few")
            continue
        cells = defaultdict(lambda: ([], []))
        for group, ids in ((0, quiet), (1, mine)):
            for i in ids:
                cells[protocol.get(i)][group].append(beyond(s[i][0], s[i][2]))
        used = [(a, b) for a, b in cells.values() if len(a) >= 10 and b]
        w = sum(len(b) for _, b in used)
        diff = sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w if w else None
        say(f"  {step}: declared ({len(mine)}) {summary([s[i] for i in mine])} | silent ({len(quiet)}) "
            f"{summary([s[i] for i in quiet])}; within protocols ({w} declaring), over at r 0.8, declared less "
            f"silent {'-' if diff is None else f'{diff:+.3f}'}")


def short(M, files, s, say):
    groups = {"short": [], "the whole flock": []}
    for i, d in files.items():
        if i not in s or not any("tamping" in ((m.get("measure") or {}).get("name") or "")
                                 for m in d.get("controlMeasures") or []
                                 if (m.get("status") or {}).get("keyValue") == "applied"):
            continue
        at, lost = 0, 0
        for q in d.get("speciesQuantities") or []:
            t = q.get("totalQuantities") or {}
            if t.get("susceptible"):
                at += t["susceptible"]
                lost += sum(t.get(k) or 0 for k in ("deaths", "killed", "slaughtered"))
        if at:
            groups["short" if lost < SHORT * at else "the whole flock"].append(i)
    say(f"wahis: outbreaks applying stamping out with the flock's numbers, the birds lost under {SHORT:.0%} of those "
        "at risk against the rest")
    for g, ids in groups.items():
        say(f"  {g} ({len(ids)}): " + (summary([s[i] for i in ids]) if len(ids) >= 10 else "too few to read"))


def countries(M, files, s, say):
    """Whether the declared deviations are a few countries' reporting (2026-12-30, after declared): for each measure
       of BIG, the declaring outbreaks by country and by the report that created them, then declared against silent
       within each country (a country with 10 or more silent and one or more declaring), weighted by the declaring,
       and the same with the country declaring most left out."""
    from collections import Counter
    country = {i: next(x.values for x in S.instances.values() if x.node == "outbreak").get("country")
               for i, S in M["selections"].items()}
    applied = {i: names(d.get("controlMeasures"), "applied") for i, d in files.items()}
    skipped = {i: names(d.get("measuresNotImplemented")) for i, d in files.items()}

    def within(mine, quiet):
        cells = defaultdict(lambda: ([], []))
        for group, ids in ((0, quiet), (1, mine)):
            for i in ids:
                cells[country.get(i)][group].append(beyond(s[i][0], s[i][2]))
        used = [(a, b) for a, b in cells.values() if len(a) >= 10 and b]
        w = sum(len(b) for _, b in used)
        return (sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w if w else None), w, len(used)

    shown_ = lambda d: "-" if d is None else f"{d:+.3f}"
    say("wahis: the outbreaks declaring a measure not implemented, by country and report; declared less silent, over "
        "at r 0.8, within countries")
    for step in BIG:
        mine = [i for i in s if step in skipped.get(i, ()) and step not in applied.get(i, ())]
        quiet = [i for i in s if step not in skipped.get(i, ()) and step not in applied.get(i, ())]
        if not mine:
            say(f"  {step}: none declaring")
            continue
        by = Counter(country.get(i) for i in mine)
        reports = len({(files[i].get("outbreak") or {}).get("createdByReportId") for i in mine})
        top = by.most_common(1)[0][0]
        d, w, n = within(mine, quiet)
        d2, w2, n2 = within([i for i in mine if country.get(i) != top], [i for i in quiet if country.get(i) != top])
        say(f"  {step}: {len(mine)} declaring from {len(by)} countries and {reports} reports ("
            + ", ".join(f"{c} {k}" for c, k in by.most_common(5)) + ")")
        say(f"    within countries ({n} with both, {w} declaring): {shown_(d)}; {top} left out ({n2}, {w2}): "
            f"{shown_(d2)}")


def first(M, files, s, say):
    """Whether the declaration was known at the first report (2026-12-30, after countries), so it could serve as a
       context at the decision point. The source keeps each outbreak's last state alone (the event's latest report,
       the outbreak's createdByReportId and lastUpdateReportId), so a declaration is known at the first report only
       on an outbreak never updated, the two ids one. For each measure of BIG: of the declaring outbreaks, how many
       were never updated; and declared against silent among the outbreaks never updated, over at r 0.8, within
       countries as countries reads it."""
    country = {i: next(x.values for x in S.instances.values() if x.node == "outbreak").get("country")
               for i, S in M["selections"].items()}
    applied = {i: names(d.get("controlMeasures"), "applied") for i, d in files.items()}
    skipped = {i: names(d.get("measuresNotImplemented")) for i, d in files.items()}
    once = {i for i, d in files.items()
            if (d.get("outbreak") or {}).get("createdByReportId") == (d.get("outbreak") or {}).get("lastUpdateReportId")}
    say(f"wahis: {len(once & set(s))} of {len(s)} outbreaks with a forecast never updated after their first report, "
        "their declarations known then; declared against silent among those")
    for step in BIG:
        mine = [i for i in s if step in skipped.get(i, ()) and step not in applied.get(i, ())]
        quiet = [i for i in s if step not in skipped.get(i, ()) and step not in applied.get(i, ()) and i in once]
        early = [i for i in mine if i in once]
        say(f"  {step}: {len(early)} of {len(mine)} declaring never updated")
        if len(early) < 10:
            continue
        cells = defaultdict(lambda: ([], []))
        for group, ids in ((0, quiet), (1, early)):
            for i in ids:
                cells[country.get(i)][group].append(beyond(s[i][0], s[i][2]))
        used = [(a, b) for a, b in cells.values() if len(a) >= 10 and b]
        w = sum(len(b) for _, b in used)
        diff = sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w if w else None
        say(f"    declared at the first report {summary([s[i] for i in early])} | silent {summary([s[i] for i in quiet])}"
            f"; within countries ({len(used)}, {w} declaring) {'-' if diff is None else f'{diff:+.3f}'}")


BIG = ("dispose", "zone", "quarantine", "movement")       # the measures whose declaration marked a long outbreak
TESTS = {"declared": declared, "short": short, "countries": countries, "first": first}


def main(test):
    M = business.load_model(DATASET)
    files = detail(sorted(M["selections"]))
    s = scored(M, sorted(files))
    lines = []
    say = lambda x="": (print(x, flush=True), lines.append(x))
    TESTS[test](M, files, s, say)
    (results(DATASET) / f"deviations-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
