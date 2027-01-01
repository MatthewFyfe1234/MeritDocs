# LaDe: testing ideas

From the source's profile (source/ARCHITECTURE.md), 2026-12-29, counts by script. No SNN testing yet (SNN.md empty). RESULTS.md holds the SPD testing: one step; the area type and the minutes left to the window's end cut the plain median's error by a third, the hour gains a point, the courier nothing.

## SNN

### The full data

- **The whole city.** One region of 30 is read: 31,391 of 1,146,781 pickups, 162 of 2,593 couriers. The other 29 give 36 times the records, the commons with the region as the party, and transfer between regions. The forecasts' tested pickups need not grow.

### Descriptors the importer leaves out

- **Distance.** The courier's fix at acceptance (64% filled) against the stop's coordinates: how far the courier was, a median 774 metres. The descriptor that should scale the minutes, which the area type and window only stand in for. Also the distance from the previous stop.
- **Notice given.** Accepted before the window opens on 94.8%; the window's start a median 77 minutes after acceptance (middle half 50 to 155). The lead time the courier had, a term of the contract beside the minutes left.

### The contract

- **The window as a deadline.** The window is 120 minutes on 99.3% of pickups (2,116 at 899 minutes, a whole day), so its length cannot be varied: a longer window against a longer pickup is not testable. The Parkinson effect is read within the slot instead: whether pickups bunch toward its end (a median 95 minutes before it), against a smooth spread.
- **Early pickups.** 31% picked up before the slot opens: the courier breaking the contract's start, for the route's sake. Whether early pickups go with a full day or a nearby stop.
- **Late pickups.** 5,398 after the window's end (0.47%): a rare bad outcome, SNN's rare harm, each region's own rate against everyone's.

### Steps and the route

- **The courier's day as a project.** A median 12 pickups a courier-day, 38 at the 90th percentile. The pickups in the order done, a chain of steps: accumulation over the day, forecasting during progress, and the order the courier chooses against the nearest-first rule (route choice as self-selection). Batches mark the route as accepted: 179,714 pickups accepted in the same minute as another of the courier's. In region 108 a median 5 other pickups fall between a pickup's accept and its own (none for 15%), and the minutes rise with them: 40 with none between, 100 with 5, 233 with 10 or more. Each pickup's minutes are mostly the courier's other stops.
- **Position in the day.** The pickup's place in the courier's day: whether later pickups take longer, read only from what was done by then.
- **Repeated places.** 6,024 AOIs, the busiest 6,513 pickups; 29% of a courier's pickups follow one in the same AOI. A courier back at an area they know: familiarity as context.

### Agents

- **Couriers across regions.** 991 work in two or more: whether a courier's strength holds across regions, which one region cannot show.
- **Workload.** Pickups accepted that day so far and open at once: RESULTS.md found the courier's day count gains (27% against 31%).
- **Experience.** 561 couriers with 30 days or more, 287 with one: exposure and newcomers, readable on the full data.

### The records' behaviour

- **Marked picked up away from the stop.** 907,069 pickups with a fix and a stop: the fix a median 80 metres from the stop, 11% over 500 metres. Pickups recorded before arriving or in batches afterwards: the integrity of records, per courier, and whether those couriers' minutes forecast worse.
- **Missing fixes.** No GPS fix on 21% of pickups and 36% of accepts: whether the missing fall on some couriers, and their minutes differ.
- **Minute resolution.** Times to the minute, seconds always 0: short pickups (5% under 13 minutes) read coarsely.

### Context

- **Primary.** The AOI and its type, the hour, the slot's start.
- **Secondary.** Weather by day and hour (a coastal city); Chinese holidays (tested: nothing); the 618 shopping festival (June 18) and its returns; China's COVID restrictions in Yantai by date (local lockdowns, closed areas). All joined by day; needs fetching.

### Beyond forecast error

- **Screening.** Flag pickups forecast to miss their slot; with 0.47% late, the catch against the flagged.
- **Choosing a courier.** Among couriers working the same AOI that day, whether the forecast picks the quicker.

### What it cannot test

- Failures beyond lateness: only pickups made are recorded, no task refused, no damage or complaint. No tools or materials. No price or payment. The window's length as a varied term.

### Order

1. Distance and notice as descriptors (a reimport of the same region).
2. The window as a deadline, within the slot (Parkinson).
3. The whole city: the commons, couriers across regions, late pickups as rare harm.
4. The courier's day as a project.
5. Pickups marked away from the stop.

Largest gain upstream (Hugging Face, Cainiao-AI/LaDe; not downloaded): the couriers' 20-second trajectories and the road network (travel apart from waiting at the stop); LaDe-D's deliveries in Yantai, a second step if its courier ids match these (not checked); the four other cities' pickups (Shanghai, Hangzhou, Chongqing, Jilin), for transfer between cities.

## SPD

RESULTS.md tests the pickup against its median, the area type, the hour, the courier's day and load as context, executors, transfer between area types, floors, allocation, contracts over the eligible and attribution. Where an idea is above, only its SPD reading is given here.

### Accumulation

- **The courier's day as a job** (above, The courier's day as a project). The model's elapsed time takes a job's steps one at a time, merging those its agent does first (pred(v)); with each pickup its own project, that never applies, though a pickup's minutes are mostly the courier's other stops. As steps of one job, the day's pickups accumulated in the order done, against each forecast alone; and the order performed against one chosen to shorten the day, the Scope's scheduling left to an implementation.

### Contract and qualifications

- **The window as the contract's term and a qualification of time** (above, The contract). The customer's slot is the time the step may be done, a qualification set by a party (the Step definition's "a time within working hours"): 31% picked up before it opens, 0.5% after it closes. The term against the forecast, and the qualification's breach as a finding of its own.
- **Notice as part of the term** (above): accepted a median 77 minutes before the slot opens.

### Eligibility and agents

- **Areas as territories.** On 87% of area-days one courier does every pickup (414,613 area-days; region 108 the same); an area's top courier does 64% of its pickups, of a median 6 who ever work it. Eligibility by area, read from the records: whether the territory is the allocation, so that contracts over the eligible reduce to the area's few couriers.
- **Accepted in batches** (above, 84,301 times): whether the platform dispatches or the courier chooses is not recorded, so self-selection cannot be told from allocation.
- **Couriers across regions** (above, The whole city): 991 couriers in two or more regions, a courier's record carried across them, and transfer between regions.
- **Exposure in the area.** 96% of pickups come from a courier who had picked up in that area before, 82% after ten or more: exposure by area separates only newcomers, readable on the full data (287 one-day couriers).

### Descriptors

- **Distance** (above). The descriptor the work is about, where the area type and window stand in: Evaluation's descriptors sharpening forecasts.

### What it cannot test

Qualifications of agents (none recorded), tools, materials, quality beyond lateness, carbon (no vehicle), contracts against forecasts. One step per project, so the master's structure is tested only if the day is made the job. Worth most to SPD for accumulation within an agent's day and for the window as term and qualification.

### Order

1. The courier's day as a job.
2. Distance as a descriptor.
3. The window as term and qualification.
4. Areas as territories, against contracts over the eligible.

Largest gain upstream: as for SNN, the couriers' trajectories, which would split travel from the stop and time each step of the day.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **Readings reconciled.** The courier's GPS fix against the recorded pickup: a fix far from the stop, or long before or after, at the pickup marks a time entered later. Check first which fields the source holds at pickup. Then the forecasts scored where the two agree against where they do not: the first direct test of triangulation.
- **An agent tires.** The pickup's place in the courier's day, the area-day's mix held, so a busy day is not read as an easy round.
