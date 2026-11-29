import { none, type Source } from './helpers';

/** The sources whose reports are still to follow: their names, modes and the few checklist rows read so far. */
export const generic: Source = { name: 'Generic', slug: 'Generic', doc: 'spd-data-generic', tone: 'grey', checklist: {} };

export const moodle: Source = {
    name: 'Moodle (TAWOS)', slug: 'Moodle', doc: 'spd-data-moodle',
    modes: ['workflow', 'observed', 'ran', 'before'],
    checklist: {
      'exposure-level': { status: 'partial', note: 'Testers 7% quicker per doubling of experience; others unclear.' },
    },
    contexts: {
      agent: { status: 'partial', note: 'The integrator: in-progress error 172% to 100%, a quick test outside the model.' },
      weekday: { status: 'tested', note: 'Weekday joined: integration error 66% to 53%, testing 80% to 55%, testing’s within each tester’s own records too.' },
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
};

export const bpic2012: Source = {
    name: 'Loan applications (BPIC 2012)', slug: 'BPIC2012', doc: 'spd-data-bpic2012', checklist: {},
    modes: ['workflow', 'observed', 'ran', 'before'],
};

export const courts: Source = {
    name: 'Courts (SCALES)', slug: 'Courts', doc: 'spd-data-courts',
    modes: ['reasoned', 'observed', 'ran', 'before'],
    checklist: {
      'exposure-level': { status: 'partial', note: 'Judges at the close +2.3% per doubling once months are adjusted.' },
      selection: { status: 'partial', note: 'Step by step 58% against case type’s 98%; sixteen points known at filing.' },
      'context-agent': {
        status: 'tested', error: 62, from: 60, note: 'The judge, assigned at random, adds nothing.',
      },
    },
    contexts: {
      deadline: { status: 'partial', note: 'Answers and responses within 0 to 3%, but the deadline is often set mid-step.' },
      hour: none('Docket entries are dated, not timed.'),
      tool: none('Not recorded.'),
      material: none('Not recorded.'),
    },
};

export const sfBuildings: Source = {
    name: 'San Francisco buildings (DBI)', slug: 'SF-Buildings', doc: 'spd-data-sf-buildings', checklist: {},
    modes: ['reasoned', 'ran', 'before'],
};

export const msha: Source = {
    name: 'Mine inspections (MSHA)', slug: 'MSHA', doc: 'spd-data-msha', checklist: {},
    modes: ['reasoned', 'found', 'before'],
};

export const hot: Source = {
    name: 'Humanitarian mapping (HOT)', slug: 'HOT', doc: 'spd-data-hot', checklist: {},
    modes: ['workflow', 'fixed', 'before'],
};

export const wahis: Source = {
    name: 'Avian influenza outbreaks (WAHIS)', slug: 'WAHIS', doc: 'spd-data-wahis', checklist: {},
    modes: ['reasoned', 'ran', 'before'],
};

export const lade: Source = {
    name: 'Parcel pickups (LaDe, Yantai)', slug: 'LaDe', doc: 'spd-data-lade', checklist: {},
    modes: ['workflow', 'fixed', 'before'],
};

export const tablets: Source = {
    name: 'Tablet batches (pharmaceutical)', slug: 'Tablets', doc: 'spd-data-tablets', checklist: {},
    modes: ['reasoned', 'fixed', 'before'],
};

export const blueprintProofs: Source = {
    name: 'Blueprint proofs (Lean)', slug: 'Blueprint-Proofs', doc: 'spd-data-blueprint-proofs', checklist: {},
    modes: ['workflow', 'ran', 'before'],
};
