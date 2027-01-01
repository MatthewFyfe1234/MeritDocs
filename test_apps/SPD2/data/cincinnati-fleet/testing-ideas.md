# Cincinnati fleet: testing ideas

From the source's profile (source/ARCHITECTURE.md), 2026-12-29. Counts over all 332,420 orders, checked by script. SNN.md runs 10 predictions and 24 tests; the importer reads 20 of the 37 fields, and one vehicle in eight.

## SNN

### The full data first

- 7 in 8 orders are unused. Several tests were too thin on the sample (credit backwards dropped, new step and rare harm at few records); the full data gives 8 times the orders on the same shops, and is the only way to read shop load (below). The shops stay 30, so firm size stays unreadable. The forecasts' 500 tested visits need not grow.

### The contract and its control

- **The due date is a contract** (datetime_due, unread). Set at opening by rule from the priority: 3 days at priority 3, 1 at 1, 0 at 2, 5 at 4, on every order; 45% finish late. Test: the forecast's chance of finishing by due against what happened, and the rule's promise as a rival.
- **Parkinson.** Finishes fall smoothly around the due date (the day before 20,804, the day 15,590, the day after 11,354), no pile-up at the deadline; 96,352 (29%) finish the day they came in. A direct test of the Parkinson effect, and of deadlines as context.
- **Control at the deadline.** Whether a late order's remaining days are forecast better once the due date has passed, read only from records made by then.
- **Priority as a term.** Priorities 1, 2 and 4 are 5,630 orders: whether shops work them faster than like cases at priority 3.

### Maintenance against its schedule

- **The schedule as a rival** (datetime_pm_sched, 77,530 maintenance orders, 43% opened after their date). The city's own plan against the forecast.
- **Late maintenance traced.** A vehicle's lateness on its last maintenance against its next repairs, road calls and comebacks, the meter held: an outcome traced to its step. Unheld, it runs the reverse: a repair (accidents and vandalism aside) follows within 30 days of 46% of maintenance done 8 or more days early, 31% on time, 28% 8 to 60 days late, 22% later still (76,917 orders); early maintenance likely marks a vehicle in heavy use, so the meter and the vehicle's rate of visits must be held.
- **Road calls as the outcome.** 24,269 road calls: a categorical outcome cleaner than the comeback (RATIONALE.md), forecast from the vehicle's maintenance record.

### Agents

- **Shop load.** Orders opened at the shop that day or week, from all vehicles' records: whether a loaded shop waits longer before first labour, within shop. Needs the full data.
- **Outside work** (comml_cost, 38,586 orders, 13,551 at the tire shop). A vendor on the step beside the shop: comparability across agent types, and outside work as a context of its own.
- **Warranty.** 53,883 repairs under warranty: the maker as a party; whether warranty work waits longer.
- **The labour rate.** One rate on 85% of a shop-year's orders (two in 2023, $104 and $110, perhaps grades); the rest half rates ($50 to $55) and premiums ($110.70, $137.70 in 2019), perhaps overtime. A check: whether premium-rate orders mark pressure. Weak as a stand-in for the mechanic.

### Materials, tools and the product

- **Parts as materials** (parts_cost, above 0 on 77%; labour and parts apart, now summed into cost). The materials the work used, as a descriptor or a metric of their own.
- **Delays** (delay_hours, 14,211 orders, a median of 119 hours). Splitting the wait out of Work. Whether it is the wait for parts is unclear: 81% of delayed orders have parts against 77% of all.
- **Parent equipment** (eq_parent_equip_no, 143,120 orders on 3,414 parents, 3,496 attachments). The selection nested: a vehicle's visit read with its parts' orders, and whether the parent's recent orders forecast the attachment's.
- **The vehicle's own record.** Visits in the last year and days since the last (RATIONALE.md's proposal), miles a month: secondary context known at opening.
- **Age.** The first order a vehicle has, a floor on its age, for vehicles first seen after the data's start.

### Quality and harm

- **Rework as recorded.** 584 orders with reason rework (about 70 in the sample): a comeback the shop admits, stricter than RATIONALE.md's 52%. Full data only. Warranty (2,746) and recall (820) as harm from upstream.
- **The reference order** (ref_work_order_no, 303, mostly 2011 and 2012). An explicit rework link: a check on the 30-day comeback definition. Thin.

### Descriptors and context

- **Timing.** Weekend arrivals (3.5%), the days before holidays and the year's end, beside Fridays (already 1.3 to 1.8 times within shop, RESULTS.md).
- **Prices.** The rate rises in 2013, 2015, 2017, 2022 and 2023: cost forecasts across a price change, the past's costs re-rated or not.
- **Weather.** Winter, road salt and snow days joined by date, against road calls and winter operations reasons. Needs NOAA's daily records (upstream).
- **Department transfers.** 577 vehicles change department: whether a vehicle's record carries across (the commons by vehicle, as by department it is unreadable).

### The records' behaviour

- **Bulk clean-ups.** 7,515 orders finished and 8,633 closed on 2011-09-29; thousands closed on a few days in early 2015 (3,471 on 26 January); closed a median 4 days after finishing, 28% over 30. The finish dates the importer reads include the clean-up: forecasts with and without the bulk days.
- **Missing orders.** 86,403 order numbers (21%) absent: whether the gaps fall on some shops, years or kinds (retention).
- **Two measures of downtime** (downtime_hrs_user, differing from the shop's on 142,012 orders, a median 10 hours more). The department's view against the shop's: a second outcome, not a noise floor, as it differs systematically.
- **Meter swaps.** The life total differs from the reading on 8,091 orders: a vehicle's record broken mid-life.

### Beyond forecast error

- **Screening at opening.** Flag the visits forecast to run past due; the share of late orders caught against those flagged.
- **Choosing a shop.** 7,379 vehicle and reason pairs repaired at two or more general shops: whether the forecast picks the quicker.

### Upstream

- No fleet inventory (make, model, year) on the city's portal; Fleet Services cites 3,450 units, and an audit an "Equipment Out-of-Lifecycle Report", not published. Weather from NOAA by date.

### Not testable here

- Mechanics (none recorded), the work's content (no parts or task lines), make, model and year, the commons by department (the forecast already groups by it), firm size (30 shops). Days, not hours: steps under a day read as zero (RESULTS.md).

### Order

1. The due date (Parkinson, contract and control) and the maintenance schedule against the forecast. 2. The full data, for the thin tests, shop load and rework. 3. The bulk clean-up days and missing orders. 4. The rest.

## SPD

RESULTS.md tests the visit against the baseline and a regression, calibration, the steps, the years, a warning and the visit's own record during it, weekday and shop as context, working time, the master varied, skills in demand, allocation read back and an experience floor. Where an idea is above, only its SPD reading is given here.

### Contract

- **The due date as a contract's term** (above, The contract and its control). By priority the term is 1 day at 1, 0 at 2, 3 at 3, 5 at 4, and the late share 28% (2,719 orders), 31% (1,768), 45% (325,416) and 83% (1,131): the longest term is missed most, so the priority marks work deferred, not urgency alone. The term against the forecast at r, per priority.
- **Outside work as a contract held by another.** comml_cost on 38,586 orders, 76% of the tire shop's 17,946 and 56% of the main office's 1,090: the shop holds the job, a vendor does part of it. The contract's holder and who did the work apart.

### Plans as rivals

- **The estimate as the shop's plan.** Estimated hours on 70,763 orders with labour, standard times mostly (0.5 hours on 19,162, 1.0 on 9,793, 1.4 on 9,201). Labour equals the estimate on 69% of repairs (14,960) and 44% of maintenance (55,803), over it on 16% and 48%. Methods compared, the plan as a rival on labour hours. The orders booked at the estimate run much like the rest (the same $85 median rate and median span of one day, done the same day on 27% against 36%), so nothing marks them as copied; whether the booking copies the plan stays open, as RESULTS.md found the estimates add nothing as descriptors.
- **The maintenance schedule as a plan** (above, Maintenance against its schedule): 77,558 dated, against the forecast of the visit's start.

### Eligibility and agents

- **Qualifications read from the records.** Of the shops with over 1,000 orders, five do no maintenance (tire, both body shops, both new equipment shops); the lubritorium is 83% maintenance. Ten shops serve one department (97-100% of orders: the five police districts, both MSD shops, West Fork, the fire shop, water works); the shared shops spread wide (the light car shop, the largest with 61,838 orders, 29% from its top department; specialized equipment 41%; 12 departments with 1% or more of orders at the tire and body shops, 14 at the lubritorium). Eligibility by trade and by department, read from the trace against what the master assumes.
- **Routing, not self-selection.** A vehicle's orders go to its most used shop 74% of the time, a department's 47%; 5,903 of 8,353 vehicles used two or more shops. Who routed each order is not recorded, so allocation is readable and the choice behind it is not.
- **Choosing a shop** (above, Beyond forecast error): allocation by the forecast against where the work went.

### Selection and extension

- **The selection nested** (above, parent equipment): an attachment's orders as instances under its vehicle, the specification as a tree.
- **Forecasting further selections.** next_nodes found 14 of 16,801 visits growing after the cut, so the visit is closed early. On the vehicle instead: the next visit's kind and timing after maintenance, the meter held (above, Late maintenance traced). The Discussion's likelihood of further selections, read on the vehicle.

### Materials

- **Parts as materials** (above): parts cost above 0 on 77%, summed into cost now. A material's quantity forecast on its own, in money only (no part lines).
- **Waiting for a product from outside.** Delay hours on 14,211 orders, a median 119: an input from outside the process (★ in the master), split out of the wait.

### Repeated work

- **Rework as a metric of its own.** 584 orders with reason rework, 303 naming an earlier order: the master section's rework counted apart, on the full data only.

### What it cannot test

Mechanics (none recorded), so exposure and floors read shops only; tools; the work's content; self-selection; carbon; a schedule risk analysis. Steps in days read zero below a day. Worth most to SPD for plans and terms (estimate, due date, schedule) and for eligibility read from the records.

### Order

1. The estimate as a plan and the due date as a term, by priority.
2. The maintenance schedule as a plan.
3. Qualifications read from the records, then choosing a shop.
4. Further selections on the vehicle, the meter held.
5. Outside work, parts, delay and rework, on the full data.

Largest gain upstream: as for SNN, the fleet inventory (make, model, year), unpublished. For SPD more, the mechanic on each labour line, which would make agents, exposure and floors readable below the shop.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **Copied records left out.** The labour booked at the estimate (47% of steps): the model fit without those records, scored on the rest, against fit with them. Where leaving them out helps, the case for records independent of the agent's own account, measured.
- **A specification written before the work.** The maintenance schedule (77,530 scheduled dates) against the work done.
- **A repair after maintenance as a forecast.** Its chance by how early the maintenance was, as the work runs.
