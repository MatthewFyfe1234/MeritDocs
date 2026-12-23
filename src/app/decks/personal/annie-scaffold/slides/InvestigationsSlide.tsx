import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// Further investigations, scored by importance (how much the result could change treatment)
// and ease from Varna (cost, travel, waiting). Researched 1 Dec 2026; see the chat for sources.

type Level = 'high' | 'medium' | 'low';
type Ease = 'easy' | 'medium' | 'hard';

type State = 'to do' | 'part done' | 'to ask';

interface Inv { name: string; why: string; where: string; importance: Level; ease: Ease; state: State; result?: string }

const STATE_STYLE: Record<State, { bg: string; fg: string }> = {
  'to do':     { bg: 'var(--slide-primary)', fg: '#fff' },
  'part done': { bg: '#e0ecfb', fg: '#1d4ed8' },
  'to ask':    { bg: '#fdecc8', fg: '#92400e' },
};

const items: Inv[] = [
  { name: 'Urgent bloods and ECG', importance: 'high', ease: 'easy', state: 'part done',
    result: 'Bloods Dec 2026: calcium (2.66) and phosphate high, other minerals normal',
    why: 'Weaker than ever, Dec 2026. Still needed: ECG, and PTH, vitamin D, ionised calcium and albumin to explain the calcium',
    where: 'Emergency department or any lab, now' },
  { name: 'Movement-disorder neurologist', importance: 'high', ease: 'easy', state: 'to do',
    why: 'Review the borderline 2015 DaTscan, examine for dystonia and functional signs, ask about Hashimoto\'s encephalopathy',
    where: 'Varna (e.g. Prof. Deleva) or St. Naum, Sofia' },
  { name: 'Measured levodopa test', importance: 'high', ease: 'medium', state: 'to do',
    why: 'Movement scored before and after a known prescription dose. Mucuna content varies widely',
    where: 'With the neurologist' },
  { name: 'Genetic panel', importance: 'high', ease: 'medium', state: 'part done', result: 'Histamine, G6PD, folate and clotting genes tested, not parkinsonism genes',
    why: 'Dystonia and parkinsonism genes, incl. dopa-responsive dystonia (GCH1)',
    where: 'Specialist referral, cost' },
  { name: 'Thyroid recheck', importance: 'medium', ease: 'easy', state: 'to do',
    result: 'Normal 7 Dec 2026; antibodies not rechecked since Aug',
    why: 'TSH, FT4, FT3 and antibodies every few months; antibodies rising',
    where: 'Any lab' },
  { name: 'Stand test (POTS)', importance: 'low', ease: 'easy', state: 'to do',
    why: 'Pulse lying, then standing for 10 min',
    where: 'Home or GP' },
  { name: 'Glucose during a crash', importance: 'low', ease: 'easy', state: 'to do',
    why: 'Rules blood sugar in or out. Pulse at 10, 20 and 30 min after eating at the same time',
    where: 'Pharmacy finger-prick meter' },
  { name: 'SIBO breath test, with methane', importance: 'medium', ease: 'medium', state: 'to ask', result: 'Ordered Jun 2026 by her gastroenterologist. Done?',
    why: 'Methane-type overgrowth causes constipation',
    where: 'Gastroenterology; check the lab measures methane' },
  { name: 'H. pylori: treatment and cure test', importance: 'medium', ease: 'easy', state: 'to ask', result: 'Positive Apr 2026. Antibiotics early summer: better, then worse again. Cure not tested',
    why: 'Possible ulcer: burning pain and hunger; hospital gave Nexium, 18 Dec. Treat, then test for cure; stop acid-blockers 2 weeks before',
    where: 'Gastroenterologist, Varna' },
  { name: 'Gastric emptying study', importance: 'medium', ease: 'medium', state: 'to do',
    why: 'Crashes usually start about 20 minutes after any food. Tests whether the stomach empties too fast',
    where: 'Gastroenterologist; done in nuclear medicine' },
  { name: 'Bone density follow-up', importance: 'medium', ease: 'easy', state: 'to do',
    result: 'Forearm in the osteoporosis range, Mar 2025 and Jul 2026',
    why: 'Hip worsening and weight down to 50 kg. Calcium, vitamin D and PTH, then a treatment decision',
    where: 'Endocrinologist' },
  { name: 'Ferritin recheck', importance: 'low', ease: 'easy', state: 'to do',
    why: 'Low end of normal, and weight down to 50 kg',
    where: 'With the next routine bloods' },
  { name: 'Urine mast-cell mediators', importance: 'low', ease: 'medium', state: 'to do',
    why: 'Urine collected during a crash: N-methylhistamine, prostaglandin D2, leukotriene E4. Tryptase alone can miss MCAS',
    where: 'Specialist lab; immunologist or allergist' },
  { name: 'Repeat infection tests', importance: 'low', ease: 'medium', state: 'to do',
    why: 'Bartonella, Mycoplasma and C. pneumoniae borderline or positive; B. miyamotoi never tested',
    where: 'Infectious disease specialist' },
  { name: 'Repeat DaTscan', importance: 'medium', ease: 'hard', state: 'to do',
    why: '2015 showed an early reduction. A repeat shows whether it has changed. The neurologist decides',
    where: 'Nuclear medicine, Varna; tracer short in Mar 2026' },
];

const LEVELS: Level[] = ['high', 'medium', 'low'];
// Only columns that hold something: done and declined tests are on the Tests to Date slide
const EASES: Ease[] = (['easy', 'medium', 'hard'] as Ease[]).filter(e => items.some(i => i.ease === e));
const cap = (s: string) => s[0].toUpperCase() + s.slice(1);

function Card({ i }: { i: Inv }) {
  const t = useT();
  const st = STATE_STYLE[i.state];
  return (
    <div className="rounded-md px-2.5 py-1.5 flex flex-col gap-0.5"
      style={{ backgroundColor: 'var(--slide-bg-card)', border: '1px solid var(--slide-border-primary)' }}>
      <div className="flex items-start justify-between gap-1.5">
        <span className="text-[12px] font-bold leading-tight" style={{ color: 'var(--slide-primary)' }}>{t(i.name)}</span>
        <span className="text-[8px] font-bold uppercase tracking-wide rounded-full px-1.5 py-[2px] leading-none whitespace-nowrap shrink-0"
          style={{ backgroundColor: st.bg, color: st.fg }}>{t(i.state)}</span>
      </div>
      {i.result && <span className="text-[10.5px] font-semibold leading-snug" style={{ color: 'var(--slide-text)' }}>{t(i.result)}</span>}
      <span className="text-[10.5px] leading-snug" style={{ color: 'var(--slide-text)' }}>{t(i.why)}</span>
      <span className="text-[10px] leading-snug" style={{ color: 'var(--slide-text-muted)' }}>{t(i.where)}</span>
    </div>
  );
}

export function InvestigationsSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Further Investigations')}
      subtitle={t('Open tests only. Importance: how much the result could change treatment. Ease: cost, travel and waiting from Varna. Start top left.')}
    >
      <div className="flex-1 min-h-0 flex flex-col">
        <div className="flex-1 min-h-0 grid gap-2"
          style={{ gridTemplateColumns: `90px repeat(${EASES.length}, minmax(0, 1fr))`, gridTemplateRows: 'auto 1.6fr 1fr 1fr' }}>
          {/* Column headings */}
          <div className="text-[9px] font-bold uppercase tracking-wider self-end" style={{ color: 'var(--slide-text-muted)' }}>
            {t('Importance')} ↓ {t('Ease')} →
          </div>
          {EASES.map(e => (
            <div key={e} className="text-[10px] font-bold uppercase tracking-wider pb-0.5"
              style={{ color: 'var(--slide-primary)', borderBottom: '1px solid var(--slide-border-primary)' }}>
              {t(cap(e))}
            </div>
          ))}

          {/* Rows */}
          {LEVELS.map(l => (
            <div key={l} className="contents">
              <div className="text-[10px] font-bold uppercase tracking-wider pt-1" style={{ color: 'var(--slide-primary)' }}>
                {t(cap(l))}
              </div>
              {EASES.map(e => {
                const cell = items.filter(i => i.importance === l && i.ease === e);
                const start = l === 'high' && e === 'easy';
                return (
                  <div key={e} className="rounded-md p-1.5 grid gap-1.5 content-start"
                    style={{
                      backgroundColor: start ? 'var(--slide-bg-primary-muted)' : 'var(--slide-bg-muted)',
                      border: start ? '1.5px solid var(--slide-primary)' : undefined,
                      gridTemplateColumns: e === 'hard' ? '1fr' : 'repeat(2, minmax(0, 1fr))',
                    }}>
                    {cell.map(i => <Card key={i.name} i={i} />)}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
    </SlideLayout>
  );
}
