import { Cite } from '@/components/paper';
import { assigned, built, none, type Source } from './helpers';

export const mimic: Source = {
    name: 'MIMIC-IV', slug: 'MIMIC', doc: 'spd-data-mimic',
    modes: ['reasoned', 'observed', 'ran', 'before'],
    contexts: { weekday: none('Dates are shifted per patient.') },
    checklist: {
      ...built('20,775', 7),
      ...assigned('Care is assigned, not chosen.'),
      floors: { status: 'tested', note: 'Admitted caregivers overrun less.' },
      forecasting: { status: 'tested', error: 42, over: 0.22, note: 'Calibrated.' },
      descriptors: { status: 'partial', error: 42, over: 0.22, note: 'Age and weight add nothing.' },
      unimodal: {
        status: 'tested',
        note: 'The operation’s second mode goes with the descriptors; pre-op’s survives, likely patients taken straight to theatre, which no descriptor records.',
      },
      'descriptors-categorical': { status: 'tested', error: 36, over: 0.19, note: 'The case type and admission carry the gain.' },
      'metric-kind': { status: 'tested', note: 'The discharge destination, a category, forecast calibrated.' },
      selection: { status: 'partial', note: 'Its gain is the care settings, known only once the course is.' },
      materials: { status: 'tested', note: 'Insulin, heparin and enoxaparin doses follow the patient’s state.' },
      dependent: { status: 'tested', note: 'Fifteen responses forecast, calibrated.' },
      'context-agent': {
        status: 'tested', error: 39, over: 0.21, from: 42,
        note: 'The caregiver, as caregivers follow the case; nothing beyond the descriptors.',
      },
      'context-tool': { status: 'tested', error: 42, over: 0.22, from: 42, note: 'The ventilator’s make adds nothing.' },
      'context-material': {
        status: 'partial', error: 42, over: 0.22, from: 42,
        note: 'Sedation adds nothing to the stay; the dose given halves a treated response’s error.',
      },
      'context-hour': { status: 'tested', error: 40, from: 42, note: 'The hour, as it follows the case; within a caregiver’s own steps it differs at and before surgery, beyond the descriptors, but too little to sharpen them, even in four bands.' },
      'context-other': {
        status: 'tested', error: 38, from: 42,
        note: 'The service holding the patient, as it follows the case; the skillsets consulted add nothing to the stay, but name the destination better (44% to 48% taken).',
      },
      'exposure-level': none('Dates shifted per patient.'),
      pooled: {
        status: 'partial', error: 38, from: 42,
        note: 'As the caregiver alone; beside the descriptors, nothing (37% to 39%).',
      },
      transfer: { status: 'tested', note: 'Mixing a type’s own with the others’ is never the worse of the two.' },
      contracts: {
        status: 'tested', note: 'Job totals calibrated (42%, 0.20 over at r = 0.8); care is assigned, not taken.',
      },
      extension: { status: 'tested', note: 'Steps added in the order care began, all kept.' },
      'extension-effects': { status: 'tested', note: 'The ED doctor’s decision adds intensive care.' },
      reforecast: { status: 'tested', note: 'The steps lead from the first step, beyond chance from the second, calibrated.' },
      'earned-value': none('No plan recorded.'),
      downstream: { status: 'partial', note: 'Only the admitting doctor and the operation.' },
      'progress-outputs': { status: 'tested', note: 'Which inputs have arrived adds nothing to the time elapsed.' },
      'progress-telemetry': { status: 'tested', note: 'Ventilator settings follow protocol, so add nothing.' },
      deviations: { status: 'tested', note: 'A warning doubles the chance of an overrun.' },
      'context-spread': { status: 'tested', note: 'The hour’s spread persists (0.76), the caregiver’s weakly (+0.25).' },
      'context-apart': { status: 'partial', note: 'The ventilator’s make, within like cases; confounded.' },
      'along-paths': { status: 'tested', note: 'Care runs in turn, so the path and the sum agree.' },
      'interaction': { status: 'tested', note: 'No interaction: flat.' },
      'next-node': { status: 'tested', note: 'Brier skill 0.61.' },
    },
    source: (
      <p>
        MIMIC-IV 3.1 <Cite id={['johnson2024mimic', 'johnson2023mimic', 'pollard2026physionet']} />, published on
        PhysioNet under credentialed access, holds the
        admissions to the Beth Israel Deaconess Medical Center, Boston, with their transfers between care units,
        procedures in intensive care, orders and charting, each timed by the hospital&rsquo;s systems. It was chosen
        for the most complete trace found: caregivers, devices, drugs and fluids are named on each record, and
        bedside readings are taken by machine. The data is kept out of the repository, and only aggregate results
        are reported.
      </p>
    ),
    quality: (
      <p>
        Transfers and charting are timed by the hospital&rsquo;s systems as the care happened, to the minute; 1% of
        durations fall on whole hours. The dates are shifted per patient, one random offset each, keeping the intervals within a stay and the
        hour of day but losing the weekday, the season and the order of a caregiver&rsquo;s work across patients.
      </p>
    ),
    preparation: (
      <p>
        Every admission of three case types was used, chosen by billing group: coronary bypass, renal failure, and
        septicaemia or severe sepsis, 20,775 admissions. Left out, and counted, were admissions with no theatre or
        cardiac intensive care recorded for a bypass, with no care recorded in the emergency department, intensive
        care or a ward, with a step whose span has no end or ends before it starts (251), and with no weight recorded
        (2,575). Each step was timed by the events that start and end it, the transfers for the emergency department
        and the wards, theatre to the intensive care unit&rsquo;s first event, and ventilation to its end, so its duration is
        elapsed time, any waiting within the step included. The step
        was attributed to whoever ordered or charted most during it, the provider ordering most on the day of surgery
        standing in for the surgeon, who is not recorded. Each record is one metric&rsquo;s value at a step; the
        dose and the response it is given for are recorded at the step they occur in.
      </p>
    ),
    authoring: (
      <>
        <p>
          The master process was taken from a reference model of the hospital (M2) and the moves the stays make
          (M4), as the coverage report labels them. The steps were taken from that model, cut down to what the data time: emergency assessment,
          pre-operative workup and the operation, ventilation and weaning, intensive care, ward care before intensive
          care and ward care, 7 steps in 4 jobs. A patient admitted to a ward who deteriorates there takes ward care
          before intensive care, so that the ward after intensive care is fed by it alone.
        </p>
        <p>
          Each of the 18 arcs is a move between steps the stays make, carrying the patient, named for the move; one
          was reasoned, from ward care before intensive care to the ward after it. In 6 stays a step began before
          one the process puts ahead of it, 9 of 52,276 pairs. The specification was taken as the
          patient, with age, weight and whether the admission was planned; the condition, bypass with its grafts and
          ventilation after surgery, renal failure or sepsis; and the care settings, each its own node as a case may
          not need it. The care settings are read back from the transfers, so each stay&rsquo;s course of care is
          known to both the model and the whole-stay forecast in advance. The data was transformed into the
          model&rsquo;s form: 24 distinct selections, read back from the steps that ran (S2), deriving 14 distinct
          processes; 3,697 agents, 3 tools (the
          ventilator, the non-invasive ventilator and the CRRT machine) and 210 materials, the drugs and fluids given.
        </p>
      </>
    ),
    scoring: (
      <p>
        Each admission was forecast from every other&rsquo;s records, leave-one-out, as the shifted dates rule out
        blocks in time; 500 were tested, evenly spaced through the 20,775. The model is set against the step
        baseline, the model with neither descriptors nor context, each step against the plain median of its past
        records, and the whole stay against the reference class forecast on the same descriptors. Both know each
        stay&rsquo;s care settings in advance, as they are read back from the transfers; at admission, without them,
        the model mixes its forecasts over the courses past stays took. The typical error and calibration are as the
        coverage report defines them (its Section 3.4).
      </p>
    ),
    findings: {
      'Forecasting & risk': (
      <>
        <p>
          The step baseline, each step from its past records with neither descriptors nor context, is calibrated (42%,
          0.22 over at <em>r</em> = 0.8, on 500 stays). The case type and how the patient was admitted carry the
          gain (36%, 0.19); age and weight add nothing, alone or with them (36% with both). Pre-operative workup
          gains most, 48% against the plain median&rsquo;s 90%. The whole stay, forecast on the same descriptors, is
          as close (37%, 0.19): where the time is, in intensive care and on the wards, the case type says little. At
          admission, with the course of care not yet known, the model mixing its forecasts over the courses past stays
          took, the whole stay leads (39% against 41%). Matching past stays on the nodes selected, rather than the
          case type alone, gives 38% against 41%, but the gain is the care settings, read back from the transfers:
          on the nodes known at admission it is 41%, as on the case type. Renal failure, forecast from the other case
          types&rsquo; shared steps, does well from the start (40%), its own stays catching up only by a hundred;
          sepsis does not, its stays running longer in the same settings, nor bypass, whose intensive care and ward
          differ from the medical stays&rsquo;. Mixing a type&rsquo;s own stays with the others&rsquo;, in proportion
          to how many it has, is never the worse of the two, and better calibrated early (bypass with two of its own,
          0.04 over at <em>r</em> = 0.8 against 0.31).
        </p>
        <p>
          Context adds little to the time a stay takes. A caregiver&rsquo;s or device&rsquo;s own records can bear on
          a step only where they set its time: not where the time is prescribed, as for a booked appointment, nor
          where the step waits on another discipline or on the hospital&rsquo;s resources, as a nurse caring for a
          patient until theatre is free. Most of the stay&rsquo;s steps are of the second kind, bounded by transfers.
          Alone, against the step baseline, the attributed caregiver, the hour and the service take the whole stay
          from 42% to 39%, 40% and 38%; the ventilator&rsquo;s make and the sedation given nothing. Added to the descriptors, each
          leaves the forecast at 36% to 37%, as with none: caregivers, hours and services follow the case, and carry
          what the case type already says. A caregiver&rsquo;s own records are
          too few to help: mixed with everyone&rsquo;s they take the whole stay from 37% to 39%, and alone to 44%.
          The emergency department is the step its doctors most control, the admit order coming a median 0.8 hours
          before the patient leaves, and it is where a doctor&rsquo;s own records help most, the step&rsquo;s error
          falling from 34% to 32% for doctors with few records. Caregivers are attributed by
          who ordered or charted most, not recorded as responsible, which blurs any effect of their own. The
          ventilator&rsquo;s make separates runs (16% longer on one make within like cases), but its choice follows
          the patient.
        </p>
        <p>
          Where context does bear is on what a step produces. Fifteen responses, the change in a reading after a drug,
          a fluid or a run on a machine, are forecast from the level before and the dose, all calibrated (0.18 to 0.24
          over at <em>r</em> = 0.8): haemodialysis takes potassium&rsquo;s error from 0.50 to 0.28, CRRT
          creatinine&rsquo;s from 1.30 to 0.68, heparin&rsquo;s next PTT from 22 to 17. For the patients given
          magnesium, knowing the dose halves the error (0.32 to 0.15) and brings the forecast near calibration (0.60
          to 0.26 over), the untreated unchanged. Most of the gain is the level before, the dose being set to the
          patient. The patient&rsquo;s state sets the dose itself where a scale applies: insulin&rsquo;s dose follows
          the glucose, rising from 2 units under 136 to 6 above 236, and is forecast from it at 1.4 units against 2.0
          for the plain median, calibrated (0.22 over). The patient&rsquo;s weight sets others: a first heparin
          infusion&rsquo;s rate is forecast at 214 units an hour against 250 without it, enoxaparin&rsquo;s dose at
          14 mg against 20, and vancomycin&rsquo;s daily dose, with the creatinine, at 396 mg against 500, all
          calibrated. Magnesium and potassium repletion are mostly fixed doses. A CRRT filter wears with use, its pressure rising from 66 to 85, and at the same point in a run
          a fresh filter&rsquo;s is lower (68 against 84).
        </p>
        <p>
          The care each discipline gives, summed as a job, is
          calibrated (0.20 over at <em>r</em> = 0.8). Criteria on
          performance admit caregivers who overrun less (0.12 over at <em>r</em> = 0.8, against 0.25 for those
          excluded).
        </p>
      </>
      ),
      Control: (
      <>
        <p>
          Decisions taken during the stay extend it. The emergency doctors sending fewest patients to intensive care
          send 33%, those sending most 62%, persistently, and each intensive care stay adds about 95 hours. The
          likelihood of a further node, read from the stays with the same selection so far, beats the base rate
          (Brier skill 0.59). Where the patient goes on discharge, a category, is forecast from the skillsets consulted
          on the ward: two days into the ward stay, the consults so far raise the skill of forecasting home from +0.06
          on the descriptors alone to +0.14, and hospice from +0.01 to +0.09, calibrated (a 37% forecast of home
          comes true 39% of the time); a rehabilitation consult by then cuts the chance of going home from 43% to 7%.
          The disciplines bear on what the stay produces, not on how long it takes. During progress, the steps still to do
          lead the whole stay given the hours spent from the first step (34% against 39%), beyond chance from the
          second (28% against 34%), and calibrated, both knowing the care settings in advance. The discharge is
          folded into the ward for this test, as its two hours, left alone at many checkpoints, would favour the
          steps. With half a
          stay&rsquo;s steps done, a step running over doubles the chance the stay will (35% against 19%), and the
          steps&rsquo; sum running over a little more (39%).
        </p>
      </>
      ),
    },
};
