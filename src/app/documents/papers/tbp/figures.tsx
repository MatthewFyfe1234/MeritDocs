import { mappingPath, type Box } from '../spd/figure-routing';

/** Creating a request: a round of tea, its need and priorities (left), and the steps the need calls for (right), each
 *  step level with the node it is mapped from, the mappings routed as in SPD. Faded parts are in the option space but
 *  not asked for. */
export function RequestFigure() {
  const H = 20, NW = 84, OFF = '#cfcfcf', BROWN = '#8a6d4a';
  // Nodes are features of the cup, not materials: the kind of milk or sweetener is a descriptor, and the material
  // used is recorded as context. [x, y, label, descriptors, asked for]
  const nodes: [number, number, string, string, boolean][] = [
    [30, 72, 'Cup', '×4, black', true],
    [46, 112, 'Whitened', '×2, dairy', true],
    [46, 152, 'Sweetened', '', false],
  ];
  // Steps, every one the same size, a name of more than one word wrapped onto two lines. Each node's steps sit on a
  // row near it, far enough from the next for a mapping channel between. No two steps overlap across, and each
  // starts the same 14 past the last. [x, label, index of its node]
  const SW = 58, SH = 28;
  const rowY = [66, 110, 152];
  const steps: [number, string, number][] = [
    [204, 'Fill and Boil Kettle', 0],
    [276, 'Brew', 0],
    [348, 'Pour', 0],
    [420, 'Add Milk', 1],
    [492, 'Add Sweetener', 2],
  ];
  const priorities: [string, number][] = [['time', 0.7], ['energy', 0.3]];
  const box = (x: number, y: number, w: number, label: string, on: boolean) => (
    <g key={label}>
      <rect x={x} y={y} width={w} height={H} rx={3} fill={on ? '#efe9e0' : '#f6f6f6'} stroke={on ? BROWN : OFF} strokeDasharray={on ? undefined : '3 2'} />
      <text x={x + w / 2} y={y + 13.5} fontSize={9} fill={on ? '#4a3c28' : '#bbb'} textAnchor="middle">{label}</text>
    </g>
  );
  const step = ([x, label, n]: [number, string, number]) => {
    const on = nodes[n][4], y = rowY[n], words = label.split(' ');
    const lines = words.length > 1 ? [words.slice(0, words.length / 2).join(' '), words.slice(words.length / 2).join(' ')] : words;
    return (
      <g key={label}>
        <rect x={x} y={y} width={SW} height={SH} rx={3} fill={on ? '#efe9e0' : '#f6f6f6'} stroke={on ? BROWN : OFF} strokeDasharray={on ? undefined : '3 2'} />
        {lines.map((line, i) => (
          <text key={line} x={x + SW / 2} y={y + SH / 2 + 3.2 + (i - (lines.length - 1) / 2) * 10} fontSize={9} fill={on ? '#4a3c28' : '#bbb'} textAnchor="middle">{line}</text>
        ))}
      </g>
    );
  };
  return (
    <svg viewBox="0 0 564 254" style={{ width: '100%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        {[['on', BROWN], ['off', OFF]].map(([key, colour]) => (
          <marker key={key} id={`request-${key}`} viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill={colour} />
          </marker>
        ))}
      </defs>
      <text x={87} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Request</text>
      <text x={372} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>
      <rect x={185} y={22} width={376} height={230} rx={4} fill="#faf9f7" stroke="#ddd9d2" />

      {/* The request: the need above, the priorities below. */}
      <rect x={1} y={22} width={172} height={230} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={37} fontSize={9} fill="#777" fontStyle="italic">need</text>
      {box(14, 44, 100, 'Round of Tea', true)}
      <path d="M22,64 V82 H30 M38,92 V122 H46" stroke="#aaa" fill="none" />
      <path d="M38,122 V162 H46" stroke="#dedede" strokeDasharray="3 2" fill="none" />
      {nodes.map(([x, y, label, descriptors, on]) => (
        <g key={label}>
          {box(x, y, NW, label, on)}
          <text x={x + 14} y={y + H + 10} fontSize={8} fill={BROWN} fontStyle="italic">{descriptors}</text>
        </g>
      ))}
      <line x1={1} y1={190} x2={173} y2={190} stroke="#ddd9d2" />
      <text x={14} y={206} fontSize={9} fill="#777" fontStyle="italic">priorities</text>
      {priorities.map(([metric, share], i) => (
        <g key={metric}>
          <text x={48} y={224 + i * 17} fontSize={9} fill="#4a3c28" textAnchor="end">{metric}</text>
          <rect x={54} y={215.5 + i * 17} width={share * 140} height={11} fill="#8d93a3" />
          <text x={59 + share * 140} y={224 + i * 17} fontSize={8.5} fill="#666">{share}</text>
        </g>
      ))}

      {/* Mapping, routed as in SPD: each node to every step it necessitates, along a channel above the steps' row,
          entering each at its top-left. */}
      {nodes.map(([x0, y, label, , on], n) => (
        <path key={label} d={mappingPath([x0 + NW, y + H / 2], 179, steps.filter((s) => s[2] === n).map(([x]) => ({
          channelY: rowY[n] - 8, box: { cx: x + SW / 2, cy: rowY[n] + SH / 2, w: SW, h: SH },
        })))} stroke={on ? '#999' : '#dedede'} strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      ))}
      {/* Each step's output to the next, across a row or along and down into the next. */}
      {steps.slice(1).map(([x, label, n], i) => {
        const [px, , pn] = steps[i], on = nodes[n][4];
        const from = rowY[pn] + SH / 2;
        const d = pn === n ? `M${px + SW},${from} H${x - 1}` : `M${px + SW},${from} H${x + SW / 2} V${rowY[n] - 1}`;
        return <path key={label} d={d} stroke={on ? BROWN : OFF} strokeWidth={1.2} fill="none" markerEnd={`url(#request-${on ? 'on' : 'off'})`} />;
      })}
      {steps.map(step)}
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

/** Resolution: the parties' priorities of PartyPrioritiesFigure resolved into one set, each party's shares scaled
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
      <text x={14} y={18} fontSize={9.5} fill="#777" fontStyle="italic">resolved</text>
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
 *  the steps the need calls for (right), in the form of RequestFigure. The step the example follows is drawn
 *  bold; every step is asked for, so none is faded. */
export function CropCycleFigure() {
  const H = 20, BROWN = '#8a6d4a';
  // Second tier: [y, label]. Third tier, the nodes steps are mapped from: [y, label, descriptors].
  const groups: [number, string][] = [[76, 'Crop Type'], [148, 'Nutrients'], [220, 'Crop Protection']];
  const nodes: [number, string, string][] = [
    [106, 'Winter Wheat', 'milling, 8 t/ha'],
    [178, 'Fertiliser', 'kg N/ha'],
    [250, 'Herbicide', ''],
    [282, 'Fungicide', ''],
  ];
  // Steps, every one the same size, a two-word name wrapped onto two lines. Each row sits near the part of the need
  // it is mapped from, far enough from the next for a mapping channel between. No two steps overlap across, and
  // each starts the same 14 past the last.
  const SW = 52, SH = 28;
  const rowY = { crop: 40, type: 84, fert: 174, herb: 240, fung: 284 };
  // [x, y, label, followed]
  const steps: [number, number, string, boolean][] = [
    [196, rowY.crop, 'Cultivate', false],
    [262, rowY.type, 'Sow', false],
    [328, rowY.fert, 'Fertilise', true],
    [394, rowY.herb, 'Apply Herbicide', false],
    [460, rowY.fung, 'Apply Fungicide', false],
    [526, rowY.crop, 'Harvest Field', false],
    [592, rowY.crop, 'Dry Grain', false],
    [658, rowY.crop, 'Store', false],
  ];
  // Mappings: [x where it leaves the need, y, the steps necessitated]. Steps any arable crop needs come from Arable
  // Crop, Sow from Crop Type, the rest from their nodes. The trunks' spans do not overlap, so they share one x.
  const maps: [number, number, number[]][] = [
    [145, 54, [0, 5, 6, 7]], [130, 86, [1]], [150, 188, [2]], [150, 260, [3]], [150, 292, [4]],
  ];
  const priorities: [string, number][] = [['cost', 0.6], ['yield', 0.4]];
  const box = (x: number, y: number, w: number, label: string, bold = false) => (
    <g key={`${label}-${x}`}>
      <rect x={x} y={y} width={w} height={H} rx={3} fill={bold ? '#e6d8c2' : '#efe9e0'} stroke={BROWN} strokeWidth={bold ? 1.8 : 1} />
      <text x={x + w / 2} y={y + 13.5} fontSize={9} fill="#4a3c28" fontWeight={bold ? 700 : 400} textAnchor="middle">{label}</text>
    </g>
  );
  const step = ([x, y, label, bold]: [number, number, string, boolean]) => {
    const lines = label.split(' ');
    return (
      <g key={label}>
        <rect x={x} y={y} width={SW} height={SH} rx={3} fill={bold ? '#e6d8c2' : '#efe9e0'} stroke={BROWN} strokeWidth={bold ? 1.8 : 1} />
        {lines.map((line, i) => (
          <text key={line} x={x + SW / 2} y={y + SH / 2 + 3.2 + (i - (lines.length - 1) / 2) * 10} fontSize={9} fill="#4a3c28" fontWeight={bold ? 700 : 400} textAnchor="middle">{line}</text>
        ))}
      </g>
    );
  };
  return (
    <svg viewBox="0 0 724 380" style={{ width: '100%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        <marker id="crop-on" viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
          <path d="M0,0 L6,3 L0,6 Z" fill={BROWN} />
        </marker>
      </defs>
      <text x={83} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Request</text>
      <text x={449} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>
      <rect x={177} y={22} width={544} height={356} rx={4} fill="#faf9f7" stroke="#ddd9d2" />

      {/* The request: the need above, the priorities below. */}
      <rect x={1} y={22} width={164} height={356} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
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
      <line x1={1} y1={314} x2={165} y2={314} stroke="#ddd9d2" />
      <text x={14} y={330} fontSize={9} fill="#777" fontStyle="italic">priorities</text>
      {priorities.map(([metric, share], i) => (
        <g key={metric}>
          <text x={48} y={348 + i * 17} fontSize={9} fill="#4a3c28" textAnchor="end">{metric}</text>
          <rect x={54} y={339.5 + i * 17} width={share * 140} height={11} fill="#8d93a3" />
          <text x={59 + share * 140} y={348 + i * 17} fontSize={8.5} fill="#666">{share}</text>
        </g>
      ))}

      {/* Mapping, routed as in SPD: each part of the need to every step it necessitates, along a channel above the
          steps' row, entering each at its top-left. */}
      {maps.map(([x0, y0, targets]) => (
        <path key={y0} d={mappingPath([x0, y0], 171, targets.map((i) => {
          const [x, y] = steps[i];
          return { channelY: y - 8, box: { cx: x + SW / 2, cy: y + SH / 2, w: SW, h: SH } };
        }))} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      ))}
      {/* Each step's output to the next: across a row, or along and then down or up into its centre. */}
      {steps.slice(1).map(([x, y, label], i) => {
        const [px, py] = steps[i];
        const d = py === y
          ? `M${px + SW},${py + SH / 2} H${x - 1}`
          : `M${px + SW},${py + SH / 2} H${x + SW / 2} V${y > py ? y - 1 : y + SH + 1}`;
        return <path key={label} d={d} stroke={BROWN} strokeWidth={1.2} fill="none" markerEnd="url(#crop-on)" />;
      })}
      {steps.map(step)}
    </svg>
  );
}

/** A course of care, for the medical example, in the form of CropCycleFigure but truncated to the branch followed:
 *  the patient as the need, the bloodstream as the body system and the infection beneath it, with no priorities
 *  shown; and the steps the need calls for. Detect Infection passes the patient on to both Give Drugs and Take Cultures,
 *  so the drugs start at once while the cultures are taken and tested. Arrows carry the patient or the sample. The test's result updates the patient's state rather than passing to Give Drugs, drawn bold. */
export function PatientCareFigure() {
  const H = 20, BROWN = '#8a6d4a';
  const y = { patient: 44, inf: 116, lab: 160 };
  // [x, width, label, y, followed]
  const steps: Record<string, [number, number, string, number, boolean]> = {
    identify: [232, 92, 'Detect Infection', y.inf, false],
    take: [232, 92, 'Take Cultures', y.lab, false],
    test: [340, 92, 'Test Cultures', y.lab, false],
    give: [340, 92, 'Give Drugs', y.inf, true],
    monitor: [448, 92, 'Monitor Creatinine', y.patient, false],
  };
  const { identify: id, take, test, give, monitor } = steps;
  const asBox = ([x, w, , sy]: [number, number, string, number, boolean]): Box => ({ cx: x + w / 2, cy: sy + H / 2, w, h: H });
  // Each step's output to the next: across, straight down, or along and then up.
  const flows = [
    `M${id[0] + id[1]},${y.inf + H / 2} H${give[0] - 1}`,
    `M${id[0] + id[1] / 2},${y.inf + H} V${y.lab - 1}`,
    `M${take[0] + take[1]},${y.lab + H / 2} H${test[0] - 1}`,
    `M${give[0] + give[1]},${y.inf + H / 2} H${monitor[0] + monitor[1] / 2} V${y.patient + H + 1}`,
  ];
  const box = (x: number, y: number, w: number, label: string, bold = false) => (
    <g key={`${label}-${x}`}>
      <rect x={x} y={y} width={w} height={H} rx={3} fill={bold ? '#e6d8c2' : '#efe9e0'} stroke={BROWN} strokeWidth={bold ? 1.8 : 1} />
      <text x={x + w / 2} y={y + 13.5} fontSize={9} fill="#4a3c28" fontWeight={bold ? 700 : 400} textAnchor="middle">{label}</text>
    </g>
  );
  return (
    <svg viewBox="0 0 554 194" style={{ width: '100%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <defs>
        <marker id="care-on" viewBox="0 0 6 6" refX={5} refY={3} markerWidth={6} markerHeight={6} orient="auto">
          <path d="M0,0 L6,3 L0,6 Z" fill={BROWN} />
        </marker>
      </defs>
      <text x={101} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Request</text>
      <text x={382} y={14} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>
      <rect x={213} y={22} width={338} height={170} rx={4} fill="#faf9f7" stroke="#ddd9d2" />

      {/* The request: the need alone, priorities left out of this example. */}
      <rect x={1} y={22} width={200} height={170} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={37} fontSize={9} fill="#777" fontStyle="italic">need</text>
      {box(14, 44, 100, 'Patient')}
      <text x={18} y={74} fontSize={8} fill={BROWN} fontStyle="italic">age, kidney function on arrival</text>
      <path d="M22,64 V68 M22,78 V94 H30 M38,104 V126 H46" stroke="#aaa" fill="none" />
      {box(30, 84, 100, 'Bloodstream')}
      {box(46, 116, 104, 'Infection')}
      <text x={50} y={146} fontSize={8} fill={BROWN} fontStyle="italic">suspected source, severity</text>
      {/* Mapping, routed as in SPD: the patient to Monitor Creatinine; the infection to every step it necessitates,
          along a channel above each row, entering each step at its top-left. */}
      <path d={mappingPath([114, y.patient + H / 2], 205, [{ channelY: y.patient - 8, box: asBox(monitor) }])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([150, y.inf + H / 2], 208, [
        { channelY: y.inf - 8, box: asBox(id) }, { channelY: y.inf - 8, box: asBox(give) },
        { channelY: y.lab - 8, box: asBox(take) }, { channelY: y.lab - 8, box: asBox(test) },
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      {flows.map((d) => <path key={d} d={d} stroke={BROWN} strokeWidth={1.2} fill="none" markerEnd="url(#care-on)" />)}
      {Object.values(steps).map(([x, w, label, sy, bold]) => box(x, sy, w, label, bold))}
    </svg>
  );
}

/** Figure 4 (the attributed step): one node of the need, carrying its descriptors, maps to the one step it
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

// The workers' colours of Figure 5, kept clear of the need's browns
const GROUP_COLOURS = ['#157f8f', '#c2722e', '#6b4c9a', '#5a7d3a', '#4a6a9a', '#a04a5a'];

const mean = (xs: number[]) => xs.reduce((t, x) => t + x, 0) / xs.length;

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
    <svg viewBox="0 0 610 202" style={{ width: '88%', height: 'auto', display: 'block', margin: '0 auto' }}>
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
      {settings.map(({ label, pts, colour, dx }, k) => {
        const mx = mean(pts.map((p) => p.cups)), my = mean(pts.map((p) => p.time));
        const b = pts.reduce((s, p) => s + (p.cups - mx) * (p.time - my), 0) / pts.reduce((s, p) => s + (p.cups - mx) ** 2, 0);
        const fit = (x: number) => my + b * (x - mx);
        // Right panel, for 100°C only: the forecast for one request, four cups, as the spread about the fit at four
        // cups on the same time axis, the expected time and the time read at the risk level r = 0.8 marked.
        const sd = Math.sqrt(mean(pts.map((p) => (p.time - fit(p.cups)) ** 2)));
        const at = 4, x0 = 440, wide = 60, zs = Array.from({ length: 25 }, (_, i) => -3 + i / 4);
        const bell = zs.map((z) => `${(x0 + wide * Math.exp(-z * z / 2)).toFixed(1)},${py(fit(at) + z * sd).toFixed(1)}`).join(' L');
        const mark = (z: number, text: string, bold: boolean) => (
          <g>
            <line x1={x0} y1={py(fit(at) + z * sd)} x2={x0 + wide * Math.exp(-z * z / 2)} y2={py(fit(at) + z * sd)} stroke={colour} strokeWidth={bold ? 1.6 : 1} />
            <text x={x0 + wide + 6} y={py(fit(at) + z * sd) + 3} fontSize={9} fill={colour}>{text}</text>
          </g>
        );
        return (
          <g key={label}>
            {k === 0 && (
              <>
                <line x1={x0} y1={top} x2={x0} y2={bottom} stroke="#444" />
                {[0, 2, 4, 6].map((t) => (
                  <text key={t} x={x0 - 5} y={py(t) + 3} fontSize={9} fill="#777" textAnchor="end">{t}</text>
                ))}
                <text x={x0 + wide / 2} y={bottom + 27} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle">forecast, 4 cups at {label}</text>
                <path d={`M${bell} Z`} fill={colour} opacity={0.22} />
                {mark(0, `expected, ${fit(at).toFixed(1)} min`, false)}
                {mark(0.84, `r = 0.8, ${(fit(at) + 0.84 * sd).toFixed(1)} min`, true)}
              </>
            )}
            <line x1={px(1.5)} y1={py(fit(1.5))} x2={px(5.5)} y2={py(fit(5.5))} stroke={colour} strokeWidth={1.5} />
            {pts.map((p, i) => <circle key={i} cx={px(p.cups) + dx} cy={py(p.time)} r={3} fill={colour} />)}
            <text x={right + 6} y={py(fit(5.5)) + 3} fontSize={10} fill={colour}>{label}</text>
          </g>
        );
      })}
    </svg>
  );
}

/** Crediting innovation: time per round over successive rounds in the kitchens that adopt filling by the cup
 *  markings. Before it, rounds scatter about the forecast; after it, they fall below, and the forecast moves down to
 *  the new level. The gain, between the forecast that held before and the new level, is shared. The adopter's part
 *  is the lag beneath the moving forecast, gone once it catches up; the originator's, at the top, is paid from the
 *  rest and tapers; the organisation keeps what remains, which passes to the client through price where steps are
 *  priced. Values are illustrative. */
export function InnovationFigure() {
  const before = 4.2, after = 2.8, event = 20, n = 60;
  const left = 46, right = 330, top = 12, bottom = 170, lo = 1.5, hi = 5;
  const px = (r: number) => left + (r / n) * (right - left);
  const py = (v: number) => bottom - ((v - lo) / (hi - lo)) * (bottom - top);
  const forecast = (r: number) => (r <= event ? before : after + (before - after) * Math.exp(-(r - event) / 6));
  const share = (r: number) => Math.exp(-(r - event) / 14);
  // The gain from the top down: the originator's share, a tapering part of what lies above the forecast; the
  // organisation's, the rest above it; and the adopter's, the lag beneath the forecast down to the new level.
  const originator = (r: number) => 0.7 * share(r) * (before - forecast(r));
  const split = (r: number) => before - originator(r);
  const rounds = Array.from({ length: n }, (_, i) => i + 1);
  const pts = rounds.map((r) => ({
    r, v: (r <= event ? before : after) + (((Math.sin(r * 12.9898) * 43758.5453) % 1 + 1) % 1 - 0.5) * 0.7,
  }));
  const gain = rounds.filter((r) => r >= event);
  const path = (f: (r: number) => number, rs: number[]) => rs.map((r, i) => `${i ? 'L' : 'M'}${px(r).toFixed(1)},${py(f(r)).toFixed(1)}`).join(' ');
  const area = (upper: (r: number) => number, lower: (r: number) => number) =>
    `${path(upper, gain)} ${[...gain].reverse().map((r) => `L${px(r).toFixed(1)},${py(lower(r)).toFixed(1)}`).join(' ')} Z`;
  return (
    <svg viewBox="0 0 470 202" style={{ width: '70%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <path d={area(() => before, split)} fill="#6b5136" opacity={0.3} />
      <path d={area(split, forecast)} fill="#b8925a" opacity={0.2} />
      <path d={area(forecast, () => after)} fill="#157f8f" opacity={0.16} />
      <line x1={left} y1={top} x2={left} y2={bottom} stroke="#444" />
      <line x1={left} y1={bottom} x2={right} y2={bottom} stroke="#444" />
      {[2, 3, 4, 5].map((t) => (
        <text key={t} x={left - 5} y={py(t) + 3} fontSize={9} fill="#777" textAnchor="end">{t}</text>
      ))}
      {[0, 20, 40, 60].map((r) => (
        <text key={r} x={px(r)} y={bottom + 12} fontSize={9} fill="#777" textAnchor="middle">{r}</text>
      ))}
      <text x={16} y={(top + bottom) / 2} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle" transform={`rotate(-90 16 ${(top + bottom) / 2})`}>time per round (min)</text>
      <text x={(left + right) / 2} y={bottom + 27} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle">rounds</text>
      <line x1={px(event)} y1={top + 8} x2={px(event)} y2={bottom} stroke="#777" strokeDasharray="1.5 2" />
      <text x={px(event)} y={top + 4} fontSize={8.5} fill="#777" textAnchor="middle" fontStyle="italic">innovation</text>
      <path d={path(() => before, gain)} stroke="#999" strokeDasharray="3 2" fill="none" />
      <path d={path(forecast, rounds)} stroke="#444" strokeWidth={1.5} fill="none" />
      {pts.map((p) => <circle key={p.r} cx={px(p.r)} cy={py(p.v)} r={2.4} fill={p.r <= event ? '#999' : '#157f8f'} />)}
      <text x={right + 6} y={py(before) + 3} fontSize={10} fill="#777">forecast before</text>
      <text x={right + 6} y={py(after) + 3} fontSize={10} fill="#444">forecast</text>
      <text x={px(26)} y={py(before) - 6} fontSize={9} fill="#6b5136">originator&rsquo;s share</text>
      <text x={px(46)} y={py(3.6) + 3} fontSize={9} fill="#8a6d4a" textAnchor="middle">organisation&rsquo;s share</text>
      <text x={px(21)} y={py(2.15) + 3} fontSize={9} fill="#157f8f">adopter&rsquo;s share, while the forecast lags</text>
    </svg>
  );
}

/** Forecasting at Fertilise: yield at harvest against the nitrogen applied, for wheat after wheat and after oilseed
 *  rape, each with its own fit, a curve that flattens toward a plateau. After wheat, the shaded band is the spread at
 *  the insured risk level. The specified rate is the least at which the band's lower edge meets the target yield;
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
      {[{ n: recommended, label: 'specified' }, { n: typical, label: 'typical' }].map(({ n, label }) => (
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

/** Attribution at Give Drugs, in the form of Figure 6: kidney injury against case difficulty, read as the forecast
 *  risk of injury from the case alone, for three units. Each point is one unit's patients in one band of difficulty.
 *  Solid line the forecast, the fit to all points; dashed lines the forecast scaled by each unit's effect, the ratio
 *  of its injuries to those forecast for its cases. Values are illustrative. */
const WARDS = (() => {
  const lift = [1.35, 1.0, 0.8];
  const points = [5, 10, 15, 20, 25].flatMap((risk, b) => lift.map((l, u) => {
    const i = b * 3 + u;
    return { u, risk, injury: risk * l * (1 + (((i * 37 + 11) % 17) / 17 - 0.5) * 0.24) };
  }));
  type P = typeof points[number];
  const mx = mean(points.map((p) => p.risk)), my = mean(points.map((p) => p.injury));
  const b = points.reduce((s, p) => s + (p.risk - mx) * (p.injury - my), 0) / points.reduce((s, p) => s + (p.risk - mx) ** 2, 0);
  const fit = (x: number) => my + b * (x - mx);
  const effect = lift.map((_, u) => {
    const ps = points.filter((p: P) => p.u === u);
    return ps.reduce((s, p) => s + p.injury, 0) / ps.reduce((s, p) => s + fit(p.risk), 0) - 1;
  });
  return { points, fit, effect };
})();

export function UnitAttributionFigure() {
  const labels = ['unit A', 'unit B', 'unit C'], colours = GROUP_COLOURS.slice(0, 3);
  const left = 46, right = 300, top = 12, bottom = 170, max = 40, lo = 2.5, hi = 27.5;
  const px = (r: number) => left + ((r - lo) / (hi - lo)) * (right - left);
  const py = (v: number) => bottom - (v / max) * (bottom - top);
  const pct = (e: number) => {
    const n = Math.round(e * 100);
    return n === 0 ? '0%' : `${n > 0 ? '+' : '−'}${Math.abs(n)}%`;
  };
  // End labels sit level with their lines, pushed apart where the lines meet.
  const ends = WARDS.effect.map((e) => py(WARDS.fit(hi) * (1 + e)));
  const order = ends.map((y, g) => ({ y, g })).sort((a, b) => a.y - b.y);
  const labelY: number[] = [];
  order.forEach(({ y, g }, k) => { labelY[g] = k ? Math.max(y, labelY[order[k - 1].g] + 13) : y; });
  return (
    <svg viewBox="0 0 420 202" style={{ width: '62%', height: 'auto', display: 'block', margin: '0 auto' }}>
      <line x1={left} y1={top} x2={left} y2={bottom} stroke="#444" />
      <line x1={left} y1={bottom} x2={right} y2={bottom} stroke="#444" />
      {[0, 10, 20, 30, 40].map((t) => (
        <text key={t} x={left - 5} y={py(t) + 3} fontSize={9} fill="#777" textAnchor="end">{t}</text>
      ))}
      {[5, 10, 15, 20, 25].map((r) => (
        <text key={r} x={px(r)} y={bottom + 12} fontSize={9} fill="#777" textAnchor="middle">{r}</text>
      ))}
      <text x={16} y={(top + bottom) / 2} fontSize={10.5} fontWeight={600} fill="#444" textAnchor="middle" transform={`rotate(-90 16 ${(top + bottom) / 2})`}>kidney injury (%)</text>
      <text x={(left + right) / 2} y={bottom + 27} fontSize={10.5} fontWeight={600} fill="#8a6d4a" textAnchor="middle">forecast risk from the case (%)</text>
      <line x1={px(lo)} y1={py(WARDS.fit(lo))} x2={px(hi)} y2={py(WARDS.fit(hi))} stroke="#444" strokeWidth={1.3} />
      {WARDS.effect.map((e, g) => (
        <g key={g}>
          <line x1={px(lo)} y1={py(WARDS.fit(lo) * (1 + e))} x2={px(hi)} y2={py(WARDS.fit(hi) * (1 + e))} stroke={colours[g]} strokeDasharray="4 3" />
          <text x={right + 6} y={labelY[g] + 3} fontSize={10} fill={colours[g]}>{labels[g]}, {pct(e)}</text>
        </g>
      ))}
      {WARDS.points.map((p, n) => (
        <circle key={n} cx={px(p.risk) + (p.u - 1) * 4} cy={py(p.injury)} r={3} fill={colours[p.u]} />
      ))}
    </svg>
  );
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
