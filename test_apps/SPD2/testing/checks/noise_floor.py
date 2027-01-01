"""The measurement's own noise as a floor on the scores' errors (2026-12-29, data/llm/llm-training/SNN.md 74, after
   data/llm/CLAIMS.md): a leaderboard score is a share of a fixed set of questions, so it carries a standard error
   (the result files', source/leaderboard-results), and a forecast exact up to the measurement still misses by it. On
   the normal, its median absolute error is 0.674 standard errors; the copy, which reads the bases' measured score
   too, by about √2 times that (one base, alike). Each score's standard error taken to the leaderboard's points by the
   slope of its normalised score on its raw one across the leaderboard's models (its contents, Raw beside the score);
   IFEval's from its prompt-level strict accuracy, its instruction-level having none (a little above the mean's).
   Population-level: the floor read over every model's earliest result file, the errors over the saved run's models
   (descriptors-on-<score>.json), the copy on those whose every base carries the score.

   Pass mark, fixed before its run (SNN.md 74): the copy's median error at least twice its floor on each score, so the
   copy's lead is not the measurement's limit.

   py -m testing.checks.noise_floor llm-training <score>     writes its section of data/prospectingclaude/noise-floor.txt

   Repeats (2026-12-29, SNN.md 75 to 77, and modded-nanogpt's and datadecide's): the same work run again, its spread
   the floor of a forecast of one project's value. Each project's floor is 0.674 of the spread a forecast exact but
   for the seed would face: where a project's value is its replicates' mean (DataDecide's seeds, the speedrun's runs,
   recorded_value), their standard deviation over √n; where each seed is its own project (MLPerf's runs, grouped by
   submission, simulation.group), the group's standard deviation. Set against the model's median error in the saved
   evaluation (evaluation-<metric>.json), on the projects with a floor; DataDecide's saved run keeps no projects, so
   its typical ratio error at the step against the floor as a share of the value.

   Pass mark, fixed before its run: the model's median error twice its floor or more, the interval's lower end too.

   py -m testing.checks.noise_floor <dataset> <metric> repeats [step=<step>] [run=<saved run>]     its section of
                                    noise-floor.txt; run another saved evaluation than evaluation-<metric>
   py -m testing.checks.noise_floor ugi <score> rescored     a model's rescorings in UGI's history (SNN.md 78): a
                                    change between two versions with the score's columns changed, the model's test date
                                    with it, half its spread (√2) per measurement; against the saved run's
                                    (descriptors-on-<score>.json)"""

import glob
import json
import math
import statistics as st
import sys

from business import DATA
from simulation import Outdated, across, saved_runs
from simulation.outcomes import load
from simulation.progress import Progress
from simulation.scoring import interval, median

SOURCE = DATA / "llm" / "llm-training" / "source"
# each score's group in the result files and the key of its standard error
KEYS = {"BBH": ("leaderboard_bbh", "acc_norm_stderr,none"), "GPQA": ("leaderboard_gpqa", "acc_norm_stderr,none"),
        "MUSR": ("leaderboard_musr", "acc_norm_stderr,none"),
        "MATH Lvl 5": ("leaderboard_math_hard", "exact_match_stderr,none"),
        "MMLU-PRO": ("leaderboard_mmlu_pro", "acc_stderr,none"),
        "IFEval": ("leaderboard_ifeval", "prompt_level_strict_acc_stderr,none")}
Z = 0.674                                                # the median of |N(0, 1)|
MARK = 2.0                                               # the copy's median error at least MARK times its floor


def slope(score):
    """Points of the normalised score per unit of the raw, the least-squares slope across the leaderboard's models."""
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    pairs = [(r[f"{score} Raw"], r[score]) for r in rows
             if isinstance(r.get(f"{score} Raw"), (int, float)) and isinstance(r.get(score), (int, float))
             and r[score] > 0]                           # a score floored at 0 left out of the fit
    xs, ys = [x for x, _ in pairs], [y for _, y in pairs]
    mx, my = st.mean(xs), st.mean(ys)
    return sum((x - mx) * (y - my) for x, y in pairs) / sum((x - mx) ** 2 for x in xs)


def errors(score):
    """Each model's earliest result file's standard error of the score, in raw units."""
    group, key = KEYS[score]
    files = sorted(glob.glob(str(SOURCE / "leaderboard-results" / "*" / "*" / "*.json")))
    earliest, bar = {}, Progress("result files", len(files))
    for f in files:
        model = f.replace("\\", "/").rsplit("/", 1)[0]
        d = json.loads(open(f, encoding="utf-8").read())
        v = ((d.get("results") or {}).get(group) or {}).get(key)
        if isinstance(v, (int, float)) and (model not in earliest or d.get("date", 0) < earliest[model][0]):
            earliest[model] = (d.get("date", 0), v)
        bar.step()
    return [v for _, v in earliest.values()]


def main(dataset, score):
    name = f"descriptors-on-{score}.json"
    try:
        saved = saved_runs(dataset, [name])[name]
    except (Outdated, KeyError, OSError) as e:
        print(f"{dataset} {score}: {name} not read, {e}")
        return
    M = load(dataset)
    k = slope(score)
    floor = median([Z * k * s for s in errors(score)])
    copy_floor = floor * math.sqrt(2)
    rows = []
    for p in saved["projects"]:
        if not isinstance(p["actual"], (int, float)) or p["model"].get("0.5") is None:
            continue
        bases = [x for x in M["selections"][p["project"]].instances.values() if x.node == "base"]
        got = [x.values.get(score) for x in bases]
        copy = st.mean(got) if got and all(isinstance(v, (int, float)) for v in got) else None
        rows.append((abs(p["actual"] - p["model"]["0.5"]),
                     None if p["baseline"].get("0.5") is None else abs(p["actual"] - p["baseline"]["0.5"]),
                     None if copy is None else abs(p["actual"] - copy)))
    copied = [r for r in rows if r[2] is not None]
    ratio = lambda rs: (median([r[2] for r in rs]) or 0) / copy_floor
    ci = interval(copied, ratio)
    print(f"{dataset} {score}: {k:.1f} points per unit raw; the measurement's median error {floor:.2f} points, the "
          f"copy's floor {copy_floor:.2f}")
    print(f"  {len(rows)} models: model {median([r[0] for r in rows]):.2f}, baseline "
          f"{median([r[1] for r in rows if r[1] is not None]):.2f}; each over its floor "
          f"{median([r[0] for r in rows]) / floor:.1f}x")
    if copied:
        print(f"  {len(copied)} with every base scored: copy {median([r[2] for r in copied]):.2f}, model "
              f"{median([r[0] for r in copied]):.2f}; the copy {ratio(copied):.1f}x its floor "
              f"({ci[0]:.1f} to {ci[1]:.1f}); twice or more: {'yes' if ci[0] >= MARK else 'no'}")


def report(label, pairs):
    """pairs [(the model's error, its floor)], one a project: the medians and the ratio's interval."""
    ratio = lambda ps: (median([e for e, _ in ps]) or 0) / (median([f for _, f in ps]) or float("inf"))
    ci = interval(pairs, ratio)
    print(f"  {label}: {len(pairs)} projects; the model {median([e for e, _ in pairs]):.4g}, the floor "
          f"{median([f for _, f in pairs]):.4g}; {ratio(pairs):.1f}x ({ci[0]:.1f} to {ci[1]:.1f}); twice or more: "
          f"{'yes' if ci[0] >= MARK else 'no'}")


def repeats(dataset, metric, step=None, run=None):
    import business
    from simulation import group, results
    M = business.load_model(dataset)
    saved = json.loads((results(dataset) / f"{run or f'evaluation-{metric}'}.json").read_text(encoding="utf-8"))
    projects = [p for p in saved["projects"] if isinstance(p["actual"], (int, float))
                and p["model"].get("0.5") is not None]
    by = {}
    for r in M["trace"]:
        if r.metric == metric and (step is None or r.step == step) and isinstance(r.value, (int, float)):
            by.setdefault((r.project, r.step), {}).setdefault(r.replicate, 0)
            by[(r.project, r.step)][r.replicate] += r.value
    within = {}
    for (i, s), reps in by.items():
        if len(reps) >= 2:
            within.setdefault(i, []).append(st.stdev(reps.values()) / math.sqrt(len(reps)))
    print(f"{dataset} {metric}{f' at {step}' if step else ''}: {len(within)} projects with replicates")
    if within:                                           # the floor of the project's value, its steps' floors added
        floor = {i: Z * math.sqrt(sum(f * f for f in fs)) for i, fs in within.items()}
        if projects and not (step and (saved.get("steps") or {}).get(step)):
            report("replicates", [(abs(p["actual"] - p["model"]["0.5"]), floor[p["project"]]) for p in projects
                                  if p["project"] in floor])
        else:                                            # a step named, or no projects kept: the step's typical ratio
                                                         # error, the whole project's holding the other steps too
            value = {i: st.mean(reps.values()) for (i, s), reps in by.items() if len(reps) >= 2}
            share = median([floor[i] / abs(value[i]) for i in floor if value.get(i)])
            got = ((saved.get("steps") or {}).get(step) or {}).get("typical", saved.get("typical") or {})
            typ = got.get("model")
            if not share:                                # most replicates agree exactly: no floor to divide by
                print(f"  the model's typical ratio error {typ:.4g}; the floor's share of the value is 0 (the "
                      f"replicates agree exactly on most projects), so the error is all beyond it")
                share = None
            if share:
                print(f"  the model's typical ratio error {typ:.4g}, the floor's share of the value {share:.4g}: "
                  f"{typ / share:.1f}x; twice or more: {'yes' if typ / share >= MARK else 'no'} (no interval: the "
                  f"saved run keeps no projects)")
    whole = {}                                           # every run's value from the trace, its steps' summed (a chain),
    for (i, s), reps in by.items():                      # for the spread: the saved run tests only a sample
        if group(i) != i:
            whole[i] = whole.get(i, 0) + st.mean(reps.values())
    groups = {}
    for i, y in whole.items():
        groups.setdefault(group(i), []).append(y)
    sd = {g: st.stdev(ys) for g, ys in groups.items() if len(ys) >= 3}
    pairs = [(abs(p["actual"] - p["model"]["0.5"]), Z * sd[group(p["project"])]) for p in projects
             if group(p["project"]) in sd]
    if pairs:
        report(f"seeds as projects ({len(sd)} groups of 3 or more runs)", pairs)


def rescored(score):
    """{model: [|change|]} between versions of UGI's table where the score and the model's test date both changed."""
    import importers.import_ugi as ugi
    column = next(c for c, m in ugi.SCORES.items() if m == score)
    last, changes = {}, {}
    for _, rows in ugi.versions():
        for n, r in rows.items():
            v, when = ugi.number(r.get(column)), r.get("Test Date")
            if v is None:
                continue
            if n in last and last[n][1] != when and last[n][0] != v:
                changes.setdefault(n, []).append(abs(v - last[n][0]))
            last[n] = (v, when)
    return changes


def rescorings(score):
    from simulation import results
    changes = rescored(score)
    each = [c / math.sqrt(2) for cs in changes.values() for c in cs[:1]]       # a model's first rescoring
    name = f"descriptors-on-{score.replace('/', '-')}.json"
    saved = json.loads((results("ugi") / name).read_text(encoding="utf-8"))
    errs = [abs(p["actual"] - p["model"]["0.5"]) for p in saved["projects"]
            if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None]
    floor = median(each)
    ci = interval(errs, lambda es: (median(es) or 0) / floor)
    print(f"ugi {score}: {len(changes)} models rescored with a new test date; a measurement's median error "
          f"{floor:.2f} (the change over root 2); the model's {median(errs):.2f} on {len(errs)} models: "
          f"{median(errs) / floor:.1f}x ({ci[0]:.1f} to {ci[1]:.1f}); twice or more: {'yes' if ci[0] >= MARK else 'no'}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    mode = args[2] if len(args) > 2 else None
    dataset, metric = args[0], args[1] if mode else args[1].replace("_", " ")     # DataDecide's names keep theirs
    section = f"{dataset} {args[1]}" + (f" {mode}" if mode else "") + (f" {opts['step']}" if "step" in opts else "")
    with across("noise-floor.txt", section, [f"llm-training {s}" for s in KEYS]):
        if mode == "repeats":
            repeats(dataset, metric, opts.get("step"), opts.get("run"))
        elif mode == "rescored":
            rescorings(metric)
        else:
            main(dataset, metric)
