// The page, as SPD2's: the master specification, its node and descriptors, beside the master process, its job's
// lane of steps and the products between them. Hovering the node draws its lines to the steps it necessitates;
// hovering a step, the line from the node. Everything shown comes from the model API (app.py).

import { processLayout, specificationLayout } from "./layout.js";

const SVG = "http://www.w3.org/2000/svg";
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
const svgEl = (tag, attrs = {}) => {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  return e;
};
const svgTitle = text => Object.assign(svgEl("title"), { textContent: text });
const measure = (() => {
  const ctx = document.createElement("canvas").getContext("2d");
  ctx.font = "11px system-ui, -apple-system, 'Segoe UI', sans-serif";
  return text => ctx.measureText(text).width;
})();
function arrowMarker(id, color) {
  const m = svgEl("marker", { id, markerWidth: 7, markerHeight: 7, refX: 5.5, refY: 3, orient: "auto" });
  m.append(svgEl("path", { d: "M0,0 L6,3 L0,6 Z", fill: color }));
  return m;
}
// A box in the paper's style, centred on (x, y)
function box(kind, x, y, w, h, name, tip, id) {
  const g = svgEl("g", { class: `node ${kind}`, "data-id": id });
  g.append(svgTitle(tip));
  g.append(svgEl("rect", { x: x - w / 2, y: y - h / 2, width: w, height: h, rx: 3 }));
  const t = svgEl("text", { x, y, "text-anchor": "middle", "dominant-baseline": "middle" });
  t.textContent = name;
  g.append(t);
  return g;
}

// A failure is said in the panels, never left blank
async function get(url) {
  const response = await fetch(url);
  if (response.ok) return response.json();
  const said = `Could not load ${url} (${response.status} ${response.statusText}).`;
  for (const body of document.querySelectorAll(".panel .body")) body.replaceChildren(el("div", "empty", said));
  throw new Error(said);
}

const [id] = await get("/api/datasets");
const M = await get(`/api/model?id=${encodeURIComponent(id)}`);

// Each worker's own colour, fixed in the listed order, for their segments of the rate bars (see renderProcess); the
// swatch on their chip is the bars' key
const WORKER_COLOURS = ["#4e79a7", "#f28e2b", "#76b7b2", "#b07aa1", "#edc948", "#9c755f", "#bab0ac"];
const colour = a => WORKER_COLOURS[M.agents.findIndex(x => x.id === a) % WORKER_COLOURS.length];

// The agents, under each job they are qualified for, ranked by how well they suit the priorities: best first,
// coloured from green, the best suited, to red, the least. Unranked, in the listed order, while no priority is set.
let ranked = 0;
async function renderAgents() {
  const mine = ++ranked;
  const w = Object.entries(blocks).map(([m, b]) => `${m}:${b}`).join(",");
  const rankings = await Promise.all(M.G.jobs.map(job =>
    get(`/api/ranking?id=${encodeURIComponent(id)}&job=${encodeURIComponent(job.id)}&w=${encodeURIComponent(w)}`)));
  if (mine !== ranked) return;                           // a later change's ranking wins
  const name = Object.fromEntries(M.agents.map(a => [a.id, a.name]));
  const types = el("div", "types");
  M.G.jobs.forEach((job, k) => {
    const card = el("div", "type");
    const title = el("div", "type-name", job.name);
    title.append(el("small", null, job.id));
    const list = el("div", "instances");
    const ranks = rankings[k], n = ranks.length;
    for (const r of ranks) {
      const chip = el("span", "instance");
      if (r.rank !== null) {
        const hue = n > 1 ? 120 * (1 - (r.rank - 1) / (n - 1)) : 120;
        chip.style.background = `hsl(${hue} 60% 85%)`;
        chip.style.borderColor = `hsl(${hue} 45% 40%)`;
        chip.append(el("small", "rank", r.rank));
      }
      const swatch = el("i", "swatch");
      swatch.style.background = colour(r.agent);
      chip.append(name[r.agent], swatch);
      const effects = Object.entries(r.effects).map(([m, e]) => `\n${m}: ${e.toFixed(2)} of typical`).join("");
      chip.title = `${name[r.agent]}` + (r.rank !== null ? `\nrank ${r.rank} of ${n}, score ${r.score.toFixed(3)}` : "")
                   + `\neffects, from the trace:${effects}`;
      list.append(chip);
    }
    card.append(title, list);
    types.append(card);
  });
  document.querySelector("#agents .body").replaceChildren(types);
}

// The master specification, drawn from the relational layout (layout.js): a row for each node in its order, indented
// by its depth; and below, the root's descriptors
function renderSpecification() {
  const n = M.T, boxH = 22, rowH = 30, indent = 22, x0 = 6, y0 = 4;
  const L = specificationLayout(n);
  const all = [];
  const walk = x => { all.push(x); (x.children ?? []).forEach(walk); };
  walk(n);
  const width = Math.max(...all.map(x => x0 + L.nodes[x.id].depth * indent + measure(x.name) + 16)) + x0;
  const svg = svgEl("svg", { width, height: y0 + L.count * rowH });
  for (const x of all) {
    const { depth, index } = L.nodes[x.id], w = measure(x.name) + 16;
    const descriptors = x.descriptors.map(d => `${d.name} (${d.kind})`).join(", ") || "none";
    svg.append(box("spec", x0 + depth * indent + w / 2, y0 + index * rowH + boxH / 2, w, boxH, x.name,
                   `${x.name}\nsteps: ${x.steps.join(", ") || "none"}\ndescriptors: ${descriptors}`, x.id));
  }
  const section = el("div", "descriptors");
  section.append(el("h3", null, `Descriptors: ${n.name}`));
  if (!n.descriptors.length) section.append(el("small", null, "None"));
  for (const d of n.descriptors) {
    const line = el("div", null, `${d.name} `);
    line.append(el("small", null, d.kind + (d.range ? `, ${d.range[0]} to ${d.range[1]}` : "")));
    section.append(line);
  }
  document.querySelector("#specification .body").replaceChildren(svg, section, prioritiesSection());
}

// The specifier's priorities: POINTS blocks shared among the metrics, a column for each. Clicking a block sets its
// metric to that height, as far as the blocks still free allow; clicking the top block again lowers it by one. No
// other column moves. A metric's weight is its blocks over POINTS, so the weights sum to 1 once all are placed.
const POINTS = 10;
const blocks = Object.fromEntries(M.G.metrics.map(m => [m.name, 0]));
const free = () => POINTS - Object.values(blocks).reduce((a, b) => a + b, 0);
function prioritiesSection() {
  const section = el("div", "descriptors priorities");
  section.append(el("h3", null, "Priorities"));
  const grid = el("div", "columns");
  const left = el("small", "left");
  const show = () => {
    for (const cell of grid.querySelectorAll(".block"))
      cell.classList.toggle("on", Number(cell.dataset.level) <= blocks[cell.dataset.metric]);
    for (const v of grid.querySelectorAll(".weight")) v.textContent = (blocks[v.dataset.metric] / POINTS).toFixed(1);
    left.textContent = free() ? `${free()} of ${POINTS} left to place` : "All placed";
  };
  for (const m of M.G.metrics) {
    const column = el("div", "column");
    const stack = el("div", "stack");
    for (let level = POINTS; level >= 1; level--) {
      const cell = el("button", "block");
      Object.assign(cell.dataset, { metric: m.name, level });
      cell.title = `${m.name}: ${level} of ${POINTS}`;
      cell.addEventListener("click", () => {
        blocks[m.name] = level === blocks[m.name] ? level - 1 : Math.min(level, blocks[m.name] + free());
        show();
        renderAgents();
        if (barsOf === "weighted") loadRates();
      });
      stack.append(cell);
    }
    const weight = el("small", "weight");
    weight.dataset.metric = m.name;
    column.append(weight, stack, choice(m.name, m.name));
    grid.append(column);
  }
  const weighted = el("div", "column");
  weighted.append(choice("weighted", "weighted"));
  grid.append(weighted);
  section.append(grid, left);
  show();
  return section;
}

// What the rate bars show: one metric, or the weighted set, chosen by clicking its name below the columns
let barsOf = M.G.metrics[0]?.name ?? "weighted";
function choice(value, text) {
  const b = el("button", "name", text);
  b.dataset.shows = value;
  b.title = value === "weighted" ? "Show the priorities' metrics together in the rate bars, weighted"
                                 : `Show ${value} in the rate bars`;
  b.setAttribute("aria-pressed", value === barsOf);
  b.addEventListener("click", () => {
    barsOf = value;
    for (const x of document.querySelectorAll(".priorities .name"))
      x.setAttribute("aria-pressed", x.dataset.shows === barsOf);
    loadRates();
  });
  return b;
}

// The rate bars' data, for what they show: {step: {agent: rate}}
let rateData = {}, asked = 0;
async function loadRates() {
  const mine = ++asked;
  const w = Object.entries(blocks).map(([m, b]) => `${m}:${b}`).join(",");
  const data = await get(`/api/rates?id=${encodeURIComponent(id)}&metric=${encodeURIComponent(barsOf)}&w=${encodeURIComponent(w)}`);
  if (mine !== asked) return;                            // a later choice's rates win
  rateData = data;
  renderProcess();
}

// The master process, drawn from the relational layout (layout.js): a lane for each job, each step's order across
// it as a column and the steps sharing an order stacked in rows, centred on the lane's rows, so the process forks
// and merges as it does. The products within the process are arrows, straight along a row or turning in the gap
// between columns; those into and out of the process vertical, labelled beside the line. Each row has room above
// its boxes for the rate bars.
// The view shown: "2d", the panels, or "3d" (view3d.js), the combined model on the stage, standing in for the Agents
// and Master process panels; switched in their headers. The 3D view is loaded only when first chosen.
let processView = "2d", view3d = null;
const stage = document.querySelector("#stage .body");
for (const toggle of document.querySelectorAll(".view-toggle")) toggle.addEventListener("click", async () => {
  processView = processView === "2d" ? "3d" : "2d";
  document.body.classList.toggle("three-d", processView === "3d");
  drawMapping([]);
  if (processView === "3d") {
    try {
      view3d ??= await import("./view3d.js");
    } catch (error) {
      stage.replaceChildren(el("div", "empty", `The 3D view could not load (${error.message}).`));
      return;
    }
  } else {
    view3d?.stop3D();
  }
  renderProcess();
});

function renderProcess() {
  if (processView === "3d") {
    if (!view3d) return;
    const units = barsOf === "weighted" ? "weighted, on a shared scale" : `${barsOf} per unit of ${M.T.descriptors[0]?.name ?? "work"}`;
    return view3d.render3D(stage, {
      M, process: processLayout(M.G), specification: specificationLayout(M.T), stacks: rateData, colour, units,
    });
  }
  render2D();
}

function render2D() {
  const body = document.querySelector("#process .body");
  const H = body.clientHeight, W = body.clientWidth;
  const labelW = 140, nodeW = 100, nodeH = 34, colW = 150;
  const { jobs, steps, arcs } = M.G;
  const L = processLayout(M.G);
  const rows = L.lanes.map(l => l.rows);
  const columns = L.orders;
  const graphW = Math.max(W - labelW, columns * colW + 80);
  const barMax = 80, barW = 26;                          // the tallest rate bar, and each bar's width
  const above = 33 + barMax + 18, below = 42, rowH = above + nodeH;
  const needed = rows.map(r => r * rowH + below);
  const spare = Math.max(0, (H - 1 - needed.reduce((a, b) => a + b, 0)) / jobs.length);
  const laneHt = needed.map(h => h + spare);
  const laneY = i => laneHt.slice(0, i).reduce((a, b) => a + b, 0);
  const graphH = laneHt.reduce((a, b) => a + b, 0);
  const rowY = (i, r) => laneY(i) + spare / 2 + r * rowH + above + nodeH / 2;
  const centre = i => rowY(i, (rows[i] - 1) / 2);
  const pos = Object.fromEntries(steps.map(s => {
    const { order, lane, parallel } = L.steps[s.id];
    return [s.id, { x: order * colW + colW / 2, y: rowY(lane, parallel.index + (rows[lane] - parallel.of) / 2), lane }];
  }));
  const top = s => pos[s].y - nodeH / 2, bottom = s => pos[s].y + nodeH / 2;
  const lanes = (svg, w) => jobs.forEach((_, i) =>
    svg.append(svgEl("rect", { class: "lane", x: 0, y: laneY(i), width: w, height: laneHt[i] })));

  const labels = svgEl("svg", { width: labelW, height: graphH });
  lanes(labels, labelW);
  jobs.forEach((j, i) => {
    const t = svgEl("text", { class: "lane-label", x: labelW - 12, y: centre(i), "text-anchor": "end", "dominant-baseline": "middle" });
    t.textContent = j.name;
    labels.append(t);
  });

  const svg = svgEl("svg", { width: graphW, height: graphH });
  const defs = svgEl("defs");
  defs.append(arrowMarker("arrow-precedence", "#8a6d4a"), arrowMarker("arrow-product", "#157f8f"));
  svg.append(defs);
  lanes(svg, graphW);
  const tipOf = e => `${e.product}\n${e.src ?? "outside"} → ${e.tgt ?? "outside"}`;
  const path = (cls, d, tip) => {
    const p = svgEl("path", { class: `flow ${cls}`, d, "marker-end": `url(#arrow-${cls})` });
    p.append(svgTitle(tip));
    svg.append(p);
  };
  const label = (text, x, y) => {
    const t = svgEl("text", { class: "product-label", x, y, "text-anchor": "start" });
    t.textContent = text;
    svg.append(t);
  };
  for (const e of arcs) {
    if (e.src !== null && e.tgt !== null) {
      const a = pos[e.src], b = pos[e.tgt], turn = a.x + colW / 2;
      path("precedence", a.y === b.y
        ? `M${a.x + nodeW / 2},${a.y} H${b.x - nodeW / 2 - 2}`
        : `M${a.x + nodeW / 2},${a.y} H${turn} V${b.y} H${b.x - nodeW / 2 - 2}`, tipOf(e));
    } else if (e.src === null) {
      const t = pos[e.tgt], y2 = top(e.tgt) - 2, y1 = y2 - 23;
      path("product", `M${t.x},${y1} V${y2}`, tipOf(e));
      label(e.product, t.x + 6, y1 + 8);
    } else {
      const s = pos[e.src], y1 = bottom(e.src), y2 = y1 + 31;
      path("product", `M${s.x},${y1} V${y2}`, tipOf(e));
      label(e.product, s.x + 6, y2 - 4);
    }
  }
  // Above each step, its rate bar: a segment for each worker, their rate there per unit delivered, of the metric
  // shown or of the weighted set, in the worker's own colour; the tallest bar barMax high. The total is labelled
  // above it.
  const totals = Object.fromEntries(steps.map(s => [s.id, Object.values(rateData[s.id] ?? {}).reduce((a, b) => a + b, 0)]));
  const most = Math.max(0, ...Object.values(totals));
  const units = barsOf === "weighted" ? "weighted, on a shared scale" : `${barsOf} per unit of ${M.T.descriptors[0]?.name ?? "work"}`;
  const fix = v => v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toFixed(2);
  for (const s of steps) {
    if (!most) break;
    const p = pos[s.id], base = top(s.id) - 33;
    let y = base;
    for (const a of M.agents) {
      const r = rateData[s.id]?.[a.id];
      if (r === undefined) continue;
      const h = r / most * barMax;
      const seg = svgEl("rect", { class: "segment", x: p.x - barW / 2, y: y - h, width: barW, height: h, fill: colour(a.id) });
      seg.append(svgTitle(`${a.name} at ${s.name}: ${fix(r)}, ${units}`));
      svg.append(seg);
      y -= h;
    }
    const t = svgEl("text", { class: "bar-label", x: p.x, y: y - 4, "text-anchor": "middle" });
    t.textContent = fix(totals[s.id]);
    svg.append(t);
  }

  for (const s of steps) {
    const p = pos[s.id];
    svg.append(box("step", p.x, p.y, nodeW, nodeH, s.name,
                   `${s.name}\njob: ${s.job}\nmetrics: ${M.G.metrics.map(m => m.name).join(", ") || "none"}`, s.id));
  }

  const graph = el("div", "graph");
  graph.append(svg);
  const fixed = el("div", "labels");
  fixed.append(labels);
  body.replaceChildren(fixed, graph);
  graph.addEventListener("scroll", () => drawMapping([]));
}

// Mapping lines, drawn over both panels: hovering the node draws its lines to the steps it necessitates;
// hovering a step, the line from the node, where it necessitates the step
const mapping = document.querySelector(".mapping");
function drawMapping(pairs) {
  const graph = document.querySelector("#process .graph")?.getBoundingClientRect();
  mapping.replaceChildren();
  for (const [node, step] of pairs) {
    const a = document.querySelector(`#specification .node[data-id="${CSS.escape(node)}"] rect`)?.getBoundingClientRect();
    const b = document.querySelector(`#process .node[data-id="${CSS.escape(step)}"] rect`)?.getBoundingClientRect();
    if (!a || !b || !graph || b.right < graph.left || b.left > graph.right) continue;
    const x1 = a.right, y1 = a.top + a.height / 2, x2 = b.left + b.width / 2, y2 = b.top;
    mapping.append(svgEl("path", { d: `M${x1},${y1} C${(x1 + x2) / 2},${y1} ${x2},${(y1 + y2) / 2} ${x2},${y2}` }));
  }
}
document.addEventListener("mouseover", event => {
  const node = event.target.closest?.(".node[data-id]");
  if (!node) return drawMapping([]);
  const id = node.dataset.id;
  drawMapping(node.classList.contains("spec") ? M.T.steps.map(s => [id, s])
              : M.T.steps.includes(id) ? [[M.T.id, id]] : []);
});

renderAgents();
renderSpecification();
renderProcess();
loadRates();
new ResizeObserver(() => { if (processView === "2d") render2D(); }).observe(document.querySelector("#process .body"));
new ResizeObserver(() => view3d?.resize3D()).observe(stage);
