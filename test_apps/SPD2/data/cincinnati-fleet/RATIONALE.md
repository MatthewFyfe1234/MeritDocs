# Cincinnati vehicle repairs: rationale of the master

How the master is formed and why (importers/import_cincinnati_fleet.py). Basis M2: the steps are those the work order dates, each between two of its dates. Sources in source/SOURCES.md. Where the records depart from the master, that is a finding, not a reason to change the importer.

## Projects

- A visit: a vehicle's spell out of service, keyed by the vehicle and the day it left service, with every order opened on it. 33,601 visits, 4,811 with two or more orders, 4,089 of two or more kinds (maintenance with a repair on 3,744).

## Specification

- The visit: the department whose vehicle it is (the 8 with 1% or more of the visits by name, the rest Other) and the meter reading, the highest of its orders' (miles or hours by vehicle, the source not saying which).
- Each order a part of the visit by its kind of work, a second order of a kind its own part: Preventive maintenance, Repair, Tires, "Body, paint and glass", New equipment. The kind is the shop's trade where the shop has one (the tire shop, the body, paint and glass shop, the new equipment shop), else the order's job type.
- On each part: the reason as the source names it (normal wear, damage in operation, road call, management request, accident and the rest, its target or non-target tag left off), the priority (1 to 4), the warranty, and the estimated hours, on 21% of orders, preventive maintenance mostly, informing labour hours and cost alone.
- The vehicle's make, model and year are not in the source (source/SOURCES.md, to find).

## Steps

- Each kind brings two steps, so a visit's process is derived from the kinds it selects: 2 steps on 29,512 visits, 4 on 4,043, 6 on 45, 8 on 1.
- Wait for labour: from the vehicle's arrival at the shop (unit in) to the first labour on the order. 0 days on most orders: the queue and any wait for parts before work starts.
- Work: from the first labour to the work finished: the work and any wait for parts once started, which the order does not date apart.
- The source dates days only, so a step is known to a day.
- Out of service and in at the shop fall on the same day on every order but 4, and back in service on the day the work finished on all but 2,193 (2,170 of them before it, the vehicle back before the order's finish was entered): neither is a step, as either would have no length. The 2,170 are a finding.

## Arcs

- Each kind a chain, vehicle at the shop → Wait for labour → Work → done, the kinds side by side. The records set no order between them: of visits with maintenance and a repair, maintenance first on 2,379, the repair first on 1,537, and 45% of such pairs overlap.
- The derived process equals the recorded steps on 33,361 of the 33,601 visits.

## Jobs

- One job per kind (Maintenance, Repair, Tires, "Body, paint and glass", New equipment fitting), each a skillset.
- The shops are the agents, 25 in the sample, named in the source; no mechanic is recorded. 18 shops qualify for two jobs, 7 for one, so shops cross the jobs: a police district's shop does its cars' maintenance and repairs, the tire shop tires for every department.
- A visit's orders are at one shop on 4,254 of the 4,811 with several, so the Cincinnati data says little on a job taken by one agent among several within a visit.

## Metrics

- Days, each step's length, accumulated along the paths: a visit's days are its longest kind's.
- Downtime hours, each order's time in the shop as the source counts it (downtime_hrs_shop), at its Work step: in hours where the dates are in days. A total over the visit's orders, so overlapping orders count their shared hours twice: the visit's own downtime is not in the source. On 89% of orders.
- Labour hours and cost (labour, parts and outside work together), at Work, totals over the orders.
- Comeback, at Repair work, on visits with a repair: 1 where the vehicle left service again, on a later day, within 30 days of the visit's last finish, for a repair of a reason the work could have caused (an accident, vandalism, damage in operation, user caused, landfill or bulk collection damage, a disaster, sale preparation, capital work, winter operations or a recall are not). Visits finished within 30 days of the data's end are unset. As the predictions (SNN.md) defined it before the build, read on the visit where they say the order.
- Comeback, as defined, is common: 52% of visits with a repair (12,768 of 24,322). The city's vehicles are in often, so a repair within 30 days marks a vehicle in heavy use as much as work done badly. To decide: kept as predicted, the tests reading it as frequent use; or the source's own rework reason (REWORK, about 70 orders in the sample), or a repair at the same shop for the same reason within 30 days, each a new definition, the predictions on comebacks then dropped as SNN.md says.

## Left out

- One vehicle in eight, by its number, every order of each kept, so a vehicle's history is whole: 1,054 vehicles, 40,806 orders. The full data would give eight times as many.
- Orders not finished (171), and orders with no first labour (1,571), whose steps cannot be dated.
- A step ending before it began, the record alone, the order's other step kept: Wait 251, Work 6.
- Delay hours (on 4%) and the user's downtime (as the shop's on most orders).
- The forecasts test visits filed 2012 to 2022, in blocks of six months (preparation): the source begins in 2008 and its last orders are still open.

## Proposals

- The vehicle's earlier visits (the count in the last year, the days since its last) as descriptors known at opening.
- The city's fleet inventory, for the vehicle's make, model and year.
