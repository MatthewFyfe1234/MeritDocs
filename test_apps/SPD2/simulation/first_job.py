"""Whether an agent's record elsewhere forecasts its first job with a new client (2026-12-19), for TBP's demonstrable value:
the case a rating carried between clients is for, when the client has seen nothing of the agent itself.

The clients are simulation.identification's (Washington's agencies, Taipei's districts, the courts' case types), and for
Washington the prime contractors too, who hire the firms. A job is an agent's work on one project, the mean over its
steps of its log ratio to the model's forecast (simulation.dated, centred by step). Its record elsewhere is its jobs
for other clients ended before the job began, LEAST or more, and its rating their mean shrunk at h / (h + k), as the
model weights an agent's own records. The first job with a client is the agent's first of those recorded, none in the
source's first year counted, as an earlier one would not be seen.

On first jobs, and on the agents' later jobs for the same clients to compare: the typical ratio error with the rating
and without it, the step's forecast alone, and the rank correlation of the rating with the job, 95% intervals over the
agents resampled.

   py -m simulation.first_job <dataset>|all     writes the dataset's section of
                                                data/prospectingclaude/first-job.txt"""

import math
import statistics as st
import sys
from datetime import date, timedelta

import preparation
from business.project import CONTEXT_K
from simulation import across
from simulation.dated import centred, dated
from simulation.identification import CLIENT
from simulation.scoring import interval, ratio, shown, spearman

LEAST = 5
DATASETS = ("washington", "taipei", "scales")            # the hospital's dates are shifted, so no job is known as first


def hirers():
    """Washington's clients as the firms who hire: {(project, firm): its hirer}, as simulation.hires reads them, the
       firms by the model's numbers."""
    from importers.import_washington import SHIP, components, is_building, numbered, read
    P, kept = read()["projects"], {}
    for pid, o in P.items():
        trades = {x["trade"] for i in o["intents"].values() for x in i["planned"]}
        if is_building(set(components(o))) and not trades & SHIP:
            kept[pid] = o
    number = numbered(sorted({a["ubi"] for o in kept.values() for a in o["affidavits"]}), "f")
    found = {}
    for pid, o in kept.items():
        for a in o["affidavits"]:
            hirer = (o["intents"].get(a["intent"]) or {}).get("hirer")
            if hirer and hirer != a["ubi"]:
                found[f"p{pid}", number[a["ubi"]]] = hirer
    return found


def gathered(rows, span, client):
    """Each agent's jobs in order of time, {agent: [(start, end, client, value)]}; span the steps' starts and ends."""
    by = {}
    for p, s, who, _, e in rows:
        c = client(p, who)
        if c is not None and (p, s) in span:
            by.setdefault(who, {}).setdefault((p, c), []).append((*span[p, s], e))
    return {who: sorted((min(x[0] for x in v), max(x[1] for x in v), c, st.fmean(x[2] for x in v))
                        for (_, c), v in js.items()) for who, js in by.items()}


def cases(by, since):
    """([one agent's (value, rating) on its first jobs with a client], [the same on its later ones])."""
    first, later = [], []
    for js in by.values():
        seen, a, b = set(), [], []
        for start, _, c, v in js:
            new = c not in seen
            seen.add(c)
            had = [x for _, end, d, x in js if d != c and end < start]
            if len(had) >= LEAST and start >= since:
                (a if new else b).append((v, sum(had) / (len(had) + CONTEXT_K)))
        first += [a] if a else []
        later += [b] if b else []
    return first, later


def run(dataset, say):
    M, rows = dated(dataset)
    rows = centred(rows)
    span = {k: (str(a), str(b)) for k, (a, b) in preparation.step_times(M).items()}
    opening = min(span[r[:2]][0] for r in rows if r[:2] in span)
    since = (date.fromisoformat(opening[:10]) + timedelta(days=365)).isoformat()
    name, of = CLIENT[dataset]
    by_project = of(M)
    clients = [(name, lambda p, who: by_project(p))]
    if dataset == "washington":
        hired = hirers()
        clients.append(("hiring firm", lambda p, who: hired.get((p, who))))
    for name, client in clients:
        say(f"{dataset}, the client its {name}: the record elsewhere of {LEAST} or more jobs")
        for label, cs in zip(("first job", "later jobs"), cases(gathered(rows, span, client), since)):
            flat = lambda cs: [x for c in cs for x in c]
            rs = flat(cs)
            if len(rs) < 30 or len(cs) < 10:
                say(f"  {label}: {len(rs)}, by {len(cs)} agents, too few")
                continue
            err = lambda rs, w: ratio([(math.exp(v), math.exp(w * r)) for v, r in rs])
            rank = lambda rs: spearman([v for v, _ in rs], [r for _, r in rs])
            gain = lambda cs: err(flat(cs), 1) - err(flat(cs), 0)
            a, b = interval(cs, gain), interval(cs, lambda cs: rank(flat(cs)))
            say(f"  {label}: {len(rs)}, by {len(cs)} agents; {err(rs, 1):.1%} off with the rating, {err(rs, 0):.1%} "
                f"without, {100 * gain(cs):+.1f} points ({100 * a[0]:+.1f} to {100 * a[1]:+.1f}); rank correlation "
                f"{shown(rank(rs))} ({b[0]:+.2f} to {b[1]:+.2f})")


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"first_job: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("first-job.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
