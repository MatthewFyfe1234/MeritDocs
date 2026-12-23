import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// One-page summary of the stomach problem for a gastroenterologist, 19 Dec 2026.
// Sources: Anita/Symptom log.txt, Anita/Records index.txt, her messages 12-18 Dec.

const now = [
  'Burning pain "like a hole". Emergency department 18 Dec: given Nexium 40',
  'Raw, bruised feeling in the oesophagus, burning (from 15 Dec)',
  'Constant hunger, an empty feeling even after eating',
  'No bowel movement for 3+ days despite 3 sachets of macrogol and a suppository (16-18 Dec)',
  'Abdomen feels inflamed. Bloating, wind, undigested food in stools',
  'Crashes about 20 min after meals: stiffness, spasms, pain',
  'Weight 50 kg (BMI about 17), down from 60 kg in Mar 2025. Very weak, sleeping little',
];

const findings = [
  'H. pylori stool antigen positive, Apr 2026. Treated early summer, probably clarithromycin and metronidazole, 10-14 days: stools and many symptoms improved, then worse again. Cure never tested',
  'Urea breath test and SIBO breath test ordered Jun 2026. Done?',
  'Calprotectin normal. Stool pathogens, parasites, C. difficile, Candida negative (Apr 2026)',
  'Coeliac panel negative (Apr 2026)',
  'Blood count normal, no anaemia (7 Dec 2026)',
  'Calcium high: 2.52 (Oct), 2.66 (Dec 2026). Phosphate high: 1.60, 1.59. Sodium, potassium, magnesium, kidneys, CK normal',
];

const taking = [
  'Nexium (esomeprazole) 40 mg, from 18 Dec',
  'Famotidine 40 mg',
  'Marial after each meal',
  'Macrogol 4000, 16-18 Dec',
  'Allegra (fexofenadine)',
  'Pramipexole 0.7 mg three times a day, from 15 Dec',
  'Mucuna (levodopa), when needed. Many supplements: list attached',
];

const questions = [
  'Is this an ulcer? A gastroscopy, with a sample to test H. pylori and its antibiotic resistance?',
  'If H. pylori is back: bismuth quadruple or levofloxacin-based treatment, not clarithromycin again? She reacts to many medicines',
  'The constipation: what to do now?',
  'Nexium or famotidine: which, and for how long?',
  'Why are calcium and phosphate high? Check PTH, vitamin D, ionised calcium and albumin?',
  'Crashes about 20 min after meals: is a gastric emptying study worthwhile?',
];

function Heading({ children }: { children: string }) {
  const t = useT();
  return (
    <span className="text-[10.5px] font-bold uppercase tracking-wider mb-1.5 block" style={{ color: 'var(--slide-primary)' }}>
      {t(children)}
    </span>
  );
}

const bullet = (t: string) => (
  <li key={t} className="text-[12.5px] leading-snug pl-3 relative" style={{ color: 'var(--slide-text)' }}>
    <span className="absolute left-0" style={{ color: 'var(--slide-primary)' }}>•</span>{t}
  </li>
);

export function StomachSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Stomach and Gut, Dec 2026')}
      subtitle={t('For the gastroenterologist. Aneta Stoyanova, born 8 Mar 1980.')}
    >
      <div className="flex-1 min-h-0 flex gap-6">
        <div className="flex-1 flex flex-col">
          <Heading>Now</Heading>
          <ul className="flex flex-col gap-2">{now.map(x => bullet(t(x)))}</ul>
        </div>

        <div className="flex-1 flex flex-col gap-4">
          <div>
            <Heading>Tests so far</Heading>
            <ul className="flex flex-col gap-2">{findings.map(x => bullet(t(x)))}</ul>
          </div>
          <div>
            <Heading>Taking now</Heading>
            <ul className="flex flex-col gap-1.5">{taking.map(x => bullet(t(x)))}</ul>
          </div>
        </div>

        <div className="flex-1 rounded-md px-4 py-3 flex flex-col"
          style={{ backgroundColor: 'var(--slide-bg-primary-muted)', border: '1px solid var(--slide-border-primary)' }}>
          <Heading>Questions</Heading>
          <ol className="flex flex-col gap-3">
            {questions.map((q, i) => (
              <li key={q} className="text-[13px] leading-snug flex gap-2" style={{ color: 'var(--slide-text)' }}>
                <span className="font-bold shrink-0" style={{ color: 'var(--slide-primary)' }}>{i + 1}.</span>{t(q)}
              </li>
            ))}
          </ol>
          <p className="text-[11px] leading-snug mt-auto pt-3" style={{ color: 'var(--slide-text-muted)' }}>
            {t('Resistance to clarithromycin and metronidazole is common in Bulgaria, so the first course may not have cleared it. Nexium can hide H. pylori on breath and stool tests.')}
          </p>
        </div>
      </div>
    </SlideLayout>
  );
}
