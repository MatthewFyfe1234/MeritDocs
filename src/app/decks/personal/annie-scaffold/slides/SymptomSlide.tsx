import { Fragment } from 'react';
import { SlideLayout } from '@/components/slides/SlideLayout';
import { infections, SYMPTOM_GROUPS, symptoms, systemOf } from '../data';
import type { Infection } from '../data';
import { REVIEW } from '../components';
import { useT } from '../i18n';

// Columns: every condition except the acute short-course infections, in system order
const acute = ['anaplasma', 'powassan', 'tbe', 'plasmodium'];
const order = ['vector', 'gut', 'intracellular', 'viral', 'immune', 'endocrine', 'nervous', 'environmental', 'nutritional'];

const short: Record<string, string> = {
  borrelia: 'Lyme', miyamotoi: 'B. miyamotoi', babesia: 'Babesia', bartonella: 'Bartonella',  hpylori: 'H. pylori', sibo: 'SIBO', candida: 'Candida', parasites: 'Parasites',
  mycoplasma: 'Mycoplasma', chlamydia: 'C. pneumoniae', ureaplasma: 'Ureaplasma',
  herpesviruses: 'EBV / CMV / HHV-6', mcas: 'MCAS', histamine: 'Histamine int.',
  thyroid: 'Thyroid', neuroborreliosis: 'Neuroborreliosis', parkinsonism: 'Parkinsonism',
  mycotoxins: 'Mycotoxins', pots: 'POTS', sfn: 'Small fibre neur.', sreat: 'Hashimoto enceph.', cervical: 'Neck nerves',
  deficiency: 'Iron deficiency', dumping: 'Fast emptying', fnd: 'FND', lowweight: 'Low weight',
};

const columns: Infection[] = infections
  .filter(i => !acute.includes(i.id))
  .sort((a, b) => order.indexOf(a.system) - order.indexOf(b.system));

// Consecutive columns sharing a system, for the header band and dividers
const runs = columns.reduce<{ system: Infection['system']; start: number; span: number }[]>((acc, inf, i) => {
  const last = acc[acc.length - 1];
  if (last && last.system === inf.system) last.span++;
  else acc.push({ system: inf.system, start: i, span: 1 });
  return acc;
}, []);
const runStarts = new Set(runs.map(r => r.start));

// Columns share the width; condition names are vertical, so no right padding is needed
const LABEL_W = 175;
// First column: the symptom group, written vertically and spanning its rows
const GROUP_W = 18;
const grid = { gridTemplateColumns: `${GROUP_W}px ${LABEL_W}px repeat(${columns.length}, minmax(0, 1fr))` };

// Short band labels so single-column systems don't run into each other
const band: Record<string, string> = {
  vector: 'Vector-borne / blood', gut: 'Gut', intracellular: 'Intracellular', viral: 'Viral',
  immune: 'Immune', endocrine: 'Endo.', nervous: 'Nervous system', environmental: 'Env.', nutritional: 'Nutr.',};
const divider = (i: number) => (runStarts.has(i) ? '1px solid var(--slide-border-primary)' : undefined);

function Mark({ link }: { link?: 'common' | 'possible' }) {
  if (!link) return null;
  return link === 'common'
    ? <span className="inline-block w-[11px] h-[11px] rounded-full" style={{ backgroundColor: 'var(--slide-primary)' }} />
    : <span className="inline-block w-[11px] h-[11px] rounded-full" style={{ border: '1.5px solid var(--slide-primary)', opacity: 0.7 }} />;
}

export function SymptomSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Symptoms and Possible Causes')}
      subtitle={t('Read down a column to see how much of the picture a condition could explain.')}
    >
      <div className="flex-1 min-h-0 flex flex-col">
        <div className="grid" style={grid}>
          {/* System band */}
          <div /><div />
          {runs.map(r => (
            <div key={r.start} className="text-[8px] font-bold uppercase tracking-wide text-center leading-tight px-0.5 pb-0.5"
              style={{ gridColumn: `${r.start + 3} / span ${r.span}`, color: 'var(--slide-primary)', borderLeft: divider(r.start),
                borderBottom: '1px solid var(--slide-border-primary)' }}>
              {t(band[r.system] ?? systemOf(r.system).label)}
            </div>
          ))}

          {/* Condition names, vertical */}
          <div /><div />
          {columns.map((c, i) => (
            <div key={c.id} className="relative h-[118px]" style={{ borderLeft: divider(i) }}>
              <span className="absolute left-1/2 bottom-1 text-[11.5px] font-semibold whitespace-nowrap inline-flex items-center gap-1"
                style={{ writingMode: 'vertical-rl', transform: 'translateX(-50%) rotate(180deg)', color: c.review ? REVIEW[c.review.kind] : 'var(--slide-text)' }}>
                {t(short[c.id] ?? c.name)}
              </span>
            </div>
          ))}

          {/* Symptom rows, grouped; the group label spans its rows on the left */}
          {SYMPTOM_GROUPS.map(g => (
            <Fragment key={g}>
              <div className="flex items-center justify-center"
                style={{ gridRow: `span ${symptoms.filter(s => s.group === g).length}`,
                  borderTop: '1.5px solid var(--slide-border-primary)', borderRight: '1px solid var(--slide-border-primary)' }}>
                <span className="text-[9px] font-bold uppercase tracking-wider whitespace-nowrap"
                  style={{ writingMode: 'vertical-rl', transform: 'rotate(180deg)', color: 'var(--slide-accent)' }}>
                  {t(g)}
                </span>
              </div>
              {symptoms.filter(s => s.group === g).map(s => (
                <Fragment key={s.label}>
                  <div className="text-[11px] py-[1.5px] pl-1.5 truncate" style={{ color: 'var(--slide-text)', borderBottom: '1px solid var(--slide-border)' }}>
                    {t(s.label)}
                  </div>
                  {columns.map((c, i) => (
                    <div key={c.id} className="flex items-center justify-center"
                      style={{ borderLeft: divider(i), borderBottom: '1px solid var(--slide-border)' }}>
                      <Mark link={s.links[c.id]} />
                    </div>
                  ))}
                </Fragment>
              ))}
            </Fragment>
          ))}
        </div>
      </div>
      <p className="text-[9px] mt-1.5 shrink-0 flex items-center gap-3" style={{ color: 'var(--slide-text-muted)' }}>
        <span className="inline-flex items-center gap-1"><Mark link="common" /> {t('common cause')}</span>
        <span className="inline-flex items-center gap-1"><Mark link="possible" /> {t('possible cause')}</span>
        <span className="inline-flex items-center gap-1" style={{ color: REVIEW.drop }}>
          <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ backgroundColor: REVIEW.drop }} /> {t('consider dropping')}
        </span>
        <span className="inline-flex items-center gap-1" style={{ color: REVIEW.test }}>
          <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ backgroundColor: REVIEW.test }} /> {t('worth testing')}
        </span>
        <span>{t('Plausible links for discussion, not a diagnosis. Acute short-course infections left out. New right groin pain (Nov 2026) left out, for a GP to check separately.')}</span>
      </p>
    </SlideLayout>
  );
}
