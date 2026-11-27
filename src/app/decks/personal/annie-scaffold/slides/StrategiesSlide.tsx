import { SlideLayout } from '@/components/slides/SlideLayout';

type Evidence = 'strong' | 'standard' | 'low-risk test' | 'mixed';

const EVIDENCE_STYLE: Record<Evidence, { bg: string; fg: string }> = {
  'strong':        { bg: '#dcf2e3', fg: '#166534' },
  'standard':      { bg: '#e2f3f1', fg: '#0f766e' },
  'low-risk test': { bg: '#e0ecfb', fg: '#1d4ed8' },
  'mixed':         { bg: '#fdecc8', fg: '#92400e' },
};

const tracks: { title: string; steps: string[]; who: string; evidence: Evidence }[] = [
  {
    title: 'Movement diagnosis and treatment',
    steps: ['Ask for a working diagnosis, given normal scans', 'Review whether levodopa suits (Sinemet, pramipexole, mucuna all tried)', 'Tell them about the mucuna; no dose changes without them'],
    who: 'Neurologist',
    evidence: 'standard',
  },
  {
    title: 'Routine experiments',
    steps: ['Mucuna 30-60 min before meals', 'Starchy vs protein breakfast; small vs large meals', 'Daily log: doses, meals, crash timing and severity, and ups and downs with no dose'],
    who: 'Annie, with family',
    evidence: 'low-risk test',
  },
  {
    title: 'Co-infections',
    steps: ['Treat only those confirmed active by direct tests', 'Stabilise first, then gut-sparing options'],
    who: 'Clinician',
    evidence: 'mixed',
  },
  {
    title: 'Clear diagnosis',
    steps: ['Thyroid normal now; recheck every few months (antibodies rising)', 'Ferritin; raise the missed periods with the GP', 'Review lab reports: how each infection was confirmed'],
    who: 'GP, neurologist',
    evidence: 'standard',
  },
  {
    title: 'Constipation',
    steps: ['Treat in its own right', 'Helps levodopa absorption and SIBO'],
    who: 'GP',
    evidence: 'standard',
  },
  {
    title: 'Supportive care',
    steps: ['Physiotherapy and graded exercise', 'Speech therapy if voice changes persist', 'Treat low mood'],
    who: 'Physio, speech therapist, GP',
    evidence: 'standard',
  },
];

export function StrategiesSlide() {
  return (
    <SlideLayout
      title="Strategies"
      subtitle="Six tracks, run in parallel. Annie's reports suggest directions; tests and logs decide."
    >
      <div className="flex-1 min-h-0 grid grid-cols-3 grid-rows-2 gap-3">
        {tracks.map((t, i) => {
          const ev = EVIDENCE_STYLE[t.evidence];
          return (
            <div key={t.title} className="rounded-lg px-4 py-3 flex flex-col gap-2"
              style={{ backgroundColor: 'var(--slide-bg-primary-muted)', border: '1px solid var(--slide-border-primary)' }}>
              <div className="flex items-center gap-2.5">
                <span className="w-7 h-7 rounded-full flex items-center justify-center text-[13px] font-bold shrink-0"
                  style={{ backgroundColor: 'var(--slide-primary)', color: '#fff' }}>{i + 1}</span>
                <span className="text-[14px] font-bold leading-tight" style={{ color: 'var(--slide-primary)' }}>{t.title}</span>
              </div>
              <ul className="flex flex-col gap-1 flex-1">
                {t.steps.map(s => (
                  <li key={s} className="text-[11.5px] leading-snug pl-3 relative" style={{ color: 'var(--slide-text)' }}>
                    <span className="absolute left-0" style={{ color: 'var(--slide-primary)' }}>•</span>{s}
                  </li>
                ))}
              </ul>
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px]" style={{ color: 'var(--slide-text-muted)' }}>{t.who}</span>
                <span className="text-[9px] font-bold uppercase tracking-wide rounded-full px-2 py-[3px] leading-none"
                  style={{ backgroundColor: ev.bg, color: ev.fg }}>
                  evidence: {t.evidence}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </SlideLayout>
  );
}
