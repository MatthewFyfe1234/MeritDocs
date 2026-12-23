import { mappingPath, terminalIn, type Box } from '../spd/figure-routing';

/** The cake, the model section's running example. Filled parts are chosen, outlined ones an option left open with its
 *  alternatives both active, and faded ones not called for. */
type State = 'chosen' | 'open' | 'off';
const BROWN = '#8a6d4a', OFF = '#cfcfcf';
const line = (s: State) => (s === 'off' ? OFF : BROWN);
const fill = (s: State) => (s === 'chosen' ? '#e3d6c3' : s === 'open' ? '#fff' : '#f6f6f6');
const text = (s: State) => (s === 'off' ? '#bbb' : '#4a3c28');
const dash = (s: State) => (s === 'off' ? '3 2' : undefined);

// [x, y, label (by line), state]
const cakeUnits: Record<string, [number, number, string[], State]> = {
  mix: [276, 164, ['Mix'], 'chosen'],
  bake: [335, 164, ['Bake'], 'chosen'],
  cool: [394, 164, ['Cool'], 'chosen'],
  whip: [464, 98, ['Whip'], 'open'],
  spread: [532, 98, ['Spread'], 'open'],
  roll: [464, 230, ['Roll'], 'open'],
  drape: [532, 230, ['Drape'], 'open'],
  fruit: [607, 164, ['Place', 'Fruit'], 'chosen'],
  candles: [689, 164, ['Place', 'Candles'], 'off'],
};
const cakeLinks: [string, string][] = [
  ['mix', 'bake'], ['bake', 'cool'], ['whip', 'spread'], ['roll', 'drape'], ['cool', 'spread'], ['cool', 'drape'],
  ['spread', 'fruit'], ['drape', 'fruit'], ['fruit', 'candles'],
];

/** The cake's network, its steps in shaded groups by skillset from `top` to `bottom`. `id` keeps each figure's
 *  arrowheads its own. */
function CakeNetwork({ id, top, bottom }: { id: string; top: number; bottom: number }) {
  const R = 9;
  // [x, width, skillset]
  const groups: [number, number, string][] = [[246, 178, 'Baker'], [436, 124, 'Confectioner'], [572, 152, 'Decorator']];
  // The upper row's units are labelled above, so links between rows cross no labels.
  const upper = (y: number) => y < 120;
  return (
    <>
      <defs>
        {([['', BROWN], ['F', OFF]] as const).map(([suffix, colour]) => (
          <marker key={suffix} id={`${id}${suffix}`} markerUnits="userSpaceOnUse" viewBox="0 0 7 7" markerWidth="8.4" markerHeight="8.4" refX="5.5" refY="3" orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill={colour} />
          </marker>
        ))}
      </defs>
      {groups.map(([x, w, label]) => (
        <g key={label}>
          <rect x={x} y={top} width={w} height={bottom - top} rx={5} fill="#f6f2ec" stroke="#e2d8c9" />
          <text x={x + w / 2} y={top + 13} fontSize={8.5} fill="#8f8270" textAnchor="middle" fontStyle="italic">{label}</text>
        </g>
      ))}
      {cakeLinks.map(([a, b]) => {
        const [ax, ay] = cakeUnits[a], [bx, by, , s] = cakeUnits[b];
        const d = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / d, uy = (by - ay) / d;
        return (
          <line key={`${a}-${b}`} x1={ax + ux * R} y1={ay + uy * R} x2={bx - ux * (R + 2)} y2={by - uy * (R + 2)}
            stroke={line(s)} strokeWidth={1.2} strokeDasharray={dash(s)} markerEnd={`url(#${id}${s === 'off' ? 'F' : ''})`} />
        );
      })}
      {Object.entries(cakeUnits).map(([key, [x, y, label, s]]) => (
        <g key={key}>
          <circle cx={x} cy={y} r={R} fill={fill(s)} stroke={line(s)} strokeWidth={1.2} strokeDasharray={dash(s)} />
          {label.map((l, i) => <text key={l} x={x} y={(upper(y) ? y - 14 - (label.length - 1) * 9.5 : y + 22) + i * 9.5} fontSize={8.5} fill={text(s)} textAnchor="middle">{l}</text>)}
        </g>
      ))}
    </>
  );
}

/** One step's forecasts, the time and waste of spreading buttercream against the sponge's diameter: from starting rules
 *  with their likely range or, where `learnt`, from the records of two confectioners, A the quicker and B the less
 *  wasteful. Time bends because the area to cover grows faster than the diameter, and waste is flat, being what is left
 *  in the bowl. */
export function StepForecastFigure({ learnt = false }: { learnt?: boolean }) {
  const W = 280, TOP = 12, BASE = 190;
  // The area of the top and an 8 cm side, in square centimetres.
  const area = (d: number) => Math.PI * d * d / 4 + Math.PI * d * 8;
  // Each worker's line and the diameters of the cakes on record; A's points are filled and B's hollow.
  const workers = [
    { name: 'A', colour: BROWN, diameters: [11, 14, 16, 18.5, 21, 23, 26, 28.5] },
    { name: 'B', colour: '#3f6f9f', diameters: [12.5, 15, 17.5, 20, 22.5, 25, 27.5, 29.5] },
  ];
  const panels = [
    {
      x0: 46, label: 'time (min)', ticks: [0, 10, 20], max: 28,
      rule: (d: number) => d / 2, sd: 1.8,
      fits: [(d: number) => area(d) / 81.7, (d: number) => area(d) / 58.4],
      values: [[5.1, 5.6, 8.2, 8.5, 11.5, 11.6, 15.3, 16.0], [8.2, 8.8, 12.5, 13.3, 17.4, 18.4, 22.9, 23.7]],
    },
    {
      x0: 430, label: 'waste (g)', ticks: [0, 30, 60], max: 72,
      rule: (d: number) => d * 2, sd: 7,
      fits: [() => 36, () => 24],
      values: [[39, 34, 37, 32, 38, 35, 40, 33], [22, 27, 23, 20, 26, 25, 21, 26]],
    },
  ];
  const range = (n: number) => Array.from({ length: n + 1 }, (_, i) => i / n);
  return (
    <svg viewBox="0 0 730 222" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {panels.map(({ x0, label, ticks, max, rule, sd, fits, values }) => {
        const px = (d: number) => x0 + (d - 10) * (W / 20);
        const py = (v: number) => BASE - v * ((BASE - TOP) / max);
        const curve = range(24).map(u => -3 + 6 * u)
          .map(z => `${(px(20) + 34 * Math.exp(-z * z / 2)).toFixed(1)},${py(rule(20) + z * sd).toFixed(1)}`).join(' L');
        const path = (f: (d: number) => number) =>
          `M${range(20).map(u => 10 + 20 * u).map(d => `${px(d).toFixed(1)},${py(f(d)).toFixed(1)}`).join(' L')}`;
        const top = learnt ? Math.max(...fits.map(f => f(20))) : rule(20);
        return (
          <g key={label}>
            <path d={`M${x0},${TOP} V${BASE} H${x0 + W}`} stroke="#999" fill="none" />
            {[10, 20, 30].map(d => <text key={d} x={px(d)} y={BASE + 12} fontSize={8.5} fill="#777" textAnchor="middle">{d}</text>)}
            {ticks.map(v => <text key={v} x={x0 - 5} y={py(v) + 3} fontSize={8.5} fill="#777" textAnchor="end">{v}</text>)}
            <text x={x0 + W / 2} y={BASE + 27} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">diameter (cm)</text>
            <text transform={`translate(${x0 - 24},${(TOP + BASE) / 2}) rotate(-90)`} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">{label}</text>
            <path d={`M${px(20)},${BASE} V${py(top)}`} stroke="#aaa" strokeDasharray="3 2" fill="none" />
            {learnt ? (
              <>
                <path d={path(rule)} stroke="#b5b5b5" strokeDasharray="4 3" fill="none" />
                {workers.map(({ name, colour, diameters }, w) => (
                  <g key={name}>
                    {diameters.map((d, i) => (
                      <circle key={d} cx={px(d)} cy={py(values[w][i])} r={2.3} fill={w ? '#fff' : colour} stroke={colour} opacity={0.75} />
                    ))}
                    <path d={path(fits[w])} stroke={colour} strokeWidth={1.7} fill="none" />
                    <text x={px(30) + 6} y={py(fits[w](30)) + 3} fontSize={9.5} fill={colour} fontWeight={700}>{name}</text>
                  </g>
                ))}
              </>
            ) : (
              <>
                <path d={`M${curve} Z`} fill="#b9996f" opacity={0.55} />
                <path d={path(rule)} stroke={BROWN} strokeWidth={1.7} fill="none" />
                <circle cx={px(20)} cy={py(rule(20))} r={3.2} fill={BROWN} />
              </>
            )}
          </g>
        );
      })}
    </svg>
  );
}

/** A practice traced and spread: the icing time of A and B on successive 20 cm sponges, before and after their shifts are
 *  swapped, then once both bakers wrap the tin. The sponge accounts for 3 minutes of the 4 between them at first. */
export function DiffusionFigure() {
  const X0 = 46, W = 640, TOP = 34, BASE = 190, MAX = 18, N = 6;
  const py = (v: number) => BASE - v * ((BASE - TOP) / MAX);
  const phaseW = W / 3;
  const px = (phase: number, i: number) => X0 + phase * phaseW + (i + 0.75) * (phaseW / (N + 0.5));
  const phases = ['only A’s baker wraps the tin', 'shifts swapped', 'both bakers wrap the tin'];
  // Each worker's mean and records by phase.
  const workers = [
    {
      name: 'A', colour: BROWN, means: [10, 13, 10],
      values: [[10.4, 9.5, 10.2, 9.7, 10.6, 9.6], [12.6, 13.5, 12.8, 13.4, 12.5, 13.2], [10.3, 9.6, 9.8, 10.5, 9.5, 10.3]],
    },
    {
      name: 'B', colour: '#3f6f9f', means: [14, 11, 11],
      values: [[13.6, 14.5, 14.1, 13.4, 14.3, 14.1], [11.4, 10.6, 11.2, 10.5, 11.3, 11.0], [11.4, 11.1, 11.3, 10.9, 11.5, 10.8]],
    },
  ];
  return (
    <svg viewBox="0 0 730 212" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {phases.map((label, p) => (
        <g key={label}>
          <text x={X0 + (p + 0.5) * phaseW} y={20} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">{label}</text>
          {p > 0 && <path d={`M${X0 + p * phaseW},${TOP - 22} V${BASE}`} stroke="#bbb" strokeDasharray="3 2" fill="none" />}
        </g>
      ))}
      <path d={`M${X0},${TOP} V${BASE} H${X0 + W}`} stroke="#999" fill="none" />
      {[0, 5, 10, 15].map(v => <text key={v} x={X0 - 5} y={py(v) + 3} fontSize={8.5} fill="#777" textAnchor="end">{v}</text>)}
      <text x={X0 + W / 2} y={BASE + 16} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">successive cakes</text>
      <text transform={`translate(${X0 - 24},${(TOP + BASE) / 2}) rotate(-90)`} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">icing time (min)</text>
      {workers.map(({ name, colour, means, values }, w) => (
        <g key={name}>
          <path d={`M${means.map((m, p) => `${px(p, 0)},${py(m)} L${px(p, N - 1)},${py(m)}`).join(' L')}`} stroke={colour} strokeWidth={1.7} fill="none" />
          {values.map((vs, p) => vs.map((v, i) => (
            <circle key={`${p}-${i}`} cx={px(p, i)} cy={py(v)} r={2.3} fill={w ? '#fff' : colour} stroke={colour} opacity={0.75} />
          )))}
          <text x={px(2, N - 1) + 9} y={py(means[2]) + (w ? 0 : 7)} fontSize={9.5} fill={colour} fontWeight={700}>{name}</text>
        </g>
      ))}
    </svg>
  );
}

/** Creating a query: a need chosen from the option space and a set of priorities (left), and the part of the network
 *  the need activates (right). */
export function QueryFigure() {
  // [x, y, label, state]
  const nodes: [number, number, string, State][] = [
    [14, 46, 'Cake', 'chosen'],
    [30, 70, 'Sponge', 'chosen'],
    [30, 108, 'Topping', 'chosen'],
    [46, 132, 'Buttercream', 'open'],
    [46, 156, 'Fondant', 'open'],
    [30, 180, 'Decoration', 'chosen'],
    [46, 204, 'Fruit', 'chosen'],
    [46, 228, 'Candles', 'off'],
  ];
  const priorities: [string, number][] = [['time', 0.6], ['waste', 0.4]];

  return (
    <svg viewBox="0 0 730 328" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <text x={93} y={14} fontSize={10} fill="#777" textAnchor="middle" fontStyle="italic">Query</text>
      <text x={478} y={14} fontSize={10} fill="#777" textAnchor="middle" fontStyle="italic">Network</text>

      {/* The query: the need above, the priorities below. */}
      <rect x={1} y={22} width={184} height={304} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={38} fontSize={9} fill="#777" fontStyle="italic">Need</text>
      <path d="M22,64 V189 H30 M22,79 H30 M22,117 H30 M38,126 V165 H46 M38,141 H46 M38,198 V213 H46" stroke="#aaa" fill="none" />
      <path d="M38,213 V237 H46" stroke="#dedede" strokeDasharray="3 2" fill="none" />
      {nodes.map(([x, y, label, s]) => (
        <g key={label}>
          <rect x={x} y={y} width={84} height={18} rx={3} fill={fill(s)} stroke={line(s)} strokeDasharray={dash(s)} />
          <text x={x + 42} y={y + 12.5} fontSize={9} fill={text(s)} textAnchor="middle">{label}</text>
        </g>
      ))}
      <text x={34} y={99} fontSize={8} fill="#888" fontStyle="italic">diameter 20 cm</text>
      <path d="M134,141 H139 V165 H134" stroke={BROWN} fill="none" />
      <text x={144} y={156} fontSize={8} fill={BROWN} fontStyle="italic">left open</text>

      <line x1={1} y1={260} x2={185} y2={260} stroke="#ddd9d2" />
      <text x={14} y={277} fontSize={9} fill="#777" fontStyle="italic">Priorities</text>
      {priorities.map(([m, share], i) => (
        <g key={m}>
          <text x={46} y={296 + i * 18} fontSize={9} fill="#4a3c28" textAnchor="end">{m}</text>
          <rect x={52} y={287.5 + i * 18} width={share * 160} height={11} fill="#8d93a3" />
          <text x={57 + share * 160} y={296 + i * 18} fontSize={8.5} fill="#666">{share}</text>
        </g>
      ))}

      {/* The need activates its steps. */}
      <line x1={188} y1={164} x2={238} y2={164} stroke="#777" markerEnd="url(#snQa)" />
      <text x={212} y={157} fontSize={8} fill="#777" textAnchor="middle" fontStyle="italic">activates</text>

      <CakeNetwork id="snQa" top={52} bottom={262} />
    </svg>
  );
}

/** Worked example: a fragment of a house's option space (left) mapped to its process space by skillset
 *  (right), in the conventions of SPD's master figures. External Wall has two children, Masonry and CLT, each
 *  mapping to its own lane; the foundation passes to the first step of either,
 *  and either variant's walls pass to the roofer. Masonry's walls carry a product time, the mortar curing. Floors,
 *  Internal Walls and the steps after the roof are faded and cut off at the edge, as part of the larger product. */
export function CltMasterFigure() {
  const W = 80, H = 22, SW = 84;
  // [center x, center y, label, faded]
  const steps: [number, number, string, boolean][] = [
    [280, 60, 'Excavate', false],
    [376, 60, 'Pour Foundation', false],
    [472, 112, 'Set Out', false],
    [568, 112, 'Lay Blockwork', false],
    [664, 112, 'Fix Wall Plate', false],
    [472, 164, 'Fix Sole Plate', false],
    [568, 164, 'Erect Panels', false],
    [472, 216, 'Erect Trusses', false],
    [568, 216, 'Tile', false],
    [664, 216, 'First Fix', true],
  ];
  const box = (label: string): Box => {
    const [cx, cy] = steps.find(s => s[2] === label)!;
    return { cx, cy, w: W, h: H };
  };
  // [x, y, label, faded, descriptors]
  const specNodes: [number, number, string, boolean, string][] = [
    [4, 34, 'House', false, 'location'],
    [20, 76, 'Foundation', false, 'area, load'],
    [20, 118, 'External Wall', false, 'length, height, U-value'],
    [36, 160, 'Masonry', false, ''],
    [36, 196, 'CLT', false, ''],
    [20, 232, 'Roof', false, 'span, pitch'],
    [20, 274, 'Floors', true, ''],
  ];
  const specIn = terminalIn(box('Excavate'));
  const pre = (faded: boolean) => (faded ? '#cfcfcf' : '#8a6d4a');
  const preM = (faded: boolean) => (faded ? 'url(#snPaF)' : 'url(#snPa)');
  const arrow = (from: string, to: string, faded = false) => {
    const a = box(from), b = box(to);
    return <line x1={a.cx + W / 2} y1={a.cy} x2={b.cx - W / 2 - 2} y2={b.cy} stroke={pre(faded)} strokeWidth={1.2} markerEnd={preM(faded)} />;
  };
  return (
    <svg viewBox="0 0 730 302" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        <marker id="snPa" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#8a6d4a" /></marker>
        <marker id="snPaF" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#cfcfcf" /></marker>
        <marker id="snPr" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#157f8f" /></marker>
      </defs>

      {/* Lanes run past the right edge, cut off as part of the larger process. */}
      {['Groundworker', 'Bricklayer', 'CLT Installer', 'Roofer'].map((name, i) => (
        <g key={name}>
          <rect x={160} y={34 + i * 52} width={600} height={52} fill={i % 2 ? '#f3f1ec' : '#faf9f7'} stroke="#e6e4e0" strokeWidth={1} />
          <text x={236} y={63 + i * 52} fontSize={8.5} fill="#999" textAnchor="end" fontStyle="italic">{name}</text>
        </g>
      ))}

      <text x={60} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Option space</text>
      <text x={470} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Process space, by skillset</text>

      {/* Specification tree */}
      <path d="M12,56 V243 H20 M12,87 H20 M12,129 H20" stroke="#aaa" strokeWidth={1} fill="none" />
      <path d="M28,140 V207 H36 M28,171 H36" stroke="#aaa" strokeWidth={1} fill="none" />
      <path d="M12,243 V285 H20" stroke="#dedede" strokeWidth={1} strokeDasharray="3 2" fill="none" />

      {/* Mappings: each of External Wall's alternatives reaches its own lane. */}
      <path d={mappingPath([104, 87], 124, [
        ...['Excavate', 'Pour Foundation'].map(l => ({ channelY: 44, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([120, 171], 132, [
        ...['Set Out', 'Lay Blockwork', 'Fix Wall Plate'].map(l => ({ channelY: 96, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([120, 207], 140, [
        ...['Fix Sole Plate', 'Erect Panels'].map(l => ({ channelY: 148, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([104, 243], 148, [
        ...['Erect Trusses', 'Tile'].map(l => ({ channelY: 200, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />

      {/* Precedence within each lane */}
      {arrow('Excavate', 'Pour Foundation')}
      {arrow('Set Out', 'Lay Blockwork')}
      {arrow('Lay Blockwork', 'Fix Wall Plate')}
      {arrow('Fix Sole Plate', 'Erect Panels')}
      {arrow('Erect Trusses', 'Tile')}
      {arrow('Tile', 'First Fix', true)}
      <line x1={704} y1={216} x2={730} y2={216} stroke="#cfcfcf" strokeWidth={1.2} />

      {/* Products: the foundation to the first step of either variant, either variant's walls to the roofer. */}
      <path d="M376,71 V112 H430 M376,112 V164 H430" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" />
      <line x1={420} y1={112} x2={430} y2={112} stroke="#157f8f" strokeWidth={1} markerEnd="url(#snPr)" />
      <line x1={420} y1={164} x2={430} y2={164} stroke="#157f8f" strokeWidth={1} markerEnd="url(#snPr)" />
      <text x={381} y={90} fontSize={7.5} fill="#157f8f" textAnchor="start">foundation</text>
      <path d="M664,123 V192 H472 V203" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snPr)" />
      <path d="M568,175 V192" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" />
      <text x={670} y={150} fontSize={7.5} fill="#157f8f" textAnchor="start">walls, curing</text>
      <text x={562} y={187} fontSize={7.5} fill="#157f8f" textAnchor="end">walls</text>

      {/* Product crossing the process boundary: the specification in. */}
      <line {...specIn} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" markerEnd="url(#snPr)" />
      <text x={specIn.x1 + 6} y={specIn.y1 + 8} fontSize={7.5} fill="#157f8f" textAnchor="start">house need</text>

      {specNodes.map(([x, y, label, faded, desc], i) => (
        <g key={`s${i}`}>
          <rect x={x} y={y} width={SW} height={22} rx={3} fill={faded ? '#f6f6f6' : '#efe9e0'} stroke={faded ? '#cfcfcf' : '#8a6d4a'} strokeWidth={1} strokeDasharray={faded ? '3 2' : undefined} />
          <text x={x + SW / 2} y={y + 14} fontSize={9} fill={faded ? '#bbb' : '#4a3c28'} textAnchor="middle">{label}</text>
          {/* A node with children sets its descriptors clear of the branch to them. */}
          {desc && <text x={label === 'External Wall' ? 34 : x + SW / 2} y={y + 31} fontSize={7} fill="#999" textAnchor={label === 'External Wall' ? 'start' : 'middle'} fontStyle="italic">{desc}</text>}
        </g>
      ))}

      {steps.map(([cx, cy, label, faded], i) => (
        <g key={`p${i}`}>
          <rect x={cx - W / 2} y={cy - H / 2} width={W} height={H} rx={3} fill={faded ? '#f6f6f6' : '#efe9e0'} stroke={faded ? '#cfcfcf' : '#8a6d4a'} strokeWidth={1} strokeDasharray={faded ? '3 2' : undefined} />
          <text x={cx} y={cy + 3} fontSize={9} fill={faded ? '#bbb' : '#4a3c28'} textAnchor="middle">{label}</text>
        </g>
      ))}
    </svg>
  );
}
