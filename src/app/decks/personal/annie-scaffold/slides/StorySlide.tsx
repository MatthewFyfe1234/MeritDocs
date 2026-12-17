import { SlideLayout } from '@/components/slides/SlideLayout';
import { useT } from '../i18n';

// Annie's story, 2007 to 2026, from her dated answers and blood tests (28 Nov 2026).
// Filled marks: month known. Hollow: year only. Dashed: date uncertain.
// The time axis widens at 2022, where events get dense; the break is marked.

const yr = (y: number, m?: number) => (m ? y + (m - 1) / 12 : y + 0.5);
const NOW = yr(2026, 12);

const START = 2006.5, BREAK = 2022, END = 2027;
const W = 1100, LW = 140, AW = 340, BW = W - LW - AW - 10;
const x = (t: number) => (t < BREAK
  ? LW + ((t - START) / (BREAK - START)) * AW
  : LW + AW + ((t - BREAK) / (END - BREAK)) * BW);

const INK = 'var(--slide-primary)';
const PROBLEM = 'var(--slide-accent)';
const ROW_H = 19, PAD = 7;

type Pos = 'inside' | 'left' | 'right';
interface Bar { from: number; to: number; row: number; label: string; pos: Pos; uncertainTo?: number; problem?: boolean }
interface Pt { at: number; row: number; label?: string; pos?: Pos; approx?: boolean; problem?: boolean; diamond?: boolean }
interface Lane { name: string; rows: number; bars?: Bar[]; points?: Pt[] }

const lanes: Lane[] = [
  {
    name: 'Symptoms',
    rows: 3,
    bars: [
      { from: 2007, uncertainTo: 2008, to: NOW, row: 0, label: 'Movement and balance symptoms, from 2007-08', pos: 'inside', problem: true },
      { from: yr(2025, 9), uncertainTo: yr(2026, 1), to: NOW, row: 1, label: 'Digestive problems, after the antibiotics', pos: 'left', problem: true },
    ],
    points: [
      { at: yr(2007), row: 1, label: 'Weakness', pos: 'right', approx: true, problem: true },
      { at: yr(2011), row: 1, label: 'Dragging left foot', pos: 'right', approx: true, problem: true },
      { at: yr(2008), row: 2, label: 'Shaking finger, left hand', pos: 'right', approx: true, problem: true },
      { at: yr(2026, 3), row: 2, label: 'Periods stop (~Mar 2026)', pos: 'left', approx: true, problem: true },
    ],
  },
  {
    name: 'Diagnosis, moves',
    rows: 3,
    points: [
      { at: yr(2011), row: 2, label: 'MRIs normal', pos: 'left', approx: true },
      { at: yr(2014, 10), row: 2 },
      { at: yr(2015, 6), row: 2, label: 'PET normal; DaTscan borderline', pos: 'right' },
      { at: yr(2022, 6), row: 2 },
      { at: yr(2025, 6), row: 2 },
      { at: yr(2026, 9), row: 2, label: 'CT normal', pos: 'left' },
      { at: yr(2014, 9), row: 0, label: 'Treated as Parkinson\'s (USA)', pos: 'right' },
      { at: yr(2015, 7), row: 1, label: 'Moves to Bulgaria (~2015)', pos: 'right', approx: true },
      { at: yr(2025, 7), row: 1, label: 'Lyme screening test positive (Romania)', pos: 'left' },
      { at: yr(2026, 5), row: 1, label: 'Confirmatory tests negative', pos: 'right' },
      { at: yr(2026, 8), row: 0, label: 'Neurologist: "tremor, unspecified"', pos: 'left' },
    ],
  },
  {
    name: 'Parkinson\'s medicines',
    rows: 3,
    bars: [
      { from: yr(2014, 9), to: yr(2015, 6), row: 0, label: 'Sinemet', pos: 'right' },
      { from: yr(2015, 8), to: yr(2016, 6), row: 1, label: 'Pramipexole', pos: 'right' },
      { from: yr(2016, 6), to: NOW, row: 2, label: 'Mucuna, doses varied', pos: 'inside' },
    ],
    points: [{ at: yr(2024), row: 0, label: 'Psilocybin', pos: 'left', approx: true }],
  },
  {
    name: 'Other treatments',
    rows: 4,
    bars: [
      { from: yr(2015, 6), to: yr(2016, 6), row: 0, label: 'Cipralex (antidepressant)', pos: 'right' },
      { from: yr(2025, 8), to: yr(2026, 4), row: 3, label: 'Antibiotics', pos: 'left' },
    ],
    points: [
      { at: yr(2022, 10), row: 1, label: 'Stem cells', pos: 'left', diamond: true },
      { at: yr(2023, 6), row: 1, diamond: true },
      { at: yr(2024, 11), row: 1, diamond: true },
      { at: yr(2025), row: 1, diamond: true, approx: true },
      { at: yr(2026, 2), row: 1, diamond: true },
      { at: yr(2026, 8), row: 1, diamond: true },
      { at: yr(2023, 3), row: 2, label: 'Faecal transplants', pos: 'left' },
      { at: yr(2023, 5), row: 2 },
      { at: yr(2024), row: 2, approx: true },
      { at: yr(2025), row: 2, approx: true },
      { at: yr(2026, 9), row: 3, label: 'SOT (Lyme)', pos: 'right' },
    ],
  },
  {
    name: 'Thyroid',
    rows: 3,
    bars: [
      { from: yr(2026, 6), to: yr(2026, 7.5), row: 1, label: 'Thyroid hormone by mistake', pos: 'left', problem: true },
      { from: yr(2026, 7.5), to: yr(2026, 10.5), row: 2, label: 'Thyrozol', pos: 'left' },
    ],
    points: [
      { at: yr(2025, 11.6), row: 0, label: 'Blood tests: normal, normal, overactive, underactive, normal, normal', pos: 'left' },
      { at: yr(2026, 3.5), row: 0 },
      { at: yr(2026, 7.5), row: 0, problem: true },
      { at: yr(2026, 9.7), row: 0, problem: true },
      { at: yr(2026, 11.6), row: 0 },
      { at: yr(2026, 12.2), row: 0 },
    ],
  },
];

const laneH = (l: Lane) => l.rows * ROW_H + PAD * 2;
const laneTops = lanes.reduce<number[]>((acc, _l, i) => [...acc, i === 0 ? 0 : acc[i - 1] + laneH(lanes[i - 1])], []);
const AXIS_Y = laneTops[lanes.length - 1] + laneH(lanes[lanes.length - 1]);
const H = AXIS_Y + 22;

const label = (text: string, pos: Pos, x0: number, x1: number, y: number, light = false) => {
  const props = pos === 'left' ? { x: x0 - 6, textAnchor: 'end' as const }
    : pos === 'right' ? { x: x1 + 6, textAnchor: 'start' as const }
    : { x: x0 + 6, textAnchor: 'start' as const };
  return <text {...props} y={y + 3.5} fontSize="10" fill={light ? '#fff' : 'var(--slide-text)'}>{text}</text>;
};

function LaneG({ lane, top }: { lane: Lane; top: number }) {
  const t = useT();
  const rowY = (r: number) => top + PAD + r * ROW_H + ROW_H / 2;
  return (
    <g>
      <line x1={0} x2={W} y1={top} y2={top} stroke="var(--slide-border)" />
      <text x={0} y={top + PAD + 11} fontSize="10.5" fontWeight="700" fill={INK}>{t(lane.name)}</text>
      {lane.bars?.map(b => {
        const c = b.problem ? PROBLEM : INK;
        const xs = x(b.from), xu = b.uncertainTo ? x(b.uncertainTo) : xs, xe = x(b.to), y = rowY(b.row);
        return (
          <g key={b.label}>
            {b.uncertainTo && <rect x={xs} y={y - 6} width={xu - xs} height={12} rx={3} fill="none" stroke={c} strokeDasharray="3 2" />}
            <rect x={xu} y={y - 6} width={Math.max(2, xe - xu)} height={12} rx={3} fill={c} opacity={0.85} />
            {label(t(b.label), b.pos, b.pos === 'inside' ? xu : xs, xe, y, b.pos === 'inside')}
          </g>
        );
      })}
      {lane.points?.map((p, i) => {
        const c = p.problem ? PROBLEM : INK, cx = x(p.at), y = rowY(p.row);
        const fill = p.approx ? 'var(--slide-bg)' : c;
        return (
          <g key={i}>
            {p.diamond
              ? <rect x={cx - 4} y={y - 4} width={8} height={8} transform={`rotate(45 ${cx} ${y})`} fill={fill} stroke={c} strokeWidth={1.5} />
              : <circle cx={cx} cy={y} r={4.5} fill={fill} stroke={c} strokeWidth={1.5} />}
            {p.label && label(t(p.label),p.pos ?? 'right', cx - 2, cx + 2, y)}
          </g>
        );
      })}
    </g>
  );
}

function Axis() {
  const t = useT();
  const ticks = [2007, 2010, 2013, 2016, 2019, 2022, 2023, 2024, 2025, 2026];
  return (
    <g>
      <line x1={LW} x2={W - 10} y1={AXIS_Y} y2={AXIS_Y} stroke="var(--slide-border-primary)" />
      {ticks.map(t => (
        <g key={t}>
          <line x1={x(t)} x2={x(t)} y1={AXIS_Y} y2={AXIS_Y + 4} stroke="var(--slide-border-primary)" />
          <text x={x(t)} y={AXIS_Y + 15} textAnchor="middle" fontSize="10" fill="var(--slide-text-muted)">{t}</text>
        </g>
      ))}
      {/* Scale break */}
      <line x1={x(BREAK)} x2={x(BREAK)} y1={0} y2={AXIS_Y} stroke="var(--slide-text-muted)" strokeDasharray="2 4" opacity={0.5} />
      <text x={x(BREAK) + 4} y={AXIS_Y - 4} fontSize="8.5" fontStyle="italic" fill="var(--slide-text-muted)">{t('scale widens')}</text>
    </g>
  );
}

const points = [
  'Symptoms began in 2007-08, on the left side. Parkinson\'s treatment began in 2014. A Lyme screening test was positive in Jul 2025; confirmatory tests in 2026 were negative.',
  'From 2022 many treatments overlap, so any change can\'t be put down to one of them.',
  'Digestive problems followed the 2025-26 antibiotics. The thyroid episode followed medication taken by mistake.',
];

export function StorySlide() {
  const t = useT();
  return (
    <SlideLayout
      title={t('The Story, 2007 to 2026')}
      subtitle={t("From Annie's dates and blood tests. Filled: month known. Hollow: year only. Dashed: date uncertain. Orange: problems.")}
    >
      <div className="flex-1 min-h-0 flex flex-col gap-3">
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full block">
          {lanes.map((l, i) => <LaneG key={l.name} lane={l} top={laneTops[i]} />)}
          <Axis />
        </svg>

        <div className="flex gap-6 shrink-0">
          <ul className="flex-1 flex flex-col gap-1">
            {points.map(p => (
              <li key={p} className="text-[11px] leading-snug pl-3 relative" style={{ color: 'var(--slide-text)' }}>
                <span className="absolute left-0" style={{ color: INK }}>•</span>{t(p)}
              </li>
            ))}
          </ul>
          <p className="w-[36%] text-[10px] leading-snug" style={{ color: 'var(--slide-text-muted)' }}>
            {t('Records date the onset between 2006 and 2009. A first MRI in 2011 was normal.')}
          </p>
        </div>
      </div>
    </SlideLayout>
  );
}
