# New York parks capital projects: rationale of the master

How the master is formed and why (importers/import_nyc_parks.py). Basis M2: the steps and their order are the phases the Capital Project Tracker dates, each between two of its dates, in the order the city's capital process sets. Sources in source/SOURCES.md. Where the records depart from that order, that is a finding, not a reason to change the importer.

## Steps

- Design: from the design's start to its completion, by NYC Parks' designers or its consultants. Median 395 days.
- Procure: from the procurement's start to its completion, the construction contract bid, awarded and registered: NYC Parks counts procurement complete when the contract is registered with the Comptroller, who has 30 days from its filing or it is deemed registered (City Charter s 328; 14.3 days on average in 2021). Median 365 days. It starts the month the design ends on 82% of projects.
- Start work: from the contract's registration to the construction's start, the notice to proceed and the contractor's mobilising. Median 61 days, 0 on 11%; 36% within a month, 30% over three. Until 2026-12-18 read as the registration (Register and start); the tracker's own phases put the registration in Procure.
- Construct: from the construction's start to its completion, by the contractor. Median 365 days.
- The tracker's dates all fall on the first of a month, so each step is known to about a month either way.

## Jobs

- Designer (design), Tendering and award (procure, the registration with it, the Comptroller's review a part of the contract's), Contractor (start work, construct): skills, not the offices that hold them.
- Start work is the Contractor's, though the notice to proceed is the agency's: mostly the mobilising, by its length, and the tracker does not date the two apart. The step is kept whole, as splitting it would make steps with no records.
- No components for a job to cross, so the jobs add little to the steps: the parks cannot test jobs, nor a process derived from the selection, only the forecast of four fixed phases from descriptors and parts.
- No agent is named: not the designer, the contractor or the procurement staff. Each project names a liaison, one of 8 over the 1,444, kept out of the model as a named person.

## Specification

- The project as the tracker states it: borough (Several where it names more than one, Citywide where it says so), who funded it, the funding, the sites, the park's type, subtype, waterfront and acres; its parts, the kinds of work.
- The kinds of work, each a part (child node) where the title or the summary names it (the importer's WORK): playgrounds, trees and planting, buildings, fields and courts, paths and structures, pools and beaches. A project naming none of them (187, 11%) has no part, as what is missing is not a kind of work: only the project's own descriptors inform it. 19% of projects have two or more, a playground with a field (81) or a building (72) most often. Each part brings all four steps, as the tracker dates only the whole project's phases: the forecast matches a project with those of the same parts and counts them, but the process is the same for every project, so the parks test the descriptors and parts, not a process derived from the selection. (The shares of parts above are the title's alone, before the summary was read.)
- The buildings part's age: years from the median construction year of its parks' structures (Parks Structures) to the year the work began, counting only those built before it, so a building the project put up does not count. On 301 of the 341 projects with a buildings part, a median 76 years. On the part, as only a project working on buildings works on them.
- Funders grouped (FUNDERS): the mayor alone (37%), elected officials alone, the City Council and the borough presidents (23%), the two together (23%), with federal, state or private money (17%).
- Funding in dollars, where the tracker gives a sum (99%); a band (Less than $1 million) is left unset. It is the project's total, and the tracker keeps only the latest: if it grew as a project ran long it carries the outcome into every phase's forecast. When it was set is not recorded, so it is tried with and without (`model_trials nyc-parks without=funding`) before it is trusted. Funders are the latest likewise, money added mid-project showing in both, and are tried the same way (`without=funders`).
- Sites: the parks the project works in, one row each in the tracker (one on 91%). The park's type and acres from the parks properties, joined by the park's number; Several where the parks differ in type; unset where no park is matched (14%). The parks are today's, so a project may have added what they count.
- The days the agency projected for each phase (planned design, procure and construct days), each informing its own phase, but not read by the forecasts (uses): they are standard lengths (a year's design on 29% of projects, nine months' procurement on 61%, a year's construction on 48%), and the tracker keeps only the latest, which may have been revised during the phase: construction's projected completion is the actual one on 26% of projects, design's 17%, procurement's 8%. Against them, design ran a median 1.11 times its plan, procurement 1.44, construction 1.00 (64%, 71% and 30% over).

## Metrics

- Days, each step's length.
- Acceptable after, the works' outcome (2026-12-18): the share of the project's parks' inspections rated acceptable overall in the year after the construction's completion, recorded at Construct, from the parks inspections (inspections.csv, 154,388 since 1999) by inspectors who did not build the works. Rated inspections only (acceptable or unacceptable, not unrated), none of a site closed or under construction except where the rest was rated; a zone's inspection counted as its park's. 1,219 projects, a median 5 inspections; 86% acceptable on average, all acceptable on 45%.
- Acceptable before, the same share in the year before the construction's start, a descriptor read by Construct alone for that metric: 1,223 projects, 81% on average.
- Clean after and clean before, the same from the inspections' cleanliness rating (2026-12-18): 1,219 projects after.
- Limits: the rating is the whole park's, so the after ratings read the project's own work only where it is most of the park, small parks and playgrounds; results are to be read by acres or sites. It follows the park's upkeep as well as the works, cleanliness most; 45% all acceptable leaves little room above.

## Arcs

- Funded project → Design → Procure → Start work → Construct → completed works, a single chain, every project taking each arc: the capital budget (City Charter ch 9), the contract documents bid under the Procurement Policy Board rules, the contract registered (Charter s 328) before the notice to proceed, the site taken over (NYC Parks, How We Build Parks).

## Left out

- A project's phases not yet finished: a phase is a record once the tracker has moved the project past it, so the unfinished projects' finished phases are kept (330 projects, 2026-12-18; before, the 756 unfinished were left out whole, leaving the past to the quicker projects). 1,774 projects, 1,444 with every phase; the whole project is scored on those alone. 545 have no phase finished. A project finished before the tracker began is not in it, so the early years hold the long projects only: the forecasts use those begun from 2013 (preparation).
- A phase ending before it began, the record alone, the project's other phases kept: start work 102 (the construction starting before the contract is registered), procure 19, design 4, construct 4. The dates fall on the first of a month, but only 17 of start work's are within a month, so most are not rounding; NYC Parks issues work orders for new sites under a contract already in construction, which may explain some: a finding, to report with the results. A finished phase undated: 24.
- The adjusted completions: set late, as they are the actual completion on half of those given (design 51%, procurement 39%, construction 57%), so no forecast made beforehand.
- The Public Design Commission's reviews during design: not dated.

## Proposals

- The inspections' safety, structural and cleanliness ratings beside the overall one; the inspectors (51, numbered in the source) as a check on the rating.
- The plans as a comparison for the forecast: the model against the projected days, at each phase's start, with the revisions above in mind.
- The liaison as the agent of every step, numbered, for a manager's effect over the whole project: 8 of them, so thin.
- The athletic facilities, structures and inspected features (source/) as descriptors of the park's assets: today's, so after the project.
