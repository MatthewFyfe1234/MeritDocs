/** Creating a request: a round of tea, its need and priorities (left), and the steps the need calls for (right), each
 *  step level with the node it is mapped from. Faded parts are in the option space but not asked for. */
export function RequestFigure() {
  const H = 20, NW = 84, OFF = '#cfcfcf', BROWN = '#8a6d4a';
  // [y, label, descriptors, asked for]
  const nodes: [number, string, string, boolean][] = [
    [78, 'Hot Water', '4 cups, 100 °C', true],
    [120, 'Tea', '', true],
    [162, 'Milk', '2 cups', true],
    [204, 'Sugar', '', false],
  ];
  // [x, width, label, index of its node]
  const steps: [number, number, string, number][] = [
    [240, 108, 'Fill and Boil Kettle', 0],
    [370, 76, 'Brew', 1],
    [470, 76, 'Pour', 1],
    [556, 76, 'Add Milk', 2],
    [646, 76, 'Add Sugar', 3],
  ];
  const priorities: [string, number][] = [['time', 0.7], ['energy', 0.3]];
  const box = (x: number, y: number, w: number, label: string, on: boolean) => (
    <g key={label}>
      <rect x={x} y={y} width={w} height={H} rx={3} fill={on ? '#efe9e0' : '#f6f6f6'} stroke={on ? BROWN : OFF} strokeDasharray={on ? undefined : '3 2'} />
      <text x={x + w / 2} y={y + 13.5} fontSize={9} fill={on ? '#4a3c28' : '#bbb'} textAnchor="middle">{label}</text>
    </g>
  );
  return (
    <svg viewBox="0 0 730 306" style={{ width: '100%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        {[['on', BROWN], ['off', OFF]].map(([key, colour]) => (
          <marker key={key} id={`request-${key}`} viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill={colour} />
          </marker>
        ))}
      </defs>
      <text x={93} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Request</text>
      <text x={481} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>

      {/* The request: the need above, the priorities below. */}
      <rect x={1} y={22} width={184} height={282} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={37} fontSize={9} fill="#777" fontStyle="italic">need</text>
      {box(14, 44, 100, 'Round of Tea', true)}
      <path d="M22,64 V172 H30 M22,88 H30 M22,130 H30" stroke="#aaa" fill="none" />
      <path d="M22,172 V214 H30" stroke="#dedede" strokeDasharray="3 2" fill="none" />
      {nodes.map(([y, label, descriptors, on]) => (
        <g key={label}>
          {box(30, y, NW, label, on)}
          <text x={34} y={y + H + 10} fontSize={8} fill={BROWN} fontStyle="italic">{descriptors}</text>
        </g>
      ))}
      <line x1={1} y1={240} x2={185} y2={240} stroke="#ddd9d2" />
      <text x={14} y={256} fontSize={9} fill="#777" fontStyle="italic">priorities</text>
      {priorities.map(([metric, share], i) => (
        <g key={metric}>
          <text x={48} y={274 + i * 17} fontSize={9} fill="#4a3c28" textAnchor="end">{metric}</text>
          <rect x={54} y={265.5 + i * 17} width={share * 140} height={11} fill="#8d93a3" />
          <text x={59 + share * 140} y={274 + i * 17} fontSize={8.5} fill="#666">{share}</text>
        </g>
      ))}

      {/* Mapping: each node to the steps on its row. */}
      {nodes.map(([y, label, , on], n) => (
        <path key={label} d={`M${30 + NW},${y + H / 2} H${steps.find((s) => s[3] === n)![0]}`} stroke={on ? '#999' : '#dedede'} strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      ))}
      {/* Each step's output to the next, across a row or down to the one below. */}
      {steps.slice(1).map(([x, w, label, n], i) => {
        const [px, pw, , pn] = steps[i], on = nodes[n][3];
        const from = nodes[pn][0] + H / 2;
        const d = pn === n ? `M${px + pw},${from} H${x - 1}` : `M${px + pw},${from} H${x + w / 2} V${nodes[n][0] - 1}`;
        return <path key={label} d={d} stroke={on ? BROWN : OFF} strokeWidth={1.2} fill="none" markerEnd={`url(#request-${on ? 'on' : 'off'})`} />;
      })}
      {steps.map(([x, w, label, n]) => box(x, nodes[n][0], w, label, nodes[n][3]))}
    </svg>
  );
}

/** Who reads whose record: the parties as hexagons in a honeycomb, each boundary the edge two of them share. The
 *  organisation and the worker are stacked, as there are many of each. Arrows cross each boundary toward the party
 *  that reads the record; client and worker read the organisation's and are read by it, the regulator reads the
 *  organisation's. */
export function RecordReadingFigure() {
  const R = 80, GAP = 4, BROWN = '#8a6d4a', STACK = 3.5;
  const ox = 300, oy = 210, dx = 1.5 * R, dy = (Math.sqrt(3) / 2) * R;
  // [key, centre x, centre y, name, lines, stacked]
  const parties: [string, number, number, string, string[], boolean][] = [
    ['client', ox - dx, oy - dy, 'Client', ['reads the organisations’', 'records, and chooses', 'a supplier on what', 'it delivers'], false],
    ['regulator', ox + dx, oy - dy, 'Regulator', ['reads the organisations’', 'records, and traces', 'carbon and safety', 'to their source'], false],
    ['organisation', ox, oy, 'Organisations', ['read the workers’ and', 'the client’s records, and', 'allocate and reward', 'work on contribution'], true],
    ['worker', ox, oy + 2 * dy, 'Workers', ['read the organisations’', 'records, and choose', 'employers on how', 'their workers fare'], true],
  ];
  const hex = (cx: number, cy: number, r: number) =>
    Array.from({ length: 6 }, (_, k) => `${cx + r * Math.cos((k * Math.PI) / 3)},${cy + r * Math.sin((k * Math.PI) / 3)}`).join(' ');
  // Each boundary: the two parties, and whether the record is read both ways.
  const boundaries: [number, number, boolean][] = [[0, 2, true], [1, 2, false], [3, 2, true]];
  return (
    <svg viewBox="92 64 432 376" style={{ width: '72%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        <marker id="reading-arrow" viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto-start-reverse">
          <path d="M0,0 L6,3 L0,6 Z" fill={BROWN} />
        </marker>
      </defs>
      {/* The stacks first, so the tiles in front cover them. */}
      {parties.filter((p) => p[5]).map(([key, cx, cy]) => [2, 1].map((n) => (
        <polygon key={`${key}-${n}`} points={hex(cx + n * STACK, cy + n * STACK, R - GAP / 2)} fill="#f1eee9" stroke="#ddd9d2" strokeWidth={1.2} />
      )))}
      {parties.map(([key, cx, cy, name, lines]) => (
        <g key={key}>
          <polygon points={hex(cx, cy, R - GAP / 2)} fill="#faf9f7" stroke="#ddd9d2" strokeWidth={1.2} />
          <text x={cx} y={cy - (key === 'regulator' ? 24 : 14)} fontSize={11} fill="#4a3c28" textAnchor="middle" fontWeight={600}>{name}</text>
          {key === 'regulator' && <text x={cx} y={cy - 11} fontSize={8.5} fill="#8a6d4a" textAnchor="middle" fontStyle="italic">(for the public)</text>}
          {lines.map((line, i) => (
            <text key={i} x={cx} y={cy + 4 + i * 12} fontSize={8.5} fill="#666" textAnchor="middle">{line}</text>
          ))}
        </g>
      ))}
      {boundaries.map(([a, b, both]) => {
        const [, ax, ay] = parties[a], [, bx, by] = parties[b];
        const mx = (ax + bx) / 2, my = (ay + by) / 2, len = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / len, uy = (by - ay) / len;
        const h = 12;
        // Drawn from the organisation toward the reader, so the head lands on the party that reads.
        return (
          <line key={`${a}-${b}`} x1={mx + ux * h} y1={my + uy * h} x2={mx - ux * h} y2={my - uy * h}
            stroke={BROWN} strokeWidth={1.4} markerEnd="url(#reading-arrow)" markerStart={both ? 'url(#reading-arrow)' : undefined} />
        );
      })}
    </svg>
  );
}

/** Alignment: the priorities of the three parties to a round of tea, side by side over the same metrics, in the
 *  bar style of RequestFigure. Each party's shares sum to one. Pass metrics and parties for another example; labelX
 *  is where the metric labels end, widened for longer labels. */
export function PartyPrioritiesFigure({
  metrics = ['time', 'temperature', 'worker time', 'energy'],
  parties = [
    ['drinker', [0.6, 0.4, 0, 0]],
    ['maker', [0, 0, 1, 0]],
    ['payer', [0, 0, 0.3, 0.7]],
  ],
  labelX = 66,
}: { metrics?: string[]; parties?: [string, number[]][]; labelX?: number } = {}) {
  const PW = 200, BAR = PW - labelX - 24;
  return (
    <svg viewBox={`0 0 ${PW * parties.length} 112`} style={{ width: `${Math.min(100, (88 * parties.length) / 3)}%`, height: 'auto', display: 'block', margin: '0 auto' }}>
      {parties.map(([party, shares], p) => (
        <g key={party} transform={`translate(${p * PW} 0)`}>
          <rect x={2} y={2} width={PW - 8} height={108} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
          <text x={14} y={18} fontSize={9.5} fill="#777" fontStyle="italic">{party}</text>
          {metrics.map((metric, i) => (
            <g key={metric}>
              <text x={labelX} y={40 + i * 18} fontSize={9} fill="#4a3c28" textAnchor="end">{metric}</text>
              {shares[i] > 0 && <rect x={labelX + 6} y={31.5 + i * 18} width={shares[i] * BAR} height={11} fill="#8d93a3" />}
              <text x={labelX + 11 + shares[i] * BAR} y={40 + i * 18} fontSize={8.5} fill="#666">{shares[i] > 0 ? shares[i] : ''}</text>
            </g>
          ))}
        </g>
      ))}
    </svg>
  );
}

/** Pooling: the parties' priorities of PartyPrioritiesFigure combined into one weighting, each party's shares scaled
 *  by its say and summed. Each bar is stacked by the parties' contributions; the say of each is in the legend. Equal
 *  say by default. */
export function PooledPrioritiesFigure({
  metrics = ['time', 'temperature', 'worker time', 'energy'],
  parties = [
    ['drinker', [0.6, 0.4, 0, 0]],
    ['maker', [0, 0, 1, 0]],
    ['payer', [0, 0, 0.3, 0.7]],
  ],
  say = [1 / 3, 1 / 3, 1 / 3],
  labelX = 66,
}: { metrics?: string[]; parties?: [string, number[]][]; say?: number[]; labelX?: number } = {}) {
  const colours = ['#6b5136', '#b8925a', '#8d93a3', '#5f7a6a'];
  const BAR = 240;
  const fmt = (v: number) => (Math.abs(v * 3 - Math.round(v * 3)) < 1e-9 && v < 1 ? `${Math.round(v * 3)}/3` : `${+v.toFixed(2)}`);
  return (
    <svg viewBox="0 0 480 112" style={{ width: '80%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <rect x={2} y={2} width={476} height={108} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={18} fontSize={9.5} fill="#777" fontStyle="italic">pooled</text>
      {metrics.map((metric, i) => {
        let x = labelX + 6;
        const total = parties.reduce((t, [, shares], p) => t + say[p] * shares[i], 0);
        return (
          <g key={metric}>
            <text x={labelX} y={40 + i * 18} fontSize={9} fill="#4a3c28" textAnchor="end">{metric}</text>
            {parties.map(([party, shares], p) => {
              const w = say[p] * shares[i] * BAR;
              const r = <rect key={party} x={x} y={31.5 + i * 18} width={w} height={11} fill={colours[p]} />;
              x += w;
              return w > 0 ? r : null;
            })}
            <text x={x + 5} y={40 + i * 18} fontSize={8.5} fill="#666">{total.toFixed(2)}</text>
          </g>
        );
      })}
      {parties.map(([party], p) => (
        <g key={party} transform={`translate(372 ${33 + p * 16})`}>
          <rect x={0} y={0} width={9} height={9} fill={colours[p]} />
          <text x={14} y={8} fontSize={9} fill="#4a3c28">{party}, say {fmt(say[p])}</text>
        </g>
      ))}
    </svg>
  );
}

/** A crop cycle, for the worked example: a request for a crop of milling wheat, its need and priorities (left), and
 *  the steps the need calls for (right), in the form of RequestFigure. The two steps the section follows are drawn
 *  bold; every step is asked for, so none is faded. */
export function CropCycleFigure() {
  const H = 20, BROWN = '#8a6d4a';
  // Second tier: [y, label]. Third tier, the nodes steps are mapped from: [y, label, descriptors].
  const groups: [number, string][] = [[76, 'Wheat'], [148, 'Nutrients'], [220, 'Crop Protection']];
  const nodes: [number, string, string][] = [
    [106, 'Winter Wheat', 'milling, 8 t/ha'],
    [178, 'Ammonium Nitrate', 'kg N/ha'],
    [250, 'Herbicide', ''],
    [282, 'Fungicide', ''],
  ];
  // [x, width, label, index of its node, followed]
  const steps: [number, number, string, number, boolean][] = [
    [232, 62, 'Cultivate', 0, false],
    [312, 46, 'Sow', 0, false],
    [376, 60, 'Fertilise', 1, true],
    [454, 86, 'Apply Herbicide', 2, false],
    [558, 88, 'Apply Fungicide', 3, false],
    [664, 80, 'Harvest Field', 0, true],
    [762, 62, 'Dry Grain', 0, false],
    [842, 46, 'Store', 0, false],
  ];
  const priorities: [string, number][] = [['cost', 0.6], ['yield', 0.4]];
  const box = (x: number, y: number, w: number, label: string, bold = false) => (
    <g key={`${label}-${x}`}>
      <rect x={x} y={y} width={w} height={H} rx={3} fill={bold ? '#e6d8c2' : '#efe9e0'} stroke={BROWN} strokeWidth={bold ? 1.8 : 1} />
      <text x={x + w / 2} y={y + 13.5} fontSize={9} fill="#4a3c28" fontWeight={bold ? 700 : 400} textAnchor="middle">{label}</text>
    </g>
  );
  return (
    <svg viewBox="0 0 892 380" style={{ width: '100%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        <marker id="crop-on" viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
          <path d="M0,0 L6,3 L0,6 Z" fill={BROWN} />
        </marker>
      </defs>
      <text x={101} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Request</text>
      <text x={560} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>

      {/* The request: the need above, the priorities below. */}
      <rect x={1} y={22} width={200} height={356} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={37} fontSize={9} fill="#777" fontStyle="italic">need</text>
      {box(14, 44, 100, 'Arable Crop')}
      <text x={120} y={57.5} fontSize={8} fill={BROWN} fontStyle="italic">40 ha</text>
      <path d={`M22,64 V${220 + H / 2} ${groups.map(([y]) => `M22,${y + H / 2} H30`).join(' ')}`} stroke="#aaa" fill="none" />
      <path d="M38,96 V116 H46 M38,168 V188 H46 M38,240 V292 H46 M38,260 H46" stroke="#aaa" fill="none" />
      {groups.map(([y, label]) => box(30, y, 100, label))}
      {nodes.map(([y, label, descriptors]) => (
        <g key={label}>
          {box(46, y, 104, label)}
          <text x={50} y={y + H + 10} fontSize={8} fill={BROWN} fontStyle="italic">{descriptors}</text>
        </g>
      ))}
      <line x1={1} y1={314} x2={201} y2={314} stroke="#ddd9d2" />
      <text x={14} y={330} fontSize={9} fill="#777" fontStyle="italic">priorities</text>
      {priorities.map(([metric, share], i) => (
        <g key={metric}>
          <text x={48} y={348 + i * 17} fontSize={9} fill="#4a3c28" textAnchor="end">{metric}</text>
          <rect x={54} y={339.5 + i * 17} width={share * 140} height={11} fill="#8d93a3" />
          <text x={59 + share * 140} y={348 + i * 17} fontSize={8.5} fill="#666">{share}</text>
        </g>
      ))}

      {/* Mapping: each node to the first step on its row. */}
      {nodes.map(([y, label], n) => (
        <path key={label} d={`M150,${y + H / 2} H${steps.find((s) => s[3] === n)![0]}`} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      ))}
      {/* Each step's output to the next: across a row, or along and then down or up to the next row. */}
      {steps.slice(1).map(([x, w, label, n], i) => {
        const [px, pw, , pn] = steps[i];
        const from = nodes[pn][0] + H / 2, to = nodes[n][0];
        const d = pn === n
          ? `M${px + pw},${from} H${x - 1}`
          : `M${px + pw},${from} H${x + w / 2} V${to > nodes[pn][0] ? to - 1 : to + H + 1}`;
        return <path key={label} d={d} stroke={BROWN} strokeWidth={1.2} fill="none" markerEnd="url(#crop-on)" />;
      })}
      {steps.map(([x, w, label, n, bold]) => box(x, nodes[n][0], w, label, bold))}
    </svg>
  );
}

/** Figure 3 (the attributed step): one node of the need, carrying its descriptors, maps to the one step it
 *  necessitates, and the step holds the record each delivery leaves: the agent, tools and materials involved and the
 *  metrics of the step. The output lies outside the record, with any metrics of its own beneath it, and passes to the
 *  steps that follow. Each node shows only its name, with its details in an inner box, and the record sits inside
 *  the step rather than beside it, since it is what the step leaves, not a further stage. The boxes grow with the
 *  longest list. Palette and labelling follow the companion SPD figures: browns for need and process, grey
 *  italic headers. */
export function AttributedStepFigure({
  node = 'A',
  step = 'p1',
  descriptors = ['quantity', 'grade of material'],
  resources = [],
  context = [],
  metrics = ['time taken', 'material used', 'quality rating'],
  output = '',
  outputMetrics = [],
}: {
  node?: string; step?: string; descriptors?: string[]; resources?: string[]; context?: string[]; metrics?: string[]; output?: string;
  outputMetrics?: string[];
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
  const width = ox + 40 + Math.max(longest([output, 'output']) * 4.6, longest(outputMetrics) * 5.2) - 20;
  return (
    <svg viewBox={`20 4 ${width} ${oh + 32}`} style={{ width: `${Math.min(96, (width / 490) * 84)}%`, height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        <marker id="out-arrow" viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
          <path d="M0,0 L6,3 L0,6 Z" fill="#999" />
        </marker>
      </defs>
      <text x={95} y={18} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Need</text>
      <text x={sx + stepW / 2} y={18} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>

      {/* The need's node A, its descriptors in an inner box */}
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
      {outputMetrics.length > 0 && <text x={ox + 36} y={mid + 22} fontSize={7} fill="#aaa" fontStyle="italic">metrics</text>}
      {outputMetrics.map((m, i) => (
        <text key={m} x={ox + 36} y={mid + 35 + i * 12} fontSize={8.5} fontWeight={600} fill="#444">{m}</text>
      ))}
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
// The workers' colours of Figure 4, kept clear of the need's browns
const GROUP_COLOURS = ['#157f8f', '#c2722e', '#6b4c9a', '#5a7d3a', '#4a6a9a', '#a04a5a'];

/** A node of the need stacked by delivery, each slab's height its size and its shade a second descriptor, beside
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
      <text x={spec.x + spec.w / 2} y={43} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Need</text>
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

/** Simulated deliveries of step p1 for Figure 4: three quantities and grades of node A, each delivered once by each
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

/** Simulated rounds of tea for the attribution example: two workers and two kettles, each worker making rounds of two
 *  to five cups once with each kettle, so 16 rounds, all to the same target temperature. Water drawn depends on the
 *  worker, time on the water drawn and the kettle, each with a fixed pseudo-random scatter. The forecast is the fit to
 *  all rounds, and a group's effect the ratio of its total to the forecast's, as the effects multiply. */
const KITCHEN = (() => {
  const overfill = [1.05, 1.35];
  const minPerLitre = [2.4, 3.6]; // 3 kW and 2 kW kettles, tap to boiling, allowing for losses
  const overhead = 0.3; // minutes
  const rounds = [2, 3, 4, 5].flatMap((cups, c) => [0, 1].flatMap((w) => [0, 1].map((k) => {
    const i = c * 4 + w * 2 + k;
    const noise = (a: number, m: number) => 1 + (((i * a + 13) % m) / m - 0.5) * 0.14;
    const water = 0.25 * cups * overfill[w] * noise(37, 17);
    return { w, k, cups, water, time: overhead + water * minPerLitre[k] * noise(23, 19) };
  })));
  type R = typeof rounds[number];
  const read = (value: (r: R) => number) => {
    const mx = mean(rounds.map((r) => r.cups)), my = mean(rounds.map(value));
    const b = rounds.reduce((s, r) => s + (r.cups - mx) * (value(r) - my), 0) / rounds.reduce((s, r) => s + (r.cups - mx) ** 2, 0);
    const fit = (x: number) => my + b * (x - mx);
    const effect = (key: (r: R) => number) => [0, 1].map((g) => {
      const rs = rounds.filter((r) => key(r) === g);
      return rs.reduce((s, r) => s + value(r), 0) / rs.reduce((s, r) => s + fit(r.cups), 0) - 1;
    });
    return { value, fit, effect };
  };
  return { rounds, time: read((r) => r.time), water: read((r) => r.water) };
})();

/** Forecasting: time taken against number of cups at two target temperatures, each with its own fit. The rounds to
 *  100 °C are those of KITCHEN; those to 80 °C are made the same way, scaled by the smaller rise from a 12 °C tap. */
export function KettleForecastFigure() {
  const hot = KITCHEN.rounds.map((r) => ({ cups: r.cups, time: r.time }));
  const warm = KITCHEN.rounds.map((r, i) => ({
    cups: r.cups, time: 0.3 + (r.time - 0.3) * (68 / 88) * (1 + (((i * 29 + 5) % 17) / 17 - 0.5) * 0.1),
  }));
  const settings = [
    { label: '100°C', pts: hot, colour: '#6b5136', dx: 4 },
    { label: '80°C', pts: warm, colour: '#b8925a', dx: -4 },
  ];
  const left = 46, right = 350, top = 12, bottom = 170, max = 7;
  const px = (cups: number) => left + ((cups - 1.5) / 4) * (right - left);
  const py = (v: number) => bottom - (v / max) * (bottom - top);
  return (
    <svg viewBox="0 0 420 202" style={{ width: '62%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <line x1={left} y1={top} x2={left} y2={bottom} stroke="#444" />
      <line x1={left} y1={bottom} x2={right} y2={bottom} stroke="#444" />
      {[0, 2, 4, 6].map((t) => (
        <text key={t} x={left - 5} y={py(t) + 3} fontSize={9} fill="#777" textAnchor="end">{t}</text>
      ))}
      {[2, 3, 4, 5].map((c) => (
        <text key={c} x={px(c)} y={bottom + 12} fontSize={9} fill="#777" textAnchor="middle">{c}</text>
      ))}
      <text x={16} y={(top + bottom) / 2} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle" transform={`rotate(-90 16 ${(top + bottom) / 2})`}>time taken (min)</text>
      <text x={(left + right) / 2} y={bottom + 27} fontSize={10.5} fontWeight={600} fill="#8a6d4a" textAnchor="middle">number of cups</text>
      {settings.map(({ label, pts, colour, dx }) => {
        const mx = mean(pts.map((p) => p.cups)), my = mean(pts.map((p) => p.time));
        const b = pts.reduce((s, p) => s + (p.cups - mx) * (p.time - my), 0) / pts.reduce((s, p) => s + (p.cups - mx) ** 2, 0);
        const fit = (x: number) => my + b * (x - mx);
        return (
          <g key={label}>
            <line x1={px(1.5)} y1={py(fit(1.5))} x2={px(5.5)} y2={py(fit(5.5))} stroke={colour} strokeWidth={1.5} />
            {pts.map((p, i) => <circle key={i} cx={px(p.cups) + dx} cy={py(p.time)} r={3} fill={colour} />)}
            <text x={right + 6} y={py(fit(5.5)) + 3} fontSize={10} fill={colour}>{label}</text>
          </g>
        );
      })}
    </svg>
  );
}

/** Forecasting at Fertilise: yield at harvest against the nitrogen applied, for wheat after wheat and after oilseed
 *  rape, each with its own fit, a curve that flattens toward a plateau. After wheat, the shaded band is the spread at
 *  the insured risk level. The recommended rate is the least at which the band's lower edge meets the target yield;
 *  the typical application lies further along the plateau. Values are illustrative. */
export function FertiliserForecastFigure() {
  const crops = [
    { label: 'after wheat', top: 9.2, rise: 4.8, scale: 75, colour: '#6b5136', band: true },
    { label: 'after oilseed rape', top: 9.6, rise: 4.6, scale: 60, colour: '#b8925a', band: false },
  ];
  const fitOf = (c: typeof crops[number]) => (n: number) => c.top - c.rise * Math.exp(-n / c.scale);
  const spread = 0.64, target = 8, typical = 220;
  const left = 46, right = 340, top = 12, bottom = 170, lo = 3, hi = 10, maxN = 250;
  const px = (n: number) => left + (n / maxN) * (right - left);
  const py = (v: number) => bottom - ((v - lo) / (hi - lo)) * (bottom - top);
  const steps = Array.from({ length: maxN / 5 + 1 }, (_, i) => i * 5);
  // The least rate at which the band's lower edge after wheat (fit minus spread) reaches the target.
  const wheat = crops[0];
  const recommended = -wheat.scale * Math.log((wheat.top - target - spread) / wheat.rise);
  return (
    <svg viewBox="0 0 440 202" style={{ width: '64%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <line x1={left} y1={top} x2={left} y2={bottom} stroke="#444" />
      <line x1={left} y1={bottom} x2={right} y2={bottom} stroke="#444" />
      {[4, 6, 8, 10].map((t) => (
        <text key={t} x={left - 5} y={py(t) + 3} fontSize={9} fill="#777" textAnchor="end">{t}</text>
      ))}
      {[0, 50, 100, 150, 200, 250].map((n) => (
        <text key={n} x={px(n)} y={bottom + 12} fontSize={9} fill="#777" textAnchor="middle">{n}</text>
      ))}
      <text x={16} y={(top + bottom) / 2} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle" transform={`rotate(-90 16 ${(top + bottom) / 2})`}>yield (t/ha)</text>
      <text x={(left + right) / 2} y={bottom + 27} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle">nitrogen applied (kg N/ha)</text>
      {crops.map((c, k) => {
        const fit = fitOf(c);
        const pts = Array.from({ length: 14 }, (_, i) => {
          const n = 15 + i * 16 + ((i * 7 + k * 3) % 5) * 2;
          return { n, y: fit(n) + (((i * 37 + 11 + k * 13) % 19) / 19 - 0.5) * 1.5 * spread };
        });
        const line = steps.map((n, i) => `${i ? 'L' : 'M'}${px(n).toFixed(1)},${py(fit(n)).toFixed(1)}`).join(' ');
        const band = c.band
          ? `${steps.map((n, i) => `${i ? 'L' : 'M'}${px(n).toFixed(1)},${py(fit(n) + spread).toFixed(1)}`).join(' ')} ${[...steps].reverse().map((n) => `L${px(n).toFixed(1)},${py(fit(n) - spread).toFixed(1)}`).join(' ')} Z`
          : '';
        return (
          <g key={c.label}>
            {c.band && <path d={band} fill={c.colour} opacity={0.14} />}
            <path d={line} stroke={c.colour} strokeWidth={1.5} fill="none" />
            {pts.map((p, i) => <circle key={i} cx={px(p.n)} cy={py(p.y)} r={2.6} fill={c.colour} />)}
            <text x={right + 6} y={py(fit(maxN)) + (k ? -2 : 8)} fontSize={10} fill={c.colour}>{c.label}</text>
          </g>
        );
      })}
      <line x1={left} y1={py(target)} x2={right} y2={py(target)} stroke="#999" strokeDasharray="3 2" />
      <text x={left + 4} y={py(target) - 4} fontSize={8.5} fill="#777" fontStyle="italic">target yield</text>
      {[{ n: recommended, label: 'recommended' }, { n: typical, label: 'typical' }].map(({ n, label }) => (
        <g key={label}>
          <line x1={px(n)} y1={top + 8} x2={px(n)} y2={bottom} stroke="#777" strokeDasharray="1.5 2" />
          <text x={px(n)} y={top + 4} fontSize={8.5} fill="#777" textAnchor="middle" fontStyle="italic">{label}</text>
        </g>
      ))}
    </svg>
  );
}

/** The same 16 rounds in four panels: time taken and water drawn (rows), coloured by worker and by kettle (columns).
 *  Solid line the forecast, dashed lines the forecast scaled by each group's effect. */
export function KettleAttributionFigure() {
  const rows = [
    { name: 'time taken (min)', read: KITCHEN.time, max: 7, ticks: [0, 2, 4, 6] },
    { name: 'water drawn (litres)', read: KITCHEN.water, max: 2, ticks: [0, 0.5, 1, 1.5, 2] },
  ];
  const cols = [
    { title: 'by worker', key: (r: typeof KITCHEN.rounds[number]) => r.w, labels: ['worker 1', 'worker 2'], colours: GROUP_COLOURS.slice(0, 2) },
    { title: 'by kettle', key: (r: typeof KITCHEN.rounds[number]) => r.k, labels: ['3 kW', '2 kW'], colours: GROUP_COLOURS.slice(2, 4) },
  ];
  const W = 360, H = 190, left = 46, right = 262, top = 26, bottom = 150;
  const px = (cups: number) => left + ((cups - 1.5) / 4) * (right - left);
  const pct = (e: number) => {
    const n = Math.round(e * 100);
    return n === 0 ? '0%' : `${n > 0 ? '+' : '−'}${Math.abs(n)}%`;
  };
  return (
    <svg viewBox={`0 0 ${W * 2} ${H * 2}`} style={{ width: '100%', height: 'auto', display: 'block' }}>
      {rows.map((row, j) => cols.map((col, i) => {
        const py = (v: number) => bottom - (v / row.max) * (bottom - top);
        const { fit, value } = row.read;
        const effects = row.read.effect(col.key);
        // End labels sit level with their lines, pushed apart where the lines meet.
        const ends = effects.map((e) => py(fit(5.5) * (1 + e)));
        const mid = (ends[0] + ends[1]) / 2, gap = Math.max(Math.abs(ends[0] - ends[1]), 13);
        const labelY = ends[0] >= ends[1] ? [mid + gap / 2, mid - gap / 2] : [mid - gap / 2, mid + gap / 2];
        return (
          <g key={`${i}-${j}`} transform={`translate(${i * W} ${j * H})`}>
            {j === 0 && <text x={left} y={14} fontSize={11} fill="#999" fontStyle="italic">{col.title}</text>}
            <line x1={left} y1={top} x2={left} y2={bottom} stroke="#444" />
            <line x1={left} y1={bottom} x2={right} y2={bottom} stroke="#444" />
            {row.ticks.map((t) => (
              <text key={t} x={left - 5} y={py(t) + 3} fontSize={9} fill="#777" textAnchor="end">{t}</text>
            ))}
            {[2, 3, 4, 5].map((c) => (
              <text key={c} x={px(c)} y={bottom + 12} fontSize={9} fill="#777" textAnchor="middle">{c}</text>
            ))}
            <text x={16} y={(top + bottom) / 2} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle" transform={`rotate(-90 16 ${(top + bottom) / 2})`}>{row.name}</text>
            <text x={(left + right) / 2} y={bottom + 26} fontSize={10.5} fontWeight={600} fill="#8a6d4a" textAnchor="middle">number of cups</text>
            <line x1={px(1.5)} y1={py(fit(1.5))} x2={px(5.5)} y2={py(fit(5.5))} stroke="#444" strokeWidth={1.3} />
            {effects.map((e, g) => (
              <g key={g}>
                <line x1={px(1.5)} y1={py(fit(1.5) * (1 + e))} x2={px(5.5)} y2={py(fit(5.5) * (1 + e))} stroke={col.colours[g]} strokeDasharray="4 3" />
                <text x={right + 6} y={labelY[g] + 3} fontSize={10} fill={col.colours[g]}>{col.labels[g]}, {pct(e)}</text>
              </g>
            ))}
            {KITCHEN.rounds.map((r, n) => (
              <circle key={n} cx={px(r.cups)} cy={py(value(r))} r={3} fill={col.colours[col.key(r)]} />
            ))}
          </g>
        );
      }))}
    </svg>
  );
}

/** Simulated harvests for the example in Section 6: a contractor's three operators and two combine models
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
