# Evaluation (draft)

Temporary. Built here, to be pasted into the paper's Evaluation section, replacing it.

## Data

Thirteen datasets, from ten domains, were built into the model's master objects. Each is public or available under a
data use agreement.

| Dataset | Domain | Projects | Steps | Agents | Folds |
|---|---|---|---|---|---|
| DSLIB IT [Batselier and Vanhoucke 2015] | IT projects | 14 | 18 | 126 | leave-one-out |
| DSLIB construction [Batselier and Vanhoucke 2015] | house building | 16 | 36 | none recorded | leave-one-out |
| MIMIC-IV | hospital care | 20,775 | 7 | 3,697 | leave-one-out |
| Moodle (TAWOS) | software issues | 16,400 | 4 | 236 | six months |
| BPIC 2012 | loan applications | 9,606 | 5 | 56 | one month |
| SCALES | federal civil cases | 14,958 | 10 | 5,935 | six months |
| DBI building permits | construction | 27,874 | 6 | 3,730 | three months |
| Machine shop [Levy 2014] | batch manufacturing | 225 | 10 | 49 | leave-one-out |
| Tablet batches [Žagar and Mihelič 2022] | pharmaceutical manufacturing, to stock | 936 | 2 | none recorded | three months |
| MSHA inspections | mine safety | 36,709 | 4 | 9,474 | three months |
| HOT Tasking Manager | humanitarian mapping | 2,486 | 2 | 1,063 | seven days |
| WAHIS | outbreak response | 10,756 | 13 | 90 | six months |
| LaDe | parcel pickup | 31,391 | 1 | 162 | one month |

Each dataset's cut was fixed before any forecast was run on it, and none was chosen by how well it forecasts. The
DSLIB projects are those of a single client or contractor whose steps repeat across projects, the database holding
otherwise one project per organisation.

## What was built

An importer turns each source into the master objects: a specification of what a project selects, with its
descriptors, a master process of jobs, steps and the products carried between them, the resources, a selection per
project and a trace of records, each a metric's value at a step, dated and naming its agents where the source does.

Two forecasts are compared on the same information. The model forecasts each step from the other projects' records at
that step, scaled by the descriptors of the nodes that necessitate it, and accumulates the steps along the project's
derived process. The baseline forecasts the project as a whole, from the other projects' values, matched and scaled on
the same descriptors and nodes. Forecasts are tested forward in time where the dates are real, each block of projects
forecast from the records dated before it, and leave-one-out where they are not (MIMIC-IV's dates are shifted per
patient) or the projects are too few. The typical error is the median of the absolute difference between the actual
value and the forecast at r = 0.5, as a share of the forecast; calibration is the share of projects over the forecast
at r, against 1 - r.

## Changes and synthesis

No dataset follows the step conventions the model proposes. Each records activities, and names their products only
where it names an output (a milestone, an inspection passed). Elsewhere a step's product is implied by where its
activity ends, and the importers name it after the step.

The specification is likewise reconstructed. Where the source records no specification, its nodes are built from the
activities, stages or measures recorded, so the mapping from specification to process is partly circular: it shows
that the master objects can hold each domain, not that a specification written beforehand would select the right
process. Agents are attributed where the source does not name who was responsible (in MIMIC-IV, whoever charted or
ordered most). Projects missing a descriptor value are left out and counted, a missing value recorded as zero
distorting any fit on it. Every importer keeps finished work only, so the latest projects lean to the quick ones.

## Results

Calibration. At r = 0.8, the share of projects over the model's forecast is within the margin chance allows of the
nominal 0.20 for MIMIC-IV (0.20), HOT (0.20) and the DSLIB series, and within four points of it for building permits
(0.23), loan applications (0.24) and parcel pickups (0.18); MSHA inspections run cautious (0.15 on 2,100). Where the model and the baseline
differ, the model is usually the closer (building permits 0.23 against 0.34, HOT 0.20 against 0.34). Both run well
over for the civil cases (0.43 and 0.42) and the outbreaks (0.32 and 0.38). For the civil cases the overrun falls as
the past fills, from 0.67 when the first block learns from 378 finished cases to 0.26 from 5,319: early blocks learn
only from cases that finished quickly, and with every block learning only from the half-year before it, the overrun
returns in each (0.56 to 0.67). The outbreaks' overrun lies in the first block and the waves of 2020 and 2022,
longer than any outbreaks before them; over the last four blocks the model is at 0.15 to 0.27, the baseline at 0.25
to 0.37.

Derivation. In every dataset each project's selection derives exactly the steps recorded for it, which shows the
objects hold the data, the specifications being built from the records. The selections derive from one process
(parcel pickups, HOT) to 104 (civil cases) and 172 (outbreaks). Each project's selection was grown a node at a time in
the order its work began, the process derived again at each addition: across the 171,000 projects every step and
order derived before was kept. An added step came after work it feeds had begun in 10 of the 14 DSLIB IT projects,
103 of the 209 machine shop orders with two or more steps and 4 of the 16 houses: overlapping work, which the process orders and the typed-in
records do not. In MIMIC-IV it was 7% of stays until the ward was split by its input, a ward before intensive care for
a patient who deteriorates and a ward after it; 6 stays remain.

Steps against the whole project. Forecast from the start, the steps beat the whole project where projects vary in
structure (building permits 65% against 75%, HOT 57% against 62%) and are level or slightly behind where projects are
alike and plentiful (MIMIC-IV 39% against 35%, MSHA 19% against 17%). Without knowing a stay's course of care in advance, the model
mixing its forecasts over the courses similar stays took, MIMIC-IV's whole stay leads more clearly (39% against 43%).

Forecasting during progress, the project control phase of dynamic scheduling [Vanhoucke 2012], here a by-product of
the trace. After each step done, the amount still to come was forecast from the steps still
to do, against the whole project's forecast given the amount spent. The steps lead in seven of nine datasets, and late in the other two (the hospital, the mines): the
machine shop's orders, on 31 distinct processes, at every checkpoint (37% against 53% after one operation, 36%
against 84% after five), calibrated, closer in 82 orders against 32 and then up to 84 against 4; the tablet batches after start-up (18%
against 75%); building permits from the first stage (84% against 100%, then 57% against 68%), calibrated; the house building series
throughout, the whole project's error growing from 6% to 36% as the build goes on while the steps' holds at 4-6%; the
civil cases at every step (77% against 85% after two, 59% against 75% after four); Moodle's issues, the gap widening
(55% against 64% after one step, 68% against 88% after three); and the loan applications after two and three
steps. Counting the projects where each forecast is the closer, the lead is beyond chance for Moodle's issues at every
step (332 against 154 after one, 143 against 2 after three), building permits after the first stage (321 against 143)
and the loan applications from two steps on (116 against 70, 73 against 25); for the
civil cases the two are closer about equally often, the steps' lead lying in fewer large misses, and the 16 houses are
too few to tell. For MIMIC-IV the whole stay given the hours spent leads after one and two steps (39% against 41%,
closer in 789 stays against 616), the steps after four and five (25% against 31%, closer in 168 against 124), both
forecasts knowing in advance which care settings a stay passes through.

Context. A context read from a record's time, with no change to the specification, sharpens the steps it bears on,
each step forecast once it is ready: the weekday an issue joins integration and testing (Moodle, 66% to 54% and 79% to
55%), where a random weekday with as many values, as a placebo, leaves both exactly as without context. Elsewhere the
gain is about a point, compared on the projects every run forecast, a context leaving some without one: the hour of a
pickup (LaDe, 30% to 29%, a random hour 32%), the month a construction stage becomes ready (building permits, whole
permit 62% to 61%, a random month 63%), and the number of pickups the courier had begun earlier that day (35% to 33%).
A context that does not bear on the work, or splits too few projects, thins the records each step is forecast from
and makes it worse (the month an outbreak began, 47% to 56%; the shift in the machine shop, 36% to 69%). How many
other projects were open at the step sharpens none of the eight datasets tried, and the past restricted to recent
months only the outbreaks', by a point (47% to 46%).

Agents. Forecasting a step from the agent's own records and the pooled records, mixed in the proportion h / (h + 20)
for an agent with h past records, is within two points of the better of the two in 41 of 59 steps and bands of past
records across eight datasets, and better than both in 17 (building permits, final inspection 52% against 62% pooled
and 54% own; HOT validation 45% against 54% and 49%); it does least well for the courts' judges (1 of 5). Agents
keep their relative speed between the two halves of each dataset's dates (rank correlation 0.50-0.91). Their own speed
changes with experience in three of twenty-one steps, building contractors at the final inspection (5% quicker per
doubling of their records, 95% interval 3-7%), loan staff handling leads (3%, 0-6%) and Moodle's testers (7%, 0-14%),
and does not change for MSHA's field offices (0%, within 1%); elsewhere the intervals include no change.

Transfer. A project type with few projects of its own is forecast better from the steps it shares with other types
where the work is alike (MSHA coal inspections, with ten of their own, 52% from the other commodities against 62% from
their own) and worse where it is not (building permit types, HOT projects).

Exploratory. On MIMIC-IV, forecasts at the point a decision is made were screened with a simpler forecaster: the
adjustment of a heparin infusion by the PTT before it (9% against 16% for keeping the rate), and the rise in
haemoglobin after red cells by the haemoglobin before (an error of 0.50 g/dL against the textbook rule's 0.60). The
ICU's tools were compared by make and type within like cases (ventilator runs 16% longer on one make than another,
p < 0.001). These are associations: a clinician's choice follows the patient.

## What the data cannot test

- Descriptors: the DSLIB data record none beyond the plan, and most sources few, so forecasts scale on little of what
  a project specifies.
- A specification written before execution that varies the process: only the tablet batches record one (their
  product, strength, size and lots), and every batch takes the same two steps.
- Contracts and self-selection: only HOT records who chose a task, and not who else considered it.
- The forecast of a single tool's failure: too rare (about 1% of device-days in MIMIC-IV) for a tool's type and age to
  sharpen it, though both shift the rate.
