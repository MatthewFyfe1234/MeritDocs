import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// Every test Annie has had, from her answers and records (Dec 2026). Sources: Anita/Records index.txt.
// Open and part-done tests are on the Further Investigations slide. '?' marks what we still need to ask.

interface Test { test: string; when?: string; where?: string; result?: string; note?: string }

const tests: Test[] = [
  { test: 'Brain MRI', when: '2011, Oct 2014, Jun 2022, Jun 2025', where: 'Bulgaria; Chicago, USA; Varna; Italy',
    result: 'Normal', note: '2014 and 2025: one tiny nonspecific white-matter spot' },
  { test: 'Brain MRI, report not found', when: '2018', where: 'Bulgaria' },
  { test: 'Head CT', when: 'Sep 2026', where: 'Varna', result: 'Normal' },
  { test: 'PET (FDG)', when: 'Jun 2015', where: 'Varna', result: 'Normal; no sign of MSA' },
  { test: 'DaTscan', when: 'Jun 2015', where: 'Varna',
    result: 'Early reduction, more on the left. "Unconvincing" for Parkinson\'s', note: 'The left of the brain controls the right of the body. Early exams found left-sided symptoms; 2022 and 2026 found the right as affected or more' },
  { test: 'EEG', when: 'Oct 2015', where: 'Bulgaria', result: 'Diffuse slowing, both sides' },
  { test: 'Neck X-ray, EMG', when: 'Jun 2015', where: 'Varna', result: 'Spondylosis; nerve roots C5-8 affected' },
  { test: 'Wilson\'s screen: copper, ceruloplasmin, urine copper', when: 'Apr 2014', where: 'Chicago, USA',
    result: 'Not suggestive of Wilson\'s. No copper rings in the eyes (2015)', note: 'Ceruloplasmin at the low end of normal; urine copper low' },
  { test: 'Lyme: screening and confirmatory tests', when: 'Feb 2023 to May 2026', where: 'Germany; Romania; Sofia',
    result: 'Positive screening tests (2025-26); every confirmatory test negative (2023, 2026)', note: 'Darkfield microscopy is not a validated test. The Jul 2025 blot pages are missing' },
  { test: 'Thyroid: TSH, FT4, FT3', when: 'Nov 2025 to Dec 2026, 18 tests',
    result: 'Overactive Jul 2026, after medication taken by mistake. Normal on 20 Nov and 7 Dec 2026' },
  { test: 'Thyroid antibodies: TPO, thyroglobulin, TRAb', when: '2011 to Aug 2026',
    result: 'High since 2011, fell to borderline by 2017, rose again in 2026. TRAb negative' },
  { test: 'Blood count', when: 'May 2017 to Dec 2026', where: 'Varna', result: 'Iron-deficiency anaemia (Hb 98) in 2017. Normal in 2022 and Dec 2026' },
  { test: 'Minerals, kidneys, CK, albumin', when: 'Oct 2022, Oct and Dec 2026', where: 'Belgrade, Serbia; Varna',
    result: '2026: normal except calcium (2.52, then 2.66) and phosphate (1.60, 1.59), both high', note: 'Sodium slightly low in 2022' },
  { test: 'B12, vitamin D, ferritin', when: 'B12: about Oct 2026', result: 'B12 very high, likely from supplements. Vitamin D normal. Ferritin normal, at the low end' },
  { test: 'Bone density (DEXA)', when: 'Mar 2025, Jul 2026', where: 'Varna',
    result: 'Forearm in the osteoporosis range; spine and hip low. Hip lower in 2026', note: 'Weight 60 kg (Mar 2025), 50 kg (Jul 2026), BMI 17.3' },
  { test: 'Stool: H. pylori, C. difficile, calprotectin, parasites, Candida', when: 'Apr 2026', where: 'Varna',
    result: 'H. pylori positive. The rest negative or normal', note: 'Treated with antibiotics in early summer 2026; cure not tested' },
  { test: 'Histamine, DAO, tryptase', when: 'Apr 2026', where: 'Varna',
    result: 'All normal. Tryptase still normal within an hour of a crash (10.1)' },
  { test: 'Coeliac', when: 'Apr 2026', where: 'Varna', result: 'Negative (full panel)' },
  { test: 'FSH (menopause)', when: 'Oct 2022', where: 'Belgrade, Serbia', result: '18.3. Not rechecked since periods stopped in 2026' },
  { test: 'Genetic tests: histamine, G6PD, folate, clotting', when: '2026', where: 'Sofia',
    result: 'DAO: two variants, one copy each. HNMT and G6PD normal. MTHFR: one mild variant', note: 'Not for parkinsonism' },
];

const Q = () => <span style={{ color: 'var(--slide-accent)' }}>?</span>;

export function TestsSlide() {
  const t = useT();
  const cell = 'py-[3px] pr-4 align-top text-[10.5px] leading-tight';
  return (
    <SlideLayout
      title={t('Tests to Date')}
      subtitle={t('Every test so far, with its result. Open tests are under Further Investigations; thyroid detail is in the appendix.')}
    >
      <div className="flex-1 min-h-0 flex flex-col">
        <table className="w-full" style={{ color: 'var(--slide-text)' }}>
          <thead>
            <tr className="text-[10px] font-bold uppercase tracking-wider" style={{ color: 'var(--slide-primary)', borderBottom: '1px solid var(--slide-border-primary)' }}>
              <th className="text-left pb-1 pr-4 w-[28%]">{t('Test')}</th>
              <th className="text-left pb-1 pr-4 w-[16%]">{t('When')}</th>
              <th className="text-left pb-1 pr-4 w-[16%]">{t('Where')}</th>
              <th className="text-left pb-1">{t('Result')}</th>
            </tr>
          </thead>
          <tbody>
            {tests.map(r => (
              <tr key={r.test} style={{ borderBottom: '1px solid var(--slide-border)' }}>
                <td className={`${cell} font-semibold`} style={{ color: 'var(--slide-primary)' }}>{t(r.test)}</td>
                <td className={cell}>{r.when ? t(r.when) : <Q />}</td>
                <td className={cell}>{r.where ? t(r.where) : <Q />}</td>
                <td className={cell}>
                  {r.result ? t(r.result) : <Q />}
                  {r.note && <span className="block text-[9.5px]" style={{ color: 'var(--slide-text-muted)' }}>{t(r.note)}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="text-[10.5px] mt-3" style={{ color: 'var(--slide-text-muted)' }}>
          {t('Declined: lumbar puncture (not suggested by her doctors, so neuroborreliosis stays unconfirmed) and skin biopsy.')}
        </p>
      </div>
    </SlideLayout>
  );
}
