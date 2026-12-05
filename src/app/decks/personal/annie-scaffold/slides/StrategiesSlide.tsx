import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

type Evidence = 'strong' | 'standard' | 'low-risk test' | 'mixed';

const EVIDENCE_STYLE: Record<Evidence, { bg: string; fg: string }> = {
  'strong':        { bg: '#dcf2e3', fg: '#166534' },
  'standard':      { bg: '#e2f3f1', fg: '#0f766e' },
  'low-risk test': { bg: '#e0ecfb', fg: '#1d4ed8' },
  'mixed':         { bg: '#fdecc8', fg: '#92400e' },
};

const tracks: { title: string; steps: string[]; who: string; evidence: Evidence }[] = [
  {
    title: 'One lead clinician, one record',
    steps: ['One doctor coordinates care across countries', 'This deck as the shared record'],
    who: 'GP or neurologist',
    evidence: 'standard',
  },
  {
    title: 'Medicines and supplements review',
    steps: ['Check everything she takes for interactions', 'Known doses where possible'],
    who: 'Pharmacist or doctor',
    evidence: 'standard',
  },
  {
    title: 'Clear diagnosis',
    steps: ['Confirm what is there before treating it', 'See Further Investigations'],
    who: 'GP, neurologist',
    evidence: 'standard',
  },
  {
    title: 'Fewer overlapping treatments',
    steps: ['Pause unproven treatments while each change is tested', 'With her doctors\' agreement'],
    who: 'Annie, with her doctors',
    evidence: 'low-risk test',
  },
  {
    title: 'Movement treatment',
    steps: ['Treat what the diagnosis shows: adjust the drug, dose or form', 'Not yet tried: an agonist or MAO-B inhibitor alongside levodopa', 'Target any dystonia directly'],
    who: 'Neurologist',
    evidence: 'standard',
  },
  {
    title: 'Routine experiments',
    steps: ['Change timings, meals or routines, one at a time', 'Compare before and after each change', 'Log with an app (e.g. Bearable) or a watch'],
    who: 'Annie, with family',
    evidence: 'low-risk test',
  },
  {
    title: 'Infections',
    steps: ['Treat only what tests confirm', 'No long antibiotic courses for lingering symptoms'],
    who: 'Clinician',
    evidence: 'mixed',
  },
  {
    title: 'Gut and constipation',
    steps: ['Treat constipation in its own right', 'Treat any overgrowth that tests confirm'],
    who: 'GP, gastroenterologist',
    evidence: 'standard',
  },
  {
    title: 'Nutrition',
    steps: ['Widen the diet safely; drop untested exclusions', 'Regain weight'],
    who: 'Dietitian',
    evidence: 'standard',
  },
  {
    title: 'Sleep and night-time pain',
    steps: ['Treat night pain and waking in their own right'],
    who: 'Neurologist, GP',
    evidence: 'standard',
  },
  {
    title: 'Menopause',
    steps: ['Confirmed by FSH; some symptoms may be part of it', 'Discuss treatment and bone health'],
    who: 'Gynaecologist',
    evidence: 'standard',
  },
  {
    title: 'Supportive care',
    steps: ['Physiotherapy and exercise, speech therapy, mood support'],
    who: 'Physio, speech therapist, GP',
    evidence: 'standard',
  },
];

export function StrategiesSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Strategies')}
      subtitle={t("In order: coordinate and diagnose first, then one change at a time. Gut, nutrition, sleep and supportive care throughout. Annie's reports suggest directions; tests decide.")}
    >
      <div className="flex-1 min-h-0 grid grid-cols-4 grid-rows-3 gap-3">
        {tracks.map((tr, i) => {
          const ev = EVIDENCE_STYLE[tr.evidence];
          return (
            <div key={tr.title} className="rounded-lg px-4 py-3 flex flex-col gap-2"
              style={{ backgroundColor: 'var(--slide-bg-primary-muted)', border: '1px solid var(--slide-border-primary)' }}>
              <div className="flex items-center gap-2.5">
                <span className="w-7 h-7 rounded-full flex items-center justify-center text-[13px] font-bold shrink-0"
                  style={{ backgroundColor: 'var(--slide-primary)', color: '#fff' }}>{i + 1}</span>
                <span className="text-[13px] font-bold leading-tight" style={{ color: 'var(--slide-primary)' }}>{t(tr.title)}</span>
              </div>
              <ul className="flex flex-col gap-1 flex-1">
                {tr.steps.map(s => (
                  <li key={s} className="text-[11.5px] leading-snug pl-3 relative" style={{ color: 'var(--slide-text)' }}>
                    <span className="absolute left-0" style={{ color: 'var(--slide-primary)' }}>•</span>{t(s)}
                  </li>
                ))}
              </ul>
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px]" style={{ color: 'var(--slide-text-muted)' }}>{t(tr.who)}</span>
                <span className="text-[9px] font-bold uppercase tracking-wide rounded-full px-2 py-[3px] leading-none"
                  style={{ backgroundColor: ev.bg, color: ev.fg }}>
                  {t('evidence')}: {t(tr.evidence)}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </SlideLayout>
  );
}
