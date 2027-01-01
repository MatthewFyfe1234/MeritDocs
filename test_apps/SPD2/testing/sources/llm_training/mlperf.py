"""MLPerf's runs read within the step (2026-12-30, data/llm/testing-ideas.md, From EVIDENCE.md: Progress within a
step, Stopping and screening, A tool's own risk). Each run's Train against the model's forecast (simulation.agent_view
readings, leave-one-out at r 0.5 and 0.8, minutes); its log's evaluations (eval_accuracy, a loss for each language
benchmark, lower nearer the target), each placed at the train minutes elapsed when logged (wall time since run_start
less the evaluations finished by then, as the importer times Train).

progress: the runs still training at the forecast median, their progress then, the share of the way from the first
   evaluation's loss to the target covered by the last evaluation before it; by third of progress, the share over r 0.8
   (nominal 0.20) and the minutes left over the minutes forecast left (median less elapsed, to the actual).
stopping: a rule stopping a run still short of the target at the forecast's r 0.8, and one stopping it there only where
   its progress at the median was below HALF. Every run kept reached its target, so each one stopped is stopped wrongly:
   the train minutes saved (beyond r 0.8) against the runs stopped, as shares of all.
spread: each accelerator's spread around the forecast (the interquartile range of log actual over median) in the
   earlier and later half of the rounds, for the accelerators with MIN or more runs in each; the rank correlation
   between halves, whether a tool's own risk holds.

   py -m testing.sources.llm_training.mlperf llm-training <progress|stopping|spread>
                                   writes data/llm/llm-training/prospectingclaude/mlperf-<test>.txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_llm_training as L
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond, spearman

DATASET = "llm-training"
HALF = 0.5
MIN = 8


def runs(M):
    """{project: (train minutes, [(train minutes elapsed, loss)], target, round)} for the runs the model holds."""
    print("reading the MLPerf logs", file=sys.stderr, flush=True)
    found, _ = L.read()
    train = {r.project: r.value for r in M["trace"] if r.step == "train" and r.metric == "minutes"}
    out = {}
    for project, _, _, _, bench, _, first, ev, _ in found:
        if project not in train or project not in M["selections"]:
            continue
        t0, done, start, seen = first["run_start"]["time_ms"], 0.0, None, []
        for e in ev:
            if e["key"] == "eval_start":
                start = e["time_ms"]
            elif e["key"] == "eval_stop" and start is not None:
                done, start = done + e["time_ms"] - start, None
            elif e["key"] == "eval_accuracy" and isinstance(e.get("value"), (int, float)):
                seen.append(((e["time_ms"] - t0 - done) / 60000, float(e["value"])))
        out[project] = (train[project], seen, L.TARGET[bench], "-".join(project.split("-", 2)[:2]))   # v3-0
    return out


def progress_at(seen, target, t):
    """The share of the way from the first evaluation's loss to the target covered by the last before t, None
       where none was before t or the first was already at the target."""
    before = [q for x, q in seen if x <= t]
    if not before or seen[0][1] <= target:
        return None
    return (seen[0][1] - before[-1]) / (seen[0][1] - target)


def progress(M, R, f, say):
    rows = []
    for p, (y, seen, target, _) in R.items():
        if p in f and y > f[p][0]:
            g = progress_at(seen, target, f[p][0])
            if g is not None:
                left = f[p][1] - f[p][0]
                rows.append((g, beyond(y, f[p][1]), (y - f[p][0]) / left if left > 0 else None))
    rows.sort()
    say(f"{DATASET}: {len(rows)} runs still training at the forecast median, by third of their progress then: share "
        f"over r 0.8 | minutes left over the forecast's left to r 0.8, median")
    for t in range(3):
        part = rows[len(rows) * t // 3:len(rows) * (t + 1) // 3]
        if part:
            left = [x for *_, x in part if x is not None]
            say(f"  {part[0][0]:.2f} to {part[-1][0]:.2f} ({len(part)}): {st.mean(o for _, o, _ in part):.2f} | "
                f"{st.median(left):.2f}" if left else f"  {part[0][0]:.2f} to {part[-1][0]:.2f}: -")


def stopping(M, R, f, say):
    total = sum(y for p, (y, *_) in R.items() if p in f)
    n = sum(p in f for p in R)
    for name, rule in (("at r 0.8", lambda p: True),
                       (f"at r 0.8, progress at the median below {HALF}",
                        lambda p: (lambda g: g is not None and g < HALF)(progress_at(R[p][1], R[p][2], f[p][0])))):
        stopped = [p for p, (y, *_) in R.items() if p in f and y > f[p][1] and rule(p)]
        saved = sum(R[p][0] - f[p][1] for p in stopped)
        say(f"{DATASET}, stopped {name}: {len(stopped)} of {n} runs stopped short of a target each reached "
            f"({len(stopped) / max(n, 1):.0%}); train minutes saved {saved / max(total, 1):.1%} of all")


def spread(M, R, f, say):
    rounds = sorted({rnd for *_, rnd in R.values()})
    early = set(rounds[:len(rounds) // 2])
    by = defaultdict(lambda: ([], []))
    for p, (y, *_, rnd) in R.items():
        if p in f and y > 0:
            a = next((x.values.get("accelerator") for x in M["selections"][p].instances.values()
                      if x.node == "model"), None)
            if a:
                by[a][rnd not in early].append(math.log(y / f[p][0]))
    iqr = lambda xs: (lambda q: q[2] - q[0])(st.quantiles(xs, n=4))
    used = {a: (iqr(x), iqr(z)) for a, (x, z) in by.items() if len(x) >= MIN and len(z) >= MIN}
    say(f"{DATASET}: rounds {', '.join(sorted(early))} earlier; {len(used)} accelerators with {MIN}+ runs in each "
        f"half; the spread (interquartile range of log actual over forecast) earlier | later")
    for a, (x, z) in sorted(used.items(), key=lambda kv: -kv[1][0]):
        say(f"  {a}: {x:.2f} | {z:.2f}")
    if len(used) >= 4:
        say(f"  rank correlation between halves {spearman([x for x, _ in used.values()], [z for _, z in used.values()]):+.2f}")


TESTS = {"progress": progress, "stopping": stopping, "spread": spread}


def main(test="progress"):
    M = business.load_model(DATASET)
    R = runs(M)
    f = {p: v for (p, _), v in readings(M, "minutes", [(p, "train") for p in sorted(R)], (0.5, 0.8),
                                        f"{DATASET} train minutes").items()}
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    TESTS[test](M, R, f, say)
    (results(DATASET) / f"mlperf-{test}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
