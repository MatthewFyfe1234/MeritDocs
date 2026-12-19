# New York tree work: rationale of the master

How the master is formed and why. Basis M1 and M2: the steps are the stages NYC Parks' forestry system (ForMS 2.0) records, in the order its rules set (source/SOURCES.md): a work order is made from an inspection, but for miscellaneous debris removal, and in-house work needs a task to account for its labour. Figures from the files fetched on 2026-12-16; those for 2017 to 2019, the years first used, from the 407,797 orders closed then.

## The project

- The work on one planting space, from a work order to the next: the order, the inspection it came from and the request before that, where there is one, then the inspections that follow it. Kept: closed orders. Cancelled and open ones left out.
- The orders do not name their tree or planting space; each is placed through the inspection it came from (845,895 closed orders).
- An inspection nobody requested, after the work, is a node added to the selection, bringing Inspect again; a defect it finds is a further node, bringing its work order, which begins the next project. No fixed window: it extends the latest order on its space, however long after. Of the 1,569,377 inspections nobody requested, 494,401 follow closed work on the same space, a median 1,135 days after it, 18% within a year.
- What it finds is the feedback on the work before it: a defect in 34% of those within a year of the work, 61% of those later, 39% where no work came before. Read against the crew or contract that did the earlier work, and against the time since it, by testing.

## Master process

The jobs are skillsets. A city crew or a contractor is an agent with whichever skillsets it covers, so the same work
is one step whoever does it; the order's funding (in-house, expense, capital) says which.

| Skillset | Steps |
|---|---|
| Public | Request: the request's creation, an event of 0 days |
| Forester | Inspect: from the request to the inspection, or the root's event of 0 days where no request came before. Inspect again: from the order's closing to the later inspection |
| Climber and pruner | Prune: crews' pruning, hanging limbs and utility topping; block pruning, the block's size on the order. Remove tree |
| Ground worker | Remove stump, by grinder. Clear up: picking up limbs, brush, debris and logs. Other work: what fits no other step |
| Hardscaper | Prepare tree bed: beds, excavation, paving. Repair sidewalk. Fit guard: guards and grates |
| Gardener | Plant tree: planting, with the mulch and topsoil laid. Treat: pests and disease, watering |
| Forestry office | Close order: from the last work to the closing |

- A step's work is a crew's task, dated when completed, or a contractor's line item, dated by its transaction; each runs from the order, or the work before it. A contract order with neither (block pruning, stump removal, pest treatment and others) brings its step by the order's type, timed only to the order's actual finish where one is given, else present and untimed: its days to the closing are the office's. In the sample none of block pruning is timed, so its days are all Close order's.
- The line items fall on the work: 98.7% between the order and its closing, a day before the actual finish where one is given, on two dates in most orders (the bed, then the tree). The closing comes a median 91 days after them.
- The order is made at the inspection (median 0 days between them), so no step lies between. No access, must return: a return visit, no record.

Arcs, reasoned from the stages' order: Reported tree → Request → Inspect, or from outside straight to Inspect; Inspect
→ each work step; Remove tree → Clear up, Prune → Clear up (rarely taken: clear-up is mostly an order of its own, after
a limb fell); Remove tree or Remove stump → Prepare tree bed or Plant tree (removal for planting); Prepare tree bed →
Plant tree → Fit guard; each work step → Close order → Inspect again → outside.

## Metrics

- Days, elapsed, on every step.
- Labour hours and travel hours, on the crews' tasks: 54,367 tasks, 2017 to 2019 only, median half an hour.
- Cost, on the contractors' items: quantity, unit price and total.
- The crews' outcomes, at their own steps (2026-12-18): tree lost at Plant tree, the planted tree found dead or its removal ordered within three years (2,386 orders); wood left at the last timed step cutting or clearing wood, 1 where the order records wood remaining (5,663 orders); defect found at the last timed work step, or a contract's untimed work step dated at the closing (1,424 orders), 1 where an inspection nobody requested within three years of the closing found a defect, read against the crew or contract that did the work.

## Agents

- The crew, named on its tasks; the contract, by its number, a contract held by one firm for a borough and year (BP-Q18, block pruning in Queens, 2018), the contractor's stand-in.
- The forester, the office and the public are not named, so their steps have no agent; findings cannot be ranked by inspector, the area (borough, community board, park zone) the nearest stand-in.
- A task records the staff by grade (climbers, pruners, foresters, gardeners): how many of each, not who.

## Master specification

- Planting space, the root: street or park, borough, community board (the order's where the space's are blank), overhead utilities (given on 7%).
  - Tree: species, trunk diameter, condition, structure, age. Diameter, condition and structure are the inspection's reading alone: the tree record is the tree as it is now, perhaps after the work, so only its species is read from it, and its planting date for the age at the inspection (on 43). Its stump's diameter is left out, as when it was measured is not recorded.
  - Request: category, type, priority, source, the complaint and its detail. Brings Request.
  - Inspection: type. Brings Inspect.
    - Defect, one instance a risk assessment: defect, where on the tree, likelihood of failure, impact, consequence, risk rating.
  - Work order: type, category, priority, wire conflict, equipment, who pays, and for block pruning the block's size. Brings Close order.
    - The work of each kind, an instance for each crew task, line item or contract order with neither, carrying what its records hold: staff by grade where crews do it, quantity and unit where line items do. Brings its step. These are recorded when the work is done, so the forecasts read none of them (2026-12-18; before, the bed's and the planting's quantity, the units used).
  - Later inspection: type. Brings Inspect again.
    - Defect found, as above.
- The work nodes are made from the crews' tasks and the line items, recorded when the work is done, so which steps an order brings (a clear-up after a removal, a bed and guard with a planting) is known only at its end: the runs read the final selection. The order's type is the early signal of the work to come.

## Departures and findings

- Risk mitigation orders closed by the crews with no task: 8,145 in 2017 to 2019, though the city's rule asks a task of all in-house work. Kept, with Close order their only step.
- Block pruning: the block is no node of its own, as it spans the planting spaces and so the projects; its size is a descriptor of each order, the orders of one contract closed on one day on one street (a median 3, 25,116 blocks in 2017 to 2019). So a tree pruned in a block can be set against one pruned alone (single-tree pruning) and the saving read against the size. Whether the same street and day mark one block is to check against the contract's own lists, if published. Counted at the closing, the size is not known when the order is made, so the forecasts do not read it (2026-12-18) until it is rebuilt from something set then.
- Orders' actual finish date: given on 60,426 closed orders only, so the tasks and the items date the work.
- Planting's line items out of order: Plant tree before Prepare tree bed 286 times, Fit guard before the bed or the planting about 70, Prepare tree bed before Remove stump 20 times against 80 the other way, likely items entered on one day. A finding, the arcs kept.
- Treat's tasks name no crew (58), so the step has no agent.

## Left out

- Orders whose events run backwards by more than a day (770 of the sample); return visits, which make no record (46).

- Inspections with no known work before them on the same space, unless they bring an order, whose project they begin: with nothing to extend, they are no feedback. Sidewalk ratings likewise.

## Proposals

- Tests once built: the defects an inspection finds against the time since the work before it, by the kind of work and the crew or contract that did it; the block's size against the time and cost a tree, block against single.
- The days each risk rating allows, from NYC Parks' Tree Risk Management programme, to check the records against; the data dictionary and user guide (SOURCES.md) still to read.
