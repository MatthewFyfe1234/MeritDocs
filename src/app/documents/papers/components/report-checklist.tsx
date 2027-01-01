import type { CSSProperties, ReactNode } from 'react';
import { MarkLegend, marks, toneStyle, type MarkCode, type Tone } from './marks';

/**
 * The checklist data reports share, after the SPD data reports' (spd/supporting/data-report/checklist.tsx). A paper
 * gives its claims, by stage and group; each source gives every claim a status and a note. Both tables have the same
 * three columns: a source report's Checklist (test, status, note) and the central report's Summary (claim, status,
 * description), each claim marked by the best any source shows, with the sources that show it, and those that
 * counter it, beneath.
 */

/** One claim, under its stage, and indented under its group where it has one; a sub claim is indented further, under
    the row before it. A draft claim is faded until reviewed. */
export type Claim = {
  id: string; stage: string; group?: string; sub?: true; name: string; claim: string; tone?: Tone; draft?: true;
};
const draftRow: CSSProperties = { opacity: 0.45 };

/** Shown: tested and borne out. In part: at some steps or for some agents. Countered: tested, and the opposite found,
    by the same rule a finding needs to count. Not shown: tested, with no clear result either way. Not testable: the
    source cannot test it. */
export type Status = 'shown' | 'partial' | 'countered' | 'not shown' | 'not testable';
const code: Record<Status, MarkCode> = { shown: 'h', partial: 'p', countered: 'c', 'not shown': 'o', 'not testable': 'x' };
const order: Status[] = ['shown', 'partial', 'countered', 'not shown', 'not testable'];

/** A source's result for one claim: its status and a one-line note (the result, or why not). A negative result is
    'countered' or 'not shown', never 'not testable'. */
export type Entry = {
  status: Status; note: ReactNode;
  /** The figures a source report shows beside the note: the measured result, what it is compared with (a baseline,
      chance or an interval), and what it rests on. */
  result?: ReactNode; against?: ReactNode; n?: ReactNode;
};
export type SourceChecklist = Partial<Record<string, Entry>>;

/** A source as the central report lists it; one whose report is not yet written is shown in red, preliminary. */
export type ChecklistSource = { name: string; checklist: SourceChecklist; preliminary?: true };

const stageRule: CSSProperties = { borderTop: '1.5px solid #444', paddingTop: '2mm' };
const groupRule: CSSProperties = { borderTop: '0.5px solid #bbb' };
const statusCol: CSSProperties = {
  textAlign: 'center', verticalAlign: 'top', borderLeft: '0.5px solid #bbb', borderRight: '0.5px solid #bbb',
};
const absent: CSSProperties = { color: '#aaa' };
const breakable: CSSProperties = { breakInside: 'auto' };
const nameWidth = '41mm';
const columns = (
  <colgroup>
    <col style={{ width: 'calc(24% - 10px)' }} />
    <col style={{ width: '6%' }} />
    <col />
  </colgroup>
);

/** The claims under each stage, each with its code (the stage's letter and its place, as R1) and the group it
    opens, if any. */
function byStage(claims: readonly Claim[], only?: string) {
  const stages = [...new Set(claims.map(c => c.stage))].filter(s => !only || s === only);
  return stages.map(stage => ({
    stage,
    rows: claims.filter(c => c.stage === stage).map((c, i, rows) => ({
      ...c,
      code: `${stage.charAt(0)}${i + 1}`,
      opensGroup: c.group && c.group !== rows[i - 1]?.group ? c.group : undefined,
    })),
  }));
}
type Row = ReturnType<typeof byStage>[number]['rows'][number];

const nameCell = (r: Row) => (
  <td style={r.sub ? { paddingLeft: '10mm' } : r.group ? { paddingLeft: '5mm' } : undefined}>
    <span style={{ color: '#888', fontSize: '8pt', marginRight: '1.5mm' }}>{r.code}</span>{r.name}
  </td>
);
const stageRow = (stage: string, only?: string) => !only && (
  <tr key={stage}>
    <td style={stageRule}><strong>{stage}</strong></td>
    <td style={{ ...stageRule, ...statusCol }} />
    <td style={stageRule} />
  </tr>
);
const groupRow = (group: string) => (
  <tr key={`group-${group}`}>
    <td style={groupRule}><em>{group}</em></td>
    <td style={{ ...groupRule, ...statusCol }} />
    <td style={groupRule} />
  </tr>
);

export function Legend({ preliminary }: { preliminary?: boolean }) {
  return (
    <>
      <MarkLegend items={[['h', 'shown'], ['p', 'in part'], ['c', 'countered'], ['o', 'not shown'], ['x', 'not testable']]} />
      {preliminary && <p style={{ fontSize: '9pt', ...toneStyle.red }}>Red: from a source whose report is to follow, preliminary.</p>}
    </>
  );
}

/** The figure columns within the note's cell, so stage and group rows keep their three cells. */
const figuresGrid: CSSProperties = { display: 'grid', gridTemplateColumns: '17mm 27mm 20mm 1fr', columnGap: '2mm' };
const figureHead: CSSProperties = { fontSize: '8pt', color: '#666' };

/** One source's checklist: a row per claim, with its status, its figures where the source gives any, and its note.
    Given a stage, only that stage's rows. */
export function Checklist({ claims, entries, stage: only }: { claims: readonly Claim[]; entries: SourceChecklist; stage?: string }) {
  const figured = Object.values(entries).some(e => e && (e.result ?? e.against ?? e.n) !== undefined);
  const noteCell = (e: Entry | undefined, claim: string) => {
    const text = e?.note ?? <span className="paper-todo">{claim}</span>;
    return figured ? (
      <div style={figuresGrid}>
        <span>{e?.result}</span><span>{e?.against}</span><span>{e?.n}</span><span>{text}</span>
      </div>
    ) : text;
  };
  return (
    <table style={breakable}>
      {columns}
      <thead>
        <tr>
          <th style={{ width: nameWidth }}>Test</th>
          <th style={statusCol}>Status</th>
          <th style={{ textAlign: 'left' }}>
            {figured ? (
              <div style={{ ...figuresGrid, alignItems: 'end' }}>
                <span style={figureHead}>Result</span><span style={figureHead}>Against</span>
                <span style={figureHead}>n</span><span>Note</span>
              </div>
            ) : 'Note'}
          </th>
        </tr>
      </thead>
      <tbody>
        {byStage(claims, only).map(({ stage, rows }) => [
          stageRow(stage, only),
          ...rows.flatMap(r => {
            const e = entries[r.id];
            return [
              r.opensGroup && groupRow(r.opensGroup),
              <tr key={r.id} style={{ ...(r.tone && toneStyle[r.tone]), ...(e?.status === 'not testable' && absent), ...(r.draft && draftRow) }}>
                {nameCell(r)}
                <td style={statusCol}>{e ? marks[code[e.status]] : ''}</td>
                <td style={{ textAlign: 'left' }}>{noteCell(e, r.claim)}</td>
              </tr>,
            ];
          }),
        ])}
      </tbody>
    </table>
  );
}

/** The claims across the sources: each claim marked by the best any source shows, with the sources that show it in
    full and in part beneath, the preliminary ones in red. Given a stage, only that stage's rows. */
export function Summary({ claims, sources, stage: only }: {
  claims: readonly Claim[]; sources: readonly ChecklistSource[]; stage?: string;
}) {
  const best = (among: readonly ChecklistSource[], id: string) =>
    order.find(s => among.some(d => d.checklist[id]?.status === s));
  const named = (among: readonly ChecklistSource[], id: string, s: Status) =>
    among.filter(d => d.checklist[id]?.status === s).map(d => d.name);
  const verified = sources.filter(d => !d.preliminary);
  const preliminary = sources.filter(d => d.preliminary);
  const line = (label: string, val: string[], pre: string[]) => (val.length || pre.length) ? (
    <div style={{ fontSize: '7.5pt', color: '#888', marginTop: '0.5mm' }}>
      {label} {val.join(', ')}{val.length && pre.length ? ' and ' : ''}
      {pre.length ? <span style={toneStyle.red}>{pre.join(', ')}</span> : null}.
    </div>
  ) : null;
  return (
    <table style={breakable}>
      {columns}
      <thead>
        <tr>
          <th style={{ width: nameWidth }}>Claim</th>
          <th style={statusCol}>Status</th>
          <th style={{ textAlign: 'left' }}>Description</th>
        </tr>
      </thead>
      <tbody>
        {byStage(claims, only).map(({ stage, rows }) => [
          stageRow(stage, only),
          ...rows.flatMap(r => {
            const a = best(verified, r.id), p = best(preliminary, r.id);
            const shown = a === 'shown' || a === 'partial';
            return [
              r.opensGroup && groupRow(r.opensGroup),
              <tr key={r.id} style={{ ...(r.tone && toneStyle[r.tone]), ...(r.draft && draftRow) }}>
                {nameCell(r)}
                <td style={statusCol}>
                  {shown || !p || p === 'not testable' || p === 'not shown' || (a === 'countered' && p === 'countered')
                    ? (a ? marks[code[a]] : '')
                    : <span style={toneStyle.red}>{marks[code[p]]}</span>}
                </td>
                <td style={{ textAlign: 'left' }}>
                  {r.claim}
                  {line('Shown in', named(verified, r.id, 'shown'), named(preliminary, r.id, 'shown'))}
                  {line('In part in', named(verified, r.id, 'partial'), named(preliminary, r.id, 'partial'))}
                  {line('Countered in', named(verified, r.id, 'countered'), named(preliminary, r.id, 'countered'))}
                </td>
              </tr>,
            ];
          }),
        ])}
      </tbody>
    </table>
  );
}
