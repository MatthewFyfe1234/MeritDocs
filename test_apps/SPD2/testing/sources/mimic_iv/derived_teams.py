"""Does the derived process predict who acts? (2026-12-01) The model's claim that a selection necessitates steps, tested
on mimic-iv-hospital without timing: for each admission, the teams its derived process brings (business.structure
.derivation.derive, each step's job's team) against the teams the data shows acting in it, by events only that team
makes:

   Emergency medicine          a transfer through the emergency department (hosp/transfers)
   Critical care               a transfer to an ICU (hosp/transfers)
   a service's team            the service taking the patient on (hosp/services, teams_to_sql.SERVICES)
   Laboratory medicine         a lab test run (the importer's quantities: hosp/labevents)
   Inpatient care              a dose given on a ward (the importer's quantities: hosp/emar)
   Diagnostic radiology        a radiology order (the importer's events: hosp/poe)
   Pharmacy                    a prescription (the importer's events: hosp/prescriptions)

For each team: of the admissions it is derived for, the share it acts in (precision), and of those it acts in, the
share it is derived for (recall); a team the data cannot show acting is not scored.

   py -m testing.sources.mimic_iv.derived_teams [taken-on]      writes data/mimic-iv-hospital/prospectingclaude/
                                                           derived-teams.txt, or derived-teams-taken-on.txt

   taken-on (2026-12-01): what a corrected mapping would buy, the hospital model left as it is: a team that takes
   patients on (one with a "Care coordination > Expected: <team> > Taken on" node in the tree) derived for an admission
   only where that node is reached, so a line, an ECG or a blood test no longer brings Critical care, Cardiology or
   Haematology by itself."""

import contextlib
import json
import sys
from collections import Counter, defaultdict

import business
from business.structure.derivation import derive
from simulation import results
from testing.sources.mimic_iv.roles_scope import HOSPITAL, table

DATASET = "mimic-iv-hospital"


def acted(wanted):
    """{hadm: teams the data shows acting}."""
    sys.path.insert(0, str(HOSPITAL))
    from teams_to_sql import SERVICES
    source = business.DATA / DATASET / "source"
    q = json.loads((source / "quantities.json").read_text(encoding="utf-8"))
    more = json.loads((source / "more.json").read_text(encoding="utf-8"))
    out = defaultdict(set)
    for r in table("hosp/transfers"):
        if r["hadm_id"] in wanted:
            if r["careunit"].startswith("Emergency"):
                out[r["hadm_id"]].add("Emergency medicine")
            if any(w in r["careunit"] for w in ("Intensive Care", "ICU", "CCU")):
                out[r["hadm_id"]].add("Critical care")
    for r in table("hosp/services"):
        if r["hadm_id"] in wanted and r["curr_service"] in SERVICES:
            out[r["hadm_id"]].add(SERVICES[r["curr_service"]][0])
    for h in wanted:
        if q["tests"].get(h):
            out[h].add("Laboratory medicine")
        if q["doses"].get(h):
            out[h].add("Inpatient care")
        kinds = more["agents"].get(h, {})
        if kinds.get("order:Radiology"):
            out[h].add("Diagnostic radiology")
        if kinds.get("prescription"):
            out[h].add("Pharmacy")
    return out


def main(taken_on=False):
    M = business.load_model(DATASET)
    jobs = {j["id"]: j["name"] for j in json.loads((business.dataset_dir(DATASET) / "master_process.json").read_text(
        encoding="utf-8"))["jobs"]}                       # "<job> (<team>)"
    team_of = {s.id: jobs[s.job].rsplit("(", 1)[1].rstrip(")") for s in M["G"].steps.values()}
    wanted = set(M["selections"])
    shown = acted(wanted)
    scored = {t for ts in shown.values() for t in ts}
    derived = {h: {team_of[s] for s in derive(M["selections"][h], M["mu"], M["G"]).steps} & scored for h in wanted}
    if taken_on:                                          # a coordinating team only where it takes the patient on
        T = M["T"]
        parent = {c: p for p, c in T.relations}
        coordinating = {}                                 # team: the id of its Taken on node
        for n, x in T.nodes.items():
            up = T.nodes.get(parent.get(n, ""))
            if x.name == "Taken on" and up is not None and up.name.startswith("Expected: "):
                coordinating[up.name[len("Expected: "):]] = n
        for h in wanted:
            mine = {x.node for x in M["selections"][h].instances.values()}
            derived[h] = {t for t in derived[h] if t not in coordinating or coordinating[t] in mine}
    both, only_derived, only_acted = Counter(), Counter(), Counter()
    for h in wanted:
        d, a = derived[h], shown.get(h, set())
        for t in d & a:
            both[t] += 1
        for t in d - a:
            only_derived[t] += 1
        for t in a - d:
            only_acted[t] += 1
    print(f"{DATASET}: the teams each admission's derived process brings"
          f"{', a coordinating team only once taken on,' if taken_on else ''} against those the data shows acting, "
          f"{len(wanted)} admissions; precision (derived and acted, of derived), recall (of acted)")
    for t in sorted(scored, key=lambda t: -(both[t] + only_acted[t])):
        d, a = both[t] + only_derived[t], both[t] + only_acted[t]
        print(f"  {t:32} derived {d:5}, acted {a:5}: precision {both[t] / d if d else 0:.2f}, "
              f"recall {both[t] / a if a else 0:.2f}")
    n = sum(both.values())
    print(f"  over all teams: precision {n / (n + sum(only_derived.values())):.2f}, "
          f"recall {n / (n + sum(only_acted.values())):.2f}")
    # by case type (2026-12-02): where the links over- or under-bring, so which to judge
    source = business.DATA / DATASET / "source"
    of = {h: a["type"] for h, a in json.loads((source / "events.json").read_text(encoding="utf-8"))
          ["admissions"].items()}
    print("  by case type: precision, recall, and the team most often derived without acting")
    for t in sorted(set(of.values())):
        hs = [h for h in wanted if of.get(h) == t]
        b = sum(len(derived[h] & shown.get(h, set())) for h in hs)
        d = sum(len(derived[h]) for h in hs)
        a = sum(len(shown.get(h, set())) for h in hs)
        extra = Counter(x for h in hs for x in derived[h] - shown.get(h, set())).most_common(1)
        print(f"    {t[:45]:45} {len(hs):5}: precision {b / d if d else 0:.2f}, recall {b / a if a else 0:.2f}"
              + (f"; most over-brought {extra[0][0]} ({extra[0][1]})" if extra else ""))


if __name__ == "__main__":
    from simulation.prospecting import Tee
    taken_on = "taken-on" in sys.argv[1:]
    with open(results(DATASET) / ("derived-teams-taken-on.txt" if taken_on else "derived-teams.txt"), "w",
              encoding="utf-8") as out, contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main(taken_on)
