import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// What Annie has tried, by the issue it was aimed at, from her dated list (28 Nov 2026).
// Only measured results are shown, never impressions. "Followed by" means came after, not caused.
// '?' marks what we still need to ask.

interface Tried {
  name: string;
  when?: string;
  measured?: string;
  followed?: string;
  stopped?: string; // '' shows as '?': still to ask
}

const rows: { issue: string; items: Tried[] }[] = [
  {
    issue: 'Movement (treated as Parkinson\'s)',
    items: [
      { name: 'Sinemet (carbidopa / levodopa)', when: 'Sep 2014 or early 2015, to summer 2015, USA' },
      { name: 'Pramipexole', when: 'Aug 2015 to 2016, Bulgaria', stopped: 'Switched to mucuna' },
      { name: 'Mucuna', when: 'Jun 2016 to now, doses varied. Now a 40% extract powder, about 200 mg levodopa per ¼ tsp, no carbidopa' },
      { name: 'Faecal transplant', when: 'Mar and May 2023, then 2024, 2025; Bulgaria' },
      { name: 'Psilocybin mushrooms', when: '2024, Bulgaria; not done correctly' },
      { name: 'Diazepam, very occasional', when: 'Within the last year, Plovdiv' },
      { name: 'A dopamine agonist, unnamed', when: 'Reported by her endocrinologist, Jul 2026' },
      { name: 'Selegan plus', when: 'Jul 2026, 1 month, Plovdiv' },
      { name: 'Picamilon', when: 'Daily, Aug 2026' },
    ],
  },
  {
    issue: 'Mood',
    items: [
      { name: 'Cipralex (escitalopram)', when: 'Jun 2015 to 2016, for severe depression' },
    ],
  },
  {
    issue: 'Lyme',
    items: [
      { name: 'Antibiotics', when: 'Aug 2025 to Apr 2026, on and off; Bulgaria', followed: 'Digestive problems' },
      { name: 'SOT', when: 'Sep 2026, Greece' },
      { name: 'Aciclovir, isoprinosine, herbal protocol', when: 'Jul 2025, 10 days, Constanța, Romania' },
    ],
  },
  {
    issue: 'Thyroid',
    items: [
      { name: 'Thyroid hormone, taken by mistake', when: 'Jun to Jul 2026', followed: 'Overactive thyroid (blood tests, Jul)' },
      { name: 'Thyrozol', when: 'Jul to Oct 2026, tapered', measured: 'Levels normal by late Aug' },
    ],
  },
  {
    issue: 'Diet',
    items: [
      { name: 'Low-histamine, low-FODMAP, gluten-free, no lactose / casein', when: 'Ongoing, loosely followed' },
    ],
  },
  {
    issue: 'Supplements',
    items: [
      { name: 'Stomach: famotidine 20 mg, zinc carnosine, DGL licorice, slippery elm, Sacro-B probiotic, chamomile', when: 'Current, Dec 2026' },
      { name: 'Histamine, inflammation: DAO enzyme, NeuroProtek, PEA, A.I. Enzymes', when: 'Current, Dec 2026' },
      { name: 'Lyme: Burbur Pinella, monolaurin', when: 'Current, Dec 2026' },
      { name: 'Bone: vitamin D3 5,000 IU, vitamin K2', when: 'Current, Dec 2026' },
      { name: 'Vitamins: methylfolate, riboflavin, benfotiamine, B12, TMG, molybdenum', when: 'Current, Dec 2026' },
      { name: 'Other: magnesium, L-theanine, ubiquinol, L-ornithine', when: 'Current, Dec 2026' },
    ],
  },
  {
    issue: 'Not yet linked to an issue',
    items: [
      { name: 'Stem cells', when: 'Oct 2022, Jun 2023, Nov 2024, 2025, Feb 2026, Aug 2026; Romania, Bulgaria and Serbia (3 in Serbia)' },
      { name: 'Chelation (EDTA, DMPS)', when: 'Oct 2022 Slovenia, Nov 2022 Gabrovo, 2024 Sofia' },
      { name: 'Hyperbaric oxygen, ozone, infusions', when: 'Nov 2022, Gabrovo' },
      { name: 'Acupuncture', when: 'Jun 2025, Italy' },
      { name: 'Plasmapheresis', when: '2-3 times a year since about 2024' },
    ],
  },
];

const Q = () => <span style={{ color: 'var(--slide-accent)' }}>?</span>;

function Field({ label, value, accent }: { label: string; value?: string; accent?: boolean }) {
  const t = useT();
  return (
    <p className="text-[10px] leading-snug">
      <span style={{ color: 'var(--slide-text-muted)' }}>{t(label)}: </span>
      {value
        ? <span style={{ color: accent ? 'var(--slide-accent)' : 'var(--slide-text)', fontWeight: accent ? 600 : undefined }}>{t(value)}</span>
        : <Q />}
    </p>
  );
}

function Card({ t }: { t: Tried }) {
  const tr = useT();
  const gaps = !t.when;
  return (
    <div className="w-[205px] rounded-md px-2.5 py-1.5 flex flex-col gap-0.5"
      style={{
        backgroundColor: gaps ? undefined : 'var(--slide-bg-primary-muted)',
        border: gaps ? '1px dashed var(--slide-accent)' : '1px solid var(--slide-border-primary)',
      }}>
      <span className="text-[11.5px] font-bold leading-tight" style={{ color: 'var(--slide-primary)' }}>{tr(t.name)}</span>
      <Field label="When" value={t.when} />
      {t.measured && <Field label="Measured" value={t.measured} />}
      {t.followed && <Field label="Followed by" value={t.followed} accent />}
      {t.stopped !== undefined && <Field label="Why stopped" value={t.stopped || undefined} />}
    </div>
  );
}

export function TriedSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t("What's Been Tried")}
      subtitle={t("By the issue each was aimed at. Measured results only. 'Followed by' means came after, not caused.")}
    >
      <div className="flex-1 min-h-0 flex flex-col">
        {rows.map(r => (
          <div key={r.issue} className="flex gap-4 py-1.5" style={{ borderBottom: '1px solid var(--slide-border)' }}>
            <div className="w-[150px] shrink-0 text-[11px] font-bold uppercase tracking-wide pt-1" style={{ color: 'var(--slide-primary)' }}>
              {t(r.issue)}
            </div>
            <div className="flex-1 flex flex-wrap gap-1.5">
              {r.items.map(t => <Card key={t.name} t={t} />)}
            </div>
          </div>
        ))}
        <p className="text-[9.5px] mt-2" style={{ color: 'var(--slide-text-muted)' }}>
          {t('Given in the USA, Bulgaria, Romania, Serbia, Slovenia, Greece and Italy.')}
        </p>
      </div>
    </SlideLayout>
  );
}
