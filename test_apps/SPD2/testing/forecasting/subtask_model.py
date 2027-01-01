"""The subtasks as the model's own metrics (2026-12-29, data/llm/llm-training/SNN.md 110; after 81 and 107): BBH,
GPQA, MATH Lvl 5 and MUSR and each of their subtasks forecast through the model (descriptors-on-<metric>.json), each
against copying the bases' score, the rival 37 found hard to beat. Whether the model reads the work better by the
subtasks than by their benchmark.

The benchmarks are normalised and the subtasks are not, so each metric's model is read against its own copy: the
ratio of their median errors over the models whose every base carries the metric, its 95% interval resampling
the models. A benchmark's subtasks by the median of their ratios, beside the benchmark's own.

Pass mark, fixed before its run (SNN.md 110): the subtasks' median ratio below the benchmark's on 3 or more of the
four.

On llm-subtasks (2026-12-30; before, llm-training, which no longer carries the subtasks), its runs by subtask_on. The
dataset named so the suite holds it, a reader, until they have ended.

   py -m testing.forecasting.subtask_model llm-subtasks     writes data/llm/llm-subtasks/prospectingclaude/subtask-model.txt
   ... run=<name>     reads descriptors-<name>-<metric>.json in place of descriptors-on (2026-12-31, SNN.md 122:
                      run=fit-shrunk, subtask_on's fit=shrunk), writes subtask-model-<name>.txt; its pass mark the
                      subtasks' median ratio below 1 on 3 or more of the four"""

import business
from importers.leaderboard_results import GROUPS
from simulation import Outdated, saved_runs
from simulation.progress import Progress
from simulation.scoring import interval, median

DATASET = "llm-subtasks"


RUN = "on"                                               # run=<name>: descriptors-<name>-<metric>.json (2026-12-31)


def ratio(M, metric):
    """(the model's median error over the copy's, its interval, models) or None where the run is not read."""
    name = f"descriptors-{RUN}-{metric}.json"
    try:
        saved = saved_runs(DATASET, [name])[name]["projects"]
    except (Outdated, KeyError, OSError) as e:
        print(f"  {metric}: not read, {e}")
        return None
    pairs = []
    for p in saved:
        if not isinstance(p["actual"], (int, float)) or p["model"].get("0.5") is None:
            continue
        scores = [x.values.get(metric) for x in M["selections"][p["project"]].instances.values() if x.node == "base"]
        if scores and all(isinstance(v, (int, float)) for v in scores):
            pairs.append((abs(p["actual"] - p["model"]["0.5"]), abs(p["actual"] - sum(scores) / len(scores))))
    if len(pairs) < 20:
        print(f"  {metric}: {len(pairs)} models, too few")
        return None
    of = lambda ps: median([a for a, _ in ps]) / max(median([b for _, b in ps]), 1e-9)
    return of(pairs), interval(pairs, of, draws=500), len(pairs)


def main():
    M = business.load_model(DATASET)
    tasks = sorted(m for m in M["uses"] if m.startswith("leaderboard_"))
    passed, beat, bar = 0, 0, Progress("metrics", len(GROUPS) + len(tasks))
    print(f"{DATASET}, the runs descriptors-{RUN}-<metric>.json")
    for bench, (group, _) in GROUPS.items():
        stem = group.removesuffix("_hard") + "_"
        own = ratio(M, bench)
        bar.step()
        subs = []
        for t in [t for t in tasks if t.startswith(stem)]:
            got = ratio(M, t)
            bar.step()
            if got:
                subs.append(got[0])
                print(f"    {t} (n {got[2]}): model over copy {got[0]:.2f} ({got[1][0]:.2f} to {got[1][1]:.2f})")
        if not own or not subs:
            print(f"  {bench}: not readable")
            continue
        below = median(subs) < own[0]
        passed += below
        beat += median(subs) < 1
        print(f"  {bench} (n {own[2]}): model over copy {own[0]:.2f} ({own[1][0]:.2f} to {own[1][1]:.2f}); its "
              f"{len(subs)} subtasks' median {median(subs):.2f}, below on {sum(s < own[0] for s in subs)}; "
              f"{'below' if below else 'not below'}")
    print(f"pass mark below on 3 or more of four: {'passed' if passed >= 3 else 'not passed'} ({passed})")
    if RUN != "on":                                      # SNN.md 122: the subtasks ahead of the copy itself
        print(f"pass mark (SNN.md 122) the subtasks' median ratio below 1 on 3 or more of four: "
              f"{'passed' if beat >= 3 else 'not passed'} ({beat})")


if __name__ == "__main__":
    import contextlib
    import io
    import sys
    from simulation import results
    from simulation.prospecting import Tee
    args = [a for a in sys.argv[1:] if not a.startswith("run=")]
    DATASET = args[0] if args else DATASET
    RUN = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("run=")), RUN)
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main()
    (results(DATASET) / ("subtask-model.txt" if RUN == "on" else f"subtask-model-{RUN}.txt")).write_text(
        out.getvalue(), encoding="utf-8")
