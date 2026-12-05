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
      forecasting: t('By step, calibrated (0.19 over at r = 0.8).'),
      'descriptors-categorical': t('Route and sex take the steps from 67% to 63%, the case type to 60%, calibrated.'),
      'metric-kind': t('Counts, rates, volumes and categories: ICU or ward, the destination, the antibiotic chosen, readmission.'),
      materials: p('The first antibiotic, from arrival, likeliest taken 52% against 41%.'),
      dependent: p('The glucose fall after insulin follows the dose (99% against 218%); the haemoglobin rise not the volume.'),
      transfer: p('Pooled across case types, more steps forecast and calibrated; ahead for psychoses, level or behind elsewhere.'),
      'context-hour': t('Beyond its placebo at the neurologist’s discharge (53% against 91%); nothing beside the descriptors.'),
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
      floors: t('Admitted staff fewer overruns (0.14 against 0.27).'),
      'next-node': p('Brier skill 0.11.'),
      reforecast: t('The steps closer from the second, beyond chance.'),
      deviations: t('A summed overrun followed by an overrun 45% of the time, a single step’s 35%.'),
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
      'context-apart': t('Judges assigned at random: settlement conferences and dismissal rulings at their own pace.'),
      'exposure-level': { status: 'partial', note: 'Judges at the close +2.3% per doubling once months are adjusted.' },
      transfer: p('Case types, where the work is alike.'),
      floors: t('Admitted counsel fewer overruns (0.23 against 0.33).'),
      contracts: p('Over (0.32 at r = 0.8), the window.'),
      'job-whole': t('Counsel continuing their own work 0.79 times as long.'),
      'next-node': p('Brier skill 0.11 with the descriptors.'),
      'extension-effects': t('The judge, at random, changes whether an answer is filed (36% to 73%).'),
      downstream: t('An earlier agent’s effect on later work, the judge assigned at random.'),
      deviations: p('Summed and single alike (86% against 85%).'),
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
      floors: t('Admitted contractors fewer overruns (0.12 against 0.28).'),
      contracts: p('Over (0.55 at r = 0.8), the window.'),
      'next-node': p('Brier skill 0.18 with the descriptors.'),
      reforecast: p('After review, project by project.'),
      deviations: p('Summed 81% against single 78%.'),
    },
};

export const msha: Source = {
    name: 'Mine inspections (MSHA)', slug: 'MSHA', doc: 'spd-data-msha',
    modes: ['reasoned', 'found', 'before'],
    checklist: {
      ...built('36,709', 4),
      forecasting: t('Days calibrated forward in time (0.24 against the baseline’s 0.31).'),
      thinning: p('Ahead at 30 past projects, behind with all.'),
      descriptors: p('A point better.'),
      'context-agent': t('The office at every level of experience (31-38% against 33-59%).'),
      'context-spread': t('The month’s spread persists (0.74).'),
      pooled: p('The office’s own and everyone’s mixed.'),
      transfer: t('Between commodities, where the work is alike.'),
      unimodal: p('Finalising’s second mode, the contested inspections.'),
      correlated: p('Assessment jobs’ steps too narrow as unrelated (0.30).'),
      interaction: p('More distinct steps run over more (0.34).'),
      floors: t('Admitted offices fewer overruns (0.12 against 0.52).'),
      contracts: t('Contracts near calibrated (0.24 at r = 0.8).'),
      extension: t('Citations add the steps that remedy them.'),
      'next-node': p('Brier skill 0.12 with the descriptors.'),
      'extension-effects': t('Offices cite 2 violations against 19, each about 5 days more downstream.'),
      reforecast: t('The steps closer from the second, beyond chance.'),
      deviations: t('A summed overrun followed by an overrun 59% of the time, a single step’s 39%.'),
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
      floors: t('Admitted mappers fewer overruns (0.13 against 0.49).'),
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
      floors: t('Admitted reporters fewer overruns (0.03 against 0.23).'),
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
      floors: t('Admitted couriers fewer overruns (0.16 against 0.32).'),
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
      unimodal: p('Production’s second modes told apart by the descriptors and the weekday.'),
      reforecast: t('The steps closer after start-up (18% against 38%).'),
      'progress-telemetry': t('The press’s count sharper at every checkpoint, calibrated.'),
    },
};

export const blueprintProofs: Source = {
    name: 'Blueprint proofs (Lean)', slug: 'Blueprint-Proofs', doc: 'spd-data-blueprint-proofs',
    modes: ['workflow', 'ran', 'before'],
    checklist: {
      ...built('467', 4),
      forecasting: p('The effort read from commits more forecastable than elapsed time (56% against 99%).'),
      'context-hour': p('The hour a task is posted sharpens its wait beyond placebos.'),
      selfselect: t('Tasks self-claimed from a board by 92 contributors.'),
      'selfselect-choice': p('Claimed by what the task is, and returning to the kinds done; not by own speed.'),
    },
};
