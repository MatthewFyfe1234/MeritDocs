import { mappingPath, terminalIn, type Box } from '../spd/figure-routing';

/** Worked example: a fragment of a house's master specification (left) mapped to its master process by skillset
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

      <text x={60} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Master specification</text>
      <text x={470} y={20} fontSize={9} fill="#999" textAnchor="middle" fontStyle="italic">Master process, by skillset</text>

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
      <text x={specIn.x1 + 6} y={specIn.y1 + 8} fontSize={7.5} fill="#157f8f" textAnchor="start">house specification</text>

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
