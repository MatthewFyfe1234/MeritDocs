"""Whether step records catch a real shock sooner than project totals (2026-12-20), beside testing.forecasting.decline's planted
ones: Washington's public works when the state stopped most construction (the Stay Home order of 23 March 2020, public
works let back from late April). The one source with enough dated work either side: the permits and the courts have by
then only the slow end of cases filed years before.

Each step's days against the model's forecast (simulation.outcomes residuals, centred by step), and each project's from
its award to its last step's end against the same of its steps' forecast along the process, grouped by the month begun,
so a month's short and long are followed alike. A month is out of line where its mean is LIMIT standard errors above
that of the BEFORE months before the shock; a month is known once KNOWN of it has ended, so the watch's date is that of
the first month out of line. The same is read with the shock supposed a year or more later (PLACEBOS), when nothing
stopped, to say how often such a watch cries out.

By the steps done out of doors or indoors no split is recorded, so the steps are listed as they are: those out of line,
with how far.

The same read on the other SOURCES with dated work either side (2026-12-22), the shock the pandemic's first closures.

Both ways, with an equal follow-up (2026-12-22, after the courts' work begun from June 2020 read far shorter, which a
watch for work running long cannot flag, and which a record ending soon after would give by itself, as only the
quick of what was begun late has ended): a month is out of line where its mean is LIMIT standard errors from normal
either way, and every month, before and after, keeps only the records ending within the same days of its first day,
as many as the record allows after the last month looked at. So a short month is one whose work went quicker, not one
whose slow work has not yet ended.

The alarm's level from ordinary months (2026-12-22, after every later March alarmed in Washington and the trees, months
varying more than chance alone gives): for each shock, every earlier month away from the pandemic's first year is
looked at as if it were the shock, on the same follow-up, and the largest of its AFTER months' distances kept; the
alarm is where a month passes the (1 - RATE) share of those, so a watch begun on an ordinary month cries out in RATE of
them. Too few such months (under FEWEST) and the fixed LIMIT stands, said so.

   py -m testing.forecasting.shock <dataset>|all     writes the dataset's section of data/prospectingclaude/shock.txt"""

import math
import statistics as st
import sys
from datetime import date

import preparation
from business.analysis.accumulation import along
from business.implementation.ordering import ordering
from business.structure.derivation import derive
from simulation import across
from simulation.agent_view import expected, units
from simulation.dated import centred
from simulation.outcomes import MEASURED, PAPERWORK, load

SHOCK, PLACEBOS = "2020-03", ("2021-03", "2022-03", "2023-03", "2024-03")
# those with dated work either side of March 2020, each on its usual metric (2026-12-22; before, Washington alone); a
# source with too few months before reads none out of line
SOURCES = ("washington", "sf-buildings", "scales", "nyc-trees", "msha", "cincinnati-fleet", "llm-training")
# a source's own shock, set before its run (2026-12-23): LLM production's the release of Llama 3 (18 April 2024), the
# placebo half a year on, no pandemic year to keep the ordinary months from
OWN = {"llm-training": ("2024-04", ("2024-10",), "the release of Llama 3", None)}
BEFORE, AFTER, LIMIT, KNOWN, LEAST = 6, 6, 3.0, 0.8, 10
RATE, FEWEST, PANDEMIC = 0.05, 10, ("2020-03", "2021-02")   # the months no ordinary month's watch may reach into


def month(m, k):
    """The month k after m, both YYYY-MM."""
    n = int(m[:4]) * 12 + int(m[5:7]) - 1 + k
    return f"{n // 12:04d}-{n % 12 + 1:02d}"


def dated(m, end, e):
    """A row (month begun, date ended, value, days from the month's first day to its end)."""
    return m, end, e, (date.fromisoformat(end[:10]) - date.fromisoformat(m + "-01")).days


def follow(rows, shock):
    """The days of follow-up the record allows after the shock's last month looked at."""
    last = date.fromisoformat(max(end for _, end, _, _ in rows)[:10])
    return (last - date.fromisoformat(month(shock, AFTER) + "-01")).days


def look(rows, shock, days=None):
    """(how far each month from the shock on is from those before, in standard errors and in log, the month's date
       known), for rows [dated], each kept only where it ended within the follow-up every month looked at allows
       (days, else the shock's own); None with too few before or no follow-up."""
    days = follow(rows, shock) if days is None else days
    if days <= 0:
        return None
    by = {}
    for m, end, e, d in rows:
        if d <= days:
            by.setdefault(m, []).append((end, e))
    normal = [e for k in range(-BEFORE, 0) for _, e in by.get(month(shock, k), ())]
    if len(normal) < 3 * LEAST:
        return None
    mean, sd, out = st.fmean(normal), st.pstdev(normal) or 1.0, []
    for k in range(AFTER):
        v = by.get(month(shock, k), ())
        if len(v) >= LEAST:
            up = st.fmean(e for _, e in v) - mean
            known = sorted(end for end, _ in v)[math.ceil(KNOWN * len(v)) - 1]
            out.append((month(shock, k), up / (sd * math.sqrt(1 / len(v) + 1 / len(normal))), up, known[:10], len(v)))
    return out


def level(rows, shock, pandemic=PANDEMIC):
    """(the alarm's level for a watch begun at the shock, how many ordinary months set it, or 0 where too few did and
       LIMIT stands): each earlier month whose watch, with its months before, reaches neither the pandemic's first
       year (where there is one) nor the shock's own months, looked at on the shock's follow-up, its largest distance
       either way."""
    days = follow(rows, shock)
    if days <= 0:
        return LIMIT, 0
    months = sorted({m for m, *_ in rows})
    tops = []
    for c in months:
        if month(c, AFTER) > shock or pandemic and month(c, AFTER) > pandemic[0] and month(c, -BEFORE) <= pandemic[1]:
            continue
        found = look(rows, c, days)
        if found:
            tops.append(max(abs(z) for _, z, *_ in found))
    if len(tops) < FEWEST:
        return LIMIT, 0
    return sorted(tops)[math.ceil((1 - RATE) * len(tops)) - 1], len(tops)


def run(dataset, say):
    M, metric = load(dataset), MEASURED[dataset]["metric"]
    ends = preparation.step_times(M)
    work = [u for u in units(M, metric, field=None)]
    fore = expected(M, metric, [(p, s) for p, s, *_ in work], f"{dataset} {metric}")
    kept = [(p, s, None, "", math.log(v / fore[p, s])) for p, s, _, _, v in work
            if fore.get((p, s), 0) > 0 and (p, s) in ends]
    at, every = {}, []
    for p, s, _, _, e in centred(kept):
        if s not in PAPERWORK.get(dataset, ()):
            row = dated(str(ends[p, s][0])[:7], str(ends[p, s][1]), e)
            at.setdefault(s, []).append(row)
            every.append(row)
    # a metric with no operator is a plain total, the project's its steps' sum (2026-12-22, Cincinnati's downtime)
    ops, own, whole = M["operators"].get(metric), {}, []
    for p, s, _, _, v in work:
        own.setdefault(p, {})[s] = v
    for p, v in own.items():
        if ops is None:
            steps = [s for s in v if (p, s) in fore]
            lengths = [sum(v[s] for s in steps), sum(fore[p, s] for s in steps)]
        else:
            process = along(derive(M["selections"][p], M["mu"], M["G"]), M["G"], ops)
            steps = [s for s in ordering(process) if s in v and (p, s) in fore]
            lengths = []
            for value in (v, {s: fore[p, s] for s in steps}):
                X = {}
                for s in steps:
                    X[s] = value[s] + max((X[u] for u, w in process.precedence if w == s and u in X), default=0)
                lengths.append(max(X.values(), default=0))
        if min(lengths) > 0:
            whole.append((p, "whole", None, "", math.log(lengths[0] / lengths[1])))
    whole = [dated(min(str(ends[p, s][0]) for s in own[p] if (p, s) in ends)[:7],
                   max(str(ends[p, s][1]) for s in own[p] if (p, s) in ends), e) for p, _, _, _, e in centred(whole)]
    say(f"{dataset}: {len(every)} records at {len(at)} steps, {len(whole)} projects, by the month begun, each "
        f"against the {BEFORE} months before")
    real, placebos, named, pandemic = OWN.get(dataset, (SHOCK, PLACEBOS, None, PANDEMIC))
    for shock in (real, *placebos):
        say(f"  {shock}" + ((f", {named}" if named else ", the Stay Home order" if dataset == "washington" else
                             ", the pandemic's first closures") if shock == real else ", when nothing stopped"))
        for name, rows in (("every step's work together", every), ("the projects", whole)):
            found = look(rows, shock) or [] if rows else []
            bar, ordinary = level(rows, shock, pandemic) if rows else (LIMIT, 0)
            first = next((x for x in found if abs(x[1]) > LIMIT), None)
            past = next((x for x in found if abs(x[1]) > bar), None)
            say(f"    {name}: " + ", ".join(f"{m} {up:+.2f} ({z:+.1f} se, {n})" for m, z, up, _, n in found)
                + (f"; out of line from {first[0]}, known by {first[3]}" if first else "; none out of line")
                + (f"; at the level of {ordinary} ordinary months, {bar:.1f} se: "
                   + (f"out of line from {past[0]}" if past else "none") if ordinary else
                   "; too few ordinary months to set a level"))
        read = {s: x for s, rows in at.items() if (x := look(rows, shock))}
        out = {s: f for s, x in read.items() if (f := next((y for y in x if abs(y[1]) > LIMIT), None))}
        levels = {s: level(at[s], shock, pandemic) for s in read}
        beyond = [s for s, x in read.items() if levels[s][1] and any(abs(y[1]) > levels[s][0] for y in x)]
        say(f"    single steps at the level of ordinary months: {len(beyond)} of "
            f"{sum(1 for s in read if levels[s][1])} set out of line" + (f": {', '.join(beyond[:10])}" if beyond else ""))
        say(f"    single steps: {len(out)} of {len(read)} out of line" + (": " + ", ".join(
            f"{s} from {m} ({up:+.2f}), known by {known}" for s, (m, _, up, known, _) in
            sorted(out.items(), key=lambda x: x[1][3])[:10]) if out else ""))


def main(which):
    if which not in ("all", *SOURCES):
        sys.exit(f"shock: {which} is not one of {', '.join(SOURCES)}")
    for dataset in SOURCES:
        if which in ("all", dataset):
            with across("shock.txt", dataset, list(SOURCES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
