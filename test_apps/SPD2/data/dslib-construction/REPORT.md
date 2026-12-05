# DSLIB construction: report

Source: DSLIB v3.4, the OR&S project database (Batselier and Vanhoucke, 2015): 24 projects of one contractor,
submitted together (C2016-11 to C2016-34: sixteen houses and an apartment building in eight work packages), each a workbook of activities with planned and actual durations and
costs, tracked over several periods.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Durations whole days, 67% on multiples of 5, the estate's slots.
- The estate's durations are planned slots, not measured times.
- In 4 of 16 houses a step began before one the derived process puts ahead of it (19 of 597 pairs), each a link the
  schedules record (floor insulation after screed, the electrics' finishing after the plumbing's;
  order-dslib-construction.txt).
- The tracking typed in after the fact, its order kept as a finding.

## Preparation

### The cut

Fixed before any forecast was run, then recut once on review of the activities, not of any forecast:

- The contractor's submission, the series in DSLIB's construction projects whose activities repeat across projects:
  four single houses built whole (C2016-11 to 14), the structural work of a fifth (C2016-15), the finishing works of
  eleven houses of one estate (C2016-16 to 26), 24 activities in every estate house, and an apartment building in
  eight work packages (C2016-27 to 34: foundations, three of structural work, four of finishing works), each a
  project as C2016-15 is. Not chosen by how well they forecast.
- The apartment building was first left out as its activities were thought not to repeat; on review (the left-out
  mapping, 2 December 2026) they repeat block by block and floor by floor and land on the houses' steps (94% to 100%
  of each package's activities). Added then; the results before are in before-recut/. The nodes a package selects
  tell the packages apart (a finishing package brings the finishing, a structural one the structure); the
  building's kind as a descriptor was tried and dropped, as matching on it left five packages nothing to forecast
  from.
- DSLIB grades every project's project and tracking data green for authenticity.
- The metric is cost: the estate's durations ran to plan, in fixed five-day slots, while every house's costs were
  tracked and deviate. Duration is kept, accumulated along paths, for the claims about order.

### The transformation

The importer (importers/import_dslib_construction.py) reads the houses' workbooks, fetched with DSLIB IT's
(importers/import_dslib.py), and writes:

1. Steps: one per kind of activity, 36 in 13 trades' jobs. The estate's activities are the steps; the single houses'
   finishing activities are taken as the estate's by synonyms (below), and each structural phase's activities as its
   one step, several records at it.
2. master_process.json: 84 arcs (80 before the recut; the apartment building's schedules add three links and two
   products leaving at Foundations and Shell, for the packages that end there). Within a trade, each step passes its product to the next in one order
   the schedules mostly agree with, a house's skipped step passing it on down the line, bar the solar panels, which
   pass nothing to the wiring; between trades, each link the
   schedules record where the later trade works on or needs the earlier one's product (the plaster covers the
   wiring), the enclosed house among them (the roof to the windows, the windows to services preparation, the first
   interior trade; re-judged before the figures were read). Left out: 19 links that only order the work (the garden
   needs no electrics), decided from the trades alone before any forecast was read; twelve running backwards in that order, as they would make the process
   cyclic, mostly where the single houses' order differs from the estate's (underfloor heating before the electrics'
   first phase, flooring before plastering); two within a trade that jumped a step (floor insulation to flooring,
   past screed; plumbing phase 1 to underfloor heating). Added, reasoned: what those steps are worked from instead
   (the windows and services preparation from the shell, the floor insulation from the foundations, the first fixes
   of electrics and ventilation from the shell), what three steps left fed by nothing are worked on (painting the
   plaster, the site works and the water connection the shell), the roof to its insulation, the enclosed house to
   plastering and the floors, and the house from outside into each step nothing feeds and into the first fixes, the
   water connection and the roof insulation, as 11 of the 16 schedules begin after the structure. The finished
   installations and the solar panels leave as delivered. The odd jobs ("karweien", "karweiploeg") are a crew's small
   works through the build, not snagging: in three of the four single houses they begin straight after the roof.
   Every house's derived process is well formed.
3. master_specification.json (2026-11-28): the house, bound to its total planned cost; beneath it its components
   (structure, envelope, plot, ventilation, sanitary and heating, electrics, utility connections, walls and
   ceilings, floors, interior joinery, kitchen, painting); beneath a component the systems or works a house takes
   or leaves on their own (service openings, underfloor heating, solar panels, roof insulation, the surveys, the
   finishing of plaster and floors; the estate's services installed in more fixes than the single houses', three for
   ventilation and electrics, four for sanitary and heating, the extra fixes a system of their own). Each node carries the planned cost
   of each of its own steps, informing that step alone. An
   estate house derives the finishing, a single house the structure and the finishing, C2016-15 the structure
   alone: 7 distinct processes. The arcs carry each step's product.
4. selections.json and trace.json: one selection per house, one record per activity tracked and metric (986).
   An activity with no actuals has no record, rather than zero.
5. dataset.json: duration accumulates along paths. The actual elapsed is the longest path of the recorded
   durations, so it moves with the master's arcs (the rebuild of 2026-11-30 shortened it to a median 0.80 of the calendar span, from 1.00).

No resources are recorded: the trades do the work, unnamed.

### Folds

Leave-one-out: each house forecast from the other fifteen, all built in parallel from March 2016, so none can be
forecast from houses finished before it.

## Limitations

1. Sixteen houses of one contractor; the single houses (5) and the estate's (11) share only the finishing.
2. No resources: no executors, eligibility, floors or experience.
3. Planned cost is the only descriptor: no quantities (areas, lengths) from which a unit rate could be learnt, as a
   quantity surveyor would; the contractor's plan, priced from the bill of quantities and quotes, is better still
   for most houses.
4. The schedules link activities only in part; twelve of their links run against the order taken, and 19 pass no
   product. Those 19 ordered real work: without them the path is 0.80 of the house's calendar span, so duration is
   forecast along the products' order, not the build's (data/prospectingclaude/calendar-span.txt).
5. The single houses' activities are mapped onto the estate's by judgment (below).

## Mapping assumptions

Judged from the names and phases alone (importer, SYNONYMS), for the single houses (C2016-11 to 15):

- leidingen electro, san/cv/wp, vent (rough-in) → each trade's phase 1, the estate's phases 2 and 3 left to it
- leidingen vloerverwarming → underfloor heating
- binnendeuren/uitbekleding(en), buisbek/zoldluik/platen zolder/stijl, karwei binnenschrijnwerk → interior joinery
- chapes, chapes/uitvullingen → screed; tegelwerken → flooring; trap → stairs
- plakwerken, voorbereiding + gyplat → plastering
- keuken (laminaat, kasten) → kitchen
- afwerken cv/wp, afwerken sanitair, bad en douche → sanitary and heating, finishing
- afwerken electro, verlichting, programmatie domotica → electrics, finishing
- afwerken ventilatie → ventilation, finishing
- diepsondering, bron en aansluiting → water connection
- betonplexplaten, uzl, slijpen technieken/boringen → services preparation, a step of the houses' own
- pv panelen, zonneboiler, zonnepanelen → solar, a step of the houses' own, in the electrics' job
- luchtdichten → airtightness; schilderwerken → painting; karweiploeg, karweien, rest → odd jobs

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | 7 distinct processes, each house's recorded steps its derived steps. |
| Extension | – | Schedules are fixed at the baseline. |
| Contracts and self-selection | – | No resources recorded. |
| Eligibility, floors and experience | – | No resources recorded. |
| Accumulation along paths | ✓ | Duration along paths 7% against 44% for the steps' sum. |
| Dependent metrics | ✗ | Depending on the cost so far adds little (2-3% against 3-6% mid-build), cost not building up as time does. |
| Context in the trace | – | The estate's activities ran in fixed five-day slots. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | Cost 0.33 over at r 0.8 on 24 projects, 8 against 4.8 expected: a little narrow. |
| Steps against the whole project | ✓ | Ahead at the start (4% against 12%, houses and apartment packages alike); during progress the steps hold at 3-6%, the whole project degrades to 36%. |
| More projects of one series | – | Sixteen houses, built together. |
| Transfer to sparse project types | ☐ | The single houses forecast partly from the estate's finishing. |
| Executor-specific forecasts | – | No resources recorded. |
| Context after binding | – | No context recorded. |
| Executor ranking stability | – | No resources recorded. |
| Exposure predicting performance | – | No resources recorded. |
