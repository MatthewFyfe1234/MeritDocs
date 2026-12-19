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
  { id: 'immune',        label: 'Immune',                     lines: ['Immune'],                         role: 'hub',        cascade: 'Infections act through the immune response; it acts on the nervous and endocrine systems.' },
  { id: 'nervous',       label: 'Nervous system',             lines: ['Nervous system'],                 role: 'downstream', cascade: 'Downstream target of the hub and endocrine.' },
  { id: 'endocrine',     label: 'Endocrine',                  lines: ['Endocrine'],                      role: 'downstream', cascade: 'Downstream of the hub, and a modulator of the nervous system.' },
  { id: 'environmental', label: 'Environmental',              lines: ['Environmental'],                  role: 'source',     cascade: 'Exposures, mainly inhaled. Commonly linked to mast-cell flares. Not on the system map.' },
  { id: 'nutritional',   label: 'Nutritional',                lines: ['Nutritional'],                    role: 'source',     cascade: 'Low weight and deficiencies, which mimic or worsen other conditions. Not on the system map.' },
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
    risk: 'Screening tests (immunofluorescence IgG) positive Jul 2025 and Apr 2026, Romania. Every confirmatory test negative: EliSpot (Germany, Feb 2023); western blots, line blot, microblots and PCR (Romania, May 2026); immunoblot (Sofia, Apr 2026). Darkfield microscopy is not validated. Gut disruption and Herxheimer. Guidelines advise against extended antibiotics for lingering symptoms.',
  },
  {
    ...base, id: 'miyamotoi', name: 'B. miyamotoi', system: 'vector',
    options: [
      o('Doxycycline', ABX, 'guideline'),
      o('Ceftriaxone IV for CNS involvement', ABX, 'guideline'),
    ],
    burden: { from: 'moderate', to: 'high' },
    risk: 'Very high Herxheimer risk (high bacteremia). Stabilise mast cells before starting.',
    review: { kind: 'test', note: 'Worth testing: never tested' },
  },
  {
    ...base, status: 'ruled out', id: 'babesia', name: 'Babesia', system: 'vector',
    options: [
      o('Atovaquone + azithromycin (preferred; azithromycin is an antibiotic)', ABX, 'guideline'),
      o('Clindamycin + quinine (alternative, poorly tolerated)', ABX, 'guideline'),
      o('Tafenoquine + atovaquone (emerging; G6PD test first)', NON, 'contested'),
      o('Cryptolepis (weak evidence)', NON, 'contested'),
    ],
    burden: { from: 'moderate' },
    risk: 'PCR negative Jul 2025 and May 2026 (Romania); antibodies not detected Apr 2026 (Sofia). Quinine toxicity. Azithromycin GI cramping.',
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
    risk: 'IgG borderline Jul 2025 and May 2026 (Romania), IgM negative; antibodies negative Apr 2026 (Sofia); PCR negative May 2026. Avoid fluoroquinolones (direct mast-cell activation). Rifampin interacts with many drugs, incl. MCAS meds. Tick-borne transmission debated.',
    review: { kind: 'test', note: 'Worth testing: IgG borderline twice; common co-infection' },
  },
  {
    ...base, status: 'ruled out', id: 'anaplasma', name: 'Anaplasma', system: 'vector',
    options: [
      o('Doxycycline, short course (covers Lyme too)', ABX, 'guideline'),
      o('Rifampin if doxycycline-intolerant', ABX, 'guideline'),
    ],
    burden: { from: 'low', to: 'moderate' },
    risk: 'IgM negative Jul 2025; IgG and IgM microblots and PCR negative May 2026 (Romania). Acute: treat promptly. Short course limits gut damage.',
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
    ...base, status: 'confirmed', id: 'hpylori', name: 'H. pylori', system: 'gut',
    options: [
      o('Bismuth quadruple therapy', ABX, 'guideline'),
      o('Vonoprazan + amoxicillin dual therapy (one antibiotic, fewer side effects)', ABX, 'guideline'),
      o('S. boulardii, L. reuteri DSM 17648 (raise cure, cut side effects)', NON, 'guideline'),
      o('NAC (biofilm)', NON, 'guideline'),
      o('Mastic gum (~30% as monotherapy)', NON, 'guideline'),
    ],
    burden: { from: 'high', to: 'moderate', note: 'reducible via dual therapy + probiotic' },
    risk: 'Stool antigen positive Apr 2026 (Varna), at the end of the Lyme antibiotic courses; gastritis diagnosed. No earlier test found. Breath test ordered Jun 2026, result unknown. Treated with antibiotics in early summer 2026: stools and many symptoms improved, then worse again; cure never tested. Classic triple/quad is the heaviest antibiotic exposure on the list. Confirm cure by testing.',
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
    risk: 'Breath test ordered Jun 2026 (gastroenterologist, Varna), result unknown. High relapse: address motility.',
    flag: 'Best fit for Annie\'s constraint',
    review: { kind: 'test', note: 'Worth testing: breath test with methane' },
  },
  {
    ...base, id: 'candida', name: 'Candida / SIFO', system: 'gut',
    options: [
      o('Nystatin (non-absorbed, gut-only)', NON, 'guideline'),
      o('Fluconazole (systemic, liver monitoring)', NON, 'guideline'),
      o('S. boulardii + caprylic acid, mycobiome diet', NON, 'contested'),
    ],
    burden: { from: 'none', note: 'antifungal' },
    risk: 'No Candida in stool, Apr 2026 (Varna). "Systemic candida" as a symptom driver is contested. Fluconazole: die-off and drug interactions.',
    review: { kind: 'drop', note: 'Consider dropping: stool negative' },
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
    risk: 'Stool tests and stool PCR panel negative, Apr 2026 (Varna). Treat Blastocystis only if symptomatic. Metronidazole poorly tolerated.',
    review: { kind: 'drop', note: 'Consider dropping: stool tests negative' },
  },
  {
    ...base, id: 'dumping', name: 'Fast stomach emptying (early dumping)', system: 'gut',
    options: [
      o('Small, frequent meals; fluids between meals, not with them', NON, 'guideline'),
      o('Fewer simple sugars, more protein and fibre', NON, 'guideline'),
      o('Medication only if diet fails (e.g. acarbose, octreotide)', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Crashes start about 20 minutes after any food, when food first reaches the gut. Mostly seen after stomach surgery. Never tested: a gastric emptying study would show it.',
    review: { kind: 'test', note: 'Worth testing: gastric emptying study' },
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
    risk: 'IgG and IgM normal Apr 2026 (Sofia); IgG microblot borderline May 2026 (Romania). Avoid fluoroquinolones in MCAS. Beta-lactams useless (no cell wall).',
    review: { kind: 'test', note: 'Worth testing: microblot borderline May 2026' },
  },
  {
    ...base, id: 'chlamydia', name: 'Chlamydia pneumoniae', system: 'intracellular',
    options: [
      o('Doxycycline or azithromycin, short course (acute)', ABX, 'guideline'),
      o('Combined Antibiotic Protocol (multi-drug, months)', ABX, 'contested'),
      o('NAC + sulforaphane + berberine adjuncts', NON, 'contested'),
    ],
    burden: { from: 'moderate', to: 'high', note: 'high only under contested CAP' },
    risk: 'Antibodies only: IgG and IgA positive Jul 2025, IgA positive May 2026 (Romania), IgG mildly high Apr 2026 (Sofia); IgG microblot negative May 2026. Antibodies are common after past infection. Avoid long CAP in MCAS: high adverse events, major die-off risk.',
    review: { kind: 'test', note: 'Worth testing: IgA still positive May 2026' },
  },
  {
    ...base, status: 'confirmed', id: 'ureaplasma', name: 'Ureaplasma', system: 'intracellular',
    options: [
      o('Doxycycline / azithromycin', ABX, 'guideline'),
      o('Sequential course if refractory', ABX, 'guideline'),
      o('Uva ursi / D-mannose for bladder symptoms', NON, 'contested'),
    ],
    burden: { from: 'moderate' },
    risk: 'PCR positive Feb 2025 (cervical swab) and Apr 2026 (urine); IgG positive 2025-26. Do not treat asymptomatic carriage (commensal in 40-80% of adults). Rule out interstitial cystitis first.',
    review: { kind: 'drop', note: 'Present, but commonly carried; no bladder symptoms' },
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
    risk: 'EBV IgM negative Jul 2025 and May 2026 (Romania). Aciclovir and isoprinosine given Jul 2025 (Romania). Antivirals are marrow and kidney toxic. Serology interpretation is debated.',
    review: { kind: 'drop', note: 'Consider dropping: IgM negative twice' },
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
    risk: 'Tryptase normal Apr 2026 (10.3), and still normal when taken within an hour of a crash (10.1): no rise, which argues against MCAS. Thin evidence base (few RCTs). Medication fillers can trigger reactions (compounding helps).',
    review: { kind: 'test', note: 'Worth testing: urine mediators during a crash' },
  },
  {
    ...base, id: 'histamine', name: 'Histamine intolerance', system: 'immune',
    options: [
      o('Low-histamine diet', NON, 'contested'),
      o('DAO enzyme', NON, 'contested'),
      o('Treat underlying gut', NON, 'contested'),
    ],
    burden: { from: 'none' },
    risk: 'DAO level normal (14.47; lab: "unlikely") and blood histamine normal, Apr 2026 (Varna). Genetic test: two DAO variants, one copy each, "increased risk"; HNMT normal. Overlaps MCAS.',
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
    risk: 'Normal Nov 2025 and Mar 2026. Overactive Jul 2026 after thyroid medication taken by mistake. Briefly mildly underactive Sep to Nov, normal again 20 Nov 2026. Antibodies: TPO 564.9 in 2011, 163 in 2014 (thyroglobulin 398), 34.3 about 2017, then rising again Jul-Aug 2026: suggests autoimmune thyroiditis (Hashimoto\'s).',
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
      o('Working diagnosis from the neurologist, given borderline scans', NON, 'guideline'),
      { ...o('Carbidopa / levodopa (Sinemet), ~6 months: OK, pain stayed', NON, 'guideline'), attempted: true },
      { ...o('Pramipexole, ~1 year', NON, 'guideline'), attempted: true },
      { ...o('Mucuna pruriens (natural levodopa, unstandardised, no carbidopa)', NON, 'contested'), attempted: true },
      o('Treat underlying driver', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'MRI normal (2011, Oct 2014; repeats 2018 to 2026 not yet seen). PET normal (Jun 2015, no sign of MSA). DaTscan Jun 2015: early reduction, more on the left, "unconvincing" for Parkinson\'s. Rush 2014: parkinsonism, left-sided. Varna 2015: "clinically probable MSA". Onset recorded as 2006 to 2009, left side. Neurologist, Varna, Aug 2026: "tremor, unspecified"; fine right-sided tremor, worse with emotional tension. Neurologist should know about the mucuna.',
    review: { kind: 'test', note: 'Worth testing: neurologist review, repeat DaTscan, genetic panel' },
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
  {
    ...base, id: 'sreat', name: 'Hashimoto\'s encephalopathy', system: 'nervous', alsoIn: ['endocrine'],
    options: [
      o('Neurologist review: thyroid antibodies, EEG, MRI', NON, 'guideline'),
      o('Steroid trial, only once other causes are excluded', NON, 'guideline'),
    ],
    burden: { from: 'none', to: 'moderate', note: 'steroids' },
    risk: 'Raised by a Rush endocrinologist in May 2014 ("steroid-responsive encephalopathy associated with autoimmune thyroiditis"); not followed up in the records seen. Thyroid antibodies high since 2011. EEG Oct 2015: diffuse slowing. Rare, and diagnosed only by excluding other causes.',
    review: { kind: 'test', note: 'Worth asking the neurologist' },
  },
  {
    ...base, status: 'confirmed', id: 'cervical', name: 'Neck nerve roots (C5-8)', system: 'nervous',
    options: [
      o('Physiotherapy', NON, 'guideline'),
      o('Neuropathic pain medication', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Found Jun 2015 at St Marina, Varna: spondylosis on neck X-ray, C5-8 radiculopathy on EMG. Could explain left arm and shoulder pain; not re-checked since.',
  },
  {
    ...base, id: 'fnd', name: 'Functional neurological disorder (FND)', system: 'nervous',
    options: [
      o('Diagnosis by a neurologist from positive signs on examination and videos', NON, 'guideline'),
      o('Specialist physiotherapy', NON, 'guideline'),
      o('Psychological therapy aimed at the trigger (e.g. CBT)', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'A problem in how the brain controls the body; real, common and treatable. Fits: any food triggers crashes; blood pressure, pulse and tryptase normal in crashes; worse as fear of eating grows. Can coexist with parkinsonism. Never examined for.',
    review: { kind: 'test', note: 'Worth testing: neurologist examination for positive signs' },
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
    review: { kind: 'test', note: 'Worth checking: damp or mould at home' },
  },

  // ---------------------------------------------------------------- Nutritional
  {
    ...base, status: 'confirmed', id: 'lowweight', name: 'Low weight / undernutrition', system: 'nutritional',
    options: [
      o('Dietitian: enough calories, widen the diet safely', NON, 'guideline'),
      o('Bloods: potassium, sodium, magnesium, phosphate', NON, 'guideline'),
      o('Refeed gradually if intake has been very low', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: '60 kg (Mar 2025) to 50 kg (Jul 2026), BMI 17.3. Afraid to eat because of the crashes. Causes weakness and salt imbalances, and worsens bone loss.',
  },
  {
    ...base, id: 'deficiency', name: 'Iron deficiency', system: 'nutritional',
    options: [
      o('Iron replacement if low', NON, 'guideline'),
    ],
    burden: { from: 'none' },
    risk: 'Iron-deficiency anaemia in May 2017 (Hb 98, low iron). Hb 127 in Apr 2026. Now: B12 very high (about Oct 2026), vitamin D normal, ferritin normal at the low end. Low iron also worsens POTS and restless legs.',
    review: { kind: 'test', note: 'Worth testing: recheck ferritin' },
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
  sx('Motor problems',        'Nerves / movement', ['parkinsonism', 'fnd'], ['neuroborreliosis', 'thyroid', 'sreat']),
  sx('Severe weakness',       'Nerves / movement', ['parkinsonism', 'lowweight'], ['thyroid', 'pots', 'deficiency', 'neuroborreliosis', 'fnd', 'dumping']),
  sx('Tremor at rest',       'Nerves / movement', ['parkinsonism'], ['sreat', 'fnd']),
  sx('Shuffling steps',       'Nerves / movement', ['parkinsonism'], []),
  sx('Falls / near-falls',    'Nerves / movement', ['parkinsonism'], ['pots', 'neuroborreliosis']),
  sx('Stiffness',            'Nerves / movement', ['parkinsonism'], ['borrelia', 'neuroborreliosis', 'thyroid']),
  sx('Left arm / shoulder pain', 'Nerves / movement', ['parkinsonism', 'cervical'], ['neuroborreliosis']),
  sx('Tension',             'Nerves / movement', [], ['parkinsonism', 'thyroid']),
  sx('Burning',               'Nerves / movement', ['neuroborreliosis', 'bartonella', 'sfn'], ['borrelia', 'mcas']),
  sx('Pins and needles',      'Nerves / movement', ['neuroborreliosis', 'sfn'], ['bartonella', 'borrelia', 'thyroid', 'cervical']),
  sx('Dizziness',             'Nerves / movement', ['mcas', 'pots'], ['babesia', 'thyroid', 'neuroborreliosis', 'histamine', 'sfn', 'deficiency', 'dumping', 'lowweight']),
  sx('Light / sound sensitivity', 'Nerves / movement', ['neuroborreliosis'], ['borrelia', 'bartonella', 'babesia', 'mcas']),
  sx('Headaches',             'Nerves / movement', ['neuroborreliosis'], ['babesia', 'bartonella', 'miyamotoi', 'mcas', 'histamine', 'pots', 'sreat']),

  sx('Constipation',          'Gut', ['sibo', 'parkinsonism', 'thyroid'], ['mcas']),
  sx('Flare after meals',     'Gut', ['mcas', 'histamine', 'sibo', 'dumping'], ['hpylori', 'candida', 'parasites', 'parkinsonism', 'fnd']),
  sx('Loose stools after meals', 'Gut', ['mcas', 'sibo', 'dumping'], ['histamine', 'parasites', 'candida']),
  sx('Constant hunger, empty feeling', 'Gut', ['hpylori'], ['mcas', 'sibo', 'parasites', 'histamine', 'lowweight']),

  sx('Air hunger',            'Mast cell / skin', ['babesia'], ['mcas', 'pots', 'deficiency']),
  sx('Dry skin / thinning hair', 'Mast cell / skin', ['thyroid', 'deficiency', 'lowweight'], []),
  sx('Reacts to meds / supplements', 'Mast cell / skin', ['mcas'], ['histamine']),
  sx('Itching',               'Mast cell / skin', ['mcas', 'histamine'], ['bartonella', 'parasites', 'mycotoxins']),
  sx('Chest compression',     'Mast cell / skin', ['mcas'], ['babesia', 'borrelia', 'mycoplasma', 'chlamydia', 'mycotoxins', 'pots']),

  sx('Fatigue',               'General', ['borrelia', 'babesia', 'bartonella', 'neuroborreliosis', 'herpesviruses', 'mcas', 'thyroid', 'parkinsonism', 'pots', 'deficiency', 'lowweight'],
                                         ['miyamotoi', 'sibo', 'candida', 'parasites', 'mycoplasma', 'chlamydia', 'mycotoxins', 'fnd', 'dumping']),
  sx('Brain fog',             'General', ['borrelia', 'bartonella', 'neuroborreliosis', 'mcas', 'thyroid', 'pots'],
                                         ['babesia', 'sibo', 'herpesviruses', 'histamine', 'parkinsonism', 'mycotoxins', 'deficiency', 'sreat', 'fnd', 'lowweight']),
  sx('Depression',            'General', ['bartonella', 'thyroid', 'parkinsonism'], ['borrelia', 'neuroborreliosis', 'mcas', 'deficiency', 'sreat', 'lowweight']),
  sx('Irritability',          'General', ['bartonella'], ['thyroid', 'mcas', 'neuroborreliosis', 'histamine', 'deficiency']),
  sx('Feeling cold / chills', 'General', ['thyroid', 'lowweight'], ['babesia', 'deficiency', 'parkinsonism']),
  sx('Migrating joint pain',  'General', ['borrelia'], ['bartonella', 'babesia', 'mycoplasma']),
  sx('Widespread pain',      'General', ['borrelia'], ['bartonella', 'babesia', 'thyroid', 'parkinsonism', 'mycoplasma', 'mcas', 'herpesviruses', 'sfn']),
];

export const systemOf = (id: SystemId) => systems.find(s => s.id === id)!;
export const infectionsIn = (id: SystemId) => infections.filter(i => i.system === id);
