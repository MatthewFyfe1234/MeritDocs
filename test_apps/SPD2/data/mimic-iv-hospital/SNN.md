# MIMIC-IV hospital: tests for the SNN paper's healthcare example

One question each, in order of value. Results go below, each under its own ### heading.

## The tests

1. Balanced fluids against saline (ICU): kidney injury from creatinine, dialysis, death in hospital and stay length, given the arrival descriptors; direction against SMART. Needs the importer to record fluid type as a material at the step, the outcome a metric depending on it.
2. Diffusion across caregivers: each caregiver's balanced share by band (2014–2016, 2017–2019, 2020–2022); do those who shared stays with high adopters raise their share by the next band more than those who did not, against shuffled contacts.
3. Diffusion across units: the same between ICUs (medical, surgical, cardiac and so on), standing in for diffusion between organisations.
4. Where improvement is needed: steps ranked by unexplained spread around the forecast, scaled by volume and a hospital's priorities (time, bed-days); the ranking held between two random halves of the admissions.
5. The discharge-hour lever: Release bed's duration against the hour of the last discharge order, within like cases, against the forecast, with a placebo hour.
6. The continuity lever: distinct caregivers at a step kind, or hand-offs per stay, against duration and outcome, within like cases, across all stays.
7. An intermediate measure for a late outcome: whether creatinine at discharge, or the kidney outcome of test 1, carries readmission's signal (the surrogate chain).
8. Caregiver strengths hold: each caregiver's effect on duration and on outcome at their steps, given the case; agreement between two random halves of the stays.
9. No all-rounder: caregivers' effects on duration against their effects on outcome (readmission, death); a weak or negative link means the priorities decide who ranks first.
10. Priorities reorder the ranking: caregivers ranked under weightings of duration against outcome; how far the order moves.
11. General or step-specific strengths: whether a caregiver's effect at one step kind predicts it at another.
12. A step's cost depends on the metric: steps ranked by share of duration and by share of a bad outcome; how far the orders differ.
13. Emergent trends: practice shifts across the year bands (balanced fluids, stay length, discharge hour), the specifiers' priorities moving.
14. Learning from the trace: forecasts on a fixed held-out set, trained on growing slices of admissions.
15. Matching gain: held-out stays forecast with their caregiver and with the top-ranked qualified one; the gap as the forecast value of matching, not a causal claim.
16. Unit-level priorities: each ICU's revealed weighting of duration against outcome, read from which caregivers it uses; whether units differ more than chance.
17. Credit backwards: a late outcome (readmission) apportioned to the steps of the stay by their unexplained spread; whether the steps credited agree between halves.
18. Bottleneck of diffusion: for an adopted practice (test 2's), whether adoption stalls at units or caregiver bands with few shared stays, the contact network as the constraint.
19. Specialists on hard cases: whether top-ranked caregivers' advantage grows with case difficulty (acuity at arrival), or holds flat.
20. Stability of the network: whether the step kinds and arcs learnt from one year band forecast the next band as well as its own.
21. Caregiver preference as the allocator: the caregiver's balanced share on their other stays as an instrument for the patient's fluid; choice follows who was on duty, not the case (TBP's allocated share).
22. Before and after in the adopting unit: the cardiac ICU's outcomes across its jump in balanced share (12% to 36%), against the other units over the same bands (difference-in-differences).
23. A negative-control outcome: one fluids cannot plausibly affect; a balanced–saline difference in it measures who gets which fluid.
24. Restrictive transfusion as the diffusion case: the haemoglobin before each first transfusion, by caregiver, unit and band; a known-answer innovation (TRICC, 1999, onward) with adoption read from records already in the trace.
25. Widen the cut: tests 2, 18 and 8's outcome side on all ICU stays, not the 10,000-admission sample.
26. As-if random caregiver assignment: caregiver effects re-estimated within arrival slots (hour and weekday, which survive the date shift), to check test 8's effects are not selection.
27. Outcomes at team level: outcome effects pooled by team or unit at a step, where per caregiver they are noise; the process level SNN needs.
28. Departures: caregivers present in one band and absent from the next; whether their steps run longer for their successors, against units that kept their staff.

Tests 1 and 2 carry the example, and test 1 could become the empirical evaluation; then 4, on existing outputs; then 5 and 6; then 3 and 7. Of the rest, 8 to 10 carry the ranking side of the thesis and 14 the network claim; 15 to 20 are speculative. Of 21 to 28: 21 to 23 address the innovation's confounding, 24 and 25 the diffusion's sample size, 26 to 28 optimisation and knowledge retention.

Added 2026-12-26, for the SNN paper's opening: harm that develops in care, adds to the stay, is avoidable by known practice, and is not traced. Each gives the direction expected and its pass mark, fixed before any run of these; none is edited once the first run starts. Seen by then: the metrics the build records and their counts (the first antibiotic on 5,545 admissions, Vancomycin 872 and Piperacillin 229 of them; creatinine peak and last on 9,115; the ICU unit on 3,205, its largest CVICU 1,565; the five year bands), and none of these tests' readings. A kidney injury is the standard criterion on the records already built (`fluids.kidney`): the stay's peak creatinine 1.5 times the value at arrival, or 0.3 mg/dL above it. Like cases are the dataset's own (case type, age band, and the held factors: admission route, comorbidities, lactate). Each result is an association the records show, not a cause.

29. Harm follows the drugs known to carry it (`acquired risk`): each first antibiotic given to 50 or more admissions, the share with a kidney injury less the share expected among like cases, with a bootstrap interval. Pass if Vancomycin's and Piperacillin's excesses are both above zero, their intervals above zero, and both above the median antibiotic's.
30. The harm adds days and readmissions (`acquired cost`): the stay's days (its records' durations summed) and readmission, injured against not, each less the like cases' expectation. Pass if the injured stay a median 1 day or more longer, its interval above zero, and their readmission excess is above zero.
31. Units differ in it once the case is held (`acquired units`): each ICU unit with 50 or more admissions, its injury rate less its admissions' like-case expectation; the spread of the units' excesses (their standard deviation) against 1,000 shuffles of the units among those admissions. Pass if above 95% of the shuffles.
32. A unit's difference persists (`acquired years`): each unit's excess by year band, the units with 20 or more admissions in both bands of a consecutive pair; the rank correlation of one band's excess with the next's, pooled over the pairs. Pass if +0.3 or more over 2 or more pairs.

## Results

### 4. Where improvement is needed

`py -m testing.forecasting.step_spread mimic-iv-hospital`, duration only (bed-days not a separate metric yet). 41,837 projects, 24 steps.

- Steps differ in spread beyond chance (p 0.005); spread ranks persist between random halves (+0.72).
- Duration left unexplained (spread × volume × median forecast): emergency medicine 34%, general medicine 22%, orthopaedics 18%; the next seven 1–5% each.
- The ranking holds between random halves: rank correlation +0.97, 10 of the top 10 shared.
- Bed management has the most records (9,025) but the least spread (2.94), so it ranks only 7th.

Outcome below: died or readmitted, less its expected rate among like cases (case type and age band). Caregiver effects: median ratio to the model's forecast. Halves: random halves of the admissions.

### 1. Balanced fluids against saline (partial)

`py -m simulation.fluids mimic-iv-hospital`: lactated Ringer's against 0.9% saline at Give drugs, fluids and blood, the materials as imported. Kidney injury: peak creatinine 1.5 times arrival or 0.3 mg/dL above it (KDIGO's creatinine criteria, no time windows).

- 137 ICU stays given only balanced fluid, 1,166 only saline.
- Death, against like cases: balanced 3 points lower (95% from 7 lower to 1 higher), SMART's direction but not clear of chance.
- Kidney injury: balanced 8 points higher (95% from 1 lower to 18 higher), against SMART's direction, not clear of chance.
- Died or readmitted: balanced 2 points higher (95% from 5 lower to 10 higher), no clear difference.
- Duration against forecast: balanced 1.04, saline 0.87; balanced stays run longer than forecast.
- Who gets balanced fluid is not random (mostly cardiac surgery, see test 3), so like cases by case type and age do not settle it.

`py -m simulation.fluids mimic-iv-hospital "within=ICU unit"`: compared within each ICU unit with 10+ stays of each, weighted by balanced stays.

- Death: no difference (−0.7 points, 95% −4.1 to +3.2).
- Died or readmitted: +5.8 points (95% −2.2 to +14.4), not clear of chance.
- Kidney injury, only the cardiac vascular ICU has enough: balanced +18 points (95% +4.5 to +31.5; 55 and 292 stays), against SMART's direction.
- Within the cardiac ICU the operation still differs (bypass, valve), so this is not a causal finding.

### 5. The discharge-hour lever

`py -m testing.forecasting.discharge_hour mimic-iv-hospital`: Release bed's duration against forecast, by the hour of the last discharge order.

- Before 11: 1.31 of forecast; 11 to 14: 0.99; 14 to 17: 0.83; 17 on: 0.70 (9,025 stays).
- Rank correlation −0.22; hours shuffled among like cases never as far in 200 (p 0.005).
- An early order goes with a longer Release bed, likely the wait from order to leaving; the lever acts on that wait.

### 6. The continuity lever

`py -m testing.agents.continuity mimic-iv-hospital`: stays compared with the same number of caregiver-named steps
(rerun 2026-12-30, the same).

- Fewer caregivers, quicker against forecast: 2 steps, 0.70 with one against 0.91 with two; 3 steps, 0.48, 0.69, 1.03; 4 steps, 0.65, 0.65, 0.81, 1.15.
- Outcome: no consistent pattern (within ±0.06).
- The direction is open: a short step fits within one shift, so it meets fewer caregivers because it is quick. Not evidence that continuity quickens a stay.

### 8. Caregiver strengths hold

`py -m testing.agents.effects_hold mimic-iv-hospital`

- Duration: 101 caregivers with 10+ in each half; rank correlation between halves +0.55, shuffled labels never as high in 100 (p 0.010).
- In follow-ups designed after the first results: early against late (`dates`): +0.47 over 104 (p 0.010). Within year bands (`within=band`): +0.25 (p 0.010); the era carries about half.
- Outcome, acuity at arrival held (admission route, comorbidities, lactate): 37 caregivers; +0.02 (p 0.46); early against late (a follow-up) +0.17 (p 0.05). Too few outcomes per caregiver to rank on.

### 9. No all-rounder

`py -m testing.agents.all_rounder mimic-iv-hospital`

- 309 caregivers; rank correlation of duration effect with outcome effect −0.10.
- 12 of the quickest 77 also among the best 77 on outcome, against 19 were they unrelated; the quickest ranks 59th of 309 on outcome.
- With the two read on different stays −0.08 (95% interval −0.18 to +0.01): no link seen, but the outcome ranking is noise (+0.04 between halves), so untestable.

### 10. Priorities reorder the ranking

`py -m testing.agents.priorities_rank mimic-iv-hospital`: 309 caregivers, weight w on duration, 1 − w on outcome.

- Against the even weighting: all outcome (w 0) shares 3 of the top 10, rank correlation +0.68; all duration (w 1) shares 6, +0.62.
- First place changes with the weighting (three different caregivers across five weightings).
- Read with test 8: the outcome side is noise per caregiver, so the reordering is real but the outcome ranking is not yet meaningful.

### 11. General or step-specific strengths

`py -m testing.agents.step_specific mimic-iv-hospital`

- Each step read on a different half of the stays, so the two share no patient: 23 caregivers; effect at one against the other +0.63, above their own main step's split-half +0.46.
- Within the year band +0.36 (95% interval −0.13 to +0.72), against +0.24 within the main step: much of it was the era, and on 23 caregivers whether strengths are general is unread.

### 12. A step's cost depends on the metric

- Dropped: a step's excess is that of every stay passing through it, so it marks where the sickest go (EVIDENCE-SNN.md).

### 15. Matching gain

`py -m testing.agents.matching_gain mimic-iv-hospital`: 7 steps with 3+ ranked caregivers, 767 later stays.

- The earlier top quarter against the rest: forecast 16% less, realised 8% in the later half. The forecast overstates about twice.

### 17. Credit backwards

`py -m testing.handovers.credit_backwards mimic-iv-hospital`: 21 steps; readmission or death, longest quarter less shortest.

- Acuity at arrival held. Most credit: critical care nurse step 5, +17 points; next general medicine, vascular surgery, orthopaedics, cardiac surgery, +5 to +8.
- Credit holds between halves only partly: rank correlation +0.42.

### 19. Specialists on hard cases

`py -m testing.agents.hard_cases mimic-iv-hospital`: quickest and slowest quarter of 192 caregivers, ranked on one half, read on the other.

- Duration gap (log) grows with comorbidities: none −0.63, 1 to 2 −0.80, 3 or more −0.95.
- Outcome: the quickest slightly worse in each band (+0.00 to +0.08), as test 9.

The tests below needed the importer to add the year band (on the patient, read by no forecast), the first ICU stay's unit and the creatinine's peak and last value during the stay. The reimport added 21,435 records and changed none. The data has five year bands, 2008–2010 to 2020–2022.

### 2. Diffusion across caregivers

`py -m testing.diffusion.diffusion_caregivers mimic-iv-hospital`

- Only 21 caregiver-band pairs with 3+ ICU stays in a band and the next; 5 exposed to a high adopter.
- Exposed caregivers' balanced share fell 29 points more than the rest; shuffled exposure as large in 973 of 1,000 (p 0.97). No sign of diffusion through shared stays.
- Too thin to test: the sample has 3,198 ICU stays over 15 years, one named caregiver each.

### 3. Diffusion across units

`py -m testing.diffusion.diffusion_units mimic-iv-hospital`

- Balanced share by band, cardiac vascular ICU: 8%, 12%, 36%, 36%, 30%; the medical ICU 3%, 9%, 3%, 4%, 0%. The cardiac unit adopted; the others barely moved.
- Units spread apart, not together: spread 0.05, 0.03, 0.14, 0.12, 0.14.
- A unit's change does not follow the others' lead beyond chance (+0.33 over 16 unit-bands, p 0.79).

### 7. The surrogate chain

`py -m testing.diffusion.surrogate mimic-iv-hospital`: 9,623 stays with readmission recorded, 18.3% readmitted.

- Kidney injury carries readmission's signal: readmission 4.6 points above expected with it, 1.4 below without (1,005 and 3,442 stays).
- Last creatinine against arrival: rose by a fifth or more, +3.1 points; within a fifth, −0.8; fell, +0.2.
- The chain for fluids: balanced against saline, kidney injury +8 points and readmission +5, the same direction, so the intermediate measure tracks the late one.

### 13. Emergent trends

`py -m testing.diffusion.trends mimic-iv-hospital`: by band, 4,244, 2,105, 1,728, 1,355 and 568 admissions.

- Balanced share of ICU stays: 5%, 9%, 13%, 19%, 23% (rank correlation with band +0.17).
- Duration against the forecast, which reads no band: 0.70, 0.84, 0.91, 0.95, 0.97; stays have lengthened against what the case predicts.
- Readmission: 22%, 18%, 15%, 15%, 13%; death: 3.3%, 3.6%, 4.3%, 4.2%, 5.6%.
- Discharge-order hour flat at about 13:45.

### 14. Learning from the trace

`py -m testing.forecasting.learning_curve mimic-iv-hospital`, scored by steps (MIMIC's admissions are not timed whole): 200 admissions, each step's forecast from N past admissions, the model against the step's plain past values.

- The model forecasts few steps from a small past: 56 of 1,621 at N 10, 941 at N 1,000, as its case-type matching needs like cases.
- Where both forecast, the model's typical error is 75–84% against the plain one's 64–71%, at every N.
- Against the claim with every descriptor read; on MIMIC the numerical ones (age, weight, arrival labs) lose to the plain one, as RESULTS.md's descriptors runs found.

`py -m testing.forecasting.learning_curve mimic-iv-hospital "descriptors=case type,admission route,sex"`: the categorical descriptors alone.

- Steps forecast grow with the past: 312 of 1,621 at N 10, 1,202 at N 100, 1,669 at N 1,000.
- Typical error falls as the past grows: 76–86% up to N 300, then 69%, 68%, 67%; the plain one stays at 71–77%.
- The model beats the plain one from about 1,000 past admissions on (67% against 73% at the full past). It learns from the trace, but needs many like cases to match on.

### 16. Unit-level priorities

`py -m testing.agents.unit_priorities mimic-iv-hospital`: 1,020 ICU stays by caregivers with 10+ steps and outcomes; each unit's caregivers' mean effects.

- Duration (times the forecast): coronary care 0.49, medical 0.94, medical/surgical 1.08, cardiac vascular 1.15 (950 of the stays).
- Outcome: medical ICU's caregivers best (−0.18), the rest −0.02 to −0.06.
- Shuffled units never spread as wide (p 0.005 both), but the shuffle breaks up each caregiver's stays, which sit in one unit, so this overstates; and outcome effects are noise per caregiver (test 8). Not a finding yet.

### 18. Bottleneck of diffusion

`py -m testing.diffusion.diffusion_bottleneck mimic-iv-hospital`: the same 21 caregiver-band pairs.

- Contacts against change in balanced share: rank correlation 0.00; by third of contacts +0.06, −0.04, +0.11. No sign of the network constraining adoption; too thin, as test 2.

### 20. Stability across years

`py -m testing.diffusion.band_stability mimic-iv-hospital`: each band's steps forecast from the band before and from its own.

- Typical log error, earlier band against own: 0.78 against 0.78, 0.79 against 0.75, 0.76 against 0.81, 0.78 against 0.76; the earlier band closer on 48–53% of steps.
- What is learnt in one band forecasts the next as well as the next forecasts itself.

### 21. Caregiver preference as the allocator

`py -m testing.diffusion.iv_preference mimic-iv-hospital`: 448 ICU stays whose caregiver has 5+ other stays (36 caregivers), within units.

- First stage: the caregiver's preference moves the patient's fluid (correlation +0.20, F 19), strong enough to use.
- Death: balanced −7.5 points (95% −30 to +7); died or readmitted +35 (−25 to +120); kidney injury +34 (−40 to +119).
- Intervals far too wide to conclude: 36 caregivers is too few for this design.

### 22. Before and after in the adopting unit

`py -m testing.diffusion.unit_did mimic-iv-hospital`: the cardiac vascular ICU against the other units, before 2014 and from 2014; balanced share 10% to 35% there, 5% to 8% elsewhere.

- Died or readmitted: −0.6 points (95% −6.3 to +5.2); death +0.6 (−2.9 to +3.9); kidney injury +2.3 (−4.9 to +10.0).
- The unit's shift to balanced fluid did not change its outcomes measurably. The kidney gap of test 1 (+18 within the cardiac ICU) does not appear at the unit level, so it is most likely who gets which fluid.

### 23. Negative controls

`py -m testing.diffusion.negative_control mimic-iv-hospital`: measures taken before the fluid, balanced against saline, as standardised differences after like cases.

- Beyond chance: glucose −0.17, bicarbonate +0.18. Near it: haemoglobin +0.21, weight +0.19, creatinine −0.14.
- Comorbidities and prior admissions balanced (0.00 to 0.01).
- The groups differ at arrival by 0.1–0.2 standard deviations on labs: the patient-level comparisons of test 1 measure in part who gets which fluid.

### 24. Restrictive transfusion

`py -m testing.diffusion.transfusion mimic-iv-hospital`: 740 first transfusions with the haemoglobin before; restrictive below 8 g/dL.

- Median haemoglobin before transfusion: 8.5, 8.5, 8.0, 7.5, 7.0 across the bands; restrictive share 31%, 34%, 49%, 63%, 85%. A clear diffusion of a known-answer practice.
- By unit: medical ICU 57%, 66%, 90%, 83%; medical/surgical 64%, 75%, 100%; coronary care 18%, 54%, 61%; cardiac vascular 17%, 21%, 32%, 57%, 90%. The medical units adopted first, the cardiac unit about a decade later.
- Across caregivers: 19 caregiver-band pairs, 17 exposed, too few for the exposure test.

### 26. As-if random caregiver assignment

`py -m testing.agents.arrival_slots mimic-iv-hospital`: 20,290 caregiver steps, residuals taken within 21 arrival slots (weekday, third of the day).

- Split-half rank correlation of caregiver effects: +0.55 without slots, +0.36 within (101 caregivers).
- Effects within slots follow those without at +0.89. Most of test 8's caregiver effect survives; some was when they worked.

### 27. Outcomes at team level

`py -m testing.agents.team_outcomes mimic-iv-hospital`

- Acuity at arrival held (admission route, comorbidities, lactate). By ICU unit: outcome effects hold between halves, +0.73 over 9 units (p 0.025).
- By job: +0.34 over 17 jobs (p 0.11), not clear of chance.
- Outcomes that are noise per caregiver (test 8) hold at the unit, the level a process model can rank.

### 28. Departures

`py -m testing.agents.departures mimic-iv-hospital`: 107 caregiver-bands followed by leaving; 47 step-bands.

- Leavers' share against the step's change by the next band: +0.08. Steps with more leavers 1.16 times their earlier level, fewer 1.11.
- No measurable knowledge loss at this grain.

Test 2 rerun after its code was shared with test 24: unchanged.

### 29. Harm follows the drugs known to carry it (`acquired risk`): passed

Of the 4,685 admissions whose creatinine gives both readings, 1,119 (23.9%) show a kidney injury. By first antibiotic,
the share with it less the share expected among like cases: Vancomycin +8.0% (+3.9 to +11.8, 521 admissions),
Piperacillin +8.0% (+0.9 to +15.6, 151), against a median of +3.4% over the 9 antibiotics read, and Cefazolin, the
commonest, at −0.4% (−3.0 to +2.4, 1,107). Both watched drugs are above zero with their intervals above zero and above
the median, as predicted. The records already hold what the claim needs: the harm develops during the stay, and it
falls more on the admissions given the drugs the literature names. Which antibiotic was first is not a choice made at
random, so the excess is what the records show, not a cause; pairs of drugs given together are not read here, only the
first.

### 30. The harm adds days and readmissions (`acquired cost`): not passed on the stay, the outcome as expected

Each measure less its like cases' expectation, the harmed against the rest. The bad outcome (death in hospital or
readmission within 30 days): harmed +9.6% (+6.9 to +12.4, 1,119), the rest −2.2%, an excess as predicted. The stay's
days, its records' durations summed: harmed −24.98 (−26.50 to −22.18, 1,114), the rest −29.06. Both groups sit far
below their expectation, so the mark's "1 day or more above the expected" cannot be met: the expectation is a mean
over like cases, which a few very long stays pull above the median of every group. It was a fault in the measure,
fixed before the run in the prediction and so left as it stands, and the test is not passed. Not predicted, read from
the same two figures: the harmed stay a median 4.08 days longer than the rest of their like cases. Each stay's
durations summed counts its parallel steps, so it is not the stay's calendar length.

### 31. Units differ in it once the case is held (`acquired units`): passed

On the 2,290 admissions with an ICU unit, each unit's share with a kidney injury less its admissions' like-case
expectation, for the 7 units with 50 or more: Neuro Intermediate +6.7% (65), CCU +6.6% (145), SICU +4.6% (156), MICU
+3.3% (448), CVICU +0.7% (1,065), MICU/SICU −0.5% (305), TSICU −1.8% (59). Their excesses spread 0.058 against a
median 0.015 over 1,000 shuffles of the units among the same admissions, above every shuffle. A gap of some 8 points
between the units at either end remains once the case type, age and held factors are matched: the differences are
real in the records, and larger than the case alone explains. Which patients reach which unit is not random, so the
spread may still hold differences in case the descriptors do not carry.

### 32. A unit's difference persists (`acquired years`): not passed

Each unit's excess by year band, the units with 20 or more admissions in both bands of a pair: 2008-2010 to 2011-2013,
5 units, +0.10; 2011-2013 to 2014-2016, 5 units, +0.20; 2014-2016 to 2017-2019, 3 units, −0.50. The last pair holds
one unit, too few to read. Pooled over the 3 pairs, 13 unit-pairs: −0.14. A unit's excess in one band says nothing
about its excess in the next, so on these records the differences of 31 do not hold still long enough to be read as
one unit's standing effect. With 3 to 5 units a band and 20 to a few hundred admissions each, a band's excess is
mostly noise: the test is weak, not the claim refuted. Its first run also counted a unit once for each band it
appears in, which let the one-unit pair through; rerun with each unit counted once a pair, the pooled figure moved
from −0.10 over 4 pairs to −0.14 over 3.

### Reading a deviation

`deviation_read mimic-iv-hospital duration`, 5,353 steps of 1,480 stays, leave-one-out, a lead (2026-12-30).

- Each step runs over r 0.8 28%, not 20%. Stays with a step over run above independence's share (2 steps 44% against
  36%, 5 82% against 67%, 6 or more 83% against 74%).
- One step's deviation says much: after a step over the next runs over 37%, after one within 24%. The rest of the
  stay over its medians' sum 59% against 48%.
- Judging the next step against what it received is worse: typical error 127% against 116%, though nearer on 1,485
  and further on 1,310 (p 0.001), over 0.27 against 0.24.
