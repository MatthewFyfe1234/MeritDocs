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
   cincinnati-fleet   (2026-12-23) the orders' estimated hours, which its downtime does not read (its labour hours
                  and cost do): the repair's, the commonest, and every kind's, against what it reads now; MLPerf
                  not, as it reads every descriptor it holds

   py -m testing.forecasting.new_descriptors <dataset>|all     writes the dataset's section of
                                                      data/prospectingclaude/new-descriptors.txt
   py -m testing.forecasting.new_descriptors <dataset> forward     the variants FORWARD names on the forward folds
   py -m testing.forecasting.new_descriptors <dataset> described [forward]     the descriptors added 2026-12-15 (DESCRIBED),
                                                      for sf-buildings, msha (hours), wahis and moodle (work)
   n=<projects>                                       leave-one-out on that many in place of N"""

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
    "cincinnati-fleet": ("downtime hours", {
        "now": (lambda M: M["uses"]["downtime hours"], []),
        "and the repair's estimated hours": (lambda M: M["uses"]["downtime hours"] | {("repair", "estimated hours")},
                                             []),
        "and every kind's estimated hours": (lambda M: M["uses"]["downtime hours"] | {
            (k, "estimated hours") for k in ("maintenance", "repair", "tires", "body", "new")}, []),
    }),
}


def every(*but):
    """What a dataset with no uses of its own reads, every descriptor and node, but those named."""
    return lambda M: ({(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors} | set(M["T"].nodes)) - set(but)


# The descriptors added 2026-12-15, saying what the work is (each importer says how it is read), against what is read
# now; all known when the project starts
SF_WORKS = ["kitchen", "bathroom", "windows and doors", "roof", "siding", "decks and stairs", "signs and awnings",
            "soft story", "structural", "partitions", "mechanical and electrical", "fire safety", "space added"]
SF_BUILDING = ["building age", "building area", "lot area"]
MSHA_WORK = ["mine employee hours", "mine parts worked", "miles from office"]
permit = lambda *names: [("permit", n) for n in names]
DESCRIBED = {
    "sf-buildings": ("days", {
        "now": (SF_NOW, []),
        "and the purpose": (SF_NOW + permit("purpose"), permit("purpose")),
        "and the kinds of work": (SF_NOW + permit(*SF_WORKS), []),
        "and the purpose and kinds of work": (SF_NOW + permit("purpose", *SF_WORKS), permit("purpose")),
        "and the change of use and units": (SF_NOW + permit("use changes", "units added"), permit("use changes")),
        "and the building's age and areas": (SF_NOW + permit(*SF_BUILDING), []),
        "and all of these": (SF_NOW + permit("purpose", "use changes", "units added", *SF_WORKS, *SF_BUILDING),
                             permit("purpose", "use changes")),
    }),
    "msha": ("hours", {
        "now": (MSHA_NOW, []),
        **{f"and the {f}": (MSHA_NOW + [("inspection", f)], []) for f in MSHA_WORK},
        "and all three": (MSHA_NOW + [("inspection", f) for f in MSHA_WORK], []),
    }),
    "wahis": ("days", {
        "now, without the outbreaks near": (every(("outbreak", "outbreaks near")), []),
        "and the outbreaks near": (every(), []),
        "without the protocol": (every(("outbreak", "protocol")), []),     # 2026-12-16: its gain, the country kept
    }),
    "moodle": ("work", {
        "now (nothing)": ([], []),
        "the description's words": ([("issue", "description words")], []),
        "code given": ([("issue", "code given")], []),
        "both": ([("issue", "description words"), ("issue", "code given")], []),
    }),
}


def read_now(metric, uses):
    """The model reading the uses given, a list or every()'s choice, for the metric."""
    return model(uses=lambda M: {**M["uses"], metric: set(uses(M) if callable(uses) else uses)})


def run(dataset, runs=RUNS, n=N):
    metric, variants = runs[dataset]
    M = business.load_model(dataset)
    kept = preparation.projects(M, preparation.settings(dataset))
    ids = [kept[k * len(kept) // n] for k in range(min(n, len(kept)))]
    runs = {}
    with others(ids):
        for name, (uses, fall) in variants.items():
            with contextlib.ExitStack() as stack:
                stack.enter_context(read_now(metric, uses))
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


def forward(dataset, given=RUNS):
    """The variants FORWARD names, or every one of those described, on the dataset's own forward folds (2026-11-28),
       each fold learning only from the records ended before it, so the long-running projects are missing from the
       past: does a leave-one-out gain hold there?"""
    metric, variants = given[dataset]
    runs = {}
    for name in FORWARD[dataset] if given is RUNS else variants:
        uses, fall = variants[name]
        with contextlib.ExitStack() as stack:
            stack.enter_context(read_now(metric, uses))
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


def main(which, *how):
    given = DESCRIBED if "described" in how else RUNS
    # n=<projects> (2026-12-30): fewer than N, where the whole holds over the suite's 2.5 GB cap (msha); the section
    # keeps its name, the count is in its text
    n = next((int(h.split("=", 1)[1]) for h in how if h.startswith("n=")), N)
    how = [h for h in how if not h.startswith("n=")]
    for dataset in given:
        if which in ("all", dataset):
            with across("new-descriptors.txt", " ".join([dataset, *how]), list(RUNS)):
                if "forward" in how:
                    forward(dataset, given)
                else:
                    run(dataset, given, n)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all", *sys.argv[2:])
