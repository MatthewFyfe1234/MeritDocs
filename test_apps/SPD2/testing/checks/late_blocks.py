"""The forward test's last blocks (2026-12-21). Every importer keeps finished work only, so a block filed shortly before
the data end holds only the projects that finished by then, the quick ones: its tested projects lean short, whatever the
past they are forecast from (testing.forecasting.settled takes the same window out of the past). Here the saved main evaluation's
projects are split by their block: settled where the block ended at least the 90th percentile of the projects' spans
(filing to last end) before the last record, late otherwise. The spans are the finished projects', themselves short of
the true ones, so the split errs towards calling a block settled.

For each part: the projects filed a block (fewer late, where long ones were dropped), the median actual, and the model's
and the baseline's typical error, ratio error and over at r 0.8, on the projects both forecast. No forecast is rerun.

   py -m testing.checks.late_blocks <dataset>|all     writes the dataset's section of data/prospectingclaude/late-blocks.txt"""

import sys
from datetime import date, timedelta

import business
import preparation
from simulation import Outdated, across, saved_runs
from simulation.progress import Progress
from simulation.running_bound import RUNS, cutoff
from simulation.scoring import beyond, error, median, ratio_error

Q = 0.9
CONTEXTS = {"moodle", "sf-buildings", "lade"}            # whose main run is saved with contexts on: read the run without


def next_block(start, given):
    f = given["folds"]
    if f.get("days"):
        return start + timedelta(days=f["days"])
    months = f.get("months", 6)
    k = start.month - 1 + months
    return date(start.year + k // 12, k % 12 + 1, 1)


def part(label, ps, lines):
    both = [p for p in ps if p["model"].get("0.5") is not None and p["baseline"].get("0.5") is not None]
    if not both:
        lines.append(f"  {label}: {len(ps)} tested, none both forecast")
        return
    show = lambda kind: (f"{median([error(p['actual'], p[kind]['0.5']) for p in both]):.0%}, "
                         f"{median([ratio_error(p['actual'], p[kind]['0.5']) for p in both]):.0%}, "
                         f"{sum(beyond(p['actual'], p[kind]['0.8']) for p in both) / len(both):.2f}")
    lines.append(f"  {label}: {len(both)} both forecast of {len(ps)}, median actual "
                 f"{median([p['actual'] for p in both]):.4g}; model {show('model')}; baseline {show('baseline')}")


def main(dataset):
    metric, _ = RUNS[dataset]
    name = f"evaluation-{metric}{'-nocontext' if dataset in CONTEXTS else ''}.json"
    try:
        run = saved_runs(dataset, [name])[name]
    except Outdated as e:
        print(f"{dataset}: not read, {e}")
        return
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    times = preparation.step_times(M)
    first, last = {}, {}
    for (p, _), (s, e) in times.items():
        first[p] = min(first.get(p, s), s)
        last[p] = max(last.get(p, e), e)
    end = max(last.values()).date()
    spans = sorted((last[p] - first[p]).days for p in first)
    span = spans[min(len(spans) - 1, int(Q * len(spans)))]
    filed = preparation.filed(M)
    blocks = {}
    for p in run["projects"]:
        blocks.setdefault(p["fold"], []).append(p)
    lines = [f"{dataset} {metric} ({name}): the last record {end}, the {Q:.0%} span {span} days; a block settled where "
             f"it ended by {end - timedelta(days=span)}. Typical error, ratio error, over at r 0.8"]
    settled, late, filings = [], [], {"settled": [], "late": []}
    for fold in sorted(blocks, key=lambda f: cutoff(f, given)):
        a = cutoff(fold, given)
        b = next_block(a, given)
        side = "settled" if b + timedelta(days=span) <= end else "late"
        (settled if side == "settled" else late).extend(blocks[fold])
        filings[side].append(sum(a <= d < b for d in filed.values()))
    for side, ps in (("settled", settled), ("late", late)):
        n = filings[side]
        part(f"{side} ({len(n)} blocks, {median(n) if n else 0:.0f} filed a block)", ps, lines)
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    which = sys.argv[1]
    every = list(RUNS)
    chosen = [d for d in every if which in ("all", d)]
    bar = Progress("late blocks", len(chosen))
    for d in chosen:
        with across("late-blocks.txt", d, every):
            main(d)
        bar.step()
