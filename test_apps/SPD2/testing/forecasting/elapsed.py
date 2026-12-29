"""Work and elapsed time apart, and tardiness, on the sources that record a step's wait, work and turnaround apart
(Moodle, the loans, HOT): the wait from the step ready to its work begun, the work in progress, the turnaround from
ready to done.

   parts       how a step's turnaround divides into wait, work and the rest (sessions apart, the loans and HOT)
   forecasts   each metric through the model, leave-one-out on up to 500 steps; the turnaround forecast directly and
               as the wait and work forecast apart and summed (independently); and which part's error the
               turnaround's follows (rank correlation of the log errors)
   tardiness   whether an agent's wait persists: each record's log wait (hours plus one) against its step and month's
               median, the agent's median in each half of the dates, rank-correlated across agents with 10 or more
               in each half, beside the same for work; and the agent as context (the fallback where fewer than 20
               past projects share the agent), its gain for the wait against for the work
   assigned    Moodle only: the waits whose agent was assigned the issue before the wait began (the change log's
               assignee), the one case where a wait is the agent's own, the persistence on those alone

   py -m testing.forecasting.elapsed moodle|bpic2012|hot      writes data/<dataset>/prospectingclaude/elapsed.txt
   py -m testing.forecasting.elapsed moodle assigned          the assigned waits alone, elapsed-assigned.txt"""

import math
import random
import statistics as st
import sys
from collections import defaultdict

import business
from business.analysis.forecasting import distribution, percentile
from simulation import evenly, results
from simulation.progress import Progress
from simulation.scoring import over, shown, spearman, typical

TESTED, LEAST, HALF = 500, 20, 10


def records(M):
    """{(project, step): {metric: (value, time, agent)}} for the steps with a wait, a work and a turnaround."""
    out = defaultdict(dict)
    for r in M["trace"]:
        if r.metric in ("wait", "work", "turnaround") and isinstance(r.value, (int, float)) and r.time:
            k = (r.project, r.step)
            v, t, a = out[k].get(r.metric, (0.0, str(r.time), min(r.agents) if r.agents else None))
            out[k][r.metric] = (v + r.value, min(t, str(r.time)), a)
    return {k: v for k, v in out.items() if len(v) == 3}


def relative(rows):
    """rows [(step, month, agent, value, time)]: each log(value + 1) less its step and month's median."""
    by = defaultdict(list)
    for s, mo, a, v, t in rows:
        by[(s, mo)].append(math.log1p(v))
    med = {k: st.median(v) for k, v in by.items()}
    return [(a, math.log1p(v) - med[(s, mo)], t) for s, mo, a, v, t in rows]


def persistence(rows):
    """The rank correlation of agents' medians between the halves of the dates; (rho, agents)."""
    rows = sorted(rows, key=lambda r: r[2])
    cut = rows[len(rows) // 2][2] if rows else ""
    halves = [defaultdict(list), defaultdict(list)]
    for a, y, t in rows:
        if a:
            halves[t >= cut][a].append(y)
    both = [a for a in halves[0] if len(halves[0][a]) >= HALF and len(halves[1].get(a, [])) >= HALF]
    if len(both) < 5:
        return None, len(both)
    return spearman([st.median(halves[0][a]) for a in both], [st.median(halves[1][a]) for a in both]), len(both)


def main(dataset):
    M = business.load_model(dataset)
    S, mu, T, trace = M["selections"], M["mu"], M["T"], M["trace"]
    R = records(M)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    # parts
    say(f"{dataset}: {len(R)} steps with a wait, work and turnaround; median share of the turnaround, by step")
    for s in sorted({s for _, s in R}):
        rs = [v for (p, st_), v in R.items() if st_ == s and v["turnaround"][0] > 0]
        if len(rs) < 20:
            continue
        share = lambda m: st.median(v[m][0] / v["turnaround"][0] for v in rs)
        rest = st.median(max(0.0, 1 - (v["wait"][0] + v["work"][0]) / v["turnaround"][0]) for v in rs)
        say(f"  {s} ({len(rs)}): turnaround median {st.median(v['turnaround'][0] for v in rs):.1f} h; wait "
            f"{share('wait'):.0%}, work {share('work'):.0%}, the rest {rest:.0%} (each the median of the records' "
            f"shares)")
    # forecasts
    keys = sorted(R)
    tested = evenly(keys, TESTED)
    uses = {m: M["uses"].get(m) for m in ("wait", "work", "turnaround")}     # as the dataset sets them
    agent = {k: v["work"][2] for k, v in R.items()}
    count = defaultdict(set)
    for (p, s), a in agent.items():
        if a:
            count[(a, s)].add(p)
    memo = defaultdict(dict)
    rng, rows, bar = random.Random(0), [], Progress(f"{dataset} forecasts", len(tested))
    for p, s in tested:
        bar.step()
        a = agent[(p, s)]
        own = (lambda r, a=a: r.agents is not None and a in r.agents) \
            if a and len(count[(a, s)] - {p}) >= LEAST else None
        f = {}
        for m in ("wait", "work", "turnaround"):
            f[m] = distribution(s, m, p, trace, S, mu, T, uses=uses[m], memo=memo[m])
            f[m + " agent"] = (distribution(s, m, p, trace, S, mu, T, uses=uses[m], context=own, memo=memo[m + "a"])
                               if own else None) or f[m]
        if not all(f[m] for m in ("wait", "work", "turnaround")):
            continue
        summed = [x + y for x, y in zip(f["wait"], rng.sample(f["work"], len(f["work"])))]
        rows.append(({m: R[(p, s)][m][0] for m in ("wait", "work", "turnaround")}, f, summed))
    q = lambda f, r: percentile(f, r)
    say(f"\nForecasts through the model, {len(rows)} steps: typical error (over at r 0.8)")
    for m in ("wait", "work", "turnaround"):
        pairs = [(a[m], q(f[m], 0.5)) for a, f, _ in rows]
        hi = [(a[m], q(f[m], 0.8)) for a, f, _ in rows]
        pa = [(a[m], q(f[m + " agent"], 0.5)) for a, f, _ in rows]
        ha = [(a[m], q(f[m + " agent"], 0.8)) for a, f, _ in rows]
        say(f"  {m}: {typical(pairs):.0%} ({over(hi):.2f}); with the agent as context {typical(pa):.0%} ({over(ha):.2f})")
    sp = [(a["turnaround"], q(x, 0.5)) for a, _, x in rows]
    sh = [(a["turnaround"], q(x, 0.8)) for a, _, x in rows]
    say(f"  turnaround as wait and work summed: {typical(sp):.0%} ({over(sh):.2f})")
    err = lambda a, f, m: math.log((a[m] + 0.01) / (max(0.0, q(f[m], 0.5)) + 0.01))    # a fit can dip below zero
    t = [err(a, f, "turnaround") for a, f, _ in rows]
    say(f"  the turnaround's log error follows the wait's (rank correlation "
        f"{shown(spearman(t, [err(a, f, 'wait') for a, f, _ in rows]))}) and the work's "
        f"({shown(spearman(t, [err(a, f, 'work') for a, f, _ in rows]))})")
    # tardiness
    say("\nTardiness: an agent's median, against the step and month's, in the two halves of the dates, rank "
        "correlation (agents with 10+ in each half)")
    for m in ("wait", "work"):
        raw = [(s, v[m][1][:7], v[m][2], v[m][0], v[m][1]) for (p, s), v in R.items()]
        rho, n = persistence(relative(raw))
        say(f"  {m}: {'-' if rho is None else f'{rho:+.2f}'} ({n} agents)")
    if dataset == "moodle":
        assigned(R, say)
    (results(dataset) / "elapsed.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def assigned(R, say):
    """The waits whose agent held the issue before the wait began, from the change log's assignee changes."""
    from importers.common import cached
    from importers.import_tawos import CACHE, SOURCE, extract, rows
    issues, changes = extract()
    key_of = {i: r["key"] for i, r in issues.items()}
    path = CACHE.with_name("moodle-assignees.json")

    def read():
        out = defaultdict(list)
        for r in rows("Change_Log", lambda r: r[1] == "assignee" and r[9] in issues):
            out[key_of[r[9]]].append((r[7], r[5]))
        return out
    held = {k: sorted(v, key=lambda c: c[0]) for k, v in cached(path, [SOURCE], read).items()}  # None: unassigned
    # each stage's wait start and agent, from the status changes as the importer reads them (its first pass)
    from importers.import_tawos import stages
    from collections import Counter
    raw, kinds = [], Counter()
    for i, cs in changes.items():
        for s, (start, waiting, work, end, who) in stages(sorted(tuple(c) for c in cs), Counter()).items():
            if not waiting:
                continue
            before = [to for d, to in held.get(key_of[i], []) if d <= waiting]
            mine = bool(before) and before[-1] == who
            kinds[mine] += 1
            hours = hours_between(waiting, work)
            if mine and hours is not None:
                raw.append((s, waiting[:7], who, hours, waiting))
    say(f"\nWaits whose agent held the issue before the wait began: {kinds[True]} of {kinds[True] + kinds[False]}")
    rho, n = persistence(relative(raw))
    say(f"  their persistence: {'-' if rho is None else f'{rho:+.2f}'} ({n} agents)")


def hours_between(a, b):
    """The hours from time a to time b, text."""
    from datetime import datetime
    try:
        return max(0.0, (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600)
    except (TypeError, ValueError):                      # a time missing (a wait with no end) or unreadable
        return None


if __name__ == "__main__":
    if sys.argv[2:] == ["assigned"]:                     # Moodle's assigned waits alone, its own file
        out = []
        assigned(None, lambda s="": (print(s, flush=True), out.append(s)))
        (results("moodle") / "elapsed-assigned.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    else:
        main(sys.argv[1])
