import { ChevronRight } from 'lucide-react';
import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// From Annie's answers, 24 Nov 2026. Solid = what she reports; dashed = suspected explanations.

const day = [
  { when: 'Night', text: 'Wakes in pain. Sips mucuna: 10-15 min of crash and pressure, then relief, may sleep again' },
  { when: 'Waking', text: 'Shaking a lot, severe pain and stiffness' },
  { when: 'Before eating', text: 'Sips mucuna on an empty stomach. Sometimes helps, sometimes not' },
  { when: 'Meal', text: 'Any meal can set it off. Large meals worse' },
  { when: '~20 min after', text: 'Crash: paralysis, stiffness, brain fog, pain, dragging body, low mood. 1-2 h, sometimes to next day' },
];

const known = [
  'Any meal can trigger a crash; large meals are worse',
  'Water is always fine',
  'Mucuna eases morning shaking and pain within 10-15 min, but not reliably',
  'Diets followed loosely: low-histamine, low-FODMAP, gluten-free, no lactose / casein',
];

const unconfirmed = [
  'Avoided foods (fish, leftovers, some smoothies) were never confirmed by testing',
  'Fresh meals seem better, but are rarely possible',
];

const suspects: { title: string; fits: string; against: string; lead?: boolean }[] = [
  {
    title: 'Levodopa "off" period',
    fits: 'Morning off eased by mucuna. Crash is mostly movement. Unpredictable response. Large meals worse (slower stomach emptying, protein competes with levodopa).',
    against: 'DaTscan (2015) showed only an early reduction; off periods usually come with clear dopamine loss. Not yet tested by changing mucuna timing.',
  },
  {
    title: 'Thyroid swing',
    fits: 'Overactive Jul 2026, briefly underactive Sep to Nov. Thyroid affects tremor, energy and gut speed.',
    against: 'Levels normal now (20 Nov), and normal in Nov 2025 and Mar 2026. Doesn\'t explain the ~20 min timing.',
  },
  {
    title: 'Food reaction (histamine / MCAS / SIBO)',
    fits: 'Any meal triggers it. Loose stools after meals. Reacts to medicines.',
    against: 'Crash is mainly movement, not skin or gut. No flushing or hives. Tryptase normal within an hour of a crash; DAO normal (Apr 2026).',
  },
  {
    title: 'Blood sugar swing',
    fits: 'Large meals worse. Annie\'s own suspicion.',
    against: 'No sweating or hunger during crashes. Never measured.',
  },
];

const tests = [
  'Mucuna 30-60 min before meals, not with them (same amount)',
  'Starchy breakfast vs protein breakfast, 3-4 days each',
  'Small meals vs large meals',
  'Daily log: mucuna time, meal, crash start, severity 0-10',
];

const tag = (label: string, dashed: boolean) => (
  <span className="text-[8px] font-bold uppercase tracking-wider rounded-sm px-1.5 py-[2px] leading-none shrink-0"
    style={dashed
      ? { border: '1px dashed var(--slide-accent)', color: 'var(--slide-accent)' }
      : { backgroundColor: 'var(--slide-primary)', color: '#fff' }}>
    {label}
  </span>
);

function Heading({ children, kind }: { children: string; kind?: [string, boolean] }) {
  const t = useT();
  return (
    <div className="flex items-center gap-2 mb-1.5 shrink-0">
      <span className="text-[10px] font-bold uppercase tracking-wider" style={{ color: 'var(--slide-primary)' }}>{t(children)}</span>
      {kind && tag(t(kind[0]), kind[1])}
    </div>
  );
}

const bullet = (t: string, muted = false) => (
  <li key={t} className="text-[12px] leading-snug pl-3 relative" style={{ color: muted ? 'var(--slide-text-muted)' : 'var(--slide-text)' }}>
    <span className="absolute left-0" style={{ color: 'var(--slide-primary)' }}>•</span>{t}
  </li>
);

export function MealsSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Meals, Mucuna and the Crash')}
      subtitle={t("From Annie's answers. Solid: what she reports. Dashed: suspected explanations, not yet tested.")}
    >
      <div className="flex-1 min-h-0 flex flex-col gap-4">
        {/* A typical day, in her words */}
        <div className="shrink-0">
          <Heading kind={['reported', false]}>A typical day</Heading>
          <div className="flex items-stretch gap-1">
            {day.map((d, i) => (
              <div key={d.when} className="flex-1 flex items-stretch gap-1">
                <div className="flex-1 rounded-md px-2.5 py-2 flex flex-col gap-1"
                  style={{ backgroundColor: 'var(--slide-bg-primary-muted)', border: '1px solid var(--slide-border-primary)' }}>
                  <span className="text-[10.5px] font-bold uppercase tracking-wide" style={{ color: 'var(--slide-primary)' }}>{t(d.when)}</span>
                  <span className="text-[12px] leading-snug" style={{ color: 'var(--slide-text)' }}>{t(d.text)}</span>
                </div>
                {i < day.length - 1 && (
                  <div className="flex items-center"><ChevronRight className="w-4 h-4" style={{ color: 'var(--slide-primary)', opacity: 0.5 }} /></div>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="flex-1 min-h-0 flex gap-6">
          {/* Known, assumed, and what would tell the explanations apart */}
          <div className="w-[32%] flex flex-col justify-between gap-4">
            <div>
              <Heading kind={['reported', false]}>Known</Heading>
              <ul className="flex flex-col gap-2">{known.map(k => bullet(t(k)))}</ul>
            </div>
            <div>
              <Heading kind={['unconfirmed', true]}>Assumed, never tested</Heading>
              <ul className="flex flex-col gap-2">{unconfirmed.map(u => bullet(t(u), true))}</ul>
            </div>
            <div className="rounded-md px-3 py-2.5" style={{ backgroundColor: 'var(--slide-bg-muted)' }}>
              <Heading>What would tell them apart</Heading>
              <ul className="flex flex-col gap-2">{tests.map(x => bullet(t(x)))}</ul>
              <p className="text-[10.5px] mt-2.5 leading-snug" style={{ color: 'var(--slide-text-muted)' }}>
                {t('One change at a time. Do not stop mucuna or change the amount without the neurologist.')}
              </p>
            </div>
          </div>

          {/* Suspected explanations, 2 x 2, filling the height */}
          <div className="flex-1 flex flex-col min-h-0">
            <Heading kind={['suspected', true]}>Possible explanations</Heading>
            <div className="flex-1 min-h-0 grid grid-cols-2 grid-rows-2 gap-3">
              {suspects.map(s => (
                <div key={s.title} className="rounded-md px-4 py-3 flex flex-col gap-2"
                  style={{ border: '1px dashed var(--slide-accent)', backgroundColor: s.lead ? 'var(--slide-bg-muted)' : undefined }}>
                  <div className="flex items-center gap-2">
                    <span className="text-[14px] font-bold" style={{ color: 'var(--slide-primary)' }}>{t(s.title)}</span>
                    {s.lead && <span className="text-[9px] font-bold" style={{ color: 'var(--slide-accent)' }}>★ {t('leading')}</span>}
                  </div>
                  <p className="text-[12px] leading-snug" style={{ color: 'var(--slide-text)' }}><strong>{t('Fits:')}</strong> {t(s.fits)}</p>
                  <p className="text-[12px] leading-snug" style={{ color: 'var(--slide-text-muted)' }}><strong>{t('Against:')}</strong> {t(s.against)}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
}
