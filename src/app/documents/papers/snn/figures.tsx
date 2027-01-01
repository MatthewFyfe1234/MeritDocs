import { mappingPath, terminalIn, terminalOut, type Box } from '../spd/figure-routing';

/** The cake, the model section's running example. Filled parts are chosen and faded ones not called for. */
type State = 'chosen' | 'off';
const BROWN = '#8a6d4a', OFF = '#cfcfcf';
const line = (s: State) => (s === 'off' ? OFF : BROWN);
const fill = (s: State) => (s === 'chosen' ? '#e3d6c3' : '#f6f6f6');
const text = (s: State) => (s === 'off' ? '#bbb' : '#4a3c28');
const dash = (s: State) => (s === 'off' ? '3 2' : undefined);


/** One step's forecasts, the time and waste of spreading buttercream against the sponge's diameter: from starting rules
 *  with their likely range or, where `learnt`, from the records of two confectioners, A the quicker and B the less
 *  wasteful. Time bends because the area to cover grows faster than the diameter, and waste is flat, being what is left
 *  in the bowl. With a `record`, only the time panel is drawn, with the forecast read at r for the flat sponge planned
 *  and for the domed sponge as baked, and the time recorded on execution: [recorded, at r for the domed sponge]. */
export function StepForecastFigure({ learnt = false, record }: { learnt?: boolean; record?: [number, number] }) {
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
  // The risk level's z-score, r = 0.8.
  const Z_R = 0.84;
  return (
    <svg viewBox={record === undefined ? '0 0 730 222' : '0 0 400 222'} style={{ width: record === undefined ? '100%' : '55%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {(record === undefined ? panels : panels.slice(0, 1)).map(({ x0, label, ticks, max, rule, sd, fits, values }) => {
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
                {record !== undefined && (
                  <>
                    {([[rule(20) + Z_R * sd, 'at r, flat sponge planned'], [record[1], 'at r, domed sponge as baked']] as const).map(([v, l]) => (
                      <g key={l}>
                        <path d={`M${px(20) - 14},${py(v)} H${px(20) + 46}`} stroke={BROWN} strokeDasharray="4 2" fill="none" />
                        <text x={px(20) + 50} y={py(v) + 3} fontSize={8.5} fill={BROWN} fontStyle="italic">{l}</text>
                      </g>
                    ))}
                    <circle cx={px(20)} cy={py(record[0])} r={3.2} fill="#fff" stroke="#b5543c" strokeWidth={1.5} />
                    <text x={px(20) - 18} y={py(record[0]) + 3} fontSize={8.5} fill="#b5543c" textAnchor="end">recorded</text>
                  </>
                )}
              </>
            )}
          </g>
        );
      })}
    </svg>
  );
}

/** Kept, not shown in the paper (replaced by StepForecastFigure with a record, as too much for most readers).
 *  A project controlled: the cake's finish time as forecast at each step's completion, its median (solid), its value
 *  read at r (dashed) and its spread (shaded), against the forecast at r at the start (grey). Whip runs over its own
 *  forecast while the finish holds; the domed sponge, recorded at Bake, sends Spread's forecast and the finish up. */
export function ControlFigure() {
  const X0 = 60, W = 620, TOP = 24, BASE = 180, END = 90;
  const px = (t: number) => X0 + t * (W / 100);
  const py = (v: number) => BASE - (v - 60) * ((BASE - TOP) / 45);
  // [time a step completes, the step, then the finish forecast from then on: low, median, at r, high]
  const states: [number, string, number, number, number, number][] = [
    [0, '', 72, 82, 91, 97], [11, 'Mix', 74, 83, 91, 96], [25, 'Whip', 74, 83, 91, 96],
    [42, 'Bake', 83, 89, 94, 99], [62, 'Cool', 85, 89, 92, 95], [84, 'Spread', 88, 90, 91, 92],
  ];
  const until = (i: number) => (i + 1 < states.length ? states[i + 1][0] : END);
  const run = (k: number) => states.flatMap((s, i) => [[s[0], s[2 + k]], [until(i), s[2 + k]]] as [number, number][]);
  const path = (pts: [number, number][]) => `M${pts.map(([t, v]) => `${px(t).toFixed(1)},${py(v).toFixed(1)}`).join(' L')}`;
  const done: [number, string][] = [...states.slice(1).map(s => [s[0], s[1]] as [number, string]), [END, 'Place Fruit']];
  const RED = '#b5543c';
  return (
    <svg viewBox="0 0 730 214" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {/* Each step's completion, named above. */}
      {done.map(([t, name], i) => (
        <g key={name}>
          <path d={`M${px(t)},${TOP - 4} V${BASE}`} stroke="#ddd" strokeDasharray="2 2" fill="none" />
          <text x={px(t)} y={TOP - 8} fontSize={8.5} fill="#777" textAnchor={i === done.length - 1 ? 'start' : 'middle'} fontStyle="italic">{name}</text>
        </g>
      ))}
      <path d={`M${X0},${TOP} V${BASE} H${X0 + W}`} stroke="#999" fill="none" />
      {[0, 20, 40, 60, 80, 100].map(t => <text key={t} x={px(t)} y={BASE + 12} fontSize={8.5} fill="#777" textAnchor="middle">{t}</text>)}
      {[70, 80, 90, 100].map(v => <text key={v} x={X0 - 5} y={py(v) + 3} fontSize={8.5} fill="#777" textAnchor="end">{v}</text>)}
      <text x={X0 + W / 2} y={BASE + 27} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">elapsed time (min)</text>
      <text transform={`translate(${X0 - 30},${(TOP + BASE) / 2}) rotate(-90)`} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">forecast finish (min)</text>

      {/* The forecast at r at the start, for comparison. */}
      <path d={`M${px(0)},${py(91)} H${px(100)}`} stroke="#b5b5b5" strokeDasharray="4 3" fill="none" />
      <text x={px(92)} y={py(91) - 4} fontSize={8} fill="#999" fontStyle="italic">at r, at the start</text>

      {/* The forecast through execution: spread, median and r. */}
      <path d={`${path([...run(3), ...run(0).reverse()])} Z`} fill="#b9996f" opacity={0.3} />
      <path d={path(run(1))} stroke={BROWN} strokeWidth={1.7} fill="none" />
      <path d={path(run(2))} stroke={BROWN} strokeWidth={1.2} strokeDasharray="4 2" fill="none" />
      <circle cx={px(END)} cy={py(90)} r={3.2} fill={BROWN} />
      <text x={px(END)} y={py(90) + 16} fontSize={8.5} fill="#4a3c28" textAnchor="middle">finished, 90</text>

      {/* Whip deviates, the finish holding; the domed sponge moves it. */}
      <circle cx={px(25)} cy={py(83)} r={4} fill="none" stroke={RED} strokeWidth={1.2} />
      <text x={px(25) + 7} y={py(74) + 13} fontSize={8.5} fill={RED}>Whip over its forecast, finish unchanged</text>
      <text x={px(42) + 5} y={py(99) - 5} fontSize={8.5} fill="#4a3c28">domed sponge: Spread forecast again</text>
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

/** Creating a query: a need chosen from the option space and a set of priorities (left), mapped to the steps it
 *  calls for in the process space by skillset (right), in the conventions of SPD's master figures. Chosen steps are
 *  filled and the steps not called for faded. */
export function QueryFigure() {
  // The lanes span the query panel's height, so the two spaces stand level.
  const W = 76, H = 22, LT = 22, LANE = 304 / 3;
  const laneY = (i: number) => LT + i * LANE + LANE / 2;
  // [center x, lane, label, state]
  const steps: [number, number, string, State][] = [
    [336, 0, 'Mix', 'chosen'], [424, 0, 'Bake', 'chosen'], [512, 0, 'Cool', 'chosen'],
    [424, 1, 'Whip', 'chosen'], [512, 1, 'Spread', 'chosen'], [600, 1, 'Roll', 'off'], [688, 1, 'Drape', 'off'],
    [688, 2, 'Place Fruit', 'chosen'], [776, 2, 'Place Candles', 'off'],
  ];
  const box = (label: string): Box => {
    const [cx, lane] = steps.find(s => s[2] === label)!;
    return { cx, cy: laneY(lane), w: W, h: H };
  };
  const state = (label: string) => steps.find(s => s[2] === label)![3];
  const arrow = (from: string, to: string) => {
    const a = box(from), b = box(to), s = state(to);
    return <line key={`${from}-${to}`} x1={a.cx + W / 2} y1={a.cy} x2={b.cx - W / 2 - 2} y2={b.cy} stroke={line(s)} strokeWidth={1.2} strokeDasharray={dash(s)} markerEnd={`url(#snQa${s === 'off' ? 'F' : ''})`} />;
  };
  const map = (from: [number, number], trunk: number, targets: [string, number][], faded = false) => (
    <path d={mappingPath(from, trunk, targets.map(([l, channelY]) => ({ channelY, box: box(l) })))} stroke={faded ? '#dedede' : '#999'} strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
  );
  const cakeOut = terminalOut(box('Place Fruit'));
  const prod = { stroke: '#157f8f', strokeWidth: 1, strokeDasharray: '4 2', fill: 'none', markerEnd: 'url(#snQr)' };
  // [x, y, label, state]
  const nodes: [number, number, string, State][] = [
    [14, 46, 'Cake', 'chosen'],
    [30, 70, 'Sponge', 'chosen'],
    [30, 108, 'Topping', 'chosen'],
    [46, 132, 'Buttercream', 'chosen'],
    [46, 156, 'Fondant', 'off'],
    [30, 180, 'Decoration', 'chosen'],
    [46, 204, 'Fruit', 'chosen'],
    [46, 228, 'Candles', 'off'],
  ];
  const priorities: [string, number][] = [['time', 0.6], ['waste', 0.4]];

  return (
    <svg viewBox="0 0 834 328" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        {([['snQa', BROWN], ['snQaF', OFF], ['snQr', '#157f8f']] as const).map(([mid, colour]) => (
          <marker key={mid} id={mid} markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill={colour} /></marker>
        ))}
      </defs>
      <text x={93} y={14} fontSize={10} fill="#777" textAnchor="middle" fontStyle="italic">Query</text>
      <text x={520} y={14} fontSize={10} fill="#777" textAnchor="middle" fontStyle="italic">Process space, by skillset</text>

      {/* Lanes by skillset, bordered, as in SPD's master figures. */}
      {['Baker', 'Confectioner', 'Decorator'].map((name, i) => (
        <g key={name}>
          <rect x={214} y={LT + i * LANE} width={612} height={LANE} fill={i % 2 ? '#f3f1ec' : '#faf9f7'} stroke="#e6e4e0" strokeWidth={1} />
          <text x={288} y={laneY(i) + 3} fontSize={8.5} fill="#999" textAnchor="end" fontStyle="italic">{name}</text>
        </g>
      ))}

      {/* The query: the need above, the priorities below. */}
      <rect x={1} y={22} width={184} height={304} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      <text x={14} y={38} fontSize={9} fill="#777" fontStyle="italic">Need</text>
      <path d="M22,64 V189 H30 M22,79 H30 M22,117 H30 M38,126 V141 H46 M38,198 V213 H46" stroke="#aaa" fill="none" />
      <path d="M38,141 V165 H46 M38,213 V237 H46" stroke="#dedede" strokeDasharray="3 2" fill="none" />
      {nodes.map(([x, y, label, s]) => (
        <g key={label}>
          <rect x={x} y={y} width={84} height={18} rx={3} fill={fill(s)} stroke={line(s)} strokeDasharray={dash(s)} />
          <text x={x + 42} y={y + 12.5} fontSize={9} fill={text(s)} textAnchor="middle">{label}</text>
        </g>
      ))}
      <text x={104} y={58.5} fontSize={8} fill="#888" fontStyle="italic">diameter 20 cm</text>

      <line x1={1} y1={260} x2={185} y2={260} stroke="#ddd9d2" />
      <text x={14} y={277} fontSize={9} fill="#777" fontStyle="italic">Client priorities</text>
      {priorities.map(([m, share], i) => (
        <g key={m}>
          <text x={46} y={296 + i * 18} fontSize={9} fill="#4a3c28" textAnchor="end">{m}</text>
          <rect x={52} y={287.5 + i * 18} width={share * 160} height={11} fill="#8d93a3" />
          <text x={57 + share * 160} y={296 + i * 18} fontSize={8.5} fill="#666">{share}</text>
        </g>
      ))}

      {/* Mappings: each node of the need to the steps it calls for, by trunk and in-lane channel. */}
      {map([114, 79], 190, [['Mix', 32], ['Bake', 32], ['Cool', 32]])}
      {map([130, 141], 195, [['Whip', 135], ['Spread', 135]])}
      {map([130, 165], 200, [['Roll', 130], ['Drape', 130]], true)}
      {map([130, 213], 205, [['Place Fruit', 237]])}
      {map([130, 237], 210, [['Place Candles', 242]], true)}

      {/* Precedence within each lane */}
      {arrow('Mix', 'Bake')}
      {arrow('Bake', 'Cool')}
      {arrow('Whip', 'Spread')}
      {arrow('Roll', 'Drape')}
      {arrow('Place Fruit', 'Place Candles')}

      {/* Products: the sponge to either topping, the iced cake to the decorator, the cake out of the process. */}
      <path d={`M512,${laneY(0) + 11} V${laneY(1) - 13}`} {...prod} />
      <text x={517} y={(laneY(0) + laneY(1)) / 2 + 3} fontSize={7.5} fill="#157f8f">sponge</text>
      <path d={`M550,${laneY(0)} H688 V${laneY(1) - 13}`} {...prod} stroke={OFF} markerEnd="url(#snQaF)" />
      <path d={`M688,${laneY(1) + 11} V${laneY(2) - 13}`} {...prod} stroke={OFF} markerEnd="url(#snQaF)" />
      <path d={`M512,${laneY(1) + 11} V${laneY(2)} H648`} {...prod} />
      <text x={580} y={laneY(2) - 5} fontSize={7.5} fill="#157f8f" textAnchor="middle">topped sponge</text>
      <line {...cakeOut} {...prod} />
      <text x={cakeOut.x1 + 6} y={cakeOut.y2 - 4} fontSize={7.5} fill="#157f8f">cake</text>

      {/* The same process in miniature, drawn in layers as a network (Appendix A). */}
      <text x={300} y={254} fontSize={7.5} fill="#999" fontStyle="italic">As a network, in layers</text>
      <g transform="translate(298 257) scale(0.26) translate(-8 -18)"><Layers mini /></g>

      {steps.map(([cx, lane, label, s]) => (
        <g key={label}>
          <rect x={cx - W / 2} y={laneY(lane) - H / 2} width={W} height={H} rx={3} fill={fill(s)} stroke={line(s)} strokeWidth={1} strokeDasharray={dash(s)} />
          <text x={cx} y={laneY(lane) + 3} fontSize={label.length > 11 ? 8 : 9} fill={text(s)} textAnchor="middle">{label}</text>
        </g>
      ))}
    </svg>
  );
}

/** A contract: the confectioner's job of the cake lifted out of the executable, its steps inside, the product it
 *  requires crossing in and the one it delivers crossing out, with its qualifications and forecasts. */
export function ContractFigure() {
  const W = 76, H = 22;
  const prod = { stroke: '#157f8f', strokeWidth: 1, strokeDasharray: '4 2', fill: 'none', markerEnd: 'url(#snCr)' };
  const stepBox = (cx: number, cy: number, label: string, s: State) => (
    <g key={label}>
      <rect x={cx - W / 2} y={cy - H / 2} width={W} height={H} rx={3} fill={fill(s)} stroke={line(s)} strokeDasharray={dash(s)} />
      <text x={cx} y={cy + 3} fontSize={9} fill={text(s)} textAnchor="middle">{label}</text>
    </g>
  );
  // Its part of the need, T̂ⱼ: the node calling for its steps and that node's ancestors, as in Figure 1. [x, y, label]
  const need: [number, number, string][] = [[194, 52, 'Cake'], [210, 74, 'Topping'], [226, 96, 'Buttercream']];
  const rows: [string, string][] = [
    ['in(j)', 'sponge'],
    ['out(j)', 'topped sponge'],
    ['Qual(j)', 'confectioner, hygiene certificate, 4 am to noon, nut-free tools'],
    ['φ(j)', 'time 16 min, waste 52 g, read at r = 0.8'],
  ];
  return (
    <svg viewBox="100 14 580 196" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        {([['snCr', '#157f8f'], ['snCa', BROWN]] as const).map(([mid, colour]) => (
          <marker key={mid} id={mid} markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill={colour} /></marker>
        ))}
      </defs>

      {/* The contract, its job's steps inside. */}
      {/* Drawn as a sheet of paper, its top corner folded. */}
      <path d="M183,27 H587 L603,43 V203 H183 Z" fill="#e8e6e2" />
      <path d="M180,24 H584 L600,40 V200 H180 Z" fill="#fff" stroke="#cfcac2" />
      <path d="M584,24 V40 H600" fill="#f1eee9" stroke="#cfcac2" />
      <text x={194} y={41} fontSize={9.5} fill="#777" fontStyle="italic">Contract C(j), the confectioner&rsquo;s job</text>

      {/* Its part of the need, on the left, carrying the cake's descriptor. */}
      <path d="M202,70 V83 H210 M218,92 V105 H226" stroke="#aaa" fill="none" />
      {need.map(([x, y, label]) => (
        <g key={label}>
          <rect x={x} y={y} width={84} height={18} rx={3} fill={fill('chosen')} stroke={line('chosen')} />
          <text x={x + 42} y={y + 12.5} fontSize={9} fill={text('chosen')} textAnchor="middle">{label}</text>
        </g>
      ))}
      <text x={284} y={64.5} fontSize={8} fill="#888" fontStyle="italic">diameter 20 cm</text>

      {/* The job's steps in one row, as in Figure 1's confectioner lane. */}
      {stepBox(400, 83, 'Whip', 'chosen')}
      {stepBox(488, 83, 'Spread', 'chosen')}
      <line x1={400 + W / 2} y1={83} x2={488 - W / 2 - 2} y2={83} stroke={BROWN} strokeWidth={1.2} markerEnd="url(#snCa)" />

      {/* The products in and out: the sponge in from above, the topped sponge out to the right. */}
      <line x1={488} y1={52} x2={488} y2={83 - H / 2 - 2} {...prod} />
      <text x={493} y={60} fontSize={7.5} fill="#157f8f">sponge</text>
      <line x1={488 + W / 2} y1={83} x2={584} y2={83} {...prod} />
      <text x={555} y={77} fontSize={7.5} fill="#157f8f" textAnchor="middle">topped sponge</text>

      {/* What the contract comprises. */}
      <line x1={180} y1={126} x2={600} y2={126} stroke="#ddd9d2" />
      {rows.map(([k, v], i) => (
        <g key={k}>
          <text x={250} y={146 + i * 14} fontSize={8.5} fill="#777" textAnchor="end" fontStyle="italic">{k}</text>
          <text x={260} y={146 + i * 14} fontSize={8.5} fill="#4a3c28">{v}</text>
        </g>
      ))}
    </svg>
  );
}

/** Worked example: a fragment of a house's option space (left) mapped to its process space by skillset
 *  (right), in the conventions of SPD's master figures. External Wall has two children, Masonry and CLT, each
 *  mapping to its own lanes; CLT's panels, cut to the house's design, are made off site by the fabricator and pass
 *  to the installer; the foundation passes to the first step of either,
 *  and either variant's walls pass to the roofer. Masonry's walls carry a product time, the mortar curing. Floors,
 *  Internal Walls and the steps after the roof are faded and cut off at the edge, as part of the larger product. */
export function CltMasterFigure() {
  const W = 80, H = 22, SW = 80;
  // [center x, center y, label, faded]
  const steps: [number, number, string, boolean][] = [
    [280, 60, 'Excavate', false],
    [376, 60, 'Pour Foundation', false],
    [472, 112, 'Set Out', false],
    [568, 112, 'Lay Blockwork', false],
    [664, 112, 'Fix Wall Plate', false],
    [472, 164, 'Fabricate Panels', false],
    [472, 216, 'Fix Sole Plate', false],
    [568, 216, 'Erect Panels', false],
    [472, 268, 'Erect Trusses', false],
    [568, 268, 'Tile', false],
    [664, 268, 'First Fix', true],
  ];
  const box = (label: string): Box => {
    const [cx, cy] = steps.find(s => s[2] === label)!;
    return { cx, cy, w: W, h: H };
  };
  // [x, y, label, faded, descriptors]
  const specNodes: [number, number, string, boolean, string][] = [
    [8, 42, 'House', false, 'location'],
    [24, 80, 'Foundation', false, 'area, load'],
    [24, 118, 'External Wall', false, 'length, height'],
    [40, 158, 'Masonry', false, ''],
    [40, 192, 'CLT', false, ''],
    [24, 226, 'Roof', false, 'span, pitch'],
    [24, 264, 'Floors', true, ''],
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

      {/* Lanes end within the figure, bordered, as in SPD's master figures. */}
      {['Groundworker', 'Bricklayer', 'CLT Fabricator', 'CLT Installer', 'Roofer'].map((name, i) => (
        <g key={name}>
          <rect x={160} y={34 + i * 52} width={566} height={52} fill={i % 2 ? '#f3f1ec' : '#faf9f7'} stroke="#e6e4e0" strokeWidth={1} />
          <text x={236} y={63 + i * 52} fontSize={8.5} fill="#999" textAnchor="end" fontStyle="italic">{name}</text>
        </g>
      ))}

      <text x={66} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Option space</text>
      <text x={470} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Process space, by skillset</text>

      {/* The option space framed, as the need is in Figure 1, level with the lanes. */}
      <rect x={0.5} y={34} width={132} height={260} rx={4} fill="#faf9f7" stroke="#ddd9d2" />

      {/* Specification tree */}
      <path d="M16,64 V237 H24 M16,91 H24 M16,129 H24" stroke="#aaa" strokeWidth={1} fill="none" />
      <path d="M32,140 V203 H40 M32,169 H40" stroke="#aaa" strokeWidth={1} fill="none" />
      <path d="M16,237 V275 H24" stroke="#dedede" strokeWidth={1} strokeDasharray="3 2" fill="none" />

      {/* Mappings: each of External Wall's alternatives reaches its own lane. */}
      <path d={mappingPath([104, 91], 136, [
        ...['Excavate', 'Pour Foundation'].map(l => ({ channelY: 44, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([120, 169], 142, [
        ...['Set Out', 'Lay Blockwork', 'Fix Wall Plate'].map(l => ({ channelY: 96, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([120, 203], 148, [
        { channelY: 148, box: box('Fabricate Panels') },
        ...['Fix Sole Plate', 'Erect Panels'].map(l => ({ channelY: 200, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      <path d={mappingPath([104, 237], 154, [
        ...['Erect Trusses', 'Tile'].map(l => ({ channelY: 252, box: box(l) })),
      ])} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />

      {/* Precedence within each lane */}
      {arrow('Excavate', 'Pour Foundation')}
      {arrow('Set Out', 'Lay Blockwork')}
      {arrow('Lay Blockwork', 'Fix Wall Plate')}
      {arrow('Fix Sole Plate', 'Erect Panels')}
      {arrow('Erect Trusses', 'Tile')}
      {arrow('Tile', 'First Fix', true)}

      {/* Products: the foundation to the first step of either variant, the fabricator's panels to the installer,
          either variant's walls to the roofer. */}
      <path d="M376,71 V112 H430 M376,112 V216 H430" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" />
      <line x1={420} y1={112} x2={430} y2={112} stroke="#157f8f" strokeWidth={1} markerEnd="url(#snPr)" />
      <line x1={420} y1={216} x2={430} y2={216} stroke="#157f8f" strokeWidth={1} markerEnd="url(#snPr)" />
      <text x={381} y={90} fontSize={7.5} fill="#157f8f" textAnchor="start">foundation</text>
      <path d="M512,164 H568 V203" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snPr)" />
      <text x={540} y={158} fontSize={7.5} fill="#157f8f" textAnchor="middle">panels</text>
      <path d="M664,123 V244 H472 V255" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snPr)" />
      <path d="M568,227 V244" stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" />
      <text x={670} y={180} fontSize={7.5} fill="#157f8f" textAnchor="start">walls, curing</text>
      <text x={562} y={240} fontSize={7.5} fill="#157f8f" textAnchor="end">walls</text>

      {/* Product crossing the process boundary: the specification in. */}
      <line {...specIn} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" markerEnd="url(#snPr)" />
      <text x={specIn.x1 + 6} y={specIn.y1 + 8} fontSize={7.5} fill="#157f8f" textAnchor="start">house need</text>

      {/* The two variants, each outlined in its own colour around its node and the steps it necessitates. */}
      {([['#4a78b5', [[36, 154, 88, 30], [426, 98, 284, 28]]], ['#b5603a', [[36, 188, 88, 30], [426, 149, 188, 82]]]] as [string, number[][]][]).map(([colour, rects]) =>
        rects.map(([x, y, w, h], i) => (
          <rect key={`${colour}${i}`} x={x} y={y} width={w} height={h} rx={5} fill="none" stroke={colour} strokeWidth={1.1} strokeDasharray="5 3" />
        )))}

      {specNodes.map(([x, y, label, faded, desc], i) => (
        <g key={`s${i}`}>
          <rect x={x} y={y} width={SW} height={22} rx={3} fill={faded ? '#f6f6f6' : '#efe9e0'} stroke={faded ? '#cfcfcf' : '#8a6d4a'} strokeWidth={1} strokeDasharray={faded ? '3 2' : undefined} />
          <text x={x + SW / 2} y={y + 14} fontSize={9} fill={faded ? '#bbb' : '#4a3c28'} textAnchor="middle">{label}</text>
          {/* A node with children sets its descriptors clear of the branch to them. */}
          {desc && <text x={label === 'External Wall' ? 38 : x + SW / 2} y={y + 31} fontSize={7} fill="#999" textAnchor={label === 'External Wall' ? 'start' : 'middle'} fontStyle="italic">{desc}</text>}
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

/** Worked example: one step of CltMasterFigure, Lay Blockwork, with its record overlaid by metric, in the
 *  conventions of TBP's attributed step. The node Masonry, with External Wall's descriptors, maps to the step. The
 *  record's rows are the crew, materials and tools of a delivery, each with the source its data comes from; its
 *  columns are the step's metrics, and each cell is what that row adds to the metric. Telematics, the signals plant
 *  gives while in use, is picked out in teal. The walls pass on, curing, to Fix Wall Plate. */
export function CltStepFigure() {
  const metrics = ['time', 'carbon', 'waste'];
  const mx = (i: number) => 350 + i * 62;
  // [context, source, telemetric, cells by metric]
  const rows: [string, string, boolean, string[]][] = [
    ['bricklayer', 'timesheet', false, ['hours', '', '']],
    ['blocks', 'delivery, EPD', false, ['', 'per block', 'delivered − laid']],
    ['mortar', 'delivery, EPD', false, ['', 'per tonne', 'mixed − used']],
    ['mixer', 'telematics', true, ['', 'fuel burnt', '']],
    ['telehandler', 'telematics', true, ['', 'fuel burnt', '']],
  ];
  const top = 28, h = 166, mid = top + h / 2;
  return (
    <svg viewBox="10 4 632 196" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        <marker id="snSa" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#157f8f" /></marker>
      </defs>
      <text x={75} y={18} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Need</text>
      <text x={350} y={18} fontSize={10} fill="#999" textAnchor="middle" fontStyle="italic">Process</text>

      {/* The node, with External Wall's descriptors */}
      <rect x={20} y={top} width={110} height={h} rx={3} fill="#efe9e0" stroke="#8a6d4a" strokeWidth={1} />
      <text x={75} y={45} fontSize={10} fill="#4a3c28" textAnchor="middle">Masonry</text>
      <rect x={30} y={54} width={90} height={54} rx={2} fill="#faf9f7" stroke="#d9d5ce" strokeWidth={1} />
      <text x={38} y={66} fontSize={8.5} fill="#999" fontStyle="italic">descriptors</text>
      <text x={38} y={81} fontSize={9.5} fill="#8a6d4a">length</text>
      <text x={38} y={95} fontSize={9.5} fill="#8a6d4a">height</text>
      <path d={`M130,${mid} H170`} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />

      {/* The step, its record overlaid by metric */}
      <rect x={170} y={top} width={360} height={h} rx={3} fill="#efe9e0" stroke="#8a6d4a" strokeWidth={1} />
      <text x={350} y={45} fontSize={10} fill="#4a3c28" textAnchor="middle">Lay Blockwork</text>
      <rect x={180} y={54} width={340} height={130} rx={2} fill="#faf9f7" stroke="#d9d5ce" strokeWidth={1} />
      <text x={188} y={66} fontSize={8.5} fill="#999" fontStyle="italic">record</text>
      <text x={188} y={84} fontSize={8} fill="#aaa" fontStyle="italic">context</text>
      <text x={252} y={84} fontSize={8} fill="#aaa" fontStyle="italic">source</text>
      {metrics.map((m, i) => (
        <text key={m} x={mx(i)} y={84} fontSize={9.5} fontWeight={600} fill="#444" textAnchor="middle">{m}</text>
      ))}
      <line x1={188} y1={90} x2={512} y2={90} stroke="#e2ded7" />
      <line x1={328} y1={72} x2={328} y2={178} stroke="#e2ded7" />
      {rows.map(([ctx, src, tele, cells], r) => {
        const y = 105 + r * 18;
        return (
          <g key={ctx}>
            <text x={188} y={y} fontSize={9.5} fill="#666">{ctx}</text>
            <text x={252} y={y} fontSize={9} fill={tele ? '#157f8f' : '#888'} fontStyle="italic">{src}</text>
            {cells.map((c, i) => (
              <text key={i} x={mx(i)} y={y} fontSize={c.length > 10 ? 8.5 : 9} fill={c ? '#444' : '#ccc'} textAnchor="middle">{c || '·'}</text>
            ))}
          </g>
        );
      })}

      {/* The output, passed on curing */}
      <path d={`M530,${mid} H556`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snSa)" />
      <text x={562} y={mid - 7} fontSize={8.5} fill="#999" fontStyle="italic">output</text>
      <text x={562} y={mid + 6} fontSize={9.5} fill="#4a3c28">walls, curing</text>
      <text x={562} y={mid + 19} fontSize={8.5} fill="#999">to Fix Wall Plate</text>
    </svg>
  );
}

/** Worked example: the forecast metrics of Lay Blockwork against the wall's length, at a set height, one line per
 *  metric and no y-axis, each line labelled with its values at either end. Left, with no context; right, reconciled
 *  for one delivery, its bricklayer, blocks and mixer, with the left's lines faded behind. Each metric keeps one
 *  scale across both panels, in its own band. Numbers are illustrative. */
export function CltForecastFigure() {
  const W = 230, TOP = 28, BAND = 40, BASE = TOP + 3 * BAND + 8, L0 = 4, L1 = 16, HEIGHT = 2.6;
  const area = (l: number) => l * HEIGHT;
  const thousands = (v: number) => Math.round(v).toLocaleString('en-GB');
  // [name, colour, max, format, no-context forecast, reconciled forecast], each a function of wall area
  const metrics: [string, string, number, (v: number) => string, (a: number) => number, (a: number) => number][] = [
    ['time', '#157f8f', 23, v => `${Math.round(v)} h`, a => 1 + 0.5 * a, a => 1 + 0.42 * a],
    ['carbon', '#3f6f9f', 960, v => `${thousands(Math.round(v / 10) * 10)} kg`, a => 22 * a, a => 19 * a],
    ['waste', '#6b4c9a', 25, v => `${Math.round(v)} blocks`, a => 4 + 0.35 * a, a => 5 + 0.45 * a],
  ];
  const panels = [
    { x0: 96, title: 'no context', reconciled: false },
    { x0: 470, title: 'this bricklayer, blocks and mixer', reconciled: true },
  ];
  return (
    <svg viewBox="0 0 766 188" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {metrics.map(([name], i) => (
        <text key={name} x={8} y={TOP + i * BAND + BAND / 2 + 3} fontSize={9} fill="#777" fontStyle="italic">{name}</text>
      ))}
      {panels.map(({ x0, title, reconciled }) => {
        const px = (l: number) => x0 + ((l - L0) / (L1 - L0)) * W;
        return (
          <g key={title}>
            <text x={x0 + W / 2} y={14} fontSize={9.5} fill="#777" textAnchor="middle" fontStyle="italic">{title}</text>
            <line x1={x0} y1={BASE} x2={x0 + W} y2={BASE} stroke="#999" />
            {[4, 10, 16].map(l => <text key={l} x={px(l)} y={BASE + 12} fontSize={8.5} fill="#777" textAnchor="middle">{l}</text>)}
            <text x={x0 + W / 2} y={BASE + 27} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">wall length (m), at {HEIGHT} m high</text>
            {metrics.map(([name, colour, max, fmt, general, own], i) => {
              const py = (v: number) => TOP + (i + 1) * BAND - 4 - (v / max) * (BAND - 10);
              const line = (f: (a: number) => number) => [px(L0), py(f(area(L0))), px(L1), py(f(area(L1)))];
              const [ax, ay, bx, by] = line(reconciled ? own : general);
              const f = reconciled ? own : general;
              return (
                <g key={name}>
                  {reconciled && (() => {
                    const [gx, gy, hx, hy] = line(general);
                    return <line x1={gx} y1={gy} x2={hx} y2={hy} stroke="#c8c8c8" strokeWidth={1.2} strokeDasharray="4 3" />;
                  })()}
                  <line x1={ax} y1={ay} x2={bx} y2={by} stroke={colour} strokeWidth={1.7} />
                  <text x={ax - 6} y={ay + 3} fontSize={8.5} fill={colour} textAnchor="end">{fmt(f(area(L0)))}</text>
                  <text x={bx + 6} y={by + 3} fontSize={8.5} fill={colour}>{fmt(f(area(L1)))}</text>
                </g>
              );
            })}
          </g>
        );
      })}
    </svg>
  );
}

/** Worked example: an idealised fragment of a large language model's option space (left) mapped to its process
 *  space by skillset (right), in the conventions of CltMasterFigure. The model's size, corpus and tokens are root
 *  descriptors, necessitating curation and filtering, and its access, open weights or an interface, sets how it is
 *  released; the architecture necessitates pretraining; post-training holds instruction, preference and
 *  reinforcement tuning. Six skillsets: data, pretraining, post-training, annotators (demonstrations and
 *  preferences), testers (graders for known outcomes, and benchmark testing) and publication. The capabilities
 *  required, safety among them, shape curation, the graders and the testing. A step receiving a product from
 *  another lane sits in the column of the step it comes from, as in SPD's master figures. */
export function LlmMasterFigure() {
  const W = 80, H = 22, SW = 80, LANE = 60, LT = 34;
  const laneY = (i: number) => LT + i * LANE + LANE / 2;
  // [center x, center y, label, faded]
  const steps: [number, number, string, boolean][] = [
    [280, laneY(0), 'Curate', false],
    [376, laneY(0), 'Filter', false],
    [376, laneY(1), 'Train Tokenizer', false],
    [472, laneY(1), 'Pretrain', false],
    [472, laneY(2), 'Instruction Tune', false],
    [568, laneY(2), 'Preference Tune', false],
    [664, laneY(2), 'Reinforce', false],
    [376, laneY(3), 'Write Demonstrations', false],
    [472, laneY(3), 'Collect Preferences', false],
    [664, laneY(4), 'Build Graders', false],
    [760, laneY(4), 'Benchmark Testing', false],
    [760, laneY(5), 'Release', false],
  ];
  const box = (label: string): Box => {
    const [cx, cy] = steps.find(s => s[2] === label)!;
    return { cx, cy, w: W, h: H };
  };
  // [x, y, label, faded, descriptors]
  const specNodes: [number, number, string, boolean, string][] = [
    [8, 42, 'Model', false, 'parameters, corpus, tokens, access'],
    [24, 89, 'Tokenizer', false, 'vocabulary'],
    [24, 136, 'Architecture', false, 'layers, width'],
    [24, 183, 'Post-training', false, ''],
    [40, 230, 'Instruction', false, ''],
    [40, 270, 'Preference', false, ''],
    [40, 310, 'Reinforcement', false, ''],
    [24, 352, 'Capabilities', false, 'domains, languages, safety'],
  ];
  const specIn = terminalIn(box('Curate'));
  const modelOut = terminalOut(box('Release'));
  const pre = '#8a6d4a';
  const arrow = (from: string, to: string) => {
    const a = box(from), b = box(to);
    return <line x1={a.cx + W / 2} y1={a.cy} x2={b.cx - W / 2 - 2} y2={b.cy} stroke={pre} strokeWidth={1.2} markerEnd="url(#snLPa)" />;
  };
  // [label, channel y] for each step a node necessitates
  const map = (from: [number, number], trunk: number, targets: [string, number][]) => (
    <path d={mappingPath(from, trunk, targets.map(([l, channelY]) => ({ channelY, box: box(l) })))} stroke="#999" strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
  );
  return (
    <svg viewBox="0 0 850 420" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        <marker id="snLPa" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#8a6d4a" /></marker>
        <marker id="snLPr" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#157f8f" /></marker>
      </defs>

      {/* Lanes end within the figure, bordered, as in SPD's master figures. */}
      {/* Skillsets named as roles, each label wrapped to its own lines. */}
      {[['Data', 'Engineer'], ['Pretraining', 'Engineer'], ['Post-training', 'Engineer'], ['Annotator'], ['Evaluator'], ['Release', 'Engineer']].map((lines, i) => (
        <g key={lines.join(' ')}>
          <rect x={160} y={LT + i * LANE} width={680} height={LANE} fill={i % 2 ? '#f3f1ec' : '#faf9f7'} stroke="#e6e4e0" strokeWidth={1} />
          <text y={laneY(i) + 3 - (lines.length - 1) * 5} fontSize={8.5} fill="#999" textAnchor="end" fontStyle="italic">
            {lines.map((l, j) => <tspan key={l} x={236} dy={j ? 10 : 0}>{l}</tspan>)}
          </text>
        </g>
      ))}

      <text x={63} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Option space</text>
      <text x={560} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Process space, by skillset</text>

      {/* The option space framed, as the need is in Figure 1, level with the lanes. */}
      <rect x={0.5} y={LT} width={126} height={6 * LANE} rx={4} fill="#faf9f7" stroke="#ddd9d2" />

      {/* Specification tree */}
      <path d="M16,64 V363 H24 M16,100 H24 M16,147 H24 M16,194 H24" stroke="#aaa" strokeWidth={1} fill="none" />
      <path d="M32,205 V321 H40 M32,241 H40 M32,281 H40" stroke="#aaa" strokeWidth={1} fill="none" />

      {/* Mappings: each node to the steps it necessitates, in channels of their own within each lane, so each
          node's reach stays legible. */}
      {map([88, 53], 130, [['Curate', 42], ['Filter', 42]])}
      {map([104, 100], 134, [['Train Tokenizer', 99]])}
      {map([104, 147], 138, [['Pretrain', 103]])}
      {map([120, 241], 142, [['Instruction Tune', 159], ['Write Demonstrations', 219]])}
      {map([120, 281], 146, [['Preference Tune', 163], ['Collect Preferences', 223]])}
      {map([120, 321], 150, [['Reinforce', 167], ['Build Graders', 279]])}
      {map([104, 363], 158, [['Curate', 49], ['Build Graders', 283], ['Benchmark Testing', 283]])}
      {map([88, 53], 154, [['Release', 342]])}

      {/* Precedence within each lane */}
      {arrow('Curate', 'Filter')}
      {arrow('Train Tokenizer', 'Pretrain')}
      {arrow('Instruction Tune', 'Preference Tune')}
      {arrow('Preference Tune', 'Reinforce')}

      {/* Products between lanes: the corpus to pretraining, the tester's preferences and graders up to the tuning
          that uses them, the tuned model down to the benchmark and the evaluated model to release. */}
      {/* The corpus to the tokenizer and on to pretraining, which also receives the tokenizer. */}
      <path d={`M376,${laneY(0) + 11} V${laneY(1) - 13} M376,90 H472 V${laneY(1) - 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" />
      <line x1={376} y1={laneY(1) - 15} x2={376} y2={laneY(1) - 13} stroke="#157f8f" markerEnd="url(#snLPr)" />
      <line x1={472} y1={laneY(1) - 15} x2={472} y2={laneY(1) - 13} stroke="#157f8f" markerEnd="url(#snLPr)" />
      <text x={424} y={86} fontSize={7.5} fill="#157f8f" textAnchor="middle">corpus</text>
      {/* The base model to post-training; the annotators' demonstrations and preferences up to the tuning that
          uses them, and the outputs they compare down from it; the testers' graders up to reinforcement. */}
      <path d={`M472,${laneY(1) + 11} V${laneY(2) - 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={478} y={laneY(1) + 33} fontSize={7.5} fill="#157f8f" textAnchor="start">base model</text>
      <path d={`M376,${laneY(3) - 11} V${laneY(2)} H430`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={382} y={laneY(2) + 28} fontSize={7.5} fill="#157f8f" textAnchor="start">demonstrations</text>
      <path d={`M472,${laneY(2) + 11} V${laneY(3) - 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={478} y={laneY(2) + 33} fontSize={7.5} fill="#157f8f" textAnchor="start">outputs</text>
      <path d={`M512,${laneY(3)} H568 V${laneY(2) + 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={540} y={laneY(3) - 4} fontSize={7.5} fill="#157f8f" textAnchor="middle">preferences</text>
      <path d={`M416,${laneY(0)} H616 V${laneY(4)} H622`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={520} y={laneY(0) - 4} fontSize={7.5} fill="#157f8f" textAnchor="middle">problems</text>
      <path d={`M664,${laneY(4) - 11} V${laneY(2) + 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={670} y={laneY(3) + 3} fontSize={7.5} fill="#157f8f" textAnchor="start">graders</text>
      <path d={`M704,${laneY(2)} H760 V${laneY(4) - 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={732} y={laneY(2) - 5} fontSize={7.5} fill="#157f8f" textAnchor="middle">tuned model</text>
      <path d={`M760,${laneY(4) + 11} V${laneY(5) - 13}`} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" fill="none" markerEnd="url(#snLPr)" />
      <text x={766} y={laneY(4) + 33} fontSize={7.5} fill="#157f8f" textAnchor="start">evaluated model</text>

      {/* Product crossing the process boundary: the released model out, to be the material of further fine-tunes. */}
      <line {...modelOut} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" markerEnd="url(#snLPr)" />
      <text x={modelOut.x1 + 6} y={modelOut.y2 - 4} fontSize={7.5} fill="#157f8f" textAnchor="start">released model</text>

      {/* Product crossing the process boundary: the specification in. */}
      <line {...specIn} stroke="#157f8f" strokeWidth={1} strokeDasharray="4 2" markerEnd="url(#snLPr)" />
      <text x={specIn.x1 + 6} y={specIn.y1 + 8} fontSize={7.5} fill="#157f8f" textAnchor="start">model need</text>

      {specNodes.map(([x, y, label, faded, desc], i) => (
        <g key={`s${i}`}>
          <rect x={x} y={y} width={SW} height={22} rx={3} fill={faded ? '#f6f6f6' : '#efe9e0'} stroke={faded ? '#cfcfcf' : '#8a6d4a'} strokeWidth={1} strokeDasharray={faded ? '3 2' : undefined} />
          <text x={x + SW / 2} y={y + 14} fontSize={9} fill={faded ? '#bbb' : '#4a3c28'} textAnchor="middle">{label}</text>
          {/* A node with children sets its descriptors clear of the branch to them. */}
          {desc && <text x={label === 'Model' ? 20 : x + SW / 2} y={y + 31} fontSize={label === 'Model' ? 6.5 : 7} fill="#999" textAnchor={label === 'Model' ? 'start' : 'middle'} fontStyle="italic">{desc}</text>}
        </g>
      ))}

      {steps.map(([cx, cy, label, faded], i) => (
        <g key={`p${i}`}>
          <rect x={cx - W / 2} y={cy - H / 2} width={W} height={H} rx={3} fill={faded ? '#f6f6f6' : '#efe9e0'} stroke={faded ? '#cfcfcf' : '#8a6d4a'} strokeWidth={1} strokeDasharray={faded ? '3 2' : undefined} />
          <text x={cx} y={cy + 3} fontSize={label.length > 16 ? 7.5 : 9} fill={faded ? '#bbb' : '#4a3c28'} textAnchor="middle">{label}</text>
        </g>
      ))}
    </svg>
  );
}

/** Worked example: the developer's and the public's priorities over the same model, and their combination, each
 *  party 0.5. Each point is a way of doing Pretrain, scored by its forecasts under each party's priorities. The Pareto
 *  frontier joins the ways neither party can improve on without the other losing; each party's best lies at an end
 *  of it, and the combined score picks between. Numbers are illustrative. */
export function LlmPrioritiesFigure() {
  const X0 = 330, X1 = 710, TOP = 30, BASE = 206, LO = 0.2;
  const px = (a: number) => X0 + (a - LO) * (X1 - X0) / (1 - LO);
  const py = (s: number) => BASE - (s - LO) * (BASE - TOP) / (1 - LO);
  // [public's score, developer's score]; the frontier first, in order along it
  const frontier: [number, number][] = [[0.3, 0.92], [0.45, 0.88], [0.62, 0.78], [0.68, 0.7], [0.78, 0.57], [0.86, 0.42], [0.92, 0.28]];
  const inner: [number, number][] = [
    [0.25, 0.7], [0.35, 0.6], [0.4, 0.78], [0.5, 0.55], [0.55, 0.68], [0.6, 0.45], [0.7, 0.5], [0.75, 0.35],
    [0.45, 0.4], [0.65, 0.6], [0.72, 0.25], [0.3, 0.5],
  ];
  // The agent in each combination, in the same order; an agent's combinations cluster
  const frontierAgent = ['A', 'B', 'C', 'C', 'D', 'E', 'E'];
  const innerAgent = ['A', 'B', 'A', 'D', 'B', 'D', 'D', 'E', 'D', 'C', 'E', 'A'];
  // Lines of equal combined score, where the public's and developer's scores sum to twice it
  const bands = [0.6, 0.65, 0.7].map(c => {
    const a0 = Math.max(LO, 2 * c - 1), a1 = Math.min(1, 2 * c - LO);
    return { c, x0: px(a0), y0: py(2 * c - a0), x1: px(a1), y1: py(2 * c - a1) };
  });
  const DEV = '#5b7fa6', PUB = '#4f7f4f', BAR = 280;
  // The combined score averages the two, each party 0.5; the combined point is where it is highest.
  const [ca, cs] = frontier[2];
  const ends: [[number, number], string, 'start' | 'end', string][] = [
    [frontier[0], 'developer’s best', 'start', DEV],
    [frontier[2], `resolved, ${((ca + cs) / 2).toFixed(2)}`, 'start', BROWN],
    [frontier[6], 'public’s best', 'end', PUB],
  ];
  // [metric, developer's weight, public's weight]; each set sums to 1, and the combination weights each set 0.5
  const weights: [string, number, number][] = [
    ['capability', 0.35, 0.15], ['cost', 0.2, 0.1], ['time', 0.15, 0.05], ['alignment', 0.2, 0.5], ['energy', 0.1, 0.2],
  ];
  return (
    <svg viewBox="0 0 730 238" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {/* The two sets of priorities and their combination, framed as the query is in Figure 1. */}
      <rect x={1} y={22} width={240} height={192} rx={4} fill="#faf9f7" stroke="#ddd9d2" />
      {/* Legend: each party's weights as a bar, the combination as a tick with its value. */}
      <rect x={14} y={32} width={9} height={8} fill={DEV} />
      <text x={27} y={39.5} fontSize={8.5} fill="#666">developer</text>
      <rect x={72} y={32} width={9} height={8} fill={PUB} />
      <text x={85} y={39.5} fontSize={8.5} fill="#666">public</text>
      <line x1={120} y1={30} x2={120} y2={42} stroke={BROWN} strokeWidth={1.5} />
      <text x={125} y={39.5} fontSize={8.5} fill="#666">resolved (each party 0.5)</text>
      {weights.map(([m, d, p], i) => {
        const y = 52 + i * 28, c = (d + p) / 2;
        return (
          <g key={m}>
            <text x={62} y={y + 11} fontSize={9} fill="#4a3c28" textAnchor="end">{m}</text>
            <rect x={68} y={y} width={d * BAR} height={8} fill={DEV} />
            <rect x={68} y={y + 9} width={p * BAR} height={8} fill={PUB} />
            <line x1={68 + c * BAR} y1={y - 3} x2={68 + c * BAR} y2={y + 20} stroke={BROWN} strokeWidth={1.5} />
            <text x={232} y={y + 11} fontSize={8.5} fill={BROWN} textAnchor="end">{c.toFixed(2).replace(/0$/, '')}</text>
          </g>
        );
      })}
      {/* The axis of each metric's share of the priorities. */}
      <line x1={68} y1={190} x2={68 + 0.5 * BAR} y2={190} stroke="#999" />
      {[0, 0.1, 0.2, 0.3, 0.4, 0.5].map(t => (
        <g key={t}>
          <line x1={68 + t * BAR} y1={190} x2={68 + t * BAR} y2={193} stroke="#999" />
          <text x={68 + t * BAR} y={202} fontSize={8} fill="#777" textAnchor="middle">{t}</text>
        </g>
      ))}

      {/* The ways of doing Pretrain, each scored under each party's priorities. */}
      <text x={(X0 + X1) / 2} y={16} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">Ways of doing Pretrain</text>
      <path d={`M${X0},${TOP} V${BASE} H${X1}`} stroke="#999" fill="none" />
      {[0.2, 0.4, 0.6, 0.8, 1].map(a => <text key={a} x={px(a)} y={BASE + 12} fontSize={8.5} fill="#777" textAnchor="middle">{a.toFixed(1)}</text>)}
      {[0.2, 0.4, 0.6, 0.8, 1].map(s => <text key={s} x={X0 - 5} y={py(s) + 3} fontSize={8.5} fill="#777" textAnchor="end">{s.toFixed(1)}</text>)}
      <text x={(X0 + X1) / 2} y={BASE + 27} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">public&rsquo;s score</text>
      <text transform={`translate(${X0 - 26},${(TOP + BASE) / 2}) rotate(-90)`} fontSize={9} fill="#777" textAnchor="middle" fontStyle="italic">developer&rsquo;s score</text>
      <path d={`M${frontier.map(([a, s]) => `${px(a)},${py(s)}`).join(' L')}`} stroke={BROWN} strokeWidth={1.2} fill="none" />
      {bands.map(({ c, x0, y0, x1, y1 }) => (
        <g key={c}>
          <line x1={x0} y1={y0} x2={x1} y2={y1} stroke="#bbb" strokeWidth={0.8} strokeDasharray="3 3" />
          <text x={x1 - 3} y={y1 - 3} fontSize={7} fill="#999" textAnchor="end">{c.toFixed(2)}</text>
        </g>
      ))}
      {inner.map(([a, s], i) => <circle key={`i${i}`} cx={px(a)} cy={py(s)} r={2.8} fill="#fff" stroke="#bbb" />)}
      {frontier.map(([a, s], i) => <circle key={`f${i}`} cx={px(a)} cy={py(s)} r={2.8} fill={BROWN} />)}
      {[...frontier.map((p, i) => [p, frontierAgent[i]] as const), ...inner.map((p, i) => [p, innerAgent[i]] as const)].map(([[a, s], agent], i) => (
        <text key={`a${i}`} x={px(a) - 4} y={py(s) + 9} fontSize={7} fill="#555" textAnchor="end">{agent}</text>
      ))}
      {ends.map(([[a, s], label, anchor, colour]) => (
        <g key={label}>
          <circle cx={px(a)} cy={py(s)} r={6} fill="none" stroke={colour} strokeWidth={colour === BROWN ? 1.2 : 2} />
          {/* A leader from the ring out to its label. */}
          <line x1={px(a) + (anchor === 'start' ? 4.5 : -4.5)} y1={py(s) - 4.5} x2={px(a) + (anchor === 'start' ? 15 : -15)} y2={py(s) - 12} stroke={colour} strokeWidth={0.8} />
          <text x={px(a) + (anchor === 'start' ? 17 : -17)} y={py(s) - 13} fontSize={8} fill={colour} fontStyle="italic" textAnchor={anchor}>{label}</text>
        </g>
      ))}
    </svg>
  );
}

/** Worked example: Filter set out by its agent. The data engineer whose filtering the trace links to alignment
 *  further down the lineage sets out the step as a finer process of their own, within the same skillset, so others
 *  can adopt it. */
export function LlmAuthoringFigure() {
  const W = 80, H = 22, AUTH = '#4f7f4f';
  const prod = { stroke: '#157f8f', strokeWidth: 1, strokeDasharray: '4 2', fill: 'none', markerEnd: 'url(#snAr)' };
  const stepBox = (cx: number, cy: number, label: string) => (
    <g key={label}>
      <rect x={cx - W / 2} y={cy - H / 2} width={W} height={H} rx={3} fill="#efe9e0" stroke={BROWN} />
      <text x={cx} y={cy + 3} fontSize={label.length > 14 ? 8 : 9} fill="#4a3c28" textAnchor="middle">{label}</text>
    </g>
  );
  const arrow = (x1: number, x2: number, y: number) => (
    <line x1={x1 + W / 2} y1={y} x2={x2 - W / 2 - 2} y2={y} stroke={BROWN} strokeWidth={1.2} markerEnd="url(#snAa)" />
  );
  const lane = (y: number, h: number) => (
    <>
      <rect x={10} y={y} width={700} height={h} fill="#faf9f7" stroke="#e6e4e0" />
      <text y={y + h / 2 - 2} fontSize={8.5} fill="#999" textAnchor="end" fontStyle="italic">
        <tspan x={86}>Data</tspan><tspan x={86} dy={10}>Engineer</tspan>
      </text>
    </>
  );
  const sub = ['Deduplicate', 'Score Quality', 'Match Blocklist', 'Classify Flagged'];
  const subX = (i: number) => 150 + i * 96;
  return (
    <svg viewBox="0 0 730 172" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        <marker id="snAa" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill={BROWN} /></marker>
        <marker id="snAr" markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#157f8f" /></marker>
      </defs>

      {/* The step as it stands in the master. */}
      {lane(10, 52)}
      {stepBox(150, 36, 'Curate')}
      {stepBox(246, 36, 'Filter')}
      {arrow(150, 246, 36)}
      <line x1={286} y1={36} x2={380} y2={36} {...prod} />
      <text x={333} y={31} fontSize={7.5} fill="#157f8f" textAnchor="middle">corpus</text>
      <rect x={202} y={21} width={88} height={30} rx={5} fill="none" stroke={AUTH} strokeWidth={1.1} strokeDasharray="5 3" />

      {/* The step set out as a finer process by its agent. */}
      <path d="M202,51 L10,100 M290,51 L710,100" stroke={AUTH} strokeWidth={0.8} strokeDasharray="3 2" fill="none" />
      {lane(100, 62)}
      <rect x={10} y={100} width={700} height={62} fill="none" stroke={AUTH} strokeWidth={1.1} strokeDasharray="5 3" />
      <text x={704} y={112} fontSize={8} fill={AUTH} textAnchor="end" fontStyle="italic">Filter, set out by its agent</text>
      {sub.map((l, i) => stepBox(subX(i), 134, l))}
      {sub.slice(1).map((l, i) => <g key={l}>{arrow(subX(i), subX(i + 1), 134)}</g>)}
      <line x1={subX(3) + W / 2} y1={134} x2={subX(3) + W / 2 + 90} y2={134} {...prod} />
      <text x={subX(3) + W / 2 + 45} y={129} fontSize={7.5} fill="#157f8f" textAnchor="middle">corpus</text>
    </svg>
  );
}

/** The cake's master process of Figure 1 drawn in layers, as a network: each step one layer after the furthest of
 *  the steps it follows, the need's nodes as the inputs and the cake as the output. `mini` draws it unlabelled, for
 *  shrinking into Figure 1; its lines keep their width on screen. Spans x 8 to 780, y 18 to 258. */
function Layers({ mini = false }: { mini?: boolean }) {
  const W = 72, H = 20, COL = 96, X0 = 52, NEED_X = 52;
  const ns = mini ? { vectorEffect: 'non-scaling-stroke' as const } : {};
  const colX = (layer: number) => X0 + layer * COL;     // layer 0 holds the need's nodes
  // [layer, y, label, state]
  const steps: [number, number, string, State][] = [
    [1, 50, 'Mix', 'chosen'], [1, 110, 'Whip', 'chosen'], [1, 170, 'Roll', 'off'],
    [2, 50, 'Bake', 'chosen'],
    [3, 50, 'Cool', 'chosen'],
    [4, 110, 'Spread', 'chosen'], [4, 170, 'Drape', 'off'],
    [5, 150, 'Place Fruit', 'chosen'],
    [6, 210, 'Place Candles', 'off'],
  ];
  const box = (label: string): Box => {
    const [layer, cy] = steps.find(s => s[2] === label)!;
    return { cx: colX(layer), cy, w: W, h: H };
  };
  const state = (label: string) => steps.find(s => s[2] === label)![3];
  const arc = (from: string, to: string, product = false) => {
    const a = box(from), b = box(to), s = state(to) === 'off' || state(from) === 'off' ? 'off' : 'chosen';
    const colour = s === 'off' ? OFF : product ? '#157f8f' : BROWN;
    return <line key={`${from}-${to}`} x1={a.cx + W / 2} y1={a.cy} x2={b.cx - W / 2 - 2} y2={b.cy} stroke={colour}
                 strokeWidth={mini ? 0.8 : 1.2} strokeDasharray={s === 'off' ? '3 2' : product ? '4 2' : undefined} {...ns}
                 markerEnd={mini ? undefined : `url(#snL${s === 'off' ? 'F' : product ? 'r' : 'a'})`} />;
  };
  // The need's nodes calling for steps: [y, label, state, trunk x, targets with their channel y]
  const needs: [number, string, State, number, [string, number][]][] = [
    [50, 'Sponge', 'chosen', 96, [['Mix', 30], ['Bake', 30], ['Cool', 30]]],
    [110, 'Buttercream', 'chosen', 100, [['Whip', 90], ['Spread', 90]]],
    [170, 'Fondant', 'off', 104, [['Roll', 150], ['Drape', 150]]],
    [210, 'Fruit', 'chosen', 108, [['Place Fruit', 132]]],
    [240, 'Candles', 'off', 112, [['Place Candles', 192]]],
  ];
  const cake = box('Place Fruit');
  return (
    <g>
      {/* The layers: the need's nodes as inputs, then the steps, one column a layer. */}
      {[0, 1, 2, 3, 4, 5, 6].map(l => (
        <g key={l}>
          <rect x={colX(l) - COL / 2 + 2} y={18} width={COL - 4} height={240} fill={l % 2 ? '#faf9f7' : '#f3f1ec'} />
          {!mini && <text x={colX(l)} y={12} fontSize={8.5} fill="#999" textAnchor="middle" fontStyle="italic">{l ? `Layer ${l}` : 'Need'}</text>}
        </g>
      ))}

      {/* Mappings: each node of the need to the steps it calls for, as in Figure 1. */}
      {needs.map(([y, label, s, trunk, targets]) => (
        <path key={label} d={mappingPath([NEED_X + 42, y], trunk, targets.map(([l, channelY]) => ({ channelY, box: box(l) })))}
              stroke={s === 'off' ? '#dedede' : '#999'} strokeWidth={0.8} strokeDasharray={mini ? '2 1.5' : '3 2'} fill="none" {...ns} />
      ))}

      {/* Arcs between steps: precedence within a skillset, products between skillsets (dashed). */}
      {arc('Mix', 'Bake')}
      {arc('Bake', 'Cool')}
      {arc('Whip', 'Spread')}
      {arc('Roll', 'Drape')}
      {arc('Cool', 'Spread', true)}
      {arc('Cool', 'Drape', true)}
      {arc('Spread', 'Place Fruit', true)}
      {arc('Drape', 'Place Fruit', true)}
      {arc('Place Fruit', 'Place Candles')}
      {!mini && <text x={398} y={74} fontSize={7.5} fill="#157f8f" textAnchor="middle">sponge</text>}
      {!mini && <text x={486} y={122} fontSize={7.5} fill="#157f8f">topped</text>}
      <line x1={cake.cx + W / 2} y1={cake.cy} x2={748} y2={cake.cy} stroke="#157f8f" strokeWidth={mini ? 0.8 : 1} strokeDasharray="4 2" {...ns}
            markerEnd={mini ? undefined : 'url(#snLr)'} />
      {!mini && <text x={758} y={cake.cy + 3} fontSize={8.5} fill="#157f8f">cake</text>}

      {needs.map(([y, label, s]) => (
        <g key={label}>
          <rect x={NEED_X - 42} y={y - 9} width={84} height={18} rx={3} fill={fill(s)} stroke={line(s)} strokeDasharray={dash(s)}
                strokeWidth={mini ? 0.6 : 1} {...ns} />
          {!mini && <text x={NEED_X} y={y + 3.5} fontSize={9} fill={text(s)} textAnchor="middle">{label}</text>}
        </g>
      ))}
      {steps.map(([layer, cy, label, s]) => (
        <g key={label}>
          <rect x={colX(layer) - W / 2} y={cy - H / 2} width={W} height={H} rx={3} fill={fill(s)} stroke={line(s)}
                strokeWidth={mini ? 0.6 : label === 'Spread' ? 2 : 1} strokeDasharray={dash(s)} {...ns} />
          {!mini && <text x={colX(layer)} y={cy + 3} fontSize={label.length > 11 ? 8 : 9} fill={text(s)} textAnchor="middle">{label}</text>}
        </g>
      ))}
    </g>
  );
}

/** The cake's master process in layers, as a network, in full (Appendix A). */
export function LayersFigure() {
  return (
    <svg viewBox="0 0 780 262" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      <defs>
        {([['snLa', BROWN], ['snLF', OFF], ['snLr', '#157f8f']] as const).map(([mid, colour]) => (
          <marker key={mid} id={mid} markerWidth="7" markerHeight="7" refX="5.5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill={colour} /></marker>
        ))}
      </defs>
      <Layers />
    </svg>
  );
}

/** A step's weights in three dimensions: the network on the floor, Spread with its two inputs, the sponge's diameter (a
 *  descriptor of the need) and the dome of the sponge it draws on from Cool; height is minutes of Spread's time. Each
 *  input's ribbon rises from the floor to its share of Spread's time, its weight times its value, and the shares stack
 *  with the fit's constant into Spread's forecast, its likely range beside it. */

export function WeightsFigure() {
  const BLUE = '#3f6f9f', K = 11;                        // K: pixels per minute
  // The floor, (u across, v into the page, z up) drawn obliquely.
  const P = (u: number, v: number, z = 0): [number, number] => [70 + u + 0.6 * v, 262 - 0.42 * v - z * K];
  const pt = (q: [number, number]) => q.map(n => n.toFixed(1)).join(',');
  const poly = (qs: [number, number][]) => qs.map(pt).join(' ');
  const SPREAD: [number, number] = [330, 80];
  // [floor position, name, what it gives, colour, weight, share of Spread's time in minutes]
  const inputs: [[number, number], string, string, string, string, number][] = [
    [[40, 150], 'Need: sponge', 'diameter 20 cm', BROWN, '0.4 min per cm', 8],
    [[40, 10], 'Cool', 'sponge, dome 5 mm', BLUE, '0.6 min per mm', 3],
  ];
  const BASE = 2;                                        // the fit's constant, in minutes
  const stack = [BASE, ...inputs.map(x => x[5])];
  const top = (k: number) => stack.slice(0, k + 1).reduce((a, b) => a + b, 0);
  const [su, sv] = SPREAD;
  const COL = 7;                                         // half the column's width, in floor units
  return (
    <svg viewBox="0 0 640 300" style={{ width: '100%', height: 'auto', display: 'block', margin: '0.5rem auto' }}>
      {/* The floor: the network. */}
      <polygon points={poly([P(0, 0), P(450, 0), P(450, 170), P(0, 170)])} fill="#f6f3ee" stroke="#d8d0c2" />
      {inputs.map(([[u, v], name, gives], i) => (
        <g key={name}>
          <line x1={P(u + 30, v)[0]} y1={P(u + 30, v)[1]} x2={P(su - COL, sv)[0]} y2={P(su - COL, sv)[1]}
                stroke="#b9ad99" strokeDasharray={i === 0 ? '3 2' : undefined} />
          <rect x={P(u - 30, v)[0]} y={P(u - 30, v)[1] - 9} width={66} height={18} rx={2} fill="#e3d6c3" stroke={BROWN} />
          <text x={P(u, v)[0] + 3} y={P(u, v)[1] + 3} fontSize={8.5} fill="#4a3c28" textAnchor="middle">{name}</text>
          <text x={P(u, v)[0] + 3} y={P(u, v)[1] + 20} fontSize={8} fill="#777" textAnchor="middle" fontStyle="italic">{gives}</text>
        </g>
      ))}
      <rect x={P(su, sv)[0] - 26} y={P(su, sv)[1] + 4} width={52} height={16} rx={2} fill="#e3d6c3" stroke={BROWN} />
      <text x={P(su, sv)[0]} y={P(su, sv)[1] + 15} fontSize={8.5} fill="#4a3c28" textAnchor="middle">Spread</text>

      {/* Each input's ribbon, from the floor to its share of Spread's time. */}
      {inputs.map(([[u, v], name, , colour, weight], i) => {
        const lo = top(i), hi = top(i + 1);
        const from = P(u + 30, v), edge = P(su - COL, sv, i === 0 ? hi : lo);   // the back ribbon's top edge, the front one's lower
        const t = i === 0 ? 0.3 : 0.55;
        return (
          <g key={name}>
            <polygon points={poly([from, P(su - COL, sv, lo), P(su - COL, sv, hi)])} fill={colour} opacity={0.28} />
            <text x={from[0] + t * (edge[0] - from[0])} y={from[1] + t * (edge[1] - from[1]) + (i === 0 ? -7 : 14)}
                  fontSize={8.5} fill={colour} textAnchor="middle">{weight}</text>
          </g>
        );
      })}

      {/* Spread's time: the constant and the inputs' shares, stacked. */}
      {stack.map((_, k) => {
        const lo = k ? top(k - 1) : 0, hi = top(k);
        const colour = k ? inputs[k - 1][3] : '#bbb';
        return <polygon key={k} points={poly([P(su - COL, sv, lo), P(su + COL, sv, lo), P(su + COL, sv, hi), P(su - COL, sv, hi)])}
                        fill={colour} opacity={k ? 0.75 : 0.5} stroke="#fff" strokeWidth={0.5} />;
      })}
      <text x={P(su + COL, sv, BASE / 2)[0] + 5} y={P(su + COL, sv, BASE / 2)[1] + 3} fontSize={8} fill="#777">constant 2</text>

      {/* The forecast's likely range, and its median. */}
      <line x1={P(su + 22, sv, 11)[0]} y1={P(su + 22, sv, 11)[1]} x2={P(su + 22, sv, 15)[0]} y2={P(su + 22, sv, 15)[1]}
            stroke={BROWN} strokeWidth={5} opacity={0.3} />
      <line x1={P(su + 16, sv, 13)[0]} y1={P(su + 16, sv, 13)[1]} x2={P(su + 28, sv, 13)[0]} y2={P(su + 28, sv, 13)[1]}
            stroke={BROWN} strokeWidth={1.5} />
      <text x={P(su + 34, sv, 13)[0]} y={P(su + 34, sv, 13)[1] + 3} fontSize={8.5} fill="#4a3c28">Spread, 13 min</text>
      <text x={P(su + 34, sv, 13)[0]} y={P(su + 34, sv, 13)[1] + 14} fontSize={8} fill="#777" fontStyle="italic">likely 11 to 15</text>

      {/* The height axis, in minutes, at Spread's depth so its heights read against it. */}
      <line x1={P(su + 130, sv)[0]} y1={P(su + 130, sv)[1]} x2={P(su + 130, sv, 16)[0]} y2={P(su + 130, sv, 16)[1]} stroke="#999" />
      {[0, 5, 10, 15].map(z => (
        <g key={z}>
          <line x1={P(su + 130, sv, z)[0] - 3} y1={P(su + 130, sv, z)[1]} x2={P(su + 130, sv, z)[0]} y2={P(su + 130, sv, z)[1]} stroke="#999" />
          <text x={P(su + 130, sv, z)[0] + 5} y={P(su + 130, sv, z)[1] + 3} fontSize={8} fill="#777">{z}</text>
        </g>
      ))}
      <text x={P(su + 130, sv, 16)[0]} y={P(su + 130, sv, 16)[1] - 6} fontSize={8.5} fill="#777" textAnchor="middle" fontStyle="italic">min</text>
    </svg>
  );
}
