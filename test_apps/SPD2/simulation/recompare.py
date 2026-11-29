"""The comparisons on common projects redone from the saved runs (2026-11-29): six context explorations scored their
runs against a saved run with no context drawn on another sample (a rerun at the wrong per-fold limit, or one older
than the build), so they shared only 19-100 projects. Each context's own run stands; the
closing comparison (simulation.prospecting.common) is redone against the corrected run and replaces the old one in
the output. Forecasts nothing.

   py -m simulation.recompare      rewrites the six outputs' comparison sections"""

import contextlib
import io

from simulation import results
from simulation.prospecting import common

HEAD = "whole project: typical error, each run"
TARGETS = {
    ("bpic2012", "bpic-contexts.txt"): {"none": "evaluation-turnaround.json", **{
        k: f"evaluation-turnaround-{k}.json" for k in ("load", "agentday", "elapsed")},
        "last 30 days": "evaluation-turnaround-recent30.json"},
    ("bpic2012", "bpic-hour.txt"): {"none": "evaluation-turnaround.json", **{
        k: f"evaluation-turnaround-{k}.json" for k in ("hour", "hour-placebo0", "hour-placebo1", "hour-placebo2",
                                                       "hour-placebo3")}},
    ("wahis", "wahis-contexts.txt"): {"none": "evaluation-days-nocontext.json", "load": "evaluation-days-load.json",
                                      "last 180 days": "evaluation-days-recent180.json"},
    ("moodle", "moodle-contexts.txt"): {"none": "evaluation-turnaround-nocontext.json", **{
        k: f"evaluation-turnaround-{k}.json" for k in ("load", "agentday", "elapsed", "release")},
        "last 90 days": "evaluation-turnaround-recent90.json"},
    ("msha", "msha-contexts.txt"): {"none": "evaluation-days.json", "load": "evaluation-days-load.json",
                                    "last 90 days": "evaluation-days-recent90.json"},
    ("sf-buildings", "sf-contexts.txt"): {"none": "evaluation-days-nocontext.json", **{
        k: f"evaluation-days-{k}.json" for k in ("load", "elapsed", "holiday-us")},
        "last 90 days": "evaluation-days-recent90.json"},
    ("sf-buildings", "sf-context.txt"): (SF := {"none": "evaluation-days-nocontext.json", "month": "evaluation-days.json",
                                                "placebo": "evaluation-days-placebo.json"}),
    ("sf-buildings", "sf-placebos.txt"): {**SF, **{f"placebo{s}": f"evaluation-days-placebo{s}.json" for s in (1, 2, 3)}},
    ("sf-buildings", "sf-coarse.txt"): {**SF, "season": "evaluation-days-season.json",
                                        "month, fallback": "evaluation-days-month-fallback.json",
                                        "season, fallback": "evaluation-days-season-fallback.json"},
    ("mimic-iv", "mimic-discharge.txt"): {"ward whole": (MIMIC := "descriptors-on-duration.json"),
                                          "split at the discharge order": "evaluation-duration-discharge.json"},
    ("mimic-iv", "mimic-make.txt"): {"none": MIMIC, "make": "evaluation-duration-make.json"},
    ("mimic-iv", "mimic-makeprop.txt"): {"none": MIMIC, "make-propofol": "evaluation-duration-make-propofol.json"},
    ("mimic-iv", "mimic-hourband.txt"): {"none": MIMIC, "hour-band": "evaluation-duration-hour-band.json",
                                         "hour-band-placebo": "evaluation-duration-hour-band-placebo.json"},
    ("mimic-iv", "mimic-pooled.txt"): (POOLED := {"everyone's": MIMIC, "mixed": "evaluation-duration-pooled.json",
                                                  "own only": "evaluation-duration-own.json"}),
    ("mimic-iv", "mimic-own.txt"): POOLED,
    ("moodle", "moodle-month.txt"): {"none": "evaluation-turnaround-nocontext.json", **{
        k: f"evaluation-turnaround-{k}.json" for k in ("month", "month-placebo", "week", "week-placebo")}},
}


def main():
    for (dataset, name), runs in TARGETS.items():
        path = results(dataset) / name
        lines = path.read_text(encoding="utf-8").splitlines()
        cut = max(k for k, line in enumerate(lines) if HEAD in line)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            common(dataset, runs)
        kept = "\n".join(lines[:cut]).rstrip("\n")
        path.write_text(kept + "\n" + buf.getvalue().rstrip("\n").lstrip("\n").join(["\n", "\n"]), encoding="utf-8")
        print(f"== {dataset} {name}\n{buf.getvalue().strip()}", flush=True)


if __name__ == "__main__":
    main()
