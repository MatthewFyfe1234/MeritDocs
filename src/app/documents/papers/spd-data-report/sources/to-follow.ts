import { built, none, type Source } from './helpers';

/** The sources whose reports are still to follow: their names, modes and preliminary checklists, read from SPD2's
    EVIDENCE.md and unverified (the central report marks them in red). Only what a source shows, in full or in part. */
const t = (note: string) => ({ status: 'tested' as const, note });
const p = (note: string) => ({ status: 'partial' as const, note });

export const generic: Source = { name: 'Generic', slug: 'Generic', doc: 'spd-data-generic', tone: 'grey', checklist: {} };

export const mimic: Source = {
    name: 'MIMIC-IV', slug: 'MIMIC', doc: 'spd-data-mimic',
    modes: ['reasoned', 'ran'],
    checklist: {
      build: t('10,000 projects of ten case types and 130 steps, the source’s own hospital model applied unchanged; 22 steps timed.'),
      derivation: p('The teams derived against those acting, precision 0.82, recall 0.96, partly circular; the source’s edges against the recorded order in 46%.'),
      forecasting: t('By step, calibrated (0.19 over at r = 0.8); forward between year groups within a few points of leave-one-out.'),
      floors: p('On performance with its risk, admitted caregivers fewer overruns, beyond each of 50 placebos; on the typical value within chance.'),
      'job-whole': t('After the same caregiver’s own step, 0.64 times as long, quicker for 61%.'),
      reforecast: p('Over the recorded steps, the steps still ahead closer than the whole given the time spent (89 against 10 after one), on the 110 of 500 admissions whose recorded steps run in turn.'),
      reissue: none('15% of jobs change their steps as the selection grows, but none can be scored, every job having an unrecorded step.'),
      'descriptors-categorical': t('Route and sex take the steps from 67% to 63%, the case type to 60%, calibrated.'),
      'metric-kind': t('Counts, rates, volumes and categories: ICU or ward, the destination, the antibiotic chosen, readmission.'),
      materials: p('The first antibiotic, from arrival, likeliest taken 52% against 41%.'),
      dependent: p('The glucose fall after insulin follows the dose (99% against 218%); the haemoglobin rise not the volume.'),
      transfer: p('Pooled across case types, more steps forecast and calibrated; ahead for psychoses, level or behind elsewhere.'),
      'context-hour': t('Beyond its placebo at the neurologist’s discharge (53% against 91%); nothing beside the descriptors.'),
      'progress-telemetry': p('Infusions whose rate changed: the volume left 3-15% off against 47-64%, but over too often (0.25-0.38 at r = 0.8).'),
    },
};

export const bpic2012: Source = {
    name: 'Loan applications (BPIC 2012)', slug: 'BPIC2012', doc: 'spd-data-bpic2012',
    modes: ['workflow', 'observed', 'ran', 'before'],
    checklist: {
      ...built('9,606', 5),
      forecasting: p('A little over forward in time (0.28-0.30 at r = 0.8), calibrated leave-one-out.'),
      thinning: t('Ahead with few past projects (68% against 83% from 10).'),
      'context-hour': t('The hour beyond its placebos at the leads (82% against 93-94%).'),
      'exposure-level': p('Staff on leads only.'),
      unimodal: p('The offer calls’ second mode told apart by the staff member.'),
      correlated: p('Totals over more than steps (0.30 against 0.26).'),
      floors: t('Admitted staff fewer overruns (0.14 against 0.27), beyond each of 50 placebos and resampling agents.'),
      allocation: p('The top pick quicker within like cases (0.57 times, 5 of 5 groups), no placebo as quick; resampling agents, the interval reaches no difference.'),
      'context-apart': t('Within the week and kind of application, staff differ stably at four of five jobs (+0.74 to +0.89 across halves, beyond every shuffle).'),
      contracts: p('From the eligible agents’ records no better (89% against 91%).'),
      'next-node': p('Brier skill 0.11.'),
      reforecast: t('The steps closer from the second, beyond chance.'),
      deviations: p('At half-way, the steps still to come run over 40% of the time after a summed overrun, 32% after a single step’s, against 33%: little.'),
    },
};

export const courts: Source = {
    name: 'Courts (SCALES)', slug: 'Courts', doc: 'spd-data-courts',
    modes: ['reasoned', 'observed', 'ran', 'before'],
    checklist: {
      ...built('14,958', 10),
      forecasting: p('Over forward in time (0.40), the window; calibrated leave-one-out.'),
      thinning: t('Ahead with few past projects (116 against 70 forecast from 10).'),
      selection: { status: 'partial', note: 'Step by step 58% against case type’s 98%; sixteen points known at filing.' },
      'descriptors-categorical': p('The whole case 56% against 58%.'),
      'metric-kind': p('Rulings level with the base rate once it is mixed in.'),
      'context-agent': {
        status: 'tested', error: 62, from: 60, note: 'The judge, assigned at random, adds nothing.',
      },
      'context-spread': p('The weekday’s spread persists (0.47).'),
      'context-apart': t('Judges assigned at random: settlement conferences and dismissal rulings at their own pace; within the week and kind of case, district judges differ stably (+0.43 across halves on 33, 6 of 200 shuffles as high), by about 1%.'),
      allocation: p('The top pick quicker within like cases (0.52 times, 14 of 17 groups), no placebo as quick; resampling agents, the interval reaches no difference.'),
      'exposure-level': { status: 'partial', note: 'Judges at the close +2.3% per doubling once months are adjusted.' },
      transfer: p('Case types, where the work is alike.'),
      floors: t('Admitted counsel fewer overruns (0.23 against 0.33), beyond each of 50 placebos and resampling agents.'),
      contracts: p('Over (0.32 at r = 0.8), the window; from the eligible agents’ records the same.'),
      'job-whole': t('Counsel continuing their own work 0.79 times as long.'),
      'next-node': p('Brier skill 0.11 with the descriptors.'),
      'extension-effects': t('The judge, at random, changes whether an answer is filed (36% to 73%).'),
      downstream: t('An earlier agent’s effect on later work, the judge assigned at random.'),
      deviations: p('At a third done, either flag followed by the steps still to come running over 64% of the time, against 52%; at half-way 34% against 32%.'),
    },
    contexts: {
      deadline: { status: 'partial', note: 'Answers and responses within 0 to 3%, but the deadline is often set mid-step.' },
      hour: none('Docket entries are dated, not timed.'),
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
};

export const sfBuildings: Source = {
    name: 'San Francisco buildings (DBI)', slug: 'SF-Buildings', doc: 'spd-data-sf-buildings',
    modes: ['reasoned', 'ran', 'before'],
    checklist: {
      ...built('27,874', 6),
      forecasting: p('Over forward in time (0.53), the window; calibrated leave-one-out.'),
      thinning: t('Ahead with few past projects (59-66% against 65-82%); level as the history thins.'),
      selection: p('Ahead forward in time (98% against 107%), both far off.'),
      descriptors: p('Each kind helps alone (122%), together most (102% against 123%).'),
      'descriptors-categorical': p('118% against 123% alone.'),
      'context-agent': p('Contractors with five or more permits at the final inspection, 85% to 72%.'),
      'context-spread': p('The weekday’s spread persists (0.36).'),
      'exposure-level': p('Contractors at the final inspection.'),
      transfer: p('Between types only where the scale is alike.'),
      'sum-percentiles': p('A job’s steps summed independently calibrated leave-one-out.'),
      floors: t('Admitted contractors fewer overruns (0.12 against 0.28), beyond each of 50 placebos and resampling agents.'),
      'context-apart': t('Within the week and kind of permit, contractors differ stably (+0.60 across halves on 109, beyond every shuffle).'),
      allocation: none('The top pick did 4 jobs.'),
      contracts: p('Over (0.55 at r = 0.8), the window.'),
      'next-node': p('Brier skill 0.18 with the descriptors.'),
      reforecast: p('After review, project by project.'),
      deviations: p('At a third done, either flag followed by the steps still to come running over 63% of the time, against 54%; at half-way 46% summed, 44% single, against 39%.'),
    },
};

export const hot: Source = {
    name: 'Humanitarian mapping (HOT)', slug: 'HOT', doc: 'spd-data-hot',
    modes: ['workflow', 'fixed', 'before'],
    checklist: {
      ...built('2,486', 2),
      forecasting: p('Over forward in time (0.58), the window; calibrated leave-one-out.'),
      'metric-kind': p('Invalidation, Brier skill +0.47 on 60 tasks.'),
      'context-hour': p('Within each volunteer’s mapping (5.1%), not sharpening the forecast.'),
      'exposure-level': t('Mappers 17.5% faster per doubling of tasks, counted from their first.'),
      transfer: p('A project’s own tasks better; the others’ mixed in close to it.'),
      floors: t('Admitted mappers fewer overruns (0.13 against 0.49), beyond each of 50 placebos and resampling agents.'),
      allocation: none('The trace’s top pick did none of the 1,337 jobs scored.'),
      'context-apart': { status: 'not shown', note: 'Within the week and kind of task, validators’ order holds (+0.77) but on 6, within the shuffles; mappers too few in both halves.' },
      selfselect: p('The validator who took a task faster than others that day in 67%.'),
      downstream: t('The mapper bears on the validator (12%).'),
    },
};

export const wahis: Source = {
    name: 'Avian influenza outbreaks (WAHIS)', slug: 'WAHIS', doc: 'spd-data-wahis',
    modes: ['reasoned', 'ran', 'before'],
    checklist: {
      ...built('10,756', 13),
      forecasting: p('Over forward in time (0.41), the window; calibrated leave-one-out.'),
      thinning: t('Forecasts far more with few past projects, and ahead on those both forecast.'),
      selection: t('Ahead forward in time (56% against 81%).'),
      'descriptors-categorical': t('The categorical descriptors carry it (45% alone against 89%).'),
      'exposure-level': p('New reporters faster.'),
      transfer: p('Mixed across countries.'),
      floors: t('Admitted reporters fewer overruns (0.03 against 0.23), beyond each of 50 placebos and resampling agents.'),
      allocation: none('The top pick did 1 job.'),
    },
};

export const lade: Source = {
    name: 'Parcel pickups (LaDe, Yantai)', slug: 'LaDe', doc: 'spd-data-lade',
    modes: ['workflow', 'fixed', 'before'],
    checklist: {
      ...built('31,391', 1),
      forecasting: t('Calibrated forward in time (0.19).'),
      descriptors: t('The numerical descriptors carry it (30% alone against 47%).'),
      'context-hour': p('Within each courier’s pickups (12.6%); as context within chance.'),
      'context-spread': t('The hour’s spread persists (0.96).'),
      'exposure-level': p('New couriers faster.'),
      transfer: p('A rare area type better from all types’ steps.'),
      unimodal: p('Pickups’ second mode told apart by the descriptors.'),
      floors: t('Admitted couriers fewer overruns (0.16 against 0.32), beyond each of 50 placebos, on 9 and 7 couriers.'),
      'context-apart': t('Within the week and kind of pickup, couriers differ stably (+0.89 across halves on 10, beyond every shuffle).'),
      allocation: none('The top pick did 17 jobs.'),
    },
};

export const tablets: Source = {
    name: 'Tablet batches (pharmaceutical)', slug: 'Tablets', doc: 'spd-data-tablets',
    modes: ['reasoned', 'fixed', 'before'],
    checklist: {
      ...built('936', 2),
      forecasting: t('Calibrated forward in time (0.22).'),
      thinning: t('Holds as the history thins (4% to 7% at 90% dropped).'),
      descriptors: t('Batch size scales press time (21% alone against 53%).'),
      'descriptors-categorical': t('Product and strength separate the batches (5%).'),
      dependent: t('Start-up waste forecast at the hours, calibrated.'),
      materials: none('The batch size is a nominal yield, not a minimum: 851 of 936 batches press fewer.'),
      unimodal: p('Production’s second modes told apart by the descriptors and the weekday.'),
      reforecast: t('The steps closer after start-up (18% against 38%).'),
      'progress-telemetry': t('The press’s count sharper at every checkpoint, calibrated.'),
      deviations: { status: 'not shown', note: 'At half-way, a flag followed by the steps still to come running over 21% of the time, against 25%.' },
    },
};

export const blueprintProofs: Source = {
    name: 'Blueprint proofs (Lean)', slug: 'Blueprint-Proofs', doc: 'spd-data-blueprint-proofs',
    modes: ['workflow', 'ran', 'before'],
    // Counted as verified (its report to be written): null rather than undefined, so the central report treats it so.
    findings: null,
    checklist: {
      ...built('467', 4),
      forecasting: p('The effort read from commits more forecastable than elapsed time (56% against 99%).'),
      'context-hour': p('The hour a task is posted sharpens its wait beyond placebos.'),
      selfselect: t('Tasks self-claimed from a board by 92 contributors.'),
      'selfselect-choice': p('Claimed by what the task is, and returning to the kinds done; not by own speed.'),
      reforecast: p('Closer after one step, where time always remains (239 tasks against 105, 7.7 hours against 20.6), but over too often (0.37 at r = 0.8); later, what is left is mostly a step taking no time.'),
      deviations: p('At half-way, a summed overrun followed by the steps still to come running over 36% of the time, against 28%; at a third done 52% against 37%.'),
      floors: { status: 'not shown', note: 'An exposure floor’s gain is the newcomers’, who took harder tasks; against like tasks it goes.' },
      contracts: p('Over forward in time (0.54 at r = 0.8), more than the whole task; the eligible agents’ records nearly everyone’s.'),
      'job-whole': none('Five contributors with both, too few.'),
      'exposure-level': { status: 'not shown', note: '22% quicker per doubling over 11 contributors, the interval wide.' },
      allocation: none('The trace’s top pick claimed none of the 148 drafts scored: contributors claim what the trace does not rank first.'),
      'context-apart': { status: 'not shown', note: 'Within the week and like tasks, claimants account for 30% of the variation, beyond every shuffle, but too few work in both halves to show it holds.' },
    },
};
