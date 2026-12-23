import { Fragment, type CSSProperties, type ReactNode } from 'react';

/**
 * Marks and the table of marks the papers share: comparison tables in Related work (approaches against features) and
 * the data reports' summaries (claims against sources). Each table gives its rows and its column groups as data.
 */

const glyph = (inner: ReactNode) => (
  <svg viewBox="0 0 10 10" width="0.75em" height="0.75em"
    style={{ display: 'inline-block', width: '0.75em', height: '0.75em', margin: 0, verticalAlign: '-0.05em' }}
    fill="none" stroke="currentColor" strokeWidth={1.2}>{inner}</svg>
);

/** The marks, by code: h has (or shown), p partial (or in part), c countered, o not shown, x not testable, . blank. */
export const marks = {
  h: glyph(<circle cx={5} cy={5} r={4.2} fill="currentColor" />),
  p: glyph(<><circle cx={5} cy={5} r={4.2} /><path d="M5 0.8 A4.2 4.2 0 0 0 5 9.2 Z" fill="currentColor" stroke="none" /></>),
  c: glyph(<><circle cx={5} cy={5} r={4.2} /><path d="M2 5 L8 5" strokeWidth={1.6} /></>),
  o: glyph(<circle cx={5} cy={5} r={4.2} />),
  x: glyph(<path d="M1.5 1.5 L8.5 8.5 M8.5 1.5 L1.5 8.5" />),
} as const;
export type MarkCode = keyof typeof marks;
export const has = marks.h;
export const part = marks.p;

/** A highlight for a row or column: red for one still in question, grey for one set apart, blue for a comparison. */
export type Tone = 'red' | 'grey' | 'blue';
export const toneStyle: Record<Tone, CSSProperties> = {
  red: { color: '#b3261e' },
  grey: { color: '#8a8a8a' },
  blue: { color: '#3d7fc9' },
};

/** A group of columns under one heading; each column's head is set rotated. */
export type ColumnGroup = { title: ReactNode; columns: { head: ReactNode; tone?: Tone }[] };

/** A row of marks, one code per column, spaces ignored; or a heading row across the table. */
export type MarkRow = { name: ReactNode; marks: string; tone?: Tone } | { heading: ReactNode };

const groupRule = '1px solid #999';

/** A table of marks: a name column, then the column groups, each group ruled off from the last. */
export function MarkTable({ rowHead, groups, rows }: { rowHead: ReactNode; groups: readonly ColumnGroup[]; rows: readonly MarkRow[] }) {
  const columns = groups.flatMap((g, gi) => g.columns.map((c, ci) => ({ ...c, rule: gi > 0 && ci === 0 })));
  const ruled = (rule: boolean): CSSProperties => ({ borderLeft: rule ? groupRule : 'none' });
  return (
    <table className="paper-table-rotated">
      <thead>
        <tr>
          <th rowSpan={2}>{rowHead}</th>
          {groups.map((g, gi) => <th key={gi} colSpan={g.columns.length} style={ruled(gi > 0)}>{g.title}</th>)}
        </tr>
        <tr>
          {columns.map((c, i) => (
            <th key={i} style={{ ...ruled(c.rule), ...(c.tone && toneStyle[c.tone]) }}><span>{c.head}</span></th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((r, ri) => 'heading' in r ? (
          <tr key={ri}><td colSpan={columns.length + 1} style={{ fontWeight: 600 }}>{r.heading}</td></tr>
        ) : (
          <tr key={ri} style={r.tone && toneStyle[r.tone]}>
            <td>{r.name}</td>
            {r.marks.replace(/ /g, '').split('').map((m, i) => (
              <td key={i} style={{ ...ruled(!!columns[i]?.rule), ...(columns[i]?.tone && toneStyle[columns[i].tone!]) }}>
                {marks[m as MarkCode] ?? null}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** A key to the marks a table uses, by code, with each one's label. */
export function MarkLegend({ items }: { items: readonly [MarkCode, string][] }) {
  return (
    <p style={{ fontSize: '9pt' }}>
      {items.map(([m, text], i) => <Fragment key={m}>{i > 0 && ', '}{marks[m]} {text}</Fragment>)}
    </p>
  );
}
