"""MIMIC-IV, the whole stay's duration on the 500 stays of descriptors-on-duration.json (both kinds of descriptor, no
   context), each run a context or a change of the forecast, scored on common stays against that run (simulation.
   prospecting's tasks mimic-...; each its own process, run side by side).

   agent        the attributed caregiver at each step (its first record's) as context, with the fallback
   hour         the hour each step became ready, with the fallback
   make         the ventilator's make (charted most in the admission) at ventilation, with the fallback
   propofol     the propofol dose at ventilation, in thirds, none where not given
   makeprop     the make and the propofol third together
   pooled       each caregiver's own records mixed with everyone's, own's share h / (h + 20)
   reference    the whole-stay baseline matching on the nodes selected, and on the case type alone
   transfer     a case type forecast from the steps shared with the other types (simulation.transfer)

   Each context with and without the descriptors, and its tie to them: simulation.coupled, from the labels here."""

from collections import defaultdict

import business
from simulation import contexting, hooks, transfer
from simulation.contexting import explore
from simulation.hooks import forecasting
from simulation.prospecting import common, evaluate, model

NONE = "descriptors-on-duration.json"
K = 20


first_records = lambda M: contexting.first_records(M, "duration")
agent_labels = lambda M: contexting.labels(M, "duration", "agent")
hour_labels = lambda M: contexting.labels(M, "duration", "hour")


def make_labels(M):
    from simulation.mimic_iv.source import tool_entries
    import polars as pl
    e = tool_entries().filter(pl.col("name") == "ventilator type")
    top = (e.group_by(["hadm_id", "value"]).len().sort("len", descending=True).group_by("hadm_id").first())
    by_hadm = {int(h): v for h, v in zip(top["hadm_id"], top["value"])}
    return {(p, s): by_hadm.get(int(p.rsplit("-", 1)[1]), "unknown")
            for (p, s) in first_records(M) if s == "ventilate"}


def propofol_labels(M):
    dose = {r.project: r.value for r in M["trace"] if r.step == "ventilate" and r.metric == "propofol dose"
            and isinstance(r.value, (int, float))}
    vs = sorted(dose.values())
    low, high = vs[len(vs) // 3], vs[2 * len(vs) // 3]
    band = lambda v: "low" if v < low else "mid" if v < high else "high"
    return {(p, s): band(dose[p]) if p in dose else "none" for (p, s) in first_records(M) if s == "ventilate"}


def run(name, build):
    """The context with the fallback, against the run with the descriptors and no context."""
    M = business.load_model("mimic-iv")
    explore("mimic-iv", "duration", "hours", None, NONE, [], labels={name: build(M)})


def agent():
    run("agent", agent_labels)


def hour():
    run("hour-ready", hour_labels)


def hourband():
    """The hour each step became ready in four bands (night 0-6, morning 7-12, afternoon 13-18, evening 19-23), with
       the fallback, so a step of about 100 stays is split four ways rather than 24, and a placebo: the bands
       shuffled among each step's own stays."""
    import random
    M = business.load_model("mimic-iv")
    band = lambda h: "night" if h < 7 else "morning" if h < 13 else "afternoon" if h < 19 else "evening"
    real = {k: band(int(h)) for k, h in hour_labels(M).items()}
    by_step, fake, rng = defaultdict(list), {}, random.Random(0)
    for k in real:
        by_step[k[1]].append(k)
    for keys in by_step.values():
        values = [real[k] for k in keys]
        rng.shuffle(values)
        fake.update(zip(keys, values))
    explore("mimic-iv", "duration", "hours", None, NONE, [], labels={"hour-band": real, "hour-band-placebo": fake})


def make():
    run("make", make_labels)


def propofol():
    run("propofol", propofol_labels)


def makeprop():
    def both(M):
        m, p = make_labels(M), propofol_labels(M)
        return {k: f"{m[k]}|{p.get(k, 'none')}" for k in m}
    run("make-propofol", both)


def service_labels(M):
    """The service holding the patient (hosp/services: medicine, cardiac surgery...) when each step began."""
    from simulation.mimic_iv.source import read
    s = read("hosp/services", ["hadm_id", "transfertime", "curr_service"])
    by = defaultdict(list)
    for h, t, v in zip(s["hadm_id"], s["transfertime"], s["curr_service"]):
        by[int(h)].append((str(t), v))
    for v in by.values():
        v.sort()
    out = {}
    for (p, st), r in first_records(M).items():
        held = [v for t, v in by.get(int(p.rsplit("-", 1)[1]), []) if t[:19] <= str(r.time)[:19]]
        out[(p, st)] = held[-1] if held else "?"
    return out


def service():
    run("service", service_labels)


def discharge():
    """The model with the ward split at the discharge order (importers.import_mimic.split_discharge): each part's
       length, then the evaluation, against the run before the split on common stays."""
    import statistics as st
    M = business.load_model("mimic-iv")
    for s in ("ward", "discharge"):
        v = sorted(r.value for r in M["trace"] if r.step == s and r.metric == "duration")
        print(f"{s}: {len(v)} stays, median {st.median(v):.1f} h, quartiles {v[len(v) // 4]:.1f} / "
              f"{v[3 * len(v) // 4]:.1f} h")
    evaluate("mimic-iv", "evaluation-duration-discharge", "duration", None, contexts=False)
    common("mimic-iv", {"ward whole": NONE, "split at the discharge order": "evaluation-duration-discharge.json"})


def agenthour():
    """The caregiver and the half of the day the step began in (day 7-19, night) together, with the fallback."""
    def both(M):
        a, h = agent_labels(M), hour_labels(M)
        return {k: f"{a[k]}|{'day' if 7 <= int(h[k]) < 19 else 'night'}" for k in a}
    run("agent-daynight", both)


def own():
    pooled(alone=True)


def pooled(alone=False):
    """Each step forecast from everyone's records and from the caregiver's own, mixed with own's share h / (h + K),
       h the caregiver's past stays at the step; a caregiver with none, everyone's alone. With alone, the
       caregiver's own records only wherever there are any."""
    name = "evaluation-duration-own" if alone else "evaluation-duration-pooled"
    with forecasting(hooks.pooled(agent_labels(business.load_model("mimic-iv")), "duration", K, alone)):
        evaluate("mimic-iv", name, "duration", None, contexts=False)
    common("mimic-iv", {"everyone's": NONE, "mixed": "evaluation-duration-pooled.json",
                        "own only": "evaluation-duration-own.json"})


def reference(which):
    """The baseline column only: matching on the nodes selected, or on the case type alone."""
    def run():
        known = {"patient", "chest", "bypass", "kidneys", "renal-failure", "whole-body", "sepsis"}   # at admission
        uses = {"nodes": lambda M: {"duration": set(M["T"].nodes)},
                "admission": lambda M: {"duration": known | {("bypass", "grafts")}},
                "type": lambda M: {"duration": {("patient", "billing group")}}}[which]
        with model(uses=uses):
            evaluate("mimic-iv", f"evaluation-duration-reference-{which}", "duration", None, contexts=False)
        common("mimic-iv", {"nodes and descriptors": NONE, which: f"evaluation-duration-reference-{which}.json"})
    return run


TYPES = {"sepsis": "Septicemia or severe sepsis", "renal": "Renal failure", "bypass": "Coronary bypass"}


def transferred(short, mixed=False):
    def run():
        transfer.KS, transfer.TESTED, transfer.MIX = (2, 10, 100), 200, mixed
        transfer.transfer("mimic-iv", "patient.billing group", "duration", TYPES[short])
    return run
