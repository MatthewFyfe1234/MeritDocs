import { SlideLayout } from '@/components/slides/SlideLayout';

// What Annie has tried, by the issue it was aimed at. Results are as she reports them.
// "Followed by" means came after, not caused. '?' marks what we still need to ask.

interface Tried {
  name: string;
  when?: string;
  result?: string;
  followed?: string;
}

const rows: { issue: string; items: Tried[] }[] = [
  {
    issue: 'Movement (treated as Parkinson\'s)',
    items: [
      { name: 'Sinemet (carbidopa / levodopa)', when: 'USA, ~6 months', result: 'OK, but pain stayed' },
      { name: 'Faecal transplant', when: 'Before the Lyme diagnosis' },
      { name: 'Pramipexole', when: 'Bulgaria, ~1 year' },
      { name: 'Mucuna', when: 'Current, through day and night', result: 'Helps sometimes, unpredictably' },
    ],
  },
  {
    issue: 'Lyme',
    items: [
      { name: 'Antibiotics', followed: 'Digestive problems' },
    ],
  },
  {
    issue: 'Thyroid',
    items: [
      { name: 'Thyroid hormone, taken by mistake', when: 'Jun to Jul 2026', followed: 'Overactive thyroid (blood tests, Jul)' },
      { name: 'Thyrozol', when: 'Jul to Oct 2026, tapered', result: 'Levels normal by late Aug (blood tests)' },
    ],
  },
  {
    issue: 'Diet',
    items: [
      { name: 'Low-histamine, low-FODMAP, gluten-free, no lactose / casein', when: 'Ongoing, loosely followed' },
    ],
  },
  {
    issue: 'Not yet linked to an issue',
    items: [
      { name: 'Stem cells' },
      { name: 'SOT' },
      { name: 'Many other things' },
    ],
  },
];

const Q = () => <span style={{ color: 'var(--slide-accent)' }}>?</span>;

function Field({ label, value, accent }: { label: string; value?: string; accent?: boolean }) {
  return (
    <p className="text-[10px] leading-snug">
      <span style={{ color: 'var(--slide-text-muted)' }}>{label}: </span>
      {value
        ? <span style={{ color: accent ? 'var(--slide-accent)' : 'var(--slide-text)', fontWeight: accent ? 600 : undefined }}>{value}</span>
        : <Q />}
    </p>
  );
}

function Card({ t }: { t: Tried }) {
  const gaps = !t.when && !t.result;
  return (
    <div className="w-[205px] rounded-md px-2.5 py-1.5 flex flex-col gap-0.5"
      style={{
        backgroundColor: gaps ? undefined : 'var(--slide-bg-primary-muted)',
        border: gaps ? '1px dashed var(--slide-accent)' : '1px solid var(--slide-border-primary)',
      }}>
      <span className="text-[11.5px] font-bold leading-tight" style={{ color: 'var(--slide-primary)' }}>{t.name}</span>
      <Field label="When" value={t.when} />
      <Field label="Reported" value={t.result} />
      {t.followed && <Field label="Followed by" value={t.followed} accent />}
    </div>
  );
}

export function TriedSlide() {
  return (
    <SlideLayout
      title="What's Been Tried"
      subtitle="By the issue each was aimed at. Results as reported. 'Followed by' means came after, not caused. ? = still to ask."
    >
      <div className="flex-1 min-h-0 flex flex-col">
        {rows.map(r => (
          <div key={r.issue} className="flex gap-4 py-2" style={{ borderBottom: '1px solid var(--slide-border)' }}>
            <div className="w-[150px] shrink-0 text-[11px] font-bold uppercase tracking-wide pt-1" style={{ color: 'var(--slide-primary)' }}>
              {r.issue}
            </div>
            <div className="flex-1 flex flex-wrap gap-2">
              {r.items.map(t => <Card key={t.name} t={t} />)}
            </div>
          </div>
        ))}
      </div>
    </SlideLayout>
  );
}
