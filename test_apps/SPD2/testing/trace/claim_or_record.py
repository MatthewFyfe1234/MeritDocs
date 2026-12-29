"""Whether the record is a better guide than the claim (2026-12-19), for TBP's demonstrable value: where a source holds
what an agent said beforehand, whether that or the trace better forecasts what it then did.

   washington   the prime contractor's expected start, stated on its intent, against the days from the award to the
                first work. Only intents filed before any work began, 36% being filed after; the project is then known
                not to have begun by the filing, so every way is held to a day after it or later
   taipei       the months allowed for the construction against the days it took: a limit set with the permit, not the
                contractor's own claim, so a weaker case

The dates cut in half (simulation.agent_view View), the second half forecast from what the first had shown by the cut:

   claim             as stated
   claim, corrected  times the first half's median of actual to claimed, everyone's
   claim, its own    times the agent's own such ratio, mixed with everyone's at h / (h + k), h its past projects
   records           the model's forecast from everyone's records
   record, its own   the model's forecast in the agent's context
   both              the geometric mean of the claim corrected by its own and the record, its own
   claim read        the model's forecast from everyone's records, the claim one of the descriptors it reads, on the
                     projects whose claim was filed beforehand; the dataset's own forecast does not read it
   claim read alone  the same, the claim the only descriptor, to tell what the others add

"looser" forecasts on fewer categorical descriptors where few past projects match (simulation.looser), so the record is
not judged on a handful of them.

Each way's typical ratio error (simulation.scoring ratio) and its rank correlation with the actual, and each less the
claim corrected, 95% intervals over the agents resampled; then the same on agents with LEAST or more past projects; then
by how far ahead of its filing the claimed start was (AHEAD days), as known when it was filed: one made the day before
says little of foresight.

   py -m testing.trace.claim_or_record <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/claim-or-record.txt"""

import math
import statistics as st
import sys

from business.analysis.forecasting import distribution, percentile
from business.implementation.contexts import CONTEXT_K, agent_samples
from business.structure.specification import Instance, Selection
from simulation import across, evenly
from simulation.agent_view import View, units
from simulation.looser import Looser
from simulation.outcomes import root
from simulation.progress import Progress
from simulation.scoring import interval, ratio, shown, spearman

CAP, LEAST = 2000, 5
AHEAD = (("at or before its filing", None, 0), ("1 to 14 days ahead", 1, 14), ("15 to 60 days ahead", 15, 60),
         ("over 60 days ahead", 61, None))
WAYS = ("claim", "claim, corrected", "claim, its own", "records", "records, looser", "record, its own",
        "record, its own, looser", "both", "both, looser", "claim read", "claim read, looser", "claim read alone")


def stated(M):
    """Washington: {project: (days from the award to the start the prime expected, to its filing)}, filed first."""
    from importers.import_washington import days, read
    found = {}
    for p, o in read()["projects"].items():
        i = o["intents"].get(o["prime intent"])
        began = min((a["start"] for a in o["affidavits"] if a["start"] and a["end"]), default=None)
        if f"p{p}" in M["selections"] and i and i["received"] and i["expected"] and began \
                and o["award"] <= i["received"] < began:
            found[f"p{p}"] = (days(o["award"], i["expected"]), days(o["award"], i["received"]))
    return found


def allowed(M):
    """Taipei: {project: (the days allowed, 0)}."""
    return {p: (30.4 * m, 0) for p in M["selections"] if (m := root(M, p).get("months allowed"))}


CLAIMS = {"washington": ("start", stated, "the start its prime contractor expected"),
          "taipei": ("build", allowed, "the months its permit allowed")}
READ = {"washington": "planned start days", "taipei": "months allowed"}      # the root's descriptor holding the claim


def claimed_only(M, name, claims):
    """The selections, the claim's descriptor left unbound where it was not filed beforehand."""
    out = {}
    for p, sel in M["selections"].items():
        if p not in claims and name in (x := sel.instances[sel.roots[0]]).values:
            bare = Instance(x.id, x.node, x.parent, {k: v for k, v in x.values.items() if k != name})
            sel = Selection(sel.roots, {**sel.instances, x.id: bare})
        out[p] = sel
    return out


def run(dataset, say):
    step, of, what = CLAIMS[dataset]
    view = View(dataset, "days")
    M, claims = view.M, of(view.M)
    held = lambda p: max(claims[p][0], claims[p][1] + 1)     # a claim already past when filed: the day after
    ended = {(r.project, r.step) for r in view.past}
    own, every = {}, []
    for p, s, who, _, v in units(M, "days", steps={step}):
        if (p, s) in ended and p in claims and v > claims[p][1]:
            own.setdefault(who, []).append(math.log(v / held(p)))
            every.append(own[who][-1])
    lean = st.median(every)
    tested = evenly([w for w in view.work if w[1] == (step,) and w[0] in claims and w[3] > claims[w[0]][1]], CAP)

    def after(f, floor):
        """The forecast's median among its samples after the filing."""
        left = [x for x in f if x > floor]
        return max(percentile(left, 0.5) if len(left) >= 20 else floor + 1, 1)

    S, at = claimed_only(M, READ[dataset], claims), (M["T"].root, READ[dataset])
    uses = {"claim read": set(M["uses"]["days"]) | {at}, "claim read alone": {at}}
    memo = {way: {} for way in (*uses, "looser")}
    few = Looser(M, S, step, "days", view.past, M["uses"]["days"])
    few_read = Looser(M, S, step, "days", view.past, uses["claim read"])
    rows, matched, bar = [], [], Progress(f"{dataset} {step}", len(tested))
    for p, steps, who, v in tested:
        bar.step()
        wide, narrow = view.forecast(p, steps), view.forecast(p, steps, who)
        read = {way: distribution(step, "days", p, view.past, S, M["mu"], M["T"], uses=u, memo=memo[way])
                for way, u in uses.items()}
        (u, n, dropped), (v_read, _, _) = few.uses(p), few_read.uses(p)
        ask = lambda u: distribution(step, "days", p, view.past, S, M["mu"], M["T"], uses=u, memo=memo["looser"])
        read["claim read, looser"], loose = ask(v_read), ask(u)
        if wide is None or narrow is None or loose is None or None in read.values():
            continue
        loose_own = agent_samples(step, "days", who, loose, p, view.past, S, M["mu"], M["T"], None, memo["looser"],
                                  uses=u)
        matched.append((n, dropped))
        c, floor, mine = held(p), claims[p][1], own.get(who, [])
        w = len(mine) / (len(mine) + CONTEXT_K)
        lead = w * (st.median(mine) if mine else 0.0) + (1 - w) * lean
        f = {"claim": c, "claim, corrected": max(c * math.exp(lean), floor + 1),
             "claim, its own": max(c * math.exp(lead), floor + 1),
             "records": after(wide, floor), "record, its own": after(narrow, floor),
             "records, looser": after(loose, floor), "record, its own, looser": after(loose_own, floor),
             **{way: after(g, floor) for way, g in read.items()}}
        f["both"] = math.sqrt(f["claim, its own"] * f["record, its own"])
        f["both, looser"] = math.sqrt(f["claim, its own"] * f["record, its own, looser"])
        rows.append((who, len(mine), v, f, claims[p][0] - floor))
    say(f"{dataset}: {what}, against its records; {len(every)} claims with their outcome by the cut, {len(rows)} "
        f"forecast after it; the actual a median {math.exp(lean):.2f} times the claim in the first half; "
        f"{sum(r[4] <= 0 for r in rows) / len(rows):.0%} of the claims no later than their own filing")
    say(f"  looser: descriptors dropped on {sum(d > 0 for _, d in matched) / len(matched):.0%} of the projects, leaving "
        f"a median of {st.median(n for n, _ in matched):.0f} past projects matching")
    groups = [("all", rows), (f"agents with {LEAST}+ past projects", [r for r in rows if r[1] >= LEAST])]
    if any(floor for _, floor in claims.values()):       # filed after the award, so some way ahead of the claim or not
        groups += [(f"claims {name}", [r for r in rows if (low is None or r[4] >= low) and (top is None or r[4] <= top)])
                   for name, low, top in AHEAD]
    for label, rs in groups:
        by = {}
        for r in rs:
            by.setdefault(r[0], []).append(r)
        cases = list(by.values())
        if len(rs) < 30 or len(cases) < 10:
            say(f"  {label}: {len(rs)} projects, {len(cases)} agents, too few")
            continue
        say(f"  {label}: {len(rs)} projects, {len(cases)} agents")
        err = lambda way, rs: ratio([(r[2], r[3][way]) for r in rs])
        rank = lambda way, rs: spearman([r[2] for r in rs], [r[3][way] for r in rs])
        for way in WAYS:
            cell = f"    {way}: {err(way, rs):.0%} off, rank correlation {shown(rank(way, rs))}"
            if way != "claim, corrected":
                flat = lambda cs: [r for c in cs for r in c]
                a = interval(cases, lambda cs: err(way, flat(cs)) - err("claim, corrected", flat(cs)), draws=500)
                b = interval(cases, lambda cs: rank(way, flat(cs)) - rank("claim, corrected", flat(cs)), draws=500)
                cell += (f"; less the claim corrected {100 * (err(way, rs) - err('claim, corrected', rs)):+.1f} points "
                         f"({100 * a[0]:+.1f} to {100 * a[1]:+.1f}), "
                         f"{rank(way, rs) - rank('claim, corrected', rs):+.2f} ({b[0]:+.2f} to {b[1]:+.2f})")
            say(cell)


def main(which):
    if which not in ("all", *CLAIMS):
        sys.exit(f"claim_or_record: {which} is not one of {', '.join(CLAIMS)}")
    for dataset in CLAIMS:
        if which in ("all", dataset):
            with across("claim-or-record.txt", dataset, list(CLAIMS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
