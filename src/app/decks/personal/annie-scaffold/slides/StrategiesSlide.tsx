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
    title: 'Safety now',
    steps: ['Urgent bloods and ECG: she is weaker than ever (Dec 2026)', '112 if breathing, swallowing or speech is affected'],
    who: 'Emergency department, any lab',
    evidence: 'standard',
  },
  {
    title: 'Nutrition',
    steps: ['Enough calories now', 'Then widen the diet safely; drop untested exclusions', 'Regain weight'],
    who: 'Dietitian',
    evidence: 'standard',
  },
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
    steps: ['Treat what the diagnosis shows: adjust the drug, dose or form', 'Mucuna on an empty stomach, 30-60 min before meals, when needed', 'Check: an agonist was reported in Jul 2026; Selegan plus may be an MAO-B inhibitor', 'Target any dystonia directly'],
    who: 'Neurologist',
    evidence: 'standard',
  },
  {
    title: 'Routine experiments',
    steps: ['Change timings, meals or routines, one at a time', 'Compare before and after each change', 'Log times of meals, mucuna and crashes (mySymptoms or WhatsApp)'],
    who: 'Annie, with family',
    evidence: 'low-risk test',
  },
  {
    title: 'Infections',
    steps: ['Treat only what tests confirm (H. pylori: see Stomach)', 'No long antibiotic courses for lingering symptoms'],
    who: 'Clinician',
    evidence: 'mixed',
  },
  {
    title: 'Stomach',
    steps: ['Gastroscopy: possible ulcer (burning pain, hunger, H. pylori); on Nexium since 18 Dec', 'Retest H. pylori (treated early summer, then worse); re-treat if positive', 'Gastric emptying study for the crashes after meals'],
    who: 'Gastroenterologist',
    evidence: 'standard',
  },
  {
    title: 'Menopause',
    steps: ['Periods stopped in 2026; FSH not rechecked since 2022', 'Discuss treatment and bone health'],
    who: 'Gynaecologist',
    evidence: 'standard',
  },
  {
    title: 'Supportive care',
    steps: ['Physiotherapy and exercise, speech therapy, mood support', 'Specialist physiotherapy if FND is confirmed', 'Treat night pain and waking in their own right'],
    who: 'Physio, speech therapist, GP',
    evidence: 'standard',
  },
];

export function StrategiesSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Strategies')}
      subtitle={t("In order: safety and food first, then coordinate and diagnose, then one change at a time. Supportive care throughout. Annie's reports suggest directions; tests decide.")}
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
