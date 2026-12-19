import type { ReactNode } from 'react';

/** Figure 1 (the attributed step): one node of the specification, carrying its descriptors, maps to the one step it
 *  necessitates, and the step holds the record each delivery leaves: the agent, tools and materials involved and the
 *  metrics recorded, including any measures of its output. The output itself lies outside the record and passes to
 *  the steps that follow. Each node shows only its name, with its details in an inner box, and the record sits inside
 *  the step rather than beside it, since it is what the step leaves, not a further stage. The boxes grow with the
 *  longest list. Palette and labelling follow the companion SPD figures: browns for specification and process, grey
 *  italic headers. */
export function AttributedStepFigure({
  node = 'A',
  step = 'p1',
  descriptors = ['quantity', 'grade of material'],
  resources = [],
  context = [],
  metrics = ['time taken', 'material used', 'quality rating'],
  output = '',
}: {
  node?: string; step?: string; descriptors?: string[]; resources?: string[]; context?: string[]; metrics?: string[]; output?: string;
} = {}) {
  // The record's left column is its context, as in SPD: the agent, tools and materials involved and any further
  // attributes such as the timestamp. The right column holds the metrics. Each column is headed, and the boxes grow
  // with the longest list and entry.
  const left = [...resources, ...context];
  const rows = Math.max(left.length, metrics.length);
  const ih = Math.max(28 + Math.max(3, descriptors.length) * 12, 91 + (rows - 1) * 12 - 54 + 10);
  const oh = ih + 36, mid = 28 + oh / 2;
  const longest = (xs: string[]) => Math.max(0, ...xs.map((x) => x.length));
  const resW = left.length ? longest([...left, 'context']) * 4.6 + 18 : 0;
  const innerW = Math.max(150, 16 + resW + longest(metrics) * 5 + 12);
  const sx = 210, stepW = innerW + 20, ox = sx + stepW;
  const width = ox + 40 + longest([output, 'output']) * 4.6 - 20;
  return (
    <svg viewBox={`20 4 ${width} ${oh + 32}`} style={{ width: `${Math.min(96, (width / 490) * 84)}%`, height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        <marker id="out-arrow" viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
          <path d="M0,0 L6,3 L0,6 Z" fill="#999" />
        </marker>
      </defs>
      <text x={95} y={18} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Specification</text>
      <text x={sx + stepW / 2} y={18} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>

      {/* Specification node A, its descriptors in an inner box */}
      <rect x={40} y={28} width={110} height={oh} rx={3} fill="#efe9e0" stroke="#8a6d4a" strokeWidth={1} />
      <text x={95} y={44} fontSize={9} fill="#4a3c28" textAnchor="middle">{node}</text>
      <rect x={50} y={54} width={90} height={ih} rx={2} fill="#faf9f7" stroke="#d9d5ce" strokeWidth={1} />
      <text x={58} y={65} fontSize={7.5} fill="#999" fontStyle="italic">descriptors</text>
      {descriptors.map((d, i) => (
        <text key={d} x={58} y={79 + i * 12} fontSize={8.5} fill="#8a6d4a">{d}</text>
      ))}

      <path d={`M150,${mid} H210`} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />

      {/* Process step p1, its record in an inner box */}
      <rect x={sx} y={28} width={stepW} height={oh} rx={3} fill="#efe9e0" stroke="#8a6d4a" strokeWidth={1} />
      <text x={sx + stepW / 2} y={44} fontSize={9} fill="#4a3c28" textAnchor="middle">{step}</text>
      <rect x={sx + 10} y={54} width={innerW} height={ih} rx={2} fill="#faf9f7" stroke="#d9d5ce" strokeWidth={1} />
      <text x={sx + 18} y={65} fontSize={7.5} fill="#999" fontStyle="italic">record</text>
      {left.length > 0 && <text x={sx + 18} y={78} fontSize={7} fill="#aaa" fontStyle="italic">context</text>}
      {left.map((r, i) => (
        <text key={r} x={sx + 18} y={91 + i * 12} fontSize={8.5} fill="#666">{r}</text>
      ))}
      <text x={sx + 18 + resW} y={78} fontSize={7} fill="#aaa" fontStyle="italic">metrics</text>
      {metrics.map((m, i) => (
        <text key={m} x={sx + 18 + resW} y={91 + i * 12} fontSize={8.5} fontWeight={600} fill="#444">{m}</text>
      ))}

      {/* The output, outside the record, passed to the steps that follow */}
      <path d={`M${ox},${mid} H${ox + 30}`} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" markerEnd="url(#out-arrow)" />
      <text x={ox + 36} y={output ? mid - 6 : mid + 3} fontSize={7.5} fill="#999" fontStyle="italic">output</text>
      {output && <text x={ox + 36} y={mid + 7} fontSize={8.5} fill="#4a3c28">{output}</text>}
    </svg>
  );
}

/** Mix a hex colour toward white by t (0 = colour, 1 = white), or toward black where t is negative. */
function shade(hex: string, t: number): string {
  const n = parseInt(hex.slice(1), 16);
  const ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) =>
    Math.round(t >= 0 ? c + (255 - c) * t : c * (1 + t)),
  );
  return `#${ch.map((c) => c.toString(16).padStart(2, '0')).join('')}`;
}

/** A solid isometric column divided into bands, drawn as one box: opaque front and side faces split into bands, and
 *  a single top face, so the stack reads as one object rather than separate open boxes. */
function SolidStack({ x, baseline, width, depth, bands, labels }: {
  x: number; baseline: number; width: number; depth: number;
  bands: { h: number; color: string }[]; labels?: string[];
}) {
  const dx = depth * 0.87, dy = depth * 0.5;
  let y = baseline;
  const parts = bands.map((b, i) => {
    const y0 = y, y1 = y - b.h;
    y = y1;
    return { ...b, y0, y1, i };
  });
  const top = y;
  return (
    <g>
      {parts.map((p) => (
        <polygon key={`s${p.i}`} points={`${x + width},${p.y1} ${x + width + dx},${p.y1 - dy} ${x + width + dx},${p.y0 - dy} ${x + width},${p.y0}`}
          fill={shade(p.color, -0.18)} stroke="#fff" strokeWidth={0.6} />
      ))}
      {parts.map((p) => (
        <rect key={`f${p.i}`} x={x} y={p.y1} width={width} height={p.y0 - p.y1} fill={p.color} stroke="#fff" strokeWidth={0.6} />
      ))}
      <polygon points={`${x},${top} ${x + width},${top} ${x + width + dx},${top - dy} ${x + dx},${top - dy}`}
        fill={shade(parts[parts.length - 1].color, 0.25)} stroke="#333" strokeWidth={1} />
      <polygon points={`${x},${top} ${x + width},${top} ${x + width},${baseline} ${x},${baseline}`} fill="none" stroke="#333" strokeWidth={1.2} />
      <polygon points={`${x + width},${top} ${x + width + dx},${top - dy} ${x + width + dx},${baseline - dy} ${x + width},${baseline}`} fill="none" stroke="#333" strokeWidth={1} />
      {labels && parts.map((p) => (p.y0 - p.y1 >= 11 && labels[p.i] ? (
        <text key={`l${p.i}`} x={x + width / 2} y={(p.y0 + p.y1) / 2 + 3} fontSize={7.5} fontWeight={600} fill="#fff" textAnchor="middle">{labels[p.i]}</text>
      ) : null))}
    </g>
  );
}

type Group = { label: string; share: number; dev: number };
// The workers' colours of Figure 3, kept clear of the specification's browns
const GROUP_COLOURS = ['#157f8f', '#c2722e', '#6b4c9a', '#5a7d3a', '#4a6a9a', '#a04a5a'];

/** A specification node stacked by delivery, each slab's height its size and its shade a second descriptor, beside
 *  one column per metric of its step, layered by a component of the trace. The same records are read in one row per
 *  component (by worker, by kettle), so the readings sit together against one stack. A group keeps its colour across
 *  columns; each layer's height is its share of that metric and its label is its deviation from what the descriptors
 *  would predict. Where the deliveries are too many to label, a run of them is drawn enlarged beside the stack. */
function NodeAndMetricsFigure({ node, step, descriptor, deliveries, explode, readings }: {
  node: string; step: string; descriptor: string;
  deliveries: { size: number; dark: boolean; label: string }[];
  explode?: [number, number];
  readings: { by: string; metrics: { name: string; groups: Group[] }[] }[];
}) {
  const rowH = 205, specOy = ((readings.length - 1) * rowH) / 2;
  const metrics = readings[0].metrics;
  const base = 200, H = 130;
  const spec = { x: explode ? 150 : 64, w: 44, depth: 24 };
  const col = { w: 50, depth: 30, x0: spec.x + 100, gap: 32 };
  const sizeTotal = deliveries.reduce((t, d) => t + d.size, 0);
  const specBands = deliveries.map((d) => ({ h: (d.size / sizeTotal) * H, color: d.dark ? '#6b5236' : '#c2a985' }));
  const bottoms: number[] = [];
  specBands.reduce((y, b) => (bottoms.push(y), y - b.h), base);
  const pct = (d: number) => {
    const n = Math.round(Math.abs(d) * 100);
    return n === 0 ? '0%' : `${d < 0 ? '−' : '+'}${n}%`;
  };
  const right = col.x0 + metrics.length * (col.w + col.depth * 0.87 + col.gap);

  // The enlarged run: its slabs rescaled to a fixed height and placed level with the run in the main stack.
  const mag = explode && (() => {
    const [a, b] = explode;
    const y0 = bottoms[a], y1 = bottoms[b - 1] - specBands[b - 1].h;
    const magH = 90, scale = magH / (y0 - y1);
    const baseline = Math.max(Math.min(base, (y0 + y1) / 2 + magH / 2), 70 + magH);
    return { a, b, y0, y1, x: 60, w: 40, depth: 20, baseline, top: baseline - magH, bands: specBands.slice(a, b).map((s) => ({ h: s.h * scale, color: s.color })) };
  })();
  const labelled = mag
    ? mag.bands.map((s, i) => ({ label: deliveries[mag.a + i].label, h: s.h, x: mag.x }))
    : specBands.map((s, i) => ({ label: deliveries[i].label, h: s.h, x: spec.x }));
  const labelBase = mag ? mag.baseline : base;

  return (
    <svg viewBox={`0 14 ${right + 10} ${214 + (readings.length - 1) * rowH}`} style={{ width: '88%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <text x={(col.x0 + right) / 2} y={28} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">{step}</text>

      <g transform={`translate(0 ${specOy})`}>
      <text x={spec.x + spec.w / 2} y={43} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Specification</text>
      <SolidStack x={spec.x} baseline={base} width={spec.w} depth={spec.depth} bands={specBands} />
      {mag && (
        <g>
          <rect x={spec.x} y={mag.y1} width={spec.w} height={mag.y0 - mag.y1} fill="none" stroke="#333" strokeWidth={1} strokeDasharray="3 2" />
          <line x1={spec.x} y1={mag.y1} x2={mag.x + mag.w + 2} y2={mag.top} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" />
          <line x1={spec.x} y1={mag.y0} x2={mag.x + mag.w + 2} y2={mag.baseline} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" />
          <SolidStack x={mag.x} baseline={mag.baseline} width={mag.w} depth={mag.depth} bands={mag.bands} />
        </g>
      )}
      {(() => {
        let y = labelBase;
        return labelled.map((d, i) => {
          const mid = y - d.h / 2;
          y -= d.h;
          return <text key={`d${i}`} x={d.x - 4} y={mid + 2.5} fontSize={6.5} fill="#4a3c28" textAnchor="end">{d.label}</text>;
        });
      })()}
      <text x={spec.x + spec.w / 2} y={base + 13} fontSize={8.5} fill="#4a3c28" textAnchor="middle">{node}</text>
      <text x={spec.x + spec.w / 2} y={base + 24} fontSize={7.5} fill="#8a6d4a" textAnchor="middle">{descriptor}</text>
      </g>

      {readings.map((rd, ri) => (
        <g key={rd.by} transform={`translate(0 ${ri * rowH})`}>
          <text x={col.x0} y={43} fontSize={8} fill="#999" fontStyle="italic">{rd.by}</text>
          {rd.metrics[0].groups.map((g, i) => (
            <g key={`k${i}`}>
              <rect x={col.x0 + 58 + i * 62} y={36} width={8} height={8} fill={GROUP_COLOURS[i]} />
              <text x={col.x0 + 58 + i * 62 + 11} y={43} fontSize={7.5} fill="#444">{g.label}</text>
            </g>
          ))}
          {rd.metrics.map((m, mi) => {
            const x = col.x0 + mi * (col.w + col.depth * 0.87 + col.gap);
            return (
              <g key={m.name}>
                <SolidStack x={x} baseline={base} width={col.w} depth={col.depth}
                  bands={m.groups.map((g, gi) => ({ h: g.share * H, color: GROUP_COLOURS[gi] }))}
                  labels={m.groups.map((g) => pct(g.dev))} />
                <text x={x + col.w / 2} y={base + 13} fontSize={8.5} fill="#444" textAnchor="middle">{m.name}</text>
              </g>
            );
          })}
        </g>
      ))}
    </svg>
  );
}

/** Build each group's share of a metric and its deviation from the descriptor-only forecast. */
function groupMetric<T>(rows: T[], key: (r: T) => number, n: number, labels: string[], value: (r: T) => number, forecast: (r: T) => number): Group[] {
  const total = rows.reduce((t, r) => t + value(r), 0);
  return Array.from({ length: n }, (_, g) => {
    const rs = rows.filter((r) => key(r) === g);
    const actual = rs.reduce((t, r) => t + value(r), 0);
    const expected = rs.reduce((t, r) => t + forecast(r), 0);
    return { label: labels[g], share: actual / total, dev: actual / expected - 1 };
  });
}
const mean = (xs: number[]) => xs.reduce((t, x) => t + x, 0) / xs.length;

/** Simulated deliveries of step p1 for Figure 3: three quantities and grades of node A, each delivered once by each
 *  of three workers, so nine deliveries. Time and material scale with quantity, at a rate set by the grade, and each
 *  worker has a habitual speed and wastage. Quantity rather than a spatial descriptor, so the stacked slabs do not
 *  read as the product itself. */
const STEP = (() => {
  const speed = [1.0, 0.85, 1.2], waste = [1.05, 1.2, 1.0];
  const hoursPerUnit = [0.2, 0.3], kgPerUnit = [12, 15];
  const jobs = [{ qty: 30, grade: 0 }, { qty: 20, grade: 1 }, { qty: 45, grade: 1 }];
  // Jobs in an order where neighbours differ; each job's nth occurrence goes to worker (job + n) mod 3.
  const order = [0, 2, 1, 0, 1, 2, 1, 0, 2];
  const seen = [0, 0, 0];
  const deliveries = order.map((j) => {
    const w = (j + seen[j]++) % 3, { qty, grade } = jobs[j];
    return { qty, grade, w, time: qty * hoursPerUnit[grade] * speed[w], material: qty * kgPerUnit[grade] * waste[w] };
  });
  const ms = mean(speed), mw = mean(waste);
  type D = typeof deliveries[number];
  const workers = ['worker 1', 'worker 2', 'worker 3'];
  const byWorker = [
    { name: 'time', groups: groupMetric(deliveries, (d: D) => d.w, 3, workers, (d) => d.time, (d) => d.qty * hoursPerUnit[d.grade] * ms) },
    { name: 'material', groups: groupMetric(deliveries, (d: D) => d.w, 3, workers, (d) => d.material, (d) => d.qty * kgPerUnit[d.grade] * mw) },
  ];
  return { byWorker, deliveries: deliveries.map((d) => ({ size: d.qty, dark: d.grade === 1, label: `${d.qty} units, grade ${d.grade + 1}` })) };
})();

export function StepScalingFigure() {
  return <NodeAndMetricsFigure node="A" step="p1" descriptor="quantity, grade" deliveries={STEP.deliveries} readings={[{ by: 'by worker', metrics: STEP.byWorker }]} />;
}

/** Figure 3 (attribution): deliveries of step p1 as points of the node's quantity against the time taken, coloured
 *  by worker, after the companion SPD forecast figure. The solid line is the fit to all deliveries, the forecast;
 *  each worker's dashed line is the fit offset by their mean residual, their effect. Effects are additive here, as
 *  in the decomposition, and the values simulated with a fixed pseudo-random scatter. */
const ATTRIB = (() => {
  const effect = [0.2, -1.4, 1.6];
  const pts = [0, 1, 2].flatMap((w) =>
    Array.from({ length: 8 }, (_, k) => {
      const i = w * 8 + k;
      const q = 6 + ((i * 37 + w * 11) % 46);
      const noise = (((i * 7919) % 97) / 97 - 0.5) * 1.4;
      return { w, q, t: 1 + 0.2 * q + effect[w] + noise };
    }),
  );
  const mq = mean(pts.map((p) => p.q)), mt = mean(pts.map((p) => p.t));
  const slope = pts.reduce((s, p) => s + (p.q - mq) * (p.t - mt), 0) / pts.reduce((s, p) => s + (p.q - mq) ** 2, 0);
  const intercept = mt - slope * mq;
  const fit = (q: number) => intercept + slope * q;
  const alpha = [0, 1, 2].map((w) => mean(pts.filter((p) => p.w === w).map((p) => p.t - fit(p.q))));
  return { pts, fit, alpha };
})();

/** Deliveries of step p1 of both grades of material, for Figure 3's right panel: time scales with quantity at a
 *  rate set by the grade, and each grade has its own fit. A categorical descriptor selects the relationship rather
 *  than moving along an axis. */
const GRADES = (() => {
  const effect = [0.2, -1.4, 1.6];
  // Grade 1 is the left panel's deliveries, so both panels show the same grade 1 fit; grade 2 is added.
  const grade2 = [0, 1, 2].flatMap((w) => Array.from({ length: 8 }, (_, k) => {
    const i = w * 8 + k;
    const q = 6 + ((i * 29 + w * 7) % 46);
    const noise = (((i * 6151) % 89) / 89 - 0.5) * 1.4;
    return { w, q, t: 1 + 0.3 * q + effect[w] + noise };
  }));
  const fits = [ATTRIB.pts, grade2].map((pts) => {
    const mq = mean(pts.map((p) => p.q)), mt = mean(pts.map((p) => p.t));
    const b = pts.reduce((s, p) => s + (p.q - mq) * (p.t - mt), 0) / pts.reduce((s, p) => s + (p.q - mq) ** 2, 0);
    const a = mt - b * mq;
    const fit = (q: number) => a + b * q;
    return { pts, fit };
  });
  return fits;
})();

/** Shared frame of Figure 3's two panels: the same axes, so the panels read as a pair. */
const F3 = { px: (q: number) => 46 + q * 4.1, py: (t: number) => 178 - t * 8, q0: 3, q1: 55 };

function Figure3Frame({ title, children }: { title: string; children: ReactNode }) {
  const { px, q1 } = F3;
  return (
    <svg viewBox="0 8 360 197" style={{ width: '100%', height: 'auto', display: 'block' }}>
      <text x={46} y={20} fontSize={9.5} fill="#999" fontStyle="italic">{title}</text>
      <line x1={46} y1={22} x2={46} y2={178} stroke="#444" strokeWidth={1} />
      <line x1={46} y1={178} x2={px(q1) + 4} y2={178} stroke="#444" strokeWidth={1} />
      <text x={22} y={104} fontSize={11} fontWeight={600} fill="#444" textAnchor="middle" transform="rotate(-90 22 104)">time taken</text>
      <text x={(46 + px(q1)) / 2} y={198} fontSize={11} fontWeight={600} fill="#8a6d4a" textAnchor="middle">quantity of A</text>
      {children}
    </svg>
  );
}

export function AttributionScatterFigure() {
  const colours = ['#157f8f', '#c2722e', '#6b4c9a'];
  const { px, py, q0, q1 } = F3;
  const { pts, fit, alpha } = ATTRIB;
  const fmt = (a: number) => `${a >= 0 ? '+' : '−'}${Math.abs(a).toFixed(1)} h`;
  return (
    <div>
    <svg viewBox="0 0 720 22" style={{ width: '100%', height: 'auto', display: 'block' }}>
      {colours.map((c, w) => (
        <g key={w}>
          <circle cx={20 + w * 78} cy={11} r={3.2} fill={c} />
          <text x={28 + w * 78} y={14.5} fontSize={10} fill="#444">worker {w + 1}</text>
        </g>
      ))}
      <circle cx={268} cy={11} r={3.2} fill="#777" />
      <text x={276} y={14.5} fontSize={10} fill="#444">grade 1</text>
      <rect x={333} y={8} width={6} height={6} fill="#777" />
      <text x={344} y={14.5} fontSize={10} fill="#444">grade 2</text>
      <line x1={410} y1={11} x2={432} y2={11} stroke="#444" strokeWidth={1.3} />
      <text x={438} y={14.5} fontSize={10} fill="#444">forecast</text>
      <line x1={500} y1={11} x2={522} y2={11} stroke="#888" strokeWidth={1} strokeDasharray="4 3" />
      <text x={528} y={14.5} fontSize={10} fill="#444">forecast offset by the worker&rsquo;s effect</text>
    </svg>
    <div style={{ display: 'flex', gap: '2%', justifyContent: 'center' }}>
      <div style={{ width: '49%' }}>
        <Figure3Frame title="grade 1, by worker">
          <line x1={px(q0)} y1={py(fit(q0))} x2={px(q1)} y2={py(fit(q1))} stroke="#444" strokeWidth={1.3} />
          {alpha.map((a, w) => (
            <line key={w} x1={px(q0)} y1={py(fit(q0) + a)} x2={px(q1)} y2={py(fit(q1) + a)} stroke={colours[w]} strokeWidth={1} strokeDasharray="4 3" />
          ))}
          {pts.map((p, i) => (
            <circle key={i} cx={px(p.q)} cy={py(p.t)} r={2.6} fill={colours[p.w]} />
          ))}
          {alpha.map((a, w) => (
            <text key={w} x={px(q1) + 6} y={py(fit(q1) + a) + 3} fontSize={9} fill={colours[w]}>
              worker {w + 1}, {fmt(a)}
            </text>
          ))}
        </Figure3Frame>
      </div>
      <div style={{ width: '49%' }}>
        <Figure3Frame title="both grades">
          {GRADES.map((g, k) => (
            <line key={k} x1={px(q0)} y1={py(g.fit(q0))} x2={px(q1)} y2={py(g.fit(q1))} stroke="#444" strokeWidth={1.1} />
          ))}
          {GRADES.map((g, k) => g.pts.map((p, i) => (
            k
              ? <rect key={`${k}-${i}`} x={px(p.q) - 2.4} y={py(p.t) - 2.4} width={4.8} height={4.8} fill={colours[p.w]} />
              : <circle key={`${k}-${i}`} cx={px(p.q)} cy={py(p.t)} r={2.6} fill={colours[p.w]} />
          )))}
          {GRADES.map((g, k) => (
            <text key={k} x={px(q1) + 6} y={py(g.fit(q1)) + 3} fontSize={9} fill="#444">grade {k + 1}</text>
          ))}
        </Figure3Frame>
      </div>
    </div>
    </div>
  );
}

/** Simulated tea rounds for the example in Section 4: two workers and two kettles, each worker using each kettle
 *  twice, so eight rounds. Each size and target temperature is made once by each worker on the same kettle,
 *  so the workers are compared on like rounds, and the rounds are ordered so that neighbours differ. Time and energy follow the temperature rise from the tap to the
 *  target. */
const TEA = (() => {
  const overfill = [1.05, 1.6];
  const minPerLitreK = [0.0275, 0.041]; // 3 kW and 2 kW kettles, allowing for losses
  const kwhPerLitreK = [0.00132, 0.00142];
  const inlet = 12; // tap water, °C
  const overhead = 0.3; // minutes
  const cups = [3, 4, 2, 5, 4, 3, 5, 2];
  const target = [100, 80, 80, 100, 80, 100, 100, 80];
  const worker = [0, 1, 0, 1, 0, 1, 0, 1];
  const kettle = [0, 0, 1, 1, 0, 0, 1, 1];
  const rounds = cups.map((c, r) => {
    const w = worker[r], k = kettle[r], need = 0.25 * c, rise = target[r] - inlet;
    const drawn = need * overfill[w];
    return { w, k, cups: c, target: target[r], need, rise, drawn, time: overhead + drawn * rise * minPerLitreK[k], energy: drawn * rise * kwhPerLitreK[k] };
  });
  const mo = mean(overfill), mt = mean(minPerLitreK), me = mean(kwhPerLitreK), mi = inlet;
  type R = typeof rounds[number];
  const metrics = (key: (r: R) => number, labels: string[]) => [
    { name: 'time', groups: groupMetric(rounds, key, 2, labels, (r) => r.time, (r) => overhead + r.need * mo * (r.target - mi) * mt) },
    { name: 'energy', groups: groupMetric(rounds, key, 2, labels, (r) => r.energy, (r) => r.need * mo * (r.target - mi) * me) },
    { name: 'water drawn', groups: groupMetric(rounds, key, 2, labels, (r) => r.drawn, (r) => r.need * mo) },
  ];
  const deliveries = rounds.map((r) => ({ size: r.cups, dark: r.target === 100, label: `${r.cups} cups, ${r.target}°C` }));
  return { byWorker: metrics((r) => r.w, ['worker 1', 'worker 2']), byKettle: metrics((r) => r.k, ['3 kW kettle', '2 kW kettle']), deliveries };
})();

/** Simulated harvests for the second example in Section 4: a contractor's three operators and two combine models
 *  over 36 fields of 10 to 60 hectares of wheat or barley, each combination of operator, combine, crop and moisture
 *  band occurring once. Each operator drives at a habitual pace, which shortens time but raises grain loss; each
 *  combine has its own work rate and fuel use; a damp standing crop
 *  slows the combine and raises fuel use and grain loss. Forecasts condition on area and crop and average over the
 *  rest. Values are illustrative, within the ranges field studies report. */
const HARVEST = (() => {
  const pace = [1.0, 1.2, 0.9];
  const lossRate = [1.1, 2.0, 1.0]; // per cent of yield
  const workRate = [4.6, 3.1]; // hectares per hour
  const fuelPerHour = [90, 65]; // litres per hour
  const cropRate = [1.0, 1.1], yieldT = [8, 6.5], crops = ['wheat', 'barley'];
  const moistRate = [1.0, 0.9, 0.75], moistFuel = [1.0, 1.05, 1.12], moistLoss = [1.0, 1.15, 1.5];
  // Fields are taken in the order i × 5 mod 36, so that neighbours in the stack differ.
  const fields = Array.from({ length: 36 }, (_, i) => {
    const r = (i * 5) % 36, o = r % 3, c = r % 2, block = Math.floor(r / 6), crop = block % 2, moist = block % 3;
    const area = 10 + 10 * ((r * 5 + (r >> 2)) % 6);
    const time = area / (cropRate[crop] * workRate[c] * pace[o] * moistRate[moist]);
    return { o, c, crop, moist, area, time, fuel: time * fuelPerHour[c] * moistFuel[moist], lost: (area * yieldT[crop] * lossRate[o] * moistLoss[moist]) / 100 };
  });
  const inv = (xs: number[]) => mean(xs.map((x) => 1 / x));
  const mt = inv(workRate) * inv(pace) * inv(moistRate);
  const mf = mean(fuelPerHour.map((f, i) => f / workRate[i])) * inv(pace) * mean(moistFuel.map((f, i) => f / moistRate[i]));
  const ml = mean(lossRate) * mean(moistLoss);
  type F = typeof fields[number];
  const metrics = (key: (r: F) => number, labels: string[]) => [
    { name: 'time', groups: groupMetric(fields, key, labels.length, labels, (r) => r.time, (r) => (r.area / cropRate[r.crop]) * mt) },
    { name: 'fuel', groups: groupMetric(fields, key, labels.length, labels, (r) => r.fuel, (r) => (r.area / cropRate[r.crop]) * mf) },
    { name: 'grain lost', groups: groupMetric(fields, key, labels.length, labels, (r) => r.lost, (r) => (r.area * yieldT[r.crop] * ml) / 100) },
  ];
  const deliveries = fields.map((r) => ({ size: r.area, dark: r.crop === 0, label: `${r.area} ha, ${crops[r.crop]}` }));
  return {
    byOperator: metrics((r) => r.o, ['operator 1', 'operator 2', 'operator 3']),
    byCombine: metrics((r) => r.c, ['combine A', 'combine B']),
    byMoisture: metrics((r) => r.moist, ['dry', 'moderate', 'damp']),
    deliveries,
  };
})();

export function TeaFigure() {
  return (
    <NodeAndMetricsFigure node="Hot Water" step="Fill and Boil Kettle" descriptor="number of cups, target temperature" deliveries={TEA.deliveries}
      readings={[{ by: 'by worker', metrics: TEA.byWorker }, { by: 'by kettle', metrics: TEA.byKettle }]} />
  );
}

const HARVEST_EXPLODE: [number, number] = [9, 14];

export function HarvestByOperatorFigure() {
  return <NodeAndMetricsFigure node="Harvested Crop" step="Harvest Field" descriptor="area, crop" deliveries={HARVEST.deliveries} explode={HARVEST_EXPLODE} readings={[{ by: 'by operator', metrics: HARVEST.byOperator }]} />;
}

export function HarvestByCombineFigure() {
  return <NodeAndMetricsFigure node="Harvested Crop" step="Harvest Field" descriptor="area, crop" deliveries={HARVEST.deliveries} explode={HARVEST_EXPLODE} readings={[{ by: 'by combine', metrics: HARVEST.byCombine }]} />;
}

export function HarvestByMoistureFigure() {
  return <NodeAndMetricsFigure node="Harvested Crop" step="Harvest Field" descriptor="area, crop" deliveries={HARVEST.deliveries} explode={HARVEST_EXPLODE} readings={[{ by: 'by moisture', metrics: HARVEST.byMoisture }]} />;
}

/** Boundary cost (introduction), United States data. The client, a circle, stands outside a rectangle that is a
 *  unit of cost they pay, cut into vertical bands ordered from the client to the work, each band's width its share;
 *  only the widths carry the data, so the rectangle is wide and short, leaving room to label each band inside it.
 *  Dimension lines above mark the span between client and organisation and the span of the organisation; bands too
 *  narrow for a label are named beneath, to either side.
 *  Between client and organisation: value added of wholesale and retail trade (12.2%) and finance, insurance, real
 *  estate, rental and leasing (22.4%) as a share of GDP, 2025 (BEA GDP by industry, TVA110-A), less the gross value
 *  added of owner-occupied nonfarm housing (7.2%, NIPA Table 7.4.5 line 9, B1300C, over GDP A191RC), imputed rent
 *  rather than transacting; 27.4%. Freight, the transport industries that move or hold goods (rail, water, truck,
 *  pipeline, warehousing, and other transportation and support activities, mainly couriers and freight support; air
 *  and transit left out as mainly passenger travel), 2.4% of GDP (TVA105-A). Governance, narrow (NIPA Table 3.16:
 *  executive and legislative, tax collection and financial management, police, law courts, prisons, general economic
 *  and labor affairs), 2.8% of GDP.
 *  The organisation: the remaining 67.4%, divided in proportion to shares of pay by occupation in the sectors
 *  outside the first band and transport (all but 42, 44-45, 48-49, 52 and 53), OEWS May 2025 by sector: services
 *  and sales (business and financial operations, computer and mathematical, legal, office and administrative
 *  support, 24.3%; sales, 2.4%) 26.7%, management 14.4%, the remaining occupations 58.9%.
 *  Figures reproduced by supporting/boundary-costs/compute.py. */
const BETWEEN = [
  { label: ['governance'], share: 0.028 },
  { label: ['trade, finance,', 'insurance and', 'real estate'], share: 0.274 },
  { label: ['freight'], share: 0.024 },
];
const ORG_PAY = [
  { label: ['services', 'and sales'], pay: 0.267 },
  { label: ['management'], pay: 0.144 },
  { label: ['the work', 'itself'], pay: 0.589 },
];

/** Band fills: one grey for every band before the work, the boundary cost, and white for the work itself. */
const BOUNDARY_FILL = '#d6d6d6', WORK_FILL = '#fff';

export function BoundaryCostFigure() {
  const W = 520, H = 96, x0 = 90, y0 = 40, cy = y0 + H / 2;
  const payTotal = ORG_PAY.reduce((s, b) => s + b.pay, 0);
  const between = BETWEEN.reduce((s, b) => s + b.share, 0);
  const bands = [
    ...BETWEEN,
    ...ORG_PAY.map((b) => ({ label: b.label, share: (1 - between) * b.pay / payTotal })),
  ];
  // Edge indices: the organisation begins after the bands between client and organisation; the work is the last band.
  const orgStart = BETWEEN.length, workStart = bands.length - 1;
  const edges = bands.reduce<number[]>((acc, b) => [...acc, acc[acc.length - 1] + b.share * W], [x0]);
  const narrow = (i: number) => edges[i + 1] - edges[i] < 30;
  // Narrow bands are labelled beneath, alternately to the left and the right of their leader, so neighbours clear.
  const narrowSide = (i: number) => bands.slice(0, i).filter((_, k) => narrow(k)).length % 2 === 0 ? 'end' : 'start';
  // The lower dimension drops below any labels of narrow bands.
  const yb = y0 + H + (bands.some((_, i) => narrow(i)) ? 26 : 12);
  const dim = (xa: number, xb: number, y: number, lines: string[]) => (
    <g>
      <line x1={xa} y1={y} x2={xb} y2={y} stroke="#000" strokeWidth={0.6} />
      <line x1={xa} y1={y - 4} x2={xa} y2={y + 4} stroke="#000" strokeWidth={0.6} />
      <line x1={xb} y1={y - 4} x2={xb} y2={y + 4} stroke="#000" strokeWidth={0.6} />
      {lines.map((l, k) => (
        <text key={k} x={(xa + xb) / 2} y={y - 6 - (lines.length - 1 - k) * 10} fontSize={8} fill="#000" textAnchor="middle">{l}</text>
      ))}
    </g>
  );
  return (
    <svg viewBox={`0 0 ${x0 + W + 14} ${yb + 22}`} style={{ width: '92%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <circle cx={40} cy={cy} r={22} fill="#fff" stroke="#000" strokeWidth={1} />
      <text x={40} y={cy + 3} fontSize={9} fill="#000" textAnchor="middle">client</text>
      <path d={`M62,${cy} H${x0 - 4}`} stroke="#000" strokeWidth={0.8} />
      {dim(edges[0], edges[orgStart], y0 - 12, ['between client and organisation'])}
      {dim(edges[orgStart], edges[edges.length - 1], y0 - 12, ['the organisation'])}
      {bands.map((_, i) => (
        <rect key={i} x={edges[i]} y={y0} width={edges[i + 1] - edges[i]} height={H} fill={i === workStart ? WORK_FILL : BOUNDARY_FILL} />
      ))}
      <rect x={x0} y={y0} width={W} height={H} fill="none" stroke="#000" strokeWidth={1} />
      {edges.slice(1, -1).map((x, i) => (
        <line key={i} x1={x} y1={y0} x2={x} y2={y0 + H} stroke="#000" strokeWidth={1} />
      ))}
      {/* The organisation drawn as one closed object, its border heavier than the bands'. */}
      <rect x={edges[orgStart]} y={y0} width={edges[edges.length - 1] - edges[orgStart]} height={H} fill="none" stroke="#000" strokeWidth={2.4} />
      {bands.map((b, i) => {
        const mx = (edges[i] + edges[i + 1]) / 2;
        const pct = `${Math.round(b.share * 100)}%`;
        // Every band's share sits inside it, in one row along the top.
        const share = <text x={mx} y={y0 + 14} fontSize={narrow(i) ? 6.5 : 8} fill="#000" textAnchor="middle">{pct}</text>;
        // A band too narrow for its name is named beneath the rectangle.
        if (narrow(i)) {
          const side = narrowSide(i), tx = side === 'end' ? mx - 4 : mx + 4;
          return (
            <g key={i}>
              {share}
              <line x1={mx} y1={y0 + H} x2={mx} y2={y0 + H + 9} stroke="#000" strokeWidth={0.6} />
              <line x1={mx} y1={y0 + H + 9} x2={tx} y2={y0 + H + 9} stroke="#000" strokeWidth={0.6} />
              <text x={side === 'end' ? tx - 2 : tx + 2} y={y0 + H + 12} fontSize={8} fill="#000" textAnchor={side}>{b.label.join(' ')}</text>
            </g>
          );
        }
        // Otherwise named inside, its lines centred on the band.
        return (
          <g key={i}>
            {share}
            {b.label.map((l, k) => (
              <text key={k} x={mx} y={cy + 6 + (k - (b.label.length - 1) / 2) * 10} fontSize={8} fill="#000" textAnchor="middle">{l}</text>
            ))}
          </g>
        );
      })}
      <line x1={x0} y1={yb} x2={edges[workStart]} y2={yb} stroke="#000" strokeWidth={0.6} />
      <line x1={x0} y1={yb - 4} x2={x0} y2={yb + 4} stroke="#000" strokeWidth={0.6} />
      <line x1={edges[workStart]} y1={yb - 4} x2={edges[workStart]} y2={yb + 4} stroke="#000" strokeWidth={0.6} />
      <text x={(x0 + edges[workStart]) / 2} y={yb + 15} fontSize={10} fontWeight={700} fill="#000" textAnchor="middle">
        {`between client and production, ${Math.round(bands.slice(0, workStart).reduce((s, b) => s + b.share, 0) * 100)}%`}
      </text>
    </svg>
  );
}
