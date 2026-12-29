# Evaluation (draft)

Temporary. Built here, to be pasted into the paper's Evaluation section, replacing it.

## Data

Fourteen datasets, from eleven domains, were built into the model's master objects. Each is public or available under a
data use agreement.

| Dataset | Domain | Projects | Steps | Agents | Folds |
|---|---|---|---|---|---|
| DSLIB IT [batselier2015] | IT projects | 14 | 18 | 126 | leave-one-out |
| DSLIB construction [batselier2015] | house building | 16 | 36 | none recorded | leave-one-out |
| MIMIC-IV [johnson2023mimic; johnson2024mimic] | hospital care | 20,775 | 8 | 3,873 | leave-one-out |
| Moodle (TAWOS) [tawosi2022] | software issues | 16,400 | 4 | 236 | six months |
| BPIC 2012 [vandongen2012] | loan applications | 9,606 | 5 | 56 | one month |
| SCALES [schwartz2024] | federal civil cases | 14,958 | 10 | 5,935 | six months |
| DBI building permits [datasf-permits] | construction | 27,874 | 6 | 3,730 | three months |
| Machine shop [levy2014] | batch manufacturing | 225 | 10 | 49 | leave-one-out |
| Tablet batches [zagar2022] | pharmaceutical manufacturing, to stock | 936 | 2 | none recorded | three months |
| MSHA inspections [msha-data] | mine safety | 36,709 | 4 | 9,474 | three months |
| HOT Tasking Manager [hot-tasking] | humanitarian mapping | 2,486 | 2 | 1,063 | seven days |
| WAHIS [woah-wahis] | outbreak response | 10,756 | 13 | 90 | six months |
| LaDe [wu2023lade] | parcel pickup | 31,391 | 1 | 162 | one month |
| Blueprint proofs (Lean) [etp-blueprints] | collaborative formalisation | 467 | 4 | 92 | one month |

Each dataset's cut was fixed before any forecast was run on it, and none was chosen by how well it forecasts. The
DSLIB projects are those of a single client or contractor whose steps repeat across projects, the database holding
otherwise one project per organisation.

## What was built

An importer turns each source into the master objects: a specification of what a project selects, with its
descriptors, a master process of jobs, steps and the products carried between them, the resources, a selection per
project and a trace of records, each a metric's value at a step, dated and naming its agents where the source does.

Two forecasts are compared, on the same descriptors but not the same records. The model forecasts each step from the
other projects' records at that step, scaled by the descriptors of the nodes that necessitate it, and accumulates the
steps along the project's derived process. The baseline forecasts the project as a whole, from the other projects'
values, matched and scaled on the same descriptors and nodes. Forecasts are tested forward in time where the dates are
real, each block of projects forecast from the records of steps ended before it, and leave-one-out where they are not
(MIMIC-IV's dates are shifted per patient) or the projects are too few (DSLIB, the machine shop: there later projects
forecast earlier ones). Forward, the model learns from every step that had ended, those of projects still running
included, while the baseline needs a project's whole value and so learns only from projects already finished; those
are the quicker ones, so the baseline is the more pushed towards forecasting short. Run on the finished projects'
records only, the same information as the baseline, the model loses most of its forward lead where it had one from
running projects: the building permits 104% to 135% (the baseline 144%) and HOT 145% to 879% (the baseline's own
figure, the model then forecasting as the whole task does). Elsewhere it changes by two points or less (Moodle,
the loans, the civil cases, the mines, the outbreaks, LaDe, the tablets), and the outbreaks' lead holds (96% against
118%). So the permits' and HOT's forward leads are the partial records; the rest are the step structure.

The typical error is the median of the absolute difference between the actual value and the forecast at r = 0.5, as
a share of the forecast, so a forecast too high is charged less than one as far too low, which favours forecasts
that run high. Beside it the ratio error, the median of |log(actual / forecast)| given as a percentage (its exponent
less one), charges over and under alike: a forecast double the actual and one half of it are both 100% off
(testing/checks/rescore.py, rescore.txt). The pinball loss on the log scale, a proper score, is reported too. Calibration is the share of projects over the forecast at r,
against 1 - r; its margin for chance treats projects as independent, though a block's projects share one past, so it
is narrower than it should be. Each comparison is scored on the projects both forecasts gave, with how many each gave
beside it: a model forecasting few projects can look accurate on those. Project by project, whose median is the closer
on ratio error is tested by a sign test with the blocks as the units, as a block's projects share one past
(leave-one-out, each project is its own); with few blocks it cannot reach 0.05, no lower than 0.125 with four.

## Changes and synthesis

No dataset follows the step conventions the model proposes. Each records activities, and names their products only
where it names an output (a milestone, an inspection passed). Elsewhere a step's product is implied by where its
activity ends, and the importers name it after the step.

The specification is likewise reconstructed. Where the source records no specification, its nodes are built from the
activities, stages or measures recorded, so the mapping from specification to process is partly circular: it shows
that the master objects can hold each domain, not that a specification written beforehand would select the right
process. Agents are attributed where the source does not name who was responsible (in MIMIC-IV, whoever charted or
ordered most). Projects missing a descriptor value are left out and counted, a missing value recorded as zero
distorting any fit on it. Every importer keeps finished work only, so a block filed too late for its long projects to
finish holds only the quick ones (late-blocks.txt: a block late where it ended less than the 90th percentile of the
projects' spans before the last record). Most forward tests have no such block, their years cut before the end. The
loans' and LaDe's last block is late: both forecasts' errors are lower there, the comparison between them as in the
earlier blocks. The tablets' and HOT's late blocks are too few to read (6 batches, and no task both forecast).

## Results

Calibration. At r = 0.8 the share of projects over the model's forecast is near the nominal 0.20 where every project
is forecast from all the others: the machine shop (0.21), DSLIB IT (0.23 on 13 projects) and the houses (0.25 on 16);
and forward in time for MIMIC-IV (0.19), parcel pickups (0.19), the tablet batches (0.22) and the mines' days (0.24,
the baseline 0.31). The mines' inspection hours run cautious (0.09). Forward in time, where long projects are still
running when a block is forecast, both forecasts run long: a little for Moodle's issues (0.24) and the loan
applications (0.30, the baseline 0.27), much for the civil cases (0.40 and 0.42), the outbreaks (0.41 and 0.56), the
building permits (0.53 and 0.58) and HOT (0.58 and 0.78, on the 50 of 500 tasks the model forecast). Forecast
leave-one-out, so the long projects are in the past, the same projects are near calibrated for both forecasts in
every dataset (the permits 0.22 and 0.21, the civil cases 0.23 and 0.22, the outbreaks 0.17 and 0.20, HOT 0.19 and
0.20, the loans 0.24 and 0.19, Moodle 0.20 and 0.22, the mines 0.15 and 0.19): the forward overrun is the test's
window, a past that holds only the projects that finished quickly, and it falls as the past fills (the civil cases
0.51, 0.41 and 0.30 by third of the folds). Two features of the model narrow its spread. Each step's samples are drawn
independently and summed, though a project slow at one step tends to be slow at the others, so the sum is too narrow
where steps run long together (the houses: 0.31 over at r 0.9 summed independently, 0.06 with the steps together;
the machine shop, with a shared factor fitted on earlier orders, 0.23 and 0.13 at r 0.8 and 0.9 to 0.18 and 0.10);
and a step's spread comes from its fit's own residuals, which understate it where the points are few. Resampling
whole folds rather than projects, the margin for chance widens: Moodle's 0.24 is within it (0.19-0.28, on the
contexts-off run), the loans' 0.30 is not (0.23-0.35). And a different 500 projects from the same folds, none in
common, moves a headline error by up to 9 points for the model and 11 for the baseline (the permits 98% and 89%, the
baseline 107% and 96%; the mines' days 16% and 18%; 2026-12-05).

Derivation. In every dataset but the machine shop each project's selection derives exactly the steps recorded for it
(the machine shop 69%, orders whose records stop early or begin late), which shows the objects hold the data, the
specifications being built from the records. The selections derive from one process (parcel pickups, HOT) to 104
(civil cases) and 172 (outbreaks). Each project's selection was grown a node at a time in
the order its work began, the process derived again at each addition: across the 171,000 projects every step and
order derived before was kept. An added step came after work it feeds had begun in 10 of the 14 DSLIB IT projects,
73 of the 225 machine shop orders and 4 of the 16 houses: overlapping work, which the process orders and the typed-in
records do not. In MIMIC-IV it was 7% of stays until the ward was split by its input, a ward before intensive care for
a patient who deteriorates and a ward after it; on the rebuild of 2026-11-28, 222 stays, 216 of them readmitted to
intensive care after a ward stay, which one step of each kind folds together.

Steps against the whole project. Forecast from the start, the steps lead where projects vary in structure and the
past is long enough: the machine shop's orders, on 31 distinct processes (33% against 41%, on the 125 of 155 orders
both forecast, the model 150), and the outbreaks (56% against 81%, on 263 of 500, the model 342). They are level where
projects are alike and plentiful (MIMIC-IV 37% each, the tablet batches 5% each, the mines' days 16% against
15%, Moodle 60% against 62%) and behind for the loans (67% against 60%), the civil cases (57% against 53%, on 379
of 500, the model 451) and the mines' hours (41% against 37%). The building permits (98% against 107%, on 461 of 500) and HOT (145% against 879%, on the 50
of 500 tasks the model forecast) fail for both, forward, for the window above. Before the leak in the folds was
fixed, a quarter of the records each forward block learnt from not yet ended, the permits read 65% against 75% and HOT
57% against 62%, both calibrated; those figures no longer stand.

On the ratio error, over and under alike (rescore.txt, the same projects), the verdicts stand: ahead for the machine
shop (41% against 51%), the outbreaks (97% against 115%), the permits (164% against 171%) and HOT (177% against
1,039%); behind for the loans (99% against 87%) and the civil cases (77% against 71%); level for the tablets (5% each)
and LaDe (33% against 34%). Moodle stays a little ahead (105% against 111%). The mines' hours fall further behind (59% against 45%), the model's median above the actual
for 73% of inspections against the baseline's 55%: the typical error had flattered it. Project by project, by block
(rescore.txt, 2026-12-21), the model is closer beyond chance for the machine shop (78 orders against 47, p 0.007), the
blueprint proofs (210 against 131, p 0.010) and Moodle, contexts off (283 against 217, p 0.014); the baseline beyond
chance nowhere, the loans' 216 against 283 resting at the floor four blocks allow (0.125). HOT's lead (39 against 11)
and the outbreaks' (120 against 97) are not beyond chance by block (p 0.25 and 0.13).

The pinball loss over r 0.5, 0.8 and 0.9, on the log scale so it is proper and no project's size weights it
(proper-scores.txt; with intervals resampling whole folds, calibration-margin.txt): the model is ahead beyond chance
for the machine shop (0.17 against 0.31), HOT (0.45 against 1.50), the outbreaks (0.96 against 1.13), the blueprint
proofs (0.78 against 0.83) and, contexts off, the building permits (0.51 against 0.57) and Moodle by a little (0.34
against 0.35); the baseline for the loans (0.46 against 0.39), as on typical error; level for the mines, the civil
cases, MIMIC-IV, LaDe, the tablets and the houses. (A first version divided
the pinball loss by the actual, which weights each case by its outcome and so is not proper; it favoured forecasting
low, and its disagreements with the typical error were partly of its own making.)

Forecasting during progress, the project control phase of dynamic scheduling [vanhoucke2012], here a by-product of
the trace. After each step done, the amount still to come was forecast from the steps still
to do, against the whole project's forecast given the amount spent. The comparison favours the steps by design: the
model knows which steps remain, and in what order, read from the project's own records, where the baseline knows only
how much has been spent; and the specifications are themselves built from the records. So the lead measures the
worth of knowing what remains, not of forecasting it. Two features of the test favoured the steps further and are
being corrected (rerunning 2026-11-28): a checkpoint where the whole-project forecast had no sample beyond the
amount spent was dropped for every forecast, leaving out its worst cases (now scored as its miss), and projects whose
steps overlap are left out (now counted in each report). A fourth forecast is added, the remaining steps forecast
whole from past projects that ran them, so the steps are also compared with a baseline that knows what remains. The steps lead at every checkpoint for the machine shop (34%
against 56% after one operation, 41% against 96% after six, closer in 92 orders against 33 and up to 104 against 7),
Moodle's issues (53% against 64% after one step, 66% against 86% after three, closer in 341 against 159 and 147 against
5) and the tablet batches after start-up (19% against 41%, closer in 578 against 215); from the second step for the
loan applications (49% against 56%, closer in 111 against 75) and the mines (14% against 17%, closer in 200 against
124 after two and 226 against 97 after three, on the inspections whose steps did not overlap); and for MIMIC-IV from the first step, with the short discharge
step folded into the ward (34% against 39%, then 28% against 34%), both forecasts knowing in advance which care
settings a stay passes through. The building permits after review are closer permit by permit (281 against 106) but
level on typical error (100% each); for the civil cases the whole case given the days spent is the closer after one
and two steps (82% against 64% after two). Leave-one-out, with the long projects in the past, the steps' lead holds
from the second or third step: the permits (338 against 160 after review), the civil cases from the third (85
against 46), the loans from the second (121 against 86).

The project's own record so far, how far its done steps ran over their forecasts, carries little into the rest:
scaled by it in full, the forecast is worse almost everywhere (Moodle after one step 53% to 92%); by a share learnt
from earlier projects, judged against a placebo (another project's record), a little carries for the machine shop's
first two operations (closer than the placebo in 79 orders against 51) and the building permits after review (265
against 199), and none for the civil cases, Moodle's issues and the loans after two steps slightly worse. Against earned value on
DSLIB IT, the cost so far against the model's forecast of the work earned brings the first tracking period's error
from 21% to 14%, against the cost performance index's 13% and the placebo's 17% (13 projects).

Context. A context read from a record's time, with no change to the specification, sharpens the steps it bears on,
each step forecast once it is ready: the weekday an issue joins integration and testing (Moodle, 66% to 52% and 80% to
55%, every run forecasting the same issues), where a random weekday with as many values, as a placebo, leaves both
exactly as without context. Elsewhere the gain is about a point, compared on the projects every run forecast: the
hour of a pickup (LaDe, 31% to 29% on 416 pickups, four random hours 30-34%). The month a permit's stage becomes ready sharpens its final
inspection (81% against 107%, three placebos 97-100%) and worsens its foundation (93% against 77%). A context is
read at the step, once the step is ready: a whole-project forecast at the start does not know when its later steps
will become ready, or who will take them, so whole-project gains from context carry hindsight and are not counted.
A context also splits the past records, leaving steps without a forecast where its value has too few (the permits'
month gives a whole-permit forecast for only 256 of 500). A context that does not bear on the work thins the records each step is
forecast from and makes it worse (the month an outbreak began, 56% to 64%). Mixing a weak context with everyone's
records, rather than filtering on it, does not rescue it.

Agents. Forecasting a step from the agent's own records and the pooled records, mixed in the proportion h / (h + 20)
for an agent with h past records, is within two points of the better of the two in 31 of 45 steps and bands of past
records across eight datasets, and better than both in 13; these are counts of point differences, with no interval
on each, so some of the thirteen will be chance. The agent's own records help where agents differ and have a record
at the step (the mines' offices, 30-33% against 33-36%; permit contractors with five or more past permits at the final
inspection, 85% to 72%; Moodle's testers, 77% to 64%), hurt newcomers, and over the whole project add nothing. Agents
keep their relative speed between the two halves of each dataset's dates (rank correlation 0.5-0.9). Their own speed
changes with experience in five of twenty-one steps, and a sixth at the edge, against about one expected by chance at
the 95% intervals used (five or more by chance under 1% of the time), each step done by one agent against the model's
forecast of it (2026-12-07): building contractors at the final inspection (5% quicker per doubling of their
executions, 95% interval 3-8%), loan staff handling leads (5%, 2-9%) and Moodle's testers (7%, 1-15%) quicker;
Moodle's integrators (6%, 0-9%, 14 people) and the loans' offer follow-up (12%, 5-19%, 10 staff) slower; the judges
closing cases slower at the edge (2%, 0-3%), the caseload growing; MSHA's field offices do not change (0%, within 1%).

Transfer. A project type with few projects of its own is forecast better from the steps it shares with other types
where the work is alike (MSHA coal inspections, with ten of their own, 55% from the other commodities against 65% from
their own) and worse where it is not (building permit types, HOT projects). The transfer test ignores the dates, a
type's own and the others' projects drawn from any time.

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
- Contracts, and choosing among offers: HOT and the blueprint proofs record who took a task, not who else considered
  it. What the blueprint proofs show of self-selection: contributors claim by what the task is, its kind and module
  (well beyond chance), pass over the slower modules as a crowd, and return to the kinds and modules they have done;
  not that each picks what they themselves do fastest.
- The forecast of a single tool's failure: too rare (about 1% of device-days in MIMIC-IV) for a tool's type and age to
  sharpen it, though both shift the rate.
