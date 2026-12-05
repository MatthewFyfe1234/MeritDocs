// Source of truth for the scaffold. Status/stage/attempted here are the defaults;
// clicks in the deck override them in this browser only (see store.ts).
// No dosing anywhere: agents and course type only.

export type SystemId = 'vector' | 'gut' | 'intracellular' | 'viral' | 'immune' | 'nervous' | 'endocrine' | 'environmental' | 'nutritional';
export type Status = 'suspected' | 'confirmed' | 'ruled out';
export type Stage = 'untreated' | 'treating' | 'resolved' | 'recurred';
export type Burden = 'none' | 'low' | 'moderate' | 'high';
export type Consensus = 'guideline' | 'contested';

export const STATUSES: Status[] = ['suspected', 'confirmed', 'ruled out'];
export const STAGES: Stage[] = ['untreated', 'treating', 'resolved', 'recurred'];

export interface TreatmentOption {
  label: string;
  abx: boolean;
  consensus: Consensus;
  attempted?: boolean;
}

export interface BurdenRange {
  from: Burden;
  to?: Burden;
  note?: string;
}

export interface Infection {
  id: string;
  name: string;
  system: SystemId;
  alsoIn?: SystemId[];
  status: Status;
  stage: Stage;
  options: TreatmentOption[];
  burden: BurdenRange;
  risk: string;
  flag?: string;
  review?: { kind: 'drop' | 'test'; note: string };
}

export interface SystemInfo {
  id: SystemId;
  label: string;
  lines: string[];
  role: 'source' | 'hub' | 'downstream';
  cascade: string;
}

export const systems: SystemInfo[] = [
  { id: 'vector',        label: 'Vector-borne / blood',       lines: ['Vector-borne', '/ blood'],        role: 'source',     cascade: 'Source node. Feeds the immune hub.' },
  { id: 'gut',           label: 'Gut',                        lines: ['Gut'],                            role: 'source',     cascade: 'Source node. Bidirectional with the immune hub.' },
  { id: 'intracellular', label: 'Intracellular / respiratory', lines: ['Intracellular', '/ respiratory'], role: 'source',     cascade: 'Source node. Feeds the immune hub.' },
  { id: 'viral',         label: 'Reactivated viruses',        lines: ['Reactivated', 'viruses'],         role: 'source',     cascade: 'Source node. Feeds the immune hub.' },
  { id: 'immune',        label: 'Immune / mast cell',         lines: ['Immune / mast cell'],             role: 'hub',        cascade: 'The hub and amplifier. Stabilise first.' },
  { id: 'nervous',       label: 'Nervous system',             lines: ['Nervous system'],                 role: 'downstream', cascade: 'Downstream target of the hub and endocrine.' },
  { id: 'endocrine',     label: 'Endocrine',                  lines: ['Endocrine'],                      role: 'downstream', cascade: 'Downstream of the hub, and a modulator of the nervous system.' },
  { id: 'environmental', label: 'Environmental',              lines: ['Environmental'],                  role: 'source',     cascade: 'Exposures, mainly inhaled. Commonly linked to mast-cell flares. Not on the system map.' },
  { id: 'nutritional',   label: 'Nutritional',                lines: ['Nutritional'],                    role: 'source',     cascade: 'Deficiencies that mimic or worsen other conditions. Not on the system map.' },
];

const o = (label: string, abx: boolean, consensus: Consensus): TreatmentOption => ({ label, abx, consensus });
const ABX = true;
const NON = false;

const base = { status: 'suspected' as Status, stage: 'untreated' as Stage };

export const infections: Infection[] = [
  // ---------------------------------------------------------------- Vector-borne / blood
  {
    ...base, id: 'borrelia', name: 'Lyme (B. burgdorferi)', system: 'vector',
    options: [
      o('Doxycycline / amoxicillin / cefuroxime, oral, defined course', ABX, 'guideline'),
      o('Ceftriaxone IV for neuro involvement', ABX, 'guideline'),
      o('ILADS long-course / combination', ABX, 'contested'),
      o('Herbal: cryptolepis, Japanese knotweed, Chinese skullcap (weak evidence)', NON, 'contested'),
    ],
    burden: { from: 'moderate' },
    risk: 'Confirmed Jul 2025 by a Borrelia centre in Romania (blood test, darkfield microscopy, immunoblot; immunoblot bands ?). Gut disruption and Herxheimer. Guidelines advise against extended antibiotics for lingering symptoms.',
  },
  {
    ...base, id: 'miyamotoi', name: 'B. miyamotoi', system: 'vector',
    options: [
      o('Doxycycline', ABX, 'guideline'),
      o('Ceftriaxone IV for CNS involvement', ABX, 'guideline'),
    ],
    burden: { from: 'moderate', to: 'high' },
    risk: 'Very high Herxheimer risk (high bacteremia). Stabilise mast cells before starting.',
  },
  {
    ...base, id: 'babesia', name: 'Babesia', system: 'vector',
    options: [
      o('Atovaquone + azithromycin (preferred; azithromycin is an antibiotic)', ABX, 'guideline'),
      o('Clindamycin + quinine (alternative, poorly tolerated)', ABX, 'guideline'),
      o('Tafenoquine + atovaquone (emerging; G6PD test first)', NON, 'contested'),
      o('Cryptolepis (weak evidence)', NON, 'contested'),
    ],
    burden: { from: 'moderate' },
    risk: 'Quinine toxicity. Azithromycin GI cramping.',
  },
  {
    ...base, id: 'bartonella', name: 'Bartonella', system: 'vector', alsoIn: ['nervous'],
    options: [
      o('Azithromycin (cat-scratch)', ABX, 'guideline'),
      o('Doxycycline + rifampin (severe)', ABX, 'guideline'),
      o('Long "chronic Bartonella" combinations', ABX, 'contested'),
      o('Methylene blue + clarithromycin', ABX, 'contested'),
      o('Botanicals', NON, 'contested'),
    ],
    burden: { from: 'moderate', to: 'high' },
    risk: 'Avoid fluoroquinolones (direct mast-cell activation). Rifampin interacts with many drugs, incl. MCAS meds. Tick-borne transmission debated.',
  },
  {
    ...base, id: 'anaplasma', name: 'Anaplasma', system: 'vector',
    options: [
      o('Doxycycline, short course (covers Lyme too)', ABX, 'guideline'),
      o('Rifampin if doxycycline-intolerant', ABX, 'guideline'),
    ],
    burden: { from: 'low', to: 'moderate' },
    risk: 'Acute: treat promptly. Short course limits gut damage.',
    review: { kind: 'drop', note: 'Consider dropping: short acute infection' },
  },
  {
    ...base, id: 'powassan', name: 'Powassan virus', system: 'vector',
    options: [
      o('Supportive care (no antiviral)', NON, 'guideline'),
      o('IVIG, off-label', NON, 'contested'),
      o('PEA + luteolin adjunct', NON, 'contested'),
    ],
    burden: { from: 'none' },
    risk: 'Neuro-inflammation.',
    review: { kind: 'drop', note: 'Consider dropping: acute, regional' },
  },
  {
    ...base, id: 'tbe', name: 'Tick-borne encephalitis', system: 'vector',
    options: [
      o('Supportive care', NON, 'guideline'),
      o('Vaccine, for prevention', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Neuro. Vaccine excipients may trigger MCAS.',
    review: { kind: 'drop', note: 'Consider dropping: acute, regional' },
  },
  {
    ...base, id: 'plasmodium', name: 'Plasmodium (confirm vs Babesia)', system: 'vector',
    options: [
      o('Artemisinin-based combination / chloroquine (region-dependent antimalarial)', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Confirm identity first: unusual in a non-endemic setting, biologically close to Babesia. G6PD test before primaquine/tafenoquine.',
    review: { kind: 'drop', note: 'Consider dropping: no malaria-region travel' },
  },

  // ---------------------------------------------------------------- Gut
  {
    ...base, id: 'hpylori', name: 'H. pylori', system: 'gut',
    options: [
      o('Bismuth quadruple therapy', ABX, 'guideline'),
      o('Vonoprazan + amoxicillin dual therapy (one antibiotic, fewer side effects)', ABX, 'guideline'),
      o('S. boulardii, L. reuteri DSM 17648 (raise cure, cut side effects)', NON, 'guideline'),
      o('NAC (biofilm)', NON, 'guideline'),
      o('Mastic gum (~30% as monotherapy)', NON, 'guideline'),
    ],
    burden: { from: 'high', to: 'moderate', note: 'reducible via dual therapy + probiotic' },
    risk: 'Classic triple/quad is the heaviest antibiotic exposure on the list. Confirm cure by testing.',
    flag: 'Biggest antibiotic-sparing lever',
  },
  {
    ...base, id: 'sibo', name: 'SIBO', system: 'gut',
    options: [
      o('Rifaximin (gut-selective, spares colonic flora)', ABX, 'guideline'),
      o('+ neomycin / metronidazole for methane (IMO)', ABX, 'guideline'),
      o('Elemental diet (~80-85%, antibiotic-free)', NON, 'guideline'),
      o('Herbal antimicrobials (matched rifaximin in one trial)', NON, 'contested'),
      o('Prokinetics for relapse', NON, 'guideline'),
    ],
    burden: { from: 'none', to: 'low', note: 'can be antibiotic-free' },
    risk: 'High relapse: address motility.',
    flag: 'Best fit for Annie\'s constraint',
  },
  {
    ...base, id: 'candida', name: 'Candida / SIFO', system: 'gut',
    options: [
      o('Nystatin (non-absorbed, gut-only)', NON, 'guideline'),
      o('Fluconazole (systemic, liver monitoring)', NON, 'guideline'),
      o('S. boulardii + caprylic acid, mycobiome diet', NON, 'contested'),
    ],
    burden: { from: 'none', note: 'antifungal' },
    risk: '"Systemic candida" as a symptom driver is contested. Fluconazole: die-off and drug interactions.',
  },
  {
    ...base, id: 'parasites', name: 'Parasites (Blastocystis / Giardia)', system: 'gut',
    options: [
      o('Tinidazole, short course (high cure)', ABX, 'guideline'),
      o('Nitazoxanide (non-antibiotic antiprotozoal, better tolerated)', NON, 'guideline'),
      o('Metronidazole', ABX, 'guideline'),
      o('Berberine + S. boulardii', NON, 'contested'),
    ],
    burden: { from: 'low', to: 'moderate', note: 'none with nitazoxanide' },
    risk: 'Treat Blastocystis only if symptomatic. Metronidazole poorly tolerated.',
  },

  // ---------------------------------------------------------------- Intracellular / respiratory
  {
    ...base, id: 'mycoplasma', name: 'Mycoplasma pneumoniae', system: 'intracellular',
    options: [
      o('Azithromycin (macrolide)', ABX, 'guideline'),
      o('Doxycycline (macrolide-resistant strains)', ABX, 'guideline'),
      o('Levofloxacin (reserved)', ABX, 'guideline'),
      o('Treating chronic serology-only "infection"', ABX, 'contested'),
      o('Botanicals (weak evidence)', NON, 'contested'),
    ],
    burden: { from: 'moderate' },
    risk: 'Avoid fluoroquinolones in MCAS. Beta-lactams useless (no cell wall).',
  },
  {
    ...base, id: 'chlamydia', name: 'Chlamydia pneumoniae', system: 'intracellular',
    options: [
      o('Doxycycline or azithromycin, short course (acute)', ABX, 'guideline'),
      o('Combined Antibiotic Protocol (multi-drug, months)', ABX, 'contested'),
      o('NAC + sulforaphane + berberine adjuncts', NON, 'contested'),
    ],
    burden: { from: 'moderate', to: 'high', note: 'high only under contested CAP' },
    risk: 'Avoid long CAP in MCAS: high adverse events, major die-off risk.',
  },
  {
    ...base, id: 'ureaplasma', name: 'Ureaplasma', system: 'intracellular',
    options: [
      o('Doxycycline / azithromycin', ABX, 'guideline'),
      o('Sequential course if refractory', ABX, 'guideline'),
      o('Uva ursi / D-mannose for bladder symptoms', NON, 'contested'),
    ],
    burden: { from: 'moderate' },
    risk: 'Do not treat asymptomatic carriage (commensal in 40-80% of adults). Rule out interstitial cystitis first.',
    review: { kind: 'drop', note: 'Consider dropping: commonly carried, no bladder symptoms' },
  },

  // ---------------------------------------------------------------- Reactivated viruses
  {
    ...base, id: 'herpesviruses', name: 'EBV / CMV / HHV-6', system: 'viral',
    options: [
      o('Valganciclovir / valacyclovir: severe end-organ disease, immunocompromised only', NON, 'guideline'),
      o('Antivirals for fatigue / serological reactivation', NON, 'contested'),
      o('Monolaurin, L-lysine, quercetin adjuncts', NON, 'contested'),
    ],
    burden: { from: 'none', note: 'antiviral' },
    risk: 'Antivirals are marrow and kidney toxic. Serology interpretation is debated.',
  },

  // ---------------------------------------------------------------- Immune / mast cell (hub)
  {
    ...base, id: 'mcas', name: 'MCAS', system: 'immune',
    options: [
      o('H1 + H2 antihistamines', NON, 'guideline'),
      o('Mast-cell stabilisers (cromolyn, ketotifen)', NON, 'guideline'),
      o('Vitamin C, quercetin, luteolin', NON, 'contested'),
      o('DAO', NON, 'contested'),
      o('Trigger avoidance', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Stabilising here makes later antimicrobials tolerable. Thin evidence base (few RCTs). Medication fillers can trigger reactions (compounding helps).',
    flag: 'Foundational: stabilise first',
  },
  {
    ...base, id: 'histamine', name: 'Histamine intolerance', system: 'immune',
    options: [
      o('Low-histamine diet', NON, 'contested'),
      o('DAO enzyme', NON, 'contested'),
      o('Treat underlying gut', NON, 'contested'),
    ],
    burden: { from: 'none' },
    risk: 'Overlaps MCAS: same cluster.',
    review: { kind: 'drop', note: 'Consider merging into MCAS' },
  },

  // ---------------------------------------------------------------- Endocrine
  {
    ...base, status: 'confirmed', stage: 'resolved', id: 'thyroid', name: 'Thyroid', system: 'endocrine',
    options: [
      { ...o('Thiamazole (Thyrozol), Jul to Oct 2026, tapered to stop', NON, 'guideline'), attempted: true },
      o('Recheck TSH, FT4, FT3 and antibodies every few months', NON, 'guideline'),
      o('Levothyroxine only if it becomes underactive', NON, 'guideline'),
      o('Selenium (modest effect on antibodies)', NON, 'contested'),
    ],
    burden: { from: 'none' },
    risk: 'Normal Nov 2025 and Mar 2026. Overactive Jul 2026 after thyroid medication taken by mistake. Briefly mildly underactive Sep to Nov, normal again 20 Nov 2026. TPO and thyroglobulin antibodies high and rising: suggests autoimmune thyroiditis (Hashimoto\'s).',
    flag: 'Monitor: antibodies rising',
  },

  // ---------------------------------------------------------------- Nervous system
  {
    ...base, id: 'neuroborreliosis', name: 'Neuroborreliosis', system: 'nervous', alsoIn: ['vector'],
    options: [
      o('Ceftriaxone IV', ABX, 'guideline'),
      o('Doxycycline, oral', ABX, 'guideline'),
    ],
    burden: { from: 'moderate', to: 'high', note: 'IV' },
    risk: 'Overlaps the Lyme row. Symptom-driven: no lumbar puncture yet, which is how it is confirmed.',
  },
  {
    ...base, id: 'parkinsonism', name: 'Parkinsonism', system: 'nervous',
    options: [
      o('Working diagnosis from the neurologist, given normal scans', NON, 'guideline'),
      { ...o('Carbidopa / levodopa (Sinemet), ~6 months: OK, pain stayed', NON, 'guideline'), attempted: true },
      { ...o('Pramipexole, ~1 year', NON, 'guideline'), attempted: true },
      { ...o('Mucuna pruriens (natural levodopa, unstandardised, no carbidopa)', NON, 'contested'), attempted: true },
      o('Treat underlying driver', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'MRI, DaTscan and PET all normal (2014-15; MRIs repeated 2018 to 2026), so Parkinson\'s disease is unlikely. Reported: onset 2007-08 on the left side (weakness, shaking finger, later dragging foot), softer voice, less facial expression. Neurologist should know about the mucuna.',
  },
  {
    ...base, id: 'pots', name: 'POTS / dysautonomia', system: 'nervous',
    options: [
      o('Fluids, salt, compression garments', NON, 'guideline'),
      o('Medication if needed (e.g. fludrocortisone, midodrine, ivabradine)', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Often occurs alongside MCAS. Tested with a stand test or tilt table.',
    review: { kind: 'test', note: 'Worth testing: stand test' },
  },
  {
    ...base, id: 'sfn', name: 'Small fibre neuropathy', system: 'nervous',
    options: [
      o('Treat the underlying cause', NON, 'guideline'),
      o('Neuropathic pain medication (e.g. gabapentinoids, duloxetine)', NON, 'guideline'),
      o('IVIG for immune-mediated cases', NON, 'contested'),
    ],
    burden: { from: 'none' },
    risk: 'Confirmed by skin biopsy. Causes include B12 deficiency, diabetes, Lyme and autoimmunity.',
    review: { kind: 'test', note: 'Worth testing: skin biopsy' },
  },

  // ---------------------------------------------------------------- Environmental
  {
    ...base, id: 'mycotoxins', name: 'Mycotoxins (mould exposure)', system: 'environmental',
    options: [
      o('Remove exposure: avoidance, building remediation', NON, 'guideline'),
      o('Binders (cholestyramine, charcoal, bentonite)', NON, 'contested'),
      o('Glutathione / NAC support', NON, 'contested'),
      o('Antifungals for nasal fungal colonisation', NON, 'contested'),
    ],
    burden: { from: 'none' },
    risk: 'Mould toxicity (CIRS) as an illness driver is contested, and urine mycotoxin tests are not validated. Removing exposure is worthwhile regardless. Binders also bind other medications, so timing needs clinician input.',
  },

  // ---------------------------------------------------------------- Nutritional
  {
    ...base, id: 'deficiency', name: 'Iron deficiency', system: 'nutritional',
    options: [
      o('Iron replacement if low', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'B12 very high (about Oct 2026), vitamin D normal, ferritin normal at the low end. Low iron also worsens POTS and restless legs.',
    review: { kind: 'test', note: 'Worth testing: ferritin' },
  },
];

// ---------------------------------------------------------------------------
// Symptoms against the conditions that can cause them. Plausible links for
// discussion, not diagnosis. Acute short-course infections are left out.
// ---------------------------------------------------------------------------

export type Link = 'common' | 'possible';
export type SymptomGroup = 'Nerves / movement' | 'Gut' | 'Mast cell / skin' | 'General';
export const SYMPTOM_GROUPS: SymptomGroup[] = ['Nerves / movement', 'Gut', 'Mast cell / skin', 'General'];

export interface Symptom {
  label: string;
  group: SymptomGroup;
  links: Record<string, Link>;
}

const sx = (label: string, group: SymptomGroup, common: string[], possible: string[]): Symptom => ({
  label, group,
  links: {
    ...Object.fromEntries(possible.map(id => [id, 'possible' as Link])),
    ...Object.fromEntries(common.map(id => [id, 'common' as Link])),
  },
});

export const symptoms: Symptom[] = [
  sx('Motor problems',        'Nerves / movement', ['parkinsonism'], ['neuroborreliosis', 'thyroid']),
  sx('Tremor at rest',        'Nerves / movement', ['parkinsonism'], []),
  sx('Shuffling steps',       'Nerves / movement', ['parkinsonism'], []),
  sx('Falls / near-falls',    'Nerves / movement', ['parkinsonism'], ['pots', 'neuroborreliosis']),
  sx('Stiffness',            'Nerves / movement', ['parkinsonism'], ['borrelia', 'neuroborreliosis', 'thyroid']),
  sx('Left arm / shoulder pain', 'Nerves / movement', ['parkinsonism'], ['neuroborreliosis']),
  sx('Tension',             'Nerves / movement', [], ['parkinsonism', 'thyroid']),
  sx('Burning',               'Nerves / movement', ['neuroborreliosis', 'bartonella', 'sfn'], ['borrelia', 'mcas']),
  sx('Pins and needles',      'Nerves / movement', ['neuroborreliosis', 'sfn'], ['bartonella', 'borrelia', 'thyroid']),
  sx('Dizziness',             'Nerves / movement', ['mcas', 'pots'], ['babesia', 'thyroid', 'neuroborreliosis', 'histamine', 'sfn', 'deficiency']),
  sx('Light / sound sensitivity', 'Nerves / movement', ['neuroborreliosis'], ['borrelia', 'bartonella', 'babesia', 'mcas']),
  sx('Headaches',             'Nerves / movement', ['neuroborreliosis'], ['babesia', 'bartonella', 'miyamotoi', 'mcas', 'histamine', 'pots']),

  sx('Constipation',          'Gut', ['sibo', 'parkinsonism', 'thyroid'], ['mcas']),
  sx('Flare after meals',     'Gut', ['mcas', 'histamine', 'sibo'], ['hpylori', 'candida', 'parasites']),
  sx('Loose stools after meals', 'Gut', ['mcas', 'sibo'], ['histamine', 'parasites', 'candida']),
  sx('Hole in stomach',      'Gut', ['hpylori'], ['mcas', 'sibo', 'parasites', 'histamine']),

  sx('Air hunger',            'Mast cell / skin', ['babesia'], ['mcas', 'pots', 'deficiency']),
  sx('Dry skin / thinning hair', 'Mast cell / skin', ['thyroid', 'deficiency'], []),
  sx('Reacts to meds / supplements', 'Mast cell / skin', ['mcas'], ['histamine']),
  sx('Itching',               'Mast cell / skin', ['mcas', 'histamine'], ['bartonella', 'parasites', 'mycotoxins']),
  sx('Chest compression',     'Mast cell / skin', ['mcas'], ['babesia', 'borrelia', 'mycoplasma', 'chlamydia', 'mycotoxins', 'pots']),

  sx('Fatigue',               'General', ['borrelia', 'babesia', 'bartonella', 'neuroborreliosis', 'herpesviruses', 'mcas', 'thyroid', 'parkinsonism', 'pots', 'deficiency'],
                                         ['miyamotoi', 'sibo', 'candida', 'parasites', 'mycoplasma', 'chlamydia', 'mycotoxins']),
  sx('Brain fog',             'General', ['borrelia', 'bartonella', 'neuroborreliosis', 'mcas', 'thyroid', 'pots'],
                                         ['babesia', 'sibo', 'herpesviruses', 'histamine', 'parkinsonism', 'mycotoxins', 'deficiency']),
  sx('Depression',            'General', ['bartonella', 'thyroid', 'parkinsonism'], ['borrelia', 'neuroborreliosis', 'mcas', 'deficiency']),
  sx('Irritability',          'General', ['bartonella'], ['thyroid', 'mcas', 'neuroborreliosis', 'histamine', 'deficiency']),
  sx('Feeling cold / chills', 'General', ['thyroid'], ['babesia', 'deficiency', 'parkinsonism']),
  sx('Migrating joint pain',  'General', ['borrelia'], ['bartonella', 'babesia', 'mycoplasma']),
  sx('Widespread pain',      'General', ['borrelia'], ['bartonella', 'babesia', 'thyroid', 'parkinsonism', 'mycoplasma', 'mcas', 'herpesviruses', 'sfn']),
];

export const systemOf = (id: SystemId) => systems.find(s => s.id === id)!;
export const infectionsIn = (id: SystemId) => infections.filter(i => i.system === id);
