# Taipei buildings: report

Source: Taipei City's building permits from 2001 and the occupancy permits that followed them (data.taipei, Taipei City
Construction Management Office), 6,651 buildings kept of 9,184 permits.

## Record quality

- Every date is to the day, so the steps are timed in days.
- 111 buildings had dates out of the Act's order, 235 one missing: left out.
- The floors are those of the permit, before the work; changes made during it are not recorded.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The projects are the building permits of 2001 to 2026 with one occupancy permit, all five dates present and in order
  (left out: 2,139 with no occupancy permit, 48 occupied in phases, and those above).
- Tested on the applications of 2001 to 2019, 6,140 buildings. By the permit's year, 83% to 94% of each year's are finished, against 74% of 2020's and fewer after,
  whose finished ones are the quick ones.
- Chosen for its specification, every floor described before the work, and its contractors, recurring over 20 years.
  Not chosen by how well it forecasts.

### The transformation

The importer (importers/import_taipei.py) reads the files in data/taipei/source/ and writes:

1. master_specification.json: the building, with 14 descriptors, and its basement, storeys and roof structures
   (RATIONALE.md).
2. master_process.json: five steps in four jobs, apply for permit, approve permit, start work, build, approve occupancy;
   six arcs, each citing its article of the Building Act.
3. resources.json: 1,158 designers and 1,585 contractors, numbered, their names not kept.
4. selections.json: one per building, with a node for each part it has.
5. trace.json: days, one record per step: the application at 0 on its day, application to permit, permit to start, start to completion, completion to occupancy permit.
6. dataset.json: days accumulate along the chain; the forecasts read all the descriptors but public use and zoning
   (uses).

Not done: the supervisor; the months allowed as a plan.

### Folds

Forward in time by year of the application, 2001 to 2019, each tested on the records dated before it; the first is history
only.

## Limitations

1. Days only: no hours worked, no actual cost, no quality.
2. The building work is one step, its stages not recorded.
3. The contractor is a firm, not a crew or a person.
4. Only finished buildings are kept: 6% to 17% of each year's permits to 2019 have no occupancy permit in the files,
   lapsed, unfinished or not joined.
5. Contractors are chosen by owners, so a quick one may have had easier buildings than the descriptors tell.
6. No tools or materials.
7. Approving the permit holds the owner's corrections as well as the office's review, which the dates do not part; and
   the building is described as it was permitted, which the review may have changed.

## Mapping assumptions

- A building's permit and its occupancy permit join by the permit's year and number (執照號碼, 原核發執照).
- Apply for permit: the first registration in the permit's notes (首次掛號日期), agent 設計人. Approve permit: from it to 發照日期. Start work: 發照日期 to 開工日期. Build: 開工日期 to 竣工日期, agent 承造人. Approve occupancy: 竣工日期 to the
  occupancy permit's 發照日期. Dates are in the Republic of China's calendar, the year plus 1911.
- Below ground is any floor labelled 地下, the roof's 突出物, the rest storeys; a floor is listed once for each use on it.
