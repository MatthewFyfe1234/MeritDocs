import { SlideLayout } from '@/components/slides/SlideLayout';
import { useLang, useT } from '../i18n';

// Annie's thyroid blood tests, Nov 2025 to Dec 2026 (spreadsheet, plus 7 Dec from MC Nadezhda).
// One axis per measure: TSH, FT4 and FT3 have different scales, so they get separate panels on a shared time axis.

const dates = [
  '2025-11-20', '2026-03-17', '2026-07-15', '2026-07-22', '2026-07-30', '2026-08-07', '2026-08-14', '2026-08-21',
  '2026-08-28', '2026-09-04', '2026-09-15', '2026-09-22', '2026-09-30', '2026-10-08', '2026-10-19', '2026-11-03', '2026-11-20', '2026-12-07',
].map(d => new Date(d).getTime());

const TSH = [1.58, 2.82, 0.01, 0.01, 0.01, 0.005, 0.005, 0.01, 0.78, 0.19, 5.14, 6.47, 6.14, 2.15, 4.34, 5.88, 3.28, 2.03];
const FT4 = [13.3, 15.6, 34.6, 36.38, 35.18, 26.9, 23, 18.81, 16.67, 13.51, 11.42, 11.52, 10.21, 11.77, 14.55, 15.07, 15.44, 16.0];
const FT3 = [4.22, 4.43, 8.07, 9.93, 9.75, 7, 6.06, 6.76, 4.99, 4.41, 3.72, 3.87, 4.29, 3.37, 4.05, 4.61, 4.9, 4.62];
// Thyrozol 5 mg tablets per day, as recorded at each test date
const DOSE: (number | null)[] = [null, null, 1, 2, 6, 6, 6, 6, 5, 4, 4, 2, 1, 0, 0, null, null, null];

const antibodies = [
  { date: '20 Nov 2025', tpo: 58.4, tg: 39.8 },
  { date: '17 Mar 2026', tpo: 45.6, tg: 36.8 },
  { date: '15 Jul 2026', tpo: 120, tg: 85.3 },
  { date: '14 Aug 2026', tpo: 160, tg: 159 },
  { date: '21 Aug 2026', tpo: 167.9, tg: 149.8 },
];
const TPO_MAX = 34;
const TG_MAX = 115;

// Shared time scale
const W = 760, PL = 40, PR = 8;
const T0 = new Date('2025-11-01').getTime();
const T1 = new Date('2026-12-20').getTime();
const x = (t: number) => PL + ((t - T0) / (T1 - T0)) * (W - PL - PR);
const MISTAKE = [new Date('2026-06-01').getTime(), new Date('2026-07-15').getTime()];

const fmtDate = (t: number) => new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });

const INK = 'var(--slide-primary)';
const OUT = 'var(--slide-accent)';

function MistakeBand({ h }: { h: number }) {
  return (
    <rect x={x(MISTAKE[0])} y={0} width={x(MISTAKE[1]) - x(MISTAKE[0])} height={h}
      fill={OUT} opacity={0.07} stroke={OUT} strokeOpacity={0.35} strokeDasharray="3 3" />
  );
}

function Panel({ title, vals, lo, hi, max, h = 104 }: { title: string; vals: number[]; lo: number; hi: number; max: number; h?: number }) {
  const t = useT();
  const top = 6, bottom = h - 6;
  const y = (v: number) => top + (1 - v / max) * (bottom - top);
  const path = vals.map((v, i) => `${i === 0 ? 'M' : 'L'} ${x(dates[i])} ${y(v)}`).join(' ');
  return (
    <div className="flex flex-col">
      <div className="flex items-baseline gap-2">
        <span className="text-[11px] font-bold" style={{ color: INK }}>{t(title)}</span>
        <span className="text-[9px]" style={{ color: 'var(--slide-text-muted)' }}>{t('normal')} {lo} {t('to')} {hi}</span>
      </div>
      <svg viewBox={`0 0 ${W} ${h}`} className="w-full block">
        <MistakeBand h={h} />
        {/* Normal range */}
        <rect x={PL} y={y(hi)} width={W - PL - PR} height={y(lo) - y(hi)} fill={INK} opacity={0.08} />
        {[lo, hi].map(v => (
          <g key={v}>
            <line x1={PL} x2={W - PR} y1={y(v)} y2={y(v)} stroke={INK} strokeOpacity={0.3} strokeDasharray="2 3" />
            <text x={PL - 5} y={y(v) + 3} textAnchor="end" fontSize="9" fill="var(--slide-text-muted)">{v}</text>
          </g>
        ))}
        <path d={path} fill="none" stroke={INK} strokeWidth={2} strokeLinejoin="round" />
        {vals.map((v, i) => {
          const out = v < lo || v > hi;
          return (
            <circle key={i} cx={x(dates[i])} cy={y(v)} r={4} fill={out ? OUT : INK} stroke="var(--slide-bg)" strokeWidth={1.5}>
              <title>{`${fmtDate(dates[i])}: ${v}${out ? ' (outside range)' : ''}`}</title>
            </circle>
          );
        })}
      </svg>
    </div>
  );
}

function DoseStrip({ h = 46 }: { h?: number }) {
  const t = useT();
  const max = 6, top = 4, bottom = h - 2;
  const y = (v: number) => top + (1 - v / max) * (bottom - top);
  return (
    <div className="flex flex-col">
      <span className="text-[11px] font-bold" style={{ color: INK }}>{t('Thyrozol, tablets per day')}</span>
      <svg viewBox={`0 0 ${W} ${h}`} className="w-full block">
        <MistakeBand h={h} />
        <line x1={PL} x2={W - PR} y1={bottom} y2={bottom} stroke="var(--slide-border)" />
        <text x={PL - 5} y={y(6) + 3} textAnchor="end" fontSize="9" fill="var(--slide-text-muted)">6</text>
        {DOSE.map((d, i) => {
          if (d === null || d === 0 || i === DOSE.length - 1) return null;
          const x0 = x(dates[i]) + 1, x1 = x(dates[i + 1]) - 1;
          return (
            <rect key={i} x={x0} y={y(d)} width={Math.max(0, x1 - x0)} height={bottom - y(d)} rx={2} fill={INK} opacity={0.55}>
              <title>{`From ${fmtDate(dates[i])}: ${d} tablet${d === 1 ? '' : 's'}`}</title>
            </rect>
          );
        })}
      </svg>
    </div>
  );
}

function TimeAxis() {
  const locale = useLang() === 'bg' ? 'bg-BG' : 'en-GB';
  const ticks = ['2025-11-01', '2026-01-01', '2026-03-01', '2026-05-01', '2026-07-01', '2026-09-01', '2026-11-01'];
  return (
    <svg viewBox={`0 0 ${W} 16`} className="w-full block">
      {ticks.map(t => {
        const tt = new Date(t).getTime();
        return (
          <text key={t} x={x(tt)} y={11} textAnchor="middle" fontSize="9.5" fill="var(--slide-text-muted)">
            {new Date(tt).toLocaleDateString(locale, { month: 'short', year: '2-digit' })}
          </text>
        );
      })}
    </svg>
  );
}

const shows = [
  'Normal in Nov 2025 and Mar 2026',
  'Overactive by mid-Jul 2026, after thyroid medication taken by mistake (Jun to Jul, dates approximate)',
  'Thyrozol brought levels back by late Aug',
  'Mildly underactive mid-Sep to early Nov, as the dose came down',
  'Off Thyrozol since Oct; all normal on 20 Nov and 7 Dec',
];

export function ThyroidSlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('Thyroid, Nov 2025 to Dec 2026')}
      subtitle={t('Blood tests. Shaded band: normal range. Orange points: outside range. Dashed box: medication taken by mistake.')}
    >
      <div className="flex-1 min-h-0 flex gap-6">
        {/* Charts on a shared time axis */}
        <div className="w-[64%] flex flex-col gap-1.5 min-h-0">
          <Panel title="TSH" vals={TSH} lo={0.27} hi={4.2} max={7} />
          <Panel title="Free T4 (FT4)" vals={FT4} lo={11.9} hi={21.4} max={40} />
          <Panel title="Free T3 (FT3)" vals={FT3} lo={3.1} hi={6.8} max={10.5} />
          <DoseStrip />
          <TimeAxis />
        </div>

        <div className="flex-1 flex flex-col gap-4 min-h-0">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider" style={{ color: INK }}>{t('What it shows')}</span>
            <ul className="flex flex-col gap-1.5 mt-1.5">
              {shows.map(s => (
                <li key={s} className="text-[11px] leading-snug pl-3 relative" style={{ color: 'var(--slide-text)' }}>
                  <span className="absolute left-0" style={{ color: INK }}>•</span>{t(s)}
                </li>
              ))}
            </ul>
          </div>

          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider" style={{ color: INK }}>{t('Antibodies')}</span>
            <table className="w-full mt-1.5 text-[10.5px]" style={{ color: 'var(--slide-text)' }}>
              <thead>
                <tr style={{ color: 'var(--slide-text-muted)', borderBottom: '1px solid var(--slide-border)' }}>
                  <th className="text-left font-semibold py-0.5">{t('Date')}</th>
                  <th className="text-right font-semibold py-0.5">TPO (&lt;{TPO_MAX})</th>
                  <th className="text-right font-semibold py-0.5">{t('Thyroglobulin')} (&lt;{TG_MAX})</th>
                </tr>
              </thead>
              <tbody>
                {antibodies.map(a => (
                  <tr key={a.date} style={{ borderBottom: '1px solid var(--slide-border)' }}>
                    <td className="py-0.5">{t(a.date)}</td>
                    <td className={`text-right py-0.5 ${a.tpo > TPO_MAX ? 'font-bold' : ''}`}>{a.tpo}</td>
                    <td className={`text-right py-0.5 ${a.tg > TG_MAX ? 'font-bold' : ''}`}>{a.tg}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="text-[9.5px] mt-1" style={{ color: 'var(--slide-text-muted)' }}>
              {t("Bold: above normal. TRAb negative (<0.8) in Jul and Aug, which argues against Graves' disease.")}
            </p>
          </div>

          <div className="rounded-md px-3 py-2" style={{ border: '1px dashed var(--slide-accent)' }}>
            <span className="text-[8px] font-bold uppercase tracking-wider rounded-sm px-1.5 py-[2px] leading-none"
              style={{ border: '1px dashed var(--slide-accent)', color: 'var(--slide-accent)' }}>{t('suspected')}</span>
            <p className="text-[11px] leading-snug mt-1.5" style={{ color: 'var(--slide-text)' }}>
              {t("Rising antibodies suggest autoimmune thyroiditis (Hashimoto's), which can slowly make the thyroid underactive. Recheck every few months.")}
            </p>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
}
