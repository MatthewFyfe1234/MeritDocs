# SCALES: federal court cases (sample)

Source: the SCALES open knowledge graph (Systematic Content Analysis of Litigation EventS), queried through its SPARQL
endpoint `https://apps.okn.us/scales/sparql` (registry: https://registry.okn.us/registry/kgs/scales/). Query access
only: there is no dump, so this is a sample, pulled by `scales_pull.py` (project root) on 2026-10-21. Licence: not
stated on the registry page. Party names of individuals are anonymised in the source (e.g. "filed by BCA06C8").

## `ilnd-442-employment-2015-closed/`

Every closed civil case in the US District Court for the Northern District of Illinois (`ilnd`) of case type
442 Employment (civil rights: employment discrimination), filed from 2015, with docket entries: 2,169 cases.

| File | One row per |
|---|---|
| `cases.csv` | case: court, docket id, category, case type, jurisdiction, status, start and end dates, statute |
| `case_properties.csv` | literal property of a case (long form), including the FJC Integrated Database fields (`Idb*`: disposition, procedural progress, judgment, jury ...) |
| `case_labels.csv` | event label on a case (SCALES ontology: motion_to_dismiss, settlement, trial_jury ...) |
| `docket_entries.csv` | docket entry: sequence, administrative number, date (day), text |
| `entry_labels.csv` | event label on a docket entry |
| `entry_references.csv` | entry pointing at an earlier one (a response, a joinder ...) |
| `judges.csv` | judge on a case: role (assigned, referred ...), name, disambiguated judge across cases |
| `parties.csv` | party: side (initiating, defendant, other), role, name |
| `lawyers.csv` | lawyer of a party: name, disambiguated counsel, firm, disambiguated firm |

What it gives: dated, typed steps (docket entries with labels), links between steps, the judge and the parties'
lawyers and firms (each disambiguated across cases). What it doesn't: times of day (dates only), or who filed an entry
as a structured link (it is in the entry text: "... filed by Plaintiffs ...").
