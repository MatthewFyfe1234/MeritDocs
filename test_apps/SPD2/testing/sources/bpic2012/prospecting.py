"""The loan applications: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting bpic-...).
Read from the source's events (importers.import_bpic2012.read_log), each session a START and its COMPLETE by one
member of staff, a handover the next session taken by someone else."""

import statistics as st
from collections import defaultdict
from datetime import datetime

from importers import import_bpic2012 as B

GAP_BANDS = (1, 8, 24, 72)                               # hours elapsed in the step so far, banded


def context():
    """The hour a work item became ready as context for its work, with the fallback, at the main evaluation's settings
       (300 a fold), against the saved run without (2026-11-29: the hour run had been from an earlier sample)."""
    import business
    from simulation.contexting import explore
    from simulation.coupled import generic
    explore("bpic2012", "work", "hours", 300, "evaluation-work-nocontext.json", [],
            labels={"hour": generic("hour")(business.load_model("bpic2012"), "work")})


def preaccepted_by():
    """Who pre-accepted as a context (2026-12-30, after testing.sources.bpic2012.decision_agents: staff's
       pre-acceptances declined later twice as often as the system's, 45% against 22% in the first quarter of
       amounts). Each step of an application pre-accepted (A_PREACCEPTED, its first decision) labelled by who made it,
       the system (resource 112) or staff, known from then on; the others unlabelled. Turnaround, with the fallback
       (simulation.contexting explore), against a run without context made alongside."""
    import business
    from simulation.contexting import explore
    from simulation.prospecting import evaluate
    from testing.sources.bpic2012.decision_agents import DECISIONS, SYSTEM
    M = business.load_model("bpic2012")
    who = {}
    for i, (_, events) in B.read_log().items():
        first = next((e for e in events if e["concept:name"] in DECISIONS), None)
        if first is not None and first["concept:name"] == "A_PREACCEPTED":
            who[i] = "the system" if str(first.get("org:resource")) == SYSTEM else "staff"
    steps = {r.step for r in M["trace"] if r.metric == "turnaround"} - {"leads"}   # the leads handled before it
    label = {(i, s): w for i, w in who.items() if i in M["selections"] for s in steps}
    print(f"bpic2012: {sum(w == 'staff' for w in who.values())} applications pre-accepted by staff, "
          f"{sum(w == 'the system' for w in who.values())} by the system", flush=True)
    none = "evaluation-turnaround-preaccepted-none"
    evaluate("bpic2012", none, "turnaround", 300, contexts=False)
    explore("bpic2012", "turnaround", "hours", 300, f"{none}.json", [], labels={"preaccepted-by": label})


def hour():
    """The hour each step became ready as context, with the fallback, against four placebos: the hours shuffled among
       each step's own records, so a step keeps its mix of hours but they mean nothing, each a different shuffle."""
    import random
    import business
    from simulation.contexting import explore
    from simulation.coupled import generic
    real = generic("hour")(business.load_model("bpic2012"), "turnaround")
    labels, by_step = {"hour": real}, defaultdict(list)
    for k in real:
        by_step[k[1]].append(k)
    for salt in range(4):
        rng, fake = random.Random(salt), {}
        for keys in by_step.values():
            values = [real[k] for k in keys]
            rng.shuffle(values)
            fake.update(zip(keys, values))
        labels[f"hour-placebo{salt}"] = fake
    explore("bpic2012", "turnaround", "hours", 300, "evaluation-turnaround.json", [], labels=labels)


def contexts():
    """Load, the agent's day and time elapsed as contexts, and the last 30 days (simulation.contexting)."""
    from simulation.contexting import explore
    explore("bpic2012", "turnaround", "hours", 300, "evaluation-turnaround.json", ["load", "agentday", "elapsed"],
            days=30)


def teams():
    """Staff on a step (testing.agents.teams)."""
    from testing.agents.teams import main
    main("bpic2012", "work", None, elapsed="turnaround", design="by design", size=("application", "amount"))


def sessions():
    """{(application, step): (scheduled, completed, [(start, end, agent)])}, the step's sessions in order."""
    out = {}
    for i, (amount, events) in B.read_log().items():
        open_, found = {}, defaultdict(list)
        first = {}
        for e in events:
            step = B.STEP.get(e["concept:name"])
            if step is None:
                continue
            t = datetime.fromisoformat(e["time:timestamp"])
            first.setdefault(step, t)
            if e["lifecycle:transition"] == "START":
                open_[step] = (t, e.get("org:resource"))
            elif e["lifecycle:transition"] == "COMPLETE" and step in open_:
                t0, who = open_.pop(step)
                found[step].append((t0, t, who))
        for step, ss in found.items():
            out[(i, step)] = (first[step], ss[-1][1], ss)
    return out


hours = lambda a, b: (b - a).total_seconds() / 3600
band = lambda h: next((f"<{b}h" for b in GAP_BANDS if h < b), f"{GAP_BANDS[-1]}h+")


def handovers():
    """1. The handovers so far as the step unfolds: at the end of each of its first sessions, the time still to come
          in the step forecast as the median of earlier applications at the same session and elapsed band, then also
          at the same number of handovers so far; trained on the first 60% of applications by when the step was
          scheduled, tested on the rest. A comparator: the model reads no progress within a step (as
          testing.forecasting.telemetry).
       2. Whether a handover adds the delay or marks it: the gap from a session's end to the next session's start,
          when the same member of staff takes it up against someone else, within like sessions (the step, the
          session's place, the elapsed band and the hour the session ended)."""
    S = sessions()
    order = sorted(S, key=lambda k: S[k][0])
    train = set(order[:int(0.6 * len(order))])
    print(f"{len(S)} steps of an application with sessions; {sum(len(v[2]) > 1 for v in S.values())} with two or more")
    print("\n1. Time still to come in the step after session n, typical error: by session and elapsed band | and by "
          "handovers so far (n tested)")
    for step in B.ORDER:
        for n in (1, 2, 3):
            rows = []
            for k, (sched, done, ss) in S.items():
                if k[1] != step or len(ss) <= n:
                    continue                             # finished at session n: nothing still to come in sessions
                end = ss[n - 1][1]
                handed = sum(ss[j][2] != ss[j - 1][2] for j in range(1, n))
                rows.append((k in train, band(hours(sched, end)), min(handed, 2), hours(end, done)))
            fit = defaultdict(list)
            for tr, b, h, r in rows:
                if tr:
                    fit[(b,)].append(r)
                    fit[(b, h)].append(r)
            plain, by = [], []
            for tr, b, h, r in rows:
                if tr or len(fit[(b,)]) < 20 or len(fit[(b, h)]) < 20:
                    continue
                p, q = st.median(fit[(b,)]), st.median(fit[(b, h)])
                if p > 0 and q > 0:
                    plain.append(abs(r - p) / p)
                    by.append(abs(r - q) / q)
            if len(plain) >= 30:
                print(f"  {step}, after session {n}: {100 * st.median(plain):.0f}% | {100 * st.median(by):.0f}% "
                      f"(n {len(plain)})")
    print("\n2. Gap to the next session, hours, median: same member of staff | someone else, within like sessions "
          "(strata with 10+ of each, weighted by their size)")
    for step in B.ORDER:
        strata = defaultdict(lambda: ([], []))
        for k, (sched, done, ss) in S.items():
            if k[1] != step:
                continue
            for j in range(len(ss) - 1):
                end, nxt = ss[j][1], ss[j + 1][0]
                key = (min(j, 3), band(hours(sched, end)), end.hour)
                strata[key][ss[j + 1][2] != ss[j][2]].append(hours(end, nxt))
        same, other, w = 0.0, 0.0, 0
        for a, b in strata.values():
            if len(a) >= 10 and len(b) >= 10:
                n = len(a) + len(b)
                same, other, w = same + n * st.median(a), other + n * st.median(b), w + n
        if w:
            print(f"  {step}: {same / w:.1f} | {other / w:.1f} ({w} gaps in like strata)")
