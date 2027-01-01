"""Metrics depending on others at the same step, through the model's own forecast (business.analysis.forecasting,
depends): each case is a project's step with the metric's value and the values it depends on; the metric is
forecast from every other project's records at the step, leave-one-out, at the case's own values, with each set of
dependencies named, against the plain median. Scored by the median absolute error and the share over the forecast at
r 0.8 (nominal 0.20).

   py -m testing.forecasting.responses <test> [cases]    writes data/<dataset>/prospectingclaude/responses-<test>.txt

Tests (the first MIMIC-IV's, on its stays, removed with it 2026-12-05; mimic-iv-hospital's responses are its
importer's, scored by the evaluation):
   moodle-queue   Moodle: the turnaround at peer review, integration and testing, depending on how many issues are
                  already waiting at the step when the issue joins it
   pharma        tablet batches: each step's waste, depending on the hours the step took
   levy           machine shop: each step's rejected parts, depending on the hours the step took
   llm-benchmarks llm-training: each of a model's six scores, depending on each of its other five, then all
                  (2026-12-29, data/llm/llm-training/SNN.md 67)"""

import math
import statistics as st
import sys
from datetime import datetime, timedelta

import business
from business.analysis.forecasting import DEPENDS, distribution, percentile
from business.analysis.trace import Record
from simulation import results
from simulation.progress import Progress
from simulation.scoring import beyond, sign_test

SAMPLES = 2000


def forward(M, cases, metric, base, sets, limit, say, inverse=None, test=None, kept=None, rules=None):
    """cases: [(project, step, time, {dependency: value}, y)]. Each set in sets, a tuple of dependency names, is
       forecast at the case's values; () is the base descriptors alone. inverse(case, forecast at values), if given,
       is called per case with a function reading the full set's forecast median at other values. test(case), if
       given, picks the cases tested, all the cases still learnt from. kept, a dependency's name, if given: that
       value carried over as the forecast (the rate kept); rules, {name: rule(case) -> forecast or None}, plain rules:
       each scored on the same cases, and each case paired against the full set's median, which is closer
       (2026-11-30). A case's values may hold more than the dependencies, for a rule to read."""
    rules = {**({f"the {kept} kept": lambda case: case[3][kept]} if kept else {}), **(rules or {})}
    names = sorted({d for s in sets for d in s})
    # each case a point of its own: a project with several cases at a step (a stay's adjustments, its filters) would
    # otherwise be one point, its values summed. Each case is named apart, sharing its project's selection, and is
    # forecast with all its project's cases left out.
    several = len({(p, s) for p, s, *_ in cases}) < len(cases)
    ids = [f"{p}#{k}" if several else p for k, (p, *_) in enumerate(cases)]
    selections = {**M["selections"], **{c: M["selections"][p] for c, (p, *_) in zip(ids, cases)}}
    trace, owner = [], {}
    for c, (p, s, t, deps, y) in zip(ids, cases):
        owner[c] = p
        trace += [Record(c, s, t, None, None, None, d, deps[d]) for d in names]
        trace.append(Record(c, s, t, None, None, None, metric, y))
    pool = [(c, case) for c, case in zip(ids, cases) if not test or test(case)]
    tested = pool if len(pool) <= limit else [pool[k * len(pool) // limit] for k in range(limit)]
    memo, rows, carried = {}, [], {name: [] for name in rules}
    bar = Progress(metric, len(tested))
    for c, case in tested:
        bar.step()
        p, s, t, deps, y = case
        past = [r for r in trace if owner[r.project] != p] if several else trace
        shared = None if several else memo                  # the memo holds one trace's records
        fs = []
        for ds in sets:
            kw = dict(depends=ds, at=tuple(deps[d] for d in ds)) if ds else {}
            fs.append(distribution(s, metric, c, past, selections, M["mu"], M["T"],
                                   uses=base | {(DEPENDS, d) for d in ds}, samples=SAMPLES, memo=shared, **kw))
        if all(fs):
            rows.append((y, fs, p))
            for name, rule in rules.items():
                f = rule(case)
                if f is not None:
                    carried[name].append((y, f, percentile(fs[-1], 0.5)))
            if inverse:
                full = sets[-1]
                read = lambda **v: (lambda f: percentile(f, 0.5) if f else None)(distribution(
                    s, metric, c, past, selections, M["mu"], M["T"], uses=base | {(DEPENDS, d) for d in full},
                    depends=full, at=tuple(v.get(d, deps[d]) for d in full), samples=SAMPLES, memo=shared))
                inverse(case, read)
    if not rows:
        say("  no cases forecast")
        return
    ys = [y for y, _, _ in rows]
    plain = st.median(ys)
    cells = []
    for k, ds in enumerate(sets):
        med = [percentile(fs[k], 0.5) for _, fs, _ in rows]
        over = sum(beyond(y, percentile(fs[k], 0.8)) for y, fs, _ in rows) / len(rows)
        cells.append(f"{' + '.join(ds) or 'descriptors only'} {st.median(abs(y - m) for y, m in zip(ys, med)):.2f} "
                     f"({over:.2f})")
    # the plain median of every case but those of the same project, as the model's forecast leaves the project out
    import bisect
    every, mine = sorted(c[4] for c in cases), {}
    for c in cases:
        mine.setdefault(c[0], []).append(c[4])
    def others(p):
        rest = list(every)
        for v in mine.get(p, []):
            del rest[bisect.bisect_left(rest, v)]
        return st.median(rest) if rest else None
    plains = {p: others(p) for p in {p for _, _, p in rows}}
    errs = [abs(y - plains[p]) for y, _, p in rows if plains[p] is not None]
    say(f"  {len(rows)} of {len(cases)} cases tested; median {metric} {plain:+.2f}; median absolute error (over at r "
        f"0.8): " + " | ".join(cells) + f" | plain median {st.median(errs):.2f} (the project's own cases left out)")
    for name, got in carried.items():
        if not got:
            say(f"  {name}: no case it applies to")
            continue
        model, plain = [abs(y - m) for y, _, m in got], [abs(y - f) for y, f, _ in got]
        wins = sum(a < b for a, b in zip(model, plain))
        losses = sum(a > b for a, b in zip(model, plain))
        say(f"  {name}, on the same {len(got)} cases: {st.median(plain):.2f} off, against "
            f"{' + '.join(sets[-1])} {st.median(model):.2f}; that forecast closer in {wins}, {name} in "
            f"{losses}, tied {len(got) - wins - losses}; sign test p {sign_test(wins, losses):.3g}")


# --- The datasets --------------------------------------------------------------------------------------------------

def within_step(dataset, metric, by, base, limit, say):
    M = business.load_model(dataset)
    rec = {}
    for r in M["trace"]:
        if r.metric in (metric, by):
            rec.setdefault((r.project, r.step), {})[r.metric] = r
    steps = sorted({s for _, s in rec})
    for s in steps:
        cases = [(p, q, d[metric].time, {by: d[by].value}, d[metric].value)
                 for (p, q), d in rec.items() if q == s and len(d) == 2]
        if len(cases) < 30:
            continue
        say(f"== {s}: {metric} depending on the {by} the step took")
        forward(M, cases, metric, base, [(), (by,)], limit, say)
    return dataset


def pharma(limit, say):
    base = {("batch", "code"), ("batch", "strength"), ("batch", "tablets"), ("batch", "opens campaign")}
    return within_step("pharma", "waste", "hours", base, limit, say)


def levy(limit, say):
    return within_step("levy", "rejected", "hours", {("part", "type"), ("order", "quantity")}, limit, say)


def moodle_queue(limit, say):
    """The queue a step joins (2026-11-30): an issue's turnaround at peer review, integration and testing is 96-98%
       waiting, so how many issues are already waiting there when it becomes ready, known at that moment, is the
       likeliest thing to tell it apart. Each record dates the step's start, when the issue joined the queue, and its
       wait the hours to its work beginning; the queue an issue joins, the others waiting at the step then. The
       turnaround forecast from the issue's type and priority alone, and with the queue, against the plain median."""
    import bisect
    M = business.load_model("moodle")
    rec = {}
    for r in M["trace"]:
        if r.metric in ("turnaround", "wait") and r.time:
            rec.setdefault((r.project, r.step), {})[r.metric] = r
    base = {("issue", "type"), ("issue", "priority")}
    for s in ("peer-review", "integrate", "test"):
        at = [(datetime.fromisoformat(str(d["turnaround"].time)[:19]), d) for (p, q), d in rec.items()
              if q == s and len(d) == 2]
        starts = sorted(t for t, _ in at)
        ends = sorted(t + timedelta(hours=d["wait"].value or 0) for t, d in at)
        cases = []
        for (p, q), d in rec.items():
            if q != s or len(d) != 2:
                continue
            t = datetime.fromisoformat(str(d["turnaround"].time)[:19])
            waiting = bisect.bisect_right(starts, t) - bisect.bisect_right(ends, t) - 1   # the others, not itself
            n = max(0, waiting)                 # and on a log scale, the waits skewed (2026-11-30; dependencies
            cases.append((p, s, d["turnaround"].time, {"queue": n, "log queue": math.log1p(n)},   # fit as numbers)
                          d["turnaround"].value))
        queues = sorted(c[3]["queue"] for c in cases)
        say(f"== {s}: the turnaround depending on the queue it joins ({len(cases)} issues; queue median "
            f"{queues[len(queues) // 2]}, 90th {queues[9 * len(queues) // 10]})")
        forward(M, cases, "turnaround", base, [(), ("queue",), ("log queue",)], limit, say)
    return "moodle"


SCORES = ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO")


def llm_benchmarks(limit, say):
    """A model's evaluations as a process (2026-12-29, data/llm/llm-training/SNN.md 67): each of llm-training's six
       scores forecast at the step that made the model from its descriptors as the dataset reads them (its bases'
       score among them), then depending on each one of the model's own other five scores, as if that benchmark had
       been run first, then on all five; leave-one-out, on the models with all six. Which one first tells most: the
       other score that most often gives the least error across the six targets."""
    M = business.load_model("llm-training")
    rec = {}
    for r in M["trace"]:
        if r.metric in SCORES and isinstance(r.value, (int, float)):
            rec.setdefault((r.project, r.step), {})[r.metric] = r
    full = {k: d for k, d in rec.items() if len(d) == len(SCORES)}
    for m in SCORES:
        others = [b for b in SCORES if b != m]
        cases = [(p, s, d[m].time, {b: d[b].value for b in others}, d[m].value) for (p, s), d in full.items()]
        say(f"== {m}: depending on each of the model's other scores, then all ({len(cases)} models with all six)")
        forward(M, cases, m, set(M["uses"].get(m) or ()), [()] + [(b,) for b in others] + [tuple(others)], limit,
                say)
    return "llm-training"


TESTS = {"pharma": pharma, "levy": levy, "moodle-queue": moodle_queue, "llm-benchmarks": llm_benchmarks}


def main(test, limit=1000):
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    dataset = TESTS[test](limit, say)
    (results(dataset) / f"responses-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
