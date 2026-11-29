"""Product detail the sources held and the specifications left out (added 2026-11-27): does it sharpen the forecast?
Leave-one-out (simulation.window.others) on N projects evenly spaced, each variant of what the forecast reads scored
on the projects every variant forecast, a categorical descriptor with the fallback (simulation.hooks.
descriptor_fallback: where its value has no past, forecast without it; the whole-project baseline also where fewer
than LEAST past projects match, as a context falls back, so its reference classes are not two or three projects).

   moodle         the issue's components (nodes, their count; and their names), the story points (on the 5% of
                  issues estimated), against what it reads now (nothing)
   msha           each field of the violations cited (the standard's group, likelihood, injury, negligence, the
                  citation's type), one at a time and all, against what it reads now; read back, the violations
                  cited during the inspection, so an upper bound for the steps after it
   scales         the case's parties (plaintiffs, defendants, counted) and the amount demanded, numerical, one at a
                  time and all, against what it reads now (the sub-category repeats the case type; class actions 2)
   sf-buildings   each field the permit states at filing (proposed construction type, occupancy, use, structural
                  notification, ADU), one at a time and all, against the five descriptors it reads now
   mimic-iv       what is known at arrival (2026-11-28): the patient's prior admissions, dependence on dialysis on
                  an earlier stay, the condition's lab at arrival (creatinine for renal failure, lactate for sepsis,
                  where drawn), one at a time and all, against what it reads now

   py -m simulation.new_descriptors <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/new-descriptors.txt
   py -m simulation.new_descriptors <dataset> forward     the variants FORWARD names on the forward folds"""

import contextlib
import sys

import business
import preparation
from simulation import across, evaluation
from simulation.hooks import descriptor_fallback
from simulation.prospecting import model, pct, two
from simulation.window import others

N = 500
LEAST = 20                                       # the baseline drops a new categorical descriptor below this many matches
SF_NOW = [("permit", "permit type"), ("permit", "owner builder"), ("permit", "estimated cost"), ("permit", "stories"),
          ("permit", "units"), "permit", "start", "foundation", "frame", "close"]
SF_NEW = ["construction type", "occupancy", "use", "structural notification", "ADU"]
MSHA_NOW = [("inspection", "mine type"), ("inspection", "commodity"), ("inspection", "employees"),
            ("inspection", "active sections"), ("violation", "significant and substantial"), "inspection", "violation"]
MSHA_NEW = ["standard", "likelihood", "injury", "negligence", "citation type"]
SCALES_NOW = [("resolution", d) for d in ("case type", "origin", "jury demand", "pro se plaintiff")] + [
    "resolution", "plaintiff", "defence", "rulings", "settlement-concern", "dismissal-opposition", "judgment-opposition",
    "answered", "dismissal-motion", "judgment-motion", "dismissal-ruling", "judgment-ruling", "conference"]
MIMIC_NOW = [("patient", "age"), ("patient", "admission"), ("patient", "billing group"), ("patient", "weight"),
             ("bypass", "grafts"), "patient", "chest", "bypass", "kidneys", "renal-failure", "whole-body", "sepsis",
             "care", "ventilation", "emergency", "early-ward", "intensive", "wards", "discharge-planning"]
MIMIC_SEVERITY = [("creatinine-at-arrival", "creatinine"), ("lactate-at-arrival", "lactate")]
# dataset: (metric, {variant: (uses, the categorical descriptors given the fallback)})
RUNS = {
    "moodle": ("turnaround", {
        "now (nothing)": ([], []),
        "components counted": (["component"], []),
        "components named": (["component", ("component", "component")], [("component", "component")]),
        "story points": ([("issue", "story points")], []),
        "components named and story points": (["component", ("component", "component"),
                                                ("issue", "story points")], [("component", "component")]),
    }),
    "msha": ("days", {
        "now": (MSHA_NOW, []),
        **{f"and the violations' {f}": (MSHA_NOW + [("violation", f)], [("violation", f)]) for f in MSHA_NEW},
        "and all five": (MSHA_NOW + [("violation", f) for f in MSHA_NEW], [("violation", f) for f in MSHA_NEW]),
    }),
    "scales": ("duration", {
        "now": (SCALES_NOW, []),
        **{f"and the {f}": (SCALES_NOW + [("resolution", f)], []) for f in ("plaintiffs", "defendants", "demanded")},
        "and all three": (SCALES_NOW + [("resolution", f) for f in ("plaintiffs", "defendants", "demanded")], []),
    }),
    "sf-buildings": ("days", {
        "now": (SF_NOW, []),
        **{f"and {f}": (SF_NOW + [("permit", f)], [("permit", f)]) for f in SF_NEW},
        "and all five": (SF_NOW + [("permit", f) for f in SF_NEW], [("permit", f) for f in SF_NEW]),
    }),
    "mimic-iv": ("duration", {
        "now": (MIMIC_NOW, []),
        "and prior admissions": (MIMIC_NOW + [("patient", "prior admissions")], []),
        "and on dialysis": (MIMIC_NOW + [("patient", "on dialysis")], [("patient", "on dialysis")]),
        "and the lab at arrival": (MIMIC_NOW + MIMIC_SEVERITY, []),
        "and all": (MIMIC_NOW + [("patient", "prior admissions"), ("patient", "on dialysis")] + MIMIC_SEVERITY,
                    [("patient", "on dialysis")]),
    }),
}


def run(dataset):
    metric, variants = RUNS[dataset]
    M = business.load_model(dataset)
    kept = preparation.projects(M, preparation.settings(dataset))
    ids = [kept[k * len(kept) // N] for k in range(min(N, len(kept)))]
    runs = {}
    with others(ids):
        for name, (uses, fall) in variants.items():
            with contextlib.ExitStack() as stack:
                stack.enter_context(model(uses=lambda M, u=uses: {**M["uses"], metric: set(u)}))
                for d in fall:                           # each its own fallback, nested
                    stack.enter_context(descriptor_fallback(d, least=LEAST))
                e = evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)
            runs[name] = {p["project"]: p for p in e["projects"] if p["model"][0.5] is not None}
            print(f"  {name} done, {len(runs[name])} forecast", flush=True)
    shared = sorted(set.intersection(*(set(r) for r in runs.values())))
    print(f"{dataset} {metric}, leave-one-out on {len(ids)}; on the {len(shared)} every variant forecast, typical error"
          f" (share over at r 0.8):")
    for name, r in runs.items():
        s = evaluation.scores([{"actual": r[i]["actual"], "model": r[i]["model"], "baseline": r[i]["baseline"]}
                               for i in shared], evaluation.RS)
        print(f"  {name}: model {pct(s['typical']['model'])} ({two(s['summary'][0.8]['model'])}), baseline"
              f" {pct(s['typical']['baseline'])} ({two(s['summary'][0.8]['baseline'])})")


FORWARD = {"sf-buildings": ["now", "and use", "and all five"]}


def forward(dataset):
    """The variants FORWARD names on the dataset's own forward folds (2026-11-28), each fold learning only from the
       records ended before it, so the long-running projects are missing from the past: does a leave-one-out gain
       hold there?"""
    metric, variants = RUNS[dataset]
    runs = {}
    for name in FORWARD[dataset]:
        uses, fall = variants[name]
        with contextlib.ExitStack() as stack:
            stack.enter_context(model(uses=lambda M, u=uses: {**M["uses"], metric: set(u)}))
            for d in fall:
                stack.enter_context(descriptor_fallback(d, least=LEAST))
            e = evaluation.evaluation(dataset, metric=metric, contexts=False)
        runs[name] = {p["project"]: p for p in e["projects"] if p["model"][0.5] is not None}
        print(f"  {name} done, {len(runs[name])} forecast", flush=True)
    shared = sorted(set.intersection(*(set(r) for r in runs.values())))
    print(f"{dataset} {metric}, forward folds; on the {len(shared)} every variant forecast, typical error (share over "
          f"at r 0.8):")
    for name, r in runs.items():
        s = evaluation.scores([{"actual": r[i]["actual"], "model": r[i]["model"], "baseline": r[i]["baseline"]}
                               for i in shared], evaluation.RS)
        print(f"  {name}: model {pct(s['typical']['model'])} ({two(s['summary'][0.8]['model'])}), baseline"
              f" {pct(s['typical']['baseline'])} ({two(s['summary'][0.8]['baseline'])})")


def main(which, how=None):
    for dataset in RUNS:
        if which in ("all", dataset):
            key = f"{dataset} forward" if how == "forward" else dataset
            with across("new-descriptors.txt", key, list(RUNS)):
                forward(dataset) if how == "forward" else run(dataset)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all", sys.argv[2] if len(sys.argv) > 2 else None)
