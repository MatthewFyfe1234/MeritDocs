# Washington public buildings: rationale of the master

How the master is formed and why (importers/import_washington.py). The specification is a building's breakdown into systems and components, authored here, as the source describes no building; the source's trades say which components a project has. The steps before and after the work are those public works law sets, each between two dates the records hold. Sources in source/SOURCES.md.

## The project

- A public works contract awarded from 2019 to 2024, completed, with two or more firms reporting (37,652), that is a building: its firms planned at least one component only buildings have (roofing, glazing, plumbing and so on). Two are needed where they also planned road markings or traffic control, or where the one is plumbing beside groundwork, as a quarter of those are named as civil works (pump stations, water mains). 13,018 projects.
- Most are repairs and refits: a median 3 components, 3,222 with one.
- Left out: roads and water mains, which need a breakdown of their own; vessels, planning shipbuilding or boat trades; 251 projects whose building work was never reported, and 123 reporting no work.
- 10,509 projects (81%) have a record at every step.

## Specification

- Building (root): agency category, contract type (its name without the date its rules changed, 7/1/2024), contract amount (read at every step but Bid, which settles it), federally funded, apprentice utilization required, women- and minority-owned business utilization required, and the county of most of the prime's trades, the project's place, known before the bid though read from an intent.
- From the prime's intent: time and materials, subcontractors expected and apprentices expected. The intent is filed after the award, and on 36% of the projects after the work began, so these inform Close alone, by when every intent is filed. Planned start days, from the award to the start the prime expected, is a plan to compare Start work with, read by nothing.
- Notice of completion: where the contract is over $35,000, as the law requires (RCW 60.28.051), known at the award. 7,927 projects. A notice filed on a smaller contract is known only at the end, so does not bring the node (2026-12-18).
- Its systems, each holding its components:

| System | Components |
|---|---|
| Site | Survey, Earthworks, Haulage, Underground sewer and water, Fence, Landscape, Playground, Road and parking markings, Traffic control |
| Structure | Ready-mix concrete, Concrete finish, Steel, Masonry, Metalwork |
| Envelope | Roof, Glazing, Insulation |
| Interior | Drywall, Drywall finish, Acoustical ceiling, Plaster, Flooring, Tile, Paint, Casework, Signs |
| Mechanical | Plumbing and piping, Refrigeration, Heating equipment, Boiler, Pipe and duct insulation, Machinery |
| Electrical | Power and lighting, Low voltage |
| General works | Carpentry, Labouring, Cleaning, Other works |
| In no system | Sheet metal, Fire sprinklers, Elevator, Asbestos abatement |

- A component is identified by its trade (SYSTEMS in the importer). Carpenters are told apart by their job classification where it names ceilings or floors. A trade on fewer than 100 of the projects is Other works.
- A project has the components its firms reported working on. 4,817 planned but never reported are left out, most because the firm reported other trades instead.
- Sheet metal is in no system, as it may be ductwork or the roof's. General works hold the trades that could be on any component.
- Each component carries what its firms planned: workers, the amount of their subcontracts (a subcontract planning several components counts whole in each), and whether at residential rates. These inform that component's own work alone: read at every step, a past project would serve only where it had the very same components. 5,161 components were reported but never planned, so have no values.
- Options (a membrane or a metal roof, say) are left out: the records almost never say which.

## Steps

- Bid: from the bid due date to the award. The agency's.
- Start work: from the award to the first firm's start, a median 28 days. The prime's.
- Each component brings its own step, its work: one span, from the first of its firms' starts to the last of their completions, however many firms or affidavits, and the hours of all. An owner-operator's affidavit gives dates but no trades or hours, so its work is on the components that firm planned, and the 780 components it touches have no hours.
- Collect affidavits: from the last completion to the last affidavit of wages paid, a median 54 days. The law requires every firm's before the agency releases the retainage (RCW 39.12.040). It begins once all the work is done, so a component added late never feeds a step under way.
- Close, the Notice of completion's: from the last affidavit to the notice, a median 49 days. Timed on 5,421 of the 7,927; untimed on 2,094 with no notice filed, and on 412 whose notice came before the last affidavit, the law making the affidavits a condition of the retainage, not of the notice.

## Jobs

- Each a skillset covering its steps, crossing the systems (JOBS in the importer). Beside each, of the projects with two or more of its steps, the share where one firm did at least two:

| Job | Work on | Shared |
|---|---|---|
| Agency | Bid, Close | |
| Contractor's office | Start work, Collect affidavits | |
| Groundworker | the Site components, ready-mix concrete | 71% |
| Labourer | labouring, concrete finish, cleaning, asbestos abatement | 65% |
| Mason | masonry | |
| Steelworker | steel, metalwork | 54% |
| Roofer | roof | |
| Glazier | glazing | |
| Carpenter | carpentry, ceiling, casework | 29% |
| Insulator | insulation, pipe and duct insulation | 61% |
| Plumber | plumbing and piping, boiler, fire sprinklers | 9% |
| Heating and cooling engineer | sheet metal, refrigeration, heating equipment | 70% |
| Electrician | power and lighting, low voltage | 40% |
| Millwright | machinery, elevator | 9% (22 projects) |
| Interior finisher | drywall and its finish, plaster, paint | 84% |
| Floor and tile layer | flooring, tile | 36% |
| Other | signs, other works | none |

- Where the share is low the job is judgement: sprinklers and elevators are put in by firms that mostly do nothing else. So are four of the Groundworker's steps, whose 71% comes from earthworks, haulage, sewer and water, and traffic control: a firm on the fence does another of the steps on 4% of projects, on the survey 6%, the playground 11%, ready-mix concrete 12%.
- The firms are the agents, numbered, each qualified for the jobs of the work it has reported. A job does not say a firm can do all of it: which steps it has done is in the trace. Who hired whom is in the extract, not the specification.

## Arcs

- Bid → Start work → every component's work → Collect affidavits → Close. Where there is no Notice of completion, the affidavits end the process.
- None between the components: the trades start in a usual order (site before structure, structure before envelope), but one has finished before the next starts on only about one project in ten or fewer, so an arc would make one wait for another that it overlaps.

## Metrics

- Days at every step; labour hours and the days to the affidavit (the slowest firm's) at each component's work.
- Apprentice share, for SNN: the apprentices' share of the hours on projects where 15% is required, recorded at Close where it is timed. On 1,220 of the 2,094 such projects, 41% reaching 15%. The other 857 are smaller (a median $252,000 against $1.4 million) and later (430 awarded in 2024): results hold for the larger, closed projects.
- The shares of the hours worked by women, minorities and veterans, and the share of the work by women- and minority-owned firms, for SNN: from the final report, recorded at Close where it is timed, on 5,415 projects. They describe who did the work, not how Close was done; Close is only where the report records them. Each share reads the root's requirements and funding, and what the prime's intent expected.

## Limits

- The process follows from the trades, and so does the selection: that a roof brings roofers is right by construction. The forecasts of days and hours are a fair test; the derivation is not.
- The selection is known with hindsight. It holds what was reported at the end, 2% of the components were on an intent by the award, and for 48% the intent was filed after the work began or never. The model holds one selection a project, without dates, so a forecast from it reads more than was known, and its results should say "from the final selection". For the fair one, source/arrivals.json dates what the intents planned, the components never reported among it, and simulation.at_filing forecasts from what was known on a day. Only intents that led to an affidavit are in it.
- The tests leave an untimed Close out of a project ("timed only" in dataset.json), so contracts over $35,000 with no notice are scored to the last affidavit; otherwise the small contracts would count for more.
- The components' planned values come from intents, which the runs "from the final selection" read whatever their date; only simulation.at_filing reads them from when they were filed.
- The whole-project baseline reads the agency category, contract type, contract amount and county alone ("baseline" in dataset.json), what the award holds. Reading the components too, it finds a past project only where it had the very same ones, about a third of the time. So it knows less than the model, and results against it should say so.
- A firm doing several components reports one span for them all, so their days are the same.
- 16,081 affidavits name no trade and bring no work. 6,871 are from owner-operators who planned no trade either, so what they worked on is missing; nearly all the rest had no employees on the work or passed all of it down.

## To decide

- Masonry is one component, though masons and the hod carriers who tend them are separate trades: tending is part of laying masonry, not something built. Underground sewer and water likewise.
