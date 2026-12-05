import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// Every test Annie has had, from her answers and blood test records (Dec 2026).
// Open and part-done tests are on the Further Investigations slide. '?' marks what we still need to ask.

interface Test { test: string; when?: string; where?: string; result?: string; note?: string }

const tests: Test[] = [
  { test: 'MRI, DaTscan, PET', when: '2014-15', where: 'MRI: Chicago, USA (Oct 2014). DaTscan, PET: Bulgaria', result: 'All normal' },
  { test: 'Repeat MRIs', when: '2018, 2022, 2025, 2026', where: 'Bulgaria, Italy' },
  { test: 'Lyme: blood test, darkfield microscopy, immunoblot', when: 'Jul 2025', where: 'Borrelia centre, Romania',
    result: 'Immunoblot IgG positive, IgM negative', note: 'Darkfield microscopy is not a validated test' },
  { test: 'Thyroid: TSH, FT4, FT3', when: 'Nov 2025 to Nov 2026, 17 tests',
    result: 'Overactive Jul 2026, after medication taken by mistake. Normal on 20 Nov 2026' },
  { test: 'Thyroid antibodies: TPO, thyroglobulin, TRAb', when: 'Nov 2025 to Aug 2026',
    result: 'TPO and thyroglobulin high and rising. TRAb negative' },
  { test: 'B12, vitamin D, ferritin', when: 'B12: about Oct 2026', result: 'B12 very high. Vitamin D normal. Ferritin normal, at the low end' },
  { test: 'Coeliac', result: 'Negative' },
  { test: 'FSH (menopause)', result: 'Confirms menopause. Last period about Apr 2026' },
  { test: 'Genetic tests: histamine, MTHFR', note: 'Not for parkinsonism. Report to send' },
];

const Q = () => <span style={{ color: 'var(--slide-accent)' }}>?</span>;

export function TestsSlide() {
  const t = useT();
  const cell = 'py-1.5 pr-4 align-top text-[11.5px] leading-snug';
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
                  {r.note && <span className="block text-[10px]" style={{ color: 'var(--slide-text-muted)' }}>{t(r.note)}</span>}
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
