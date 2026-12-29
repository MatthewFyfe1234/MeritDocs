// The master process panel: G drawn in job lanes, with the project shown against it, its forecasts, and,
// as it runs, its hatching, records and crosses.

import { el, svgEl, svgTitle, measure, arrowMarker, box, wrap } from "./util.js";
import { state, fadedStep, necessitating } from "./state.js";

// The master process G, in job lanes as in the paper's figures (the model has no layout; it is worked out
// here from the arcs), keeping the graph narrow and its lines short.
// Placement: steps in topological order, each in the first column that keeps its lane in order and comes
// no earlier than its suppliers. A supplier in another job may share the column, where nothing lies
// between, so the product drops straight down (or up) between the boxes, as in the paper's figures.
// Each arc carries a product. Within a job (brown): a straight arrow, or over the lane's boxes where
// others lie between. Between jobs (teal, dashed): straight where the steps share a column; otherwise the
// producer drops into its lane's out channel (below the boxes), which runs to the gap after it; one
// vertical there joins every lane involved; each consumer's lane carries it in its in channel (above the
// boxes) and down into the consumer, so no line crosses a box. Lines sharing a channel or gap are offset.
// Into and out of the process: vertical, as in the paper.
// The key in the panel's bar: each kind of line, the data's or added by an importer, hidden or shown by a
// click, the choice kept as the panel redraws
const panel = document.querySelector("#process");
for (const [kind, hide] of [["given", "hide-given"], ["added", "hide-added"]]) {
  const button = panel.querySelector(`.line-key .key-${kind}`);
  button.addEventListener("click", () => {
    const shown = button.getAttribute("aria-pressed") !== "true";
    button.setAttribute("aria-pressed", String(shown));
    panel.classList.toggle(hide, !shown);
  });
}
// Whole (2026-12-09): the panel fills the window and the process is drawn at its full size, lane labels, graph and
// key as one picture, scrolling both ways, to be read or saved whole (Save image) where it does not fit on a screen
const wholeButton = panel.querySelector(".whole-toggle"), saveButton = panel.querySelector(".save-image");
const setWhole = on => {
  panel.classList.toggle("whole", on);
  wholeButton.setAttribute("aria-pressed", String(on));
  saveButton.hidden = !on;
  if (state.model) renderProcess(state.model);
};
wholeButton.addEventListener("click", () => setWhole(!panel.classList.contains("whole")));
document.addEventListener("keydown", e => { if (e.key === "Escape" && panel.classList.contains("whole")) setWhole(false); });
saveButton.addEventListener("click", () => {
  const image = panel.querySelector("svg.whole-image");
  if (image) savePng(image, `${decodeURIComponent(location.hash.slice(1)).split("/")[0] || "process"}-process.png`);
});

// The picture as a PNG, saved into the data report's source images as <dataset>-process.png: a copy with each
// element's style written into it, as the page's stylesheet does not go with it, the hidden lines left out; drawn
// twice the size, less where that would pass what a canvas can hold
const STYLED = ["fill", "fill-opacity", "stroke", "stroke-width", "stroke-dasharray", "stroke-opacity", "opacity",
                "font-family", "font-size", "font-style", "font-weight", "paint-order", "dominant-baseline", "text-anchor"];
function savePng(svg, name) {
  const copy = svg.cloneNode(true);
  const from = [svg, ...svg.querySelectorAll("*")], to = [copy, ...copy.querySelectorAll("*")];
  const hidden = [];
  from.forEach((node, k) => {
    const style = getComputedStyle(node);
    if (style.display === "none") { hidden.push(to[k]); return; }
    to[k].setAttribute("style", STYLED.map(p => `${p}:${style.getPropertyValue(p)}`).join(";"));
  });
  hidden.forEach(node => node.remove());
  copy.querySelectorAll("title").forEach(t => t.remove());
  const w = +svg.getAttribute("width"), h = +svg.getAttribute("height");
  const scale = Math.min(2, 16000 / w, 16000 / h, Math.sqrt(200e6 / (w * h)));
  copy.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)], { type: "image/svg+xml" }));
  const img = new Image();
  img.onload = () => {
    const canvas = Object.assign(document.createElement("canvas"), { width: Math.round(w * scale), height: Math.round(h * scale) });
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.scale(scale, scale);
    ctx.drawImage(img, 0, 0, w, h);
    URL.revokeObjectURL(url);
    // to the data report's source images, through the server (app.py IMAGES), the button saying where
    fetch("/api/image", { method: "POST", headers: { "Content-Type": "application/json" },
                          body: JSON.stringify({ name, png: canvas.toDataURL("image/png") }) })
      .then(r => r.ok ? r.json() : r.text().then(t => Promise.reject(new Error(t))))
      .then(({ path }) => {
        saveButton.textContent = "Saved";
        saveButton.title = `Saved to ${path}`;
        setTimeout(() => { saveButton.textContent = "Save image"; }, 2500);
      })
      .catch(e => alert(`The image could not be saved: ${e.message}`));
  };
  img.onerror = () => { URL.revokeObjectURL(url); alert("The image could not be made from the process drawn."); };
  img.src = url;
}

export function renderProcess(M) {
  const view = state.view;
  const body = document.querySelector("#process .body");
  const whole = panel.classList.contains("whole");       // drawn at its full size (see setWhole)
  const W = body.clientWidth, H = body.clientHeight;
  const labelW = 140, nodeW = 100, colW = 116, padTop = 20;
  const jobs = Object.values(M.G.jobs), steps = Object.values(M.G.steps), arcs = M.G.arcs;

  // Each step's text: its name, then a line per metric, its forecast where the project shown has one, or
  // once executed, its recorded value beside its forecast, with the error, the recorded value's
  // difference from the forecast as a share of it, under the context it was forecast in, if any ("in Mon").
  // Every box is as tall as the most lines need.
  const fixed = v => +v.toFixed(2);
  const values = id => {
    const context = view?.contexts?.[id];
    return [...(context ? [`in ${context}`] : []), ...forecastLines(id)];
  };
  const forecastLines = id => {
    const forecast = view?.forecasts?.[id], recorded = view?.recorded?.[id];
    if (recorded) return Object.entries(recorded).flatMap(([m, v]) => forecast?.[m] !== undefined
      ? [`${m} ${fixed(v)} / ${fixed(forecast[m])}`, ...error(v, forecast[m])] : [`${m} ${fixed(v)}`]);
    return forecast ? Object.entries(forecast).map(([m, v]) => `${m} ${fixed(v)}`) : [];
  };
  // The error of a recorded value against its forecast, "+12%" over it or "−8%" under; where the forecast
  // is not above zero, as a fall in blood pressure that is forecast as a rise, a share of it means
  // nothing, so the difference in the metric's own units, "+59.4"
  function error(actual, forecast) {
    const sign = v => v > 0 ? "+" : v < 0 ? "−" : "±";
    if (forecast > 0) {
      const e = Math.round(100 * (actual - forecast) / forecast);
      return [`${sign(e)}${Math.abs(e)}%`];
    }
    const d = actual - forecast;
    return [`${sign(d)}${+Math.abs(d).toFixed(2)}`];
  }
  const text = Object.fromEntries(steps.map(s => [s.id, [...wrap(s.name), ...values(s.id)]]));
  const nodeH = Math.max(34, 8 + 13 * Math.max(...Object.values(text).map(lines => lines.length)));
  const minLaneH = nodeH + 56;                        // room above and below the boxes for the products
  const jobOf = id => M.G.steps[id].job;
  const suppliers = id => arcs.filter(e => e.tgt === id && e.src !== null).map(e => e.src);
  // The lanes in the work's order, not the order the jobs are listed in: each job by its first step placed as late as
  // the products allow, the longest run of steps after it counted back from the end (as early as allowed, a step
  // needing only the shell, as the houses' site works, would sit among the first); ties keep the listed order
  const consumers = id => arcs.filter(e => e.src === id && e.tgt !== null).map(e => e.tgt);
  const height = {};
  const high = id => height[id] ??= Math.max(0, ...consumers(id).map(v => high(v) + 1));
  const longest = Math.max(0, ...steps.map(s => high(s.id)));
  const rank = j => Math.min(Infinity, ...steps.filter(s => s.job === j.id).map(s => longest - high(s.id)));
  jobs.sort((a, b) => rank(a) - rank(b));
  const lane = Object.fromEntries(jobs.map((j, i) => [j.id, i]));
  const laneOf = id => lane[jobOf(id)];

  const order = [], placed = new Set();
  while (order.length < steps.length) {
    for (const s of steps) {
      if (!placed.has(s.id) && suppliers(s.id).every(p => placed.has(p))) { placed.add(s.id); order.push(s.id); }
    }
  }
  // Cells, "lane,column", strictly between two lanes in one column
  const between = (a, b, c) => {
    const cells = [];
    for (let l = Math.min(a, b) + 1; l < Math.max(a, b); l++) cells.push(l + "," + c);
    return cells;
  };
  const column = {}, last = {}, boxes = new Set(), used = new Set();   // used: boxes and straight drops
  for (const id of order) {
    const L = laneOf(id);
    const blocked = c => used.has(L + "," + c) || suppliers(id).some(p =>
      laneOf(p) !== L && column[p] === c && between(laneOf(p), L, c).some(k => used.has(k)));
    let c = Math.max((last[L] ?? -1) + 1, ...suppliers(id).map(p => column[p] + (laneOf(p) === L ? 1 : 0)));
    while (blocked(c)) c++;
    column[id] = c;
    last[L] = c;
    boxes.add(L + "," + c);
    used.add(L + "," + c);
    for (const p of suppliers(id)) {
      if (laneOf(p) !== L && column[p] === c) between(laneOf(p), L, c).forEach(k => used.add(k));
    }
  }
  const straight = (a, b) => column[a] === column[b];
  // A product between jobs is drawn straight only down one column into a lane below; one for a lane above is
  // routed through the channels, so every product comes into its step from above
  const drops = (a, b) => straight(a, b) && laneOf(b) > laneOf(a);

  const columns = Math.max(...Object.values(column)) + 1;
  const graphW = whole ? columns * colW + 80 : Math.max(W - labelW, columns * colW + 80);
  const n = jobs.length;
  // Each product leaving a lane for another, labelled below the boxes, has a row of its own there, ROW
  // apart, so no two labels share a line; each lane is as tall as its own rows need, any room the panel
  // has left over shared out evenly
  const ROW = 13;
  const rows = {};
  const usesRow = new Map();                             // a row each: a product down one column, or one routed
  for (const e of arcs.filter(e => e.src !== null && e.tgt !== null && jobOf(e.src) !== jobOf(e.tgt))) {
    if (drops(e.src, e.tgt)) usesRow.set(e, laneOf(e.src));
    else usesRow.set(e.src + "\u0000" + e.product, laneOf(e.src));
  }
  for (const i of usesRow.values()) rows[i] = (rows[i] ?? 0) + 1;
  const above = padTop + 26;                             // room for the products coming in from outside
  const below = i => 10 + (Math.max(1, rows[i] ?? 0) - 1) * ROW + 16;   // room for the lane's rows
  const needed = jobs.map((_, i) => Math.max(minLaneH, above + nodeH + below(i)));
  const spare = whole ? 0 : Math.max(0, (H - 1 - needed.reduce((a, b) => a + b, 0)) / n);
  // whole, the last lane has room below for a product leaving the process, which the panel's own spare gives otherwise
  const laneHt = needed.map((h, i) => h + spare + (whole && i === n - 1 ? 28 : 0));
  const laneY = i => laneHt.slice(0, i).reduce((a, b) => a + b, 0);
  const graphH = laneHt.reduce((a, b) => a + b, 0);
  const centre = i => laneY(i) + (laneHt[i] - above - nodeH - below(i)) / 2 + above + nodeH / 2;

  const pos = {};
  for (const s of steps) {
    const i = lane[s.job];
    pos[s.id] = { x: column[s.id] * colW + colW / 2, y: centre(i), lane: i };
  }
  const top = id => pos[id].y - nodeH / 2, bottom = id => pos[id].y + nodeH / 2;
  // Product channels: in above the boxes, out below
  const prodIn = i => centre(i) - nodeH / 2 - padTop / 2;
  const prodOut = i => centre(i) + nodeH / 2 + 10;

  const lanes = (svg, w) => jobs.forEach((_, i) => {
    svg.append(svgEl("rect", { class: "lane " + (i % 2 ? "b" : "a"), x: 0, y: laneY(i), width: w, height: laneHt[i] }));
  });

  // Lane labels (fixed)
  const labels = svgEl("svg", { width: labelW, height: graphH });
  lanes(labels, labelW);
  // With a project shown, a job with no steps in it is faded; once offered, each job's label carries its
  // contract's forecasts, phi(j), and once taken, the agent holding it. Each part wraps to the label's
  // width, the lines centred on the lane.
  const room = labelW - 20;                            // the label's width, short of its margins
  const fits = text => measure(text) * 12 / 11 <= room;   // the label's 12px against measure's 11px
  const wrapTo = (text, by = " ") => {
    const lines = [];
    for (const word of text.split(by)) {
      const next = lines.length ? lines[lines.length - 1] + by + word : null;
      if (next !== null && fits(next)) lines[lines.length - 1] = next;
      else lines.push(word);
    }
    return lines;
  };
  jobs.forEach((k, i) => {
    const inProject = !view || [...view.steps].some(s => jobOf(s) === k.id);
    const t = svgEl("text", { class: inProject ? "lane-label" : "lane-label faded", x: labelW - 12, y: centre(i), "text-anchor": "end", "dominant-baseline": "middle", "data-id": k.id });
    const phi = view?.contracts?.[k.id]?.forecasts;
    const named = view?.taken?.[k.id]?.split(", ") ?? [];  // the holder, and in a replay everyone else on the job
    const holder = [...named, ...(view?.crew?.[k.id] ?? []).filter(a => !named.includes(a))].join(", ");
    const lines = [...wrapTo(k.name).map(text => ({ text }))];
    if (holder) lines.push(...wrapTo(`· ${holder}`, ", ").map((text, n, all) => ({ text: text + (n < all.length - 1 ? "," : "") })));
    if (phi) lines.push(...wrapTo(Object.entries(phi).map(([m, v]) => `${m} ${+v.toFixed(2)}`).join(", "), ", ")
      .map((text, n, all) => ({ text: text + (n < all.length - 1 ? "," : ""), cls: "contract" })));
    lines.forEach(({ text, cls }, n) => {
      const line = svgEl("tspan", { x: labelW - 12, dy: n ? "1.2em" : `${-(lines.length - 1) * 0.6}em` });
      if (cls) line.setAttribute("class", cls);
      line.textContent = text;
      t.append(line);
    });
    if (phi) t.prepend(svgTitle(`Contract C(${k.id}): forecast at r ${view.r}, over the job's steps together`));
    labels.append(t);
  });

  // Graph (scrolls)
  const svg = svgEl("svg", { width: graphW, height: graphH });
  const defs = svgEl("defs");
  defs.append(arrowMarker("arrow-precedence", "#8a6d4a"), arrowMarker("arrow-product", "#157f8f"),
              arrowMarker("arrow-faded", "#cfcfcf"),
              arrowMarker("arrow-precedence-reasoned", "#a3a3a3"), arrowMarker("arrow-product-reasoned", "#a3a3a3"));
  const hatching = svgEl("pattern", { id: "hatch", width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
  hatching.append(svgEl("line", { x1: 0, y1: 0, x2: 0, y2: 6, stroke: "#8a6d4a", "stroke-width": 1.6, "stroke-opacity": .45 }));
  defs.append(hatching);
  svg.append(defs);
  lanes(svg, graphW);
  const added = svgEl("g", { class: "added" });          // the lines an importer reasoned, beneath the rest
  svg.append(added);

  // With a project shown, each arc is solid where the project derives both its ends (outside counting as
  // derived), bridged where the model says it carries a product through steps the project skips (u ~> v,
  // see business carried), and faded otherwise. A bridged arc is drawn as the paper's squiggle through
  // the skipped steps (see path).
  const derived = id => view === null || id === null || view.steps.has(id);
  const carriedArc = e => view !== null && view.carried.has(arcs.indexOf(e));
  const arcState = e => view === null || (derived(e.src) && derived(e.tgt)) ? "" : carriedArc(e) ? "bridged" : "faded";
  // A product's label is faded where it is not made, its source skipped, though its line may be bridged
  const fadedArc = e => arcState(e) === "faded" || !derived(e.src);
  // The skipped steps a carried product passes on through
  const skippedOnBridge = new Set(arcs.filter(e => carriedArc(e) && !derived(e.src)).map(e => e.src));
  // A run shared by several arcs takes the strongest of their states
  const strongest = states => states.includes("") ? "" : states.includes("bridged") ? "bridged" : "faded";

  // A path's corners, from its "M x,y H x V y" form
  const corners = d => {
    const pts = [];
    for (const [, cmd, a, b] of d.matchAll(/([MHV])\s*(-?[\d.]+)(?:,(-?[\d.]+))?/g)) {
      const last = pts[pts.length - 1];
      pts.push(cmd === "M" ? { x: +a, y: +b } : cmd === "H" ? { x: +a, y: last.y } : { x: last.x, y: +a });
    }
    return pts;
  };
  // A bridged line is drawn as usual, to and from the skipped steps on its path; through each of them, from
  // where a line arrives to where one leaves, runs the paper's squiggle (~>)
  const skippedAt = p => [...skippedOnBridge].find(id =>
    Math.abs(p.x - pos[id].x) <= nodeW / 2 + 3 && Math.abs(p.y - pos[id].y) <= nodeH / 2 + 3);
  const arrivals = {}, departures = {};             // at each skipped step: [{ point, vertical, cls }]
  // Straight runs, with a zigzag in the middle of the horizontal travel (or of the longest run, where
  // there is none)
  const wavy = pts => {
    const amp = 3, teeth = 4, w = 16;
    const runs = pts.slice(1).map((b, i) => [pts[i], b]);
    const horizontal = runs.filter(([a, b]) => a.y === b.y && a.x !== b.x);
    const length = ([a, b]) => Math.hypot(b.x - a.x, b.y - a.y);
    const zigzagged = horizontal.length ? horizontal : [runs.reduce((p, q) => length(q) > length(p) ? q : p)];
    let d = `M${pts[0].x},${pts[0].y}`;
    for (const run of runs) {
      const [a, b] = run, L = length(run);
      if (zigzagged.includes(run) && L > w) {
        const ux = (b.x - a.x) / L, uy = (b.y - a.y) / L, start = (L - w) / 2;
        d += ` L${a.x + ux * start},${a.y + uy * start}`;
        for (let k = 1; k <= teeth; k++) {
          const t = start + (w * (k - .5)) / teeth, side = k % 2 ? 1 : -1;
          d += ` L${a.x + ux * t - uy * amp * side},${a.y + uy * t + ux * amp * side}`;
        }
        d += ` L${a.x + ux * (start + w)},${a.y + uy * (start + w)}`;
      }
      d += ` L${b.x},${b.y}`;
    }
    return d;
  };

  // A line, in its look: "" solid, "bridged" or "faded"; one an importer reasoned, rather than read from
  // the data, grey and beneath the lines the data gives (see each arc's basis)
  // A run shared by arcs of both kinds is mixed: drawn as the data's, and shown while either kind is
  const path = (cls, d, marker, tip, look = "", byImporter = false, mixed = false) => {
    const kind = byImporter ? "by-importer" : mixed ? "mixed" : "given";
    if (look === "bridged") {
      const pts = corners(d), [a, b] = [pts[0], pts[1]], [y, z] = [pts[pts.length - 2], pts[pts.length - 1]];
      const out = skippedAt(a), into = skippedAt(z);
      if (out) (departures[out] ??= []).push({ point: a, vertical: a.x === b.x, cls, kind });
      if (into) (arrivals[into] ??= []).push({ point: z, vertical: y.x === z.x, cls, kind });
    }
    const shade = byImporter && look !== "faded";
    const p = svgEl("path", { class: `flow ${cls}${look ? " " + look : ""}${shade ? " reasoned" : ""} ${kind}`, d });
    if (marker) p.setAttribute("marker-end", `url(#arrow-${look === "faded" ? "faded" : marker + (shade ? "-reasoned" : "")})`);
    if (tip) p.append(svgTitle(tip + (byImporter ? "\nreasoned: added by the importer, not in the data" : "")));
    (byImporter ? added : svg).append(p);
    return p;
  };
  const reasoned = e => e.basis === "reasoned";

  // Through a skipped step: from each arrival to each departure, straight across, or along the way it
  // arrived and then across to where it leaves. Drawn last, over the faded box.
  const squiggles = svgEl("g");
  const throughSteps = () => {
    for (const s of Object.keys(arrivals)) {
      for (const a of arrivals[s]) {
        for (const d of departures[s] ?? []) {
          const corner = a.vertical ? { x: a.point.x, y: d.point.y } : { x: d.point.x, y: a.point.y };
          const pts = [a.point, corner, d.point].filter((p, i, all) => i === 0 || p.x !== all[i - 1].x || p.y !== all[i - 1].y);
          // of the kind both lines share, else mixed, so it hides and shows with them (see path)
          const kind = a.kind === d.kind ? a.kind : "mixed";
          squiggles.append(svgEl("path", { class: `flow ${d.cls} through ${kind}${kind === "by-importer" ? " reasoned" : ""}`, d: wavy(pts) }));
        }
      }
    }
  };

  const tipOf = e => {
    const heuristics = Object.entries(e.heuristics).map(([m, f]) => `\n${m} = ${f}`).join("");
    return `${e.product}\n${e.src ?? "outside"} → ${e.tgt ?? "outside"}${heuristics}`;
  };
  const label = (text, x, y, anchor = "middle", faded = false, shade = false, mixed = false) => {
    const kind = shade ? " by-importer" : mixed ? " mixed" : " given";
    const t = svgEl("text", { class: `product-label${faded ? " faded" : shade ? " reasoned" : ""}${kind}`, x, y, "text-anchor": anchor });
    t.textContent = text;
    svg.append(t);
    return t;
  };

  // Lines sharing a channel or gap are offset from one another; a lane's out channel gives each product
  // its own row (see ROW)
  const taken = {};
  const offset = key => ((taken[key] = (taken[key] ?? -1) + 1) % 3) * 4;
  const row = i => (taken["out" + i] = (taken["out" + i] ?? -1) + 1) * ROW;

  // Within a job: a straight arrow, or over the lane's boxes where others lie between
  const crossing = [];
  for (const e of arcs) {
    if (e.src !== null && e.tgt !== null && jobOf(e.src) === jobOf(e.tgt)) {
      const a = pos[e.src], b = pos[e.tgt];
      const inWay = steps.some(s => laneOf(s.id) === a.lane && column[s.id] > column[e.src] && column[s.id] < column[e.tgt]);
      const d = inWay
        ? `M${a.x},${top(e.src)} V${prodIn(a.lane) - offset("in" + a.lane)} H${b.x} V${top(e.tgt) - 2}`
        : `M${a.x + nodeW / 2},${a.y} H${b.x - nodeW / 2 - 2}`;
      path("precedence", d, "precedence", tipOf(e), arcState(e), reasoned(e));
    } else {
      crossing.push(e);
    }
  }

  // Into and out of the process, as in the paper's figures: vertical, entering a step's top-centre from
  // above and dropping from its bottom-centre, labelled beside the line
  for (const e of crossing.filter(e => e.src === null)) {
    const t = pos[e.tgt], y2 = top(e.tgt) - 2, y1 = y2 - 23;
    path("product", `M${t.x},${y1} V${y2}`, "product", tipOf(e), arcState(e), reasoned(e));
    label(e.product, t.x + 6, y1 + 8, "start", fadedArc(e), reasoned(e));
  }
  // Where the master has many exits, each one's label shows only while the pointer is on it, so the
  // labels do not crowd those of the products below the boxes
  const quiet = arcs.filter(e => e.tgt === null).length > 2;
  const exit = (src, product, tip, look, shade = false, mixed = false) => {
    const s = pos[src], y1 = bottom(src), y2 = y1 + 31;
    const line = path("product", `M${s.x},${y1} V${y2}`, "product", tip, look, shade, mixed);
    const text = label(product, s.x + 6, y2 - 4, "start", look === "faded", shade, mixed);
    if (!quiet) return;
    const g = svgEl("g", { class: "exit" });
    // its hover target hides with the line, so a hidden exit shows no label
    const hit = svgEl("path", { class: `hit ${shade ? "by-importer" : mixed ? "mixed" : "given"}`, d: `M${s.x},${y1} V${y2}` });
    hit.append(svgTitle(tip));
    text.classList.add("exit-label");
    svg.append(g);
    g.append(line, text, hit);
  };
  for (const e of crossing.filter(e => e.tgt === null)) exit(e.src, e.product, tipOf(e), fadedArc(e) ? "faded" : arcState(e), reasoned(e));
  // With a project shown, a product leaving through steps it skips leaves from its own step, the last the
  // project executes on that path (see business leaving), once for each step and product
  const leavingVia = view === null ? [] : arcs.filter(e => e.tgt !== null && view.leaving.has(arcs.indexOf(e)));
  const exits = {};
  for (const e of leavingVia) (exits[e.src + "\u0000" + e.product] ??= []).push(e);
  for (const group of Object.values(exits)) {
    const all = group.every(reasoned), some = group.some(reasoned);
    exit(group[0].src, group[0].product, `${group[0].product}\n${group[0].src} → outside, through skipped steps`, "",
         all, some && !all);
  }

  // Between jobs, straight where the steps share a column and the consumer's lane is below: down from the
  // producer's bottom into the consumer's top
  const linked = crossing.filter(e => e.src !== null && e.tgt !== null);
  // Each product labelled once at its producer (2026-12-09; before, once for each way it was drawn, straight down
  // and through the channels, so one product read as two): grey only where every arc carrying it was added,
  // mixed where some were, so the label shows while any of its lines does
  const labelled = new Set();
  const carrying = key => linked.filter(e => e.src + "\u0000" + e.product === key);
  const once = (key, draw) => {
    if (labelled.has(key)) return;
    labelled.add(key);
    const all = carrying(key).every(reasoned), some = carrying(key).some(reasoned);
    draw(all, some && !all);
  };
  for (const e of linked.filter(e => drops(e.src, e.tgt))) {
    const a = pos[e.src];
    path("product", `M${a.x},${bottom(e.src)} V${top(e.tgt) - 2}`, "product", tipOf(e), arcState(e), reasoned(e));
    const at = prodOut(a.lane) + row(a.lane) + 11;     // labelled on its own row below its producer
    if (!(exits[e.src + "\u0000" + e.product] && arcState(e) === "faded"))
      once(e.src + "\u0000" + e.product, (all, mixed) => label(e.product, a.x + 6, at, "start", fadedArc(e), all, mixed));
  }

  // Otherwise through the channels, grouped by producer and product, so one product needed by several
  // steps is drawn as one line that branches
  const groups = {};
  for (const e of linked.filter(e => !drops(e.src, e.tgt))) (groups[e.src + "\u0000" + e.product] ??= []).push(e);
  for (const group of Object.values(groups)) {
    const src = group[0].src, product = group[0].product;
    const to = group.map(e => e.tgt);
    const tip = group.map(tipOf).join("\n\n");
    const home = pos[src].lane, base = pos[src].x + colW / 2;
    const gap = base + offset("gap" + base), out = prodOut(home) + row(home);
    const joins = [out];
    const trunk = strongest(group.map(arcState));            // a shared run takes its branches' strongest state
    const trunkFaded = trunk === "faded";
    const stateTo = id => arcState(group.find(e => e.tgt === id));
    const reasonedTo = id => reasoned(group.find(e => e.tgt === id));
    const allReasoned = group.every(reasoned);              // a shared run is reasoned only if all its arcs are
    const mixed = !allReasoned && group.some(reasoned);      // and mixed where only some are

    path("product", `M${pos[src].x},${bottom(src)} V${out} H${gap}`, null, tip, trunk, allReasoned, mixed);
    // A shared stretch, from a to b along one axis, reached by the added arcs as far as r and by the data's
    // as far as g (null where none reach along it): the part both reach drawn mixed, the rest each kind's
    // own, so hiding one kind leaves no stub running on to nowhere
    const stretch = (draw, a, r, g, look) => {
      const far = (x, y) => Math.abs(x - a) >= Math.abs(y - a) ? x : y;
      if (r !== null && g !== null) {
        const near = far(r, g) === r ? g : r;
        draw(a, near, look, false, true);
        if (near !== far(r, g)) draw(near, far(r, g), look, far(r, g) === r, false);
      } else draw(a, r ?? g, look, r !== null, false);
    };
    const byLane = {};
    for (const id of to) (byLane[pos[id].lane] ??= []).push(id);
    const reach = { r: [out], g: [out] };                   // where each kind's arcs join the vertical
    if (!group.some(reasoned)) reach.r = [];
    if (group.every(reasoned)) reach.g = [];
    for (const [i, ids] of Object.entries(byLane)) {
      const y = prodIn(i) - offset("in" + i);
      const xs = kind => ids.filter(id => reasonedTo(id) === kind).map(id => pos[id].x);
      const xr = xs(true).length ? Math.max(...xs(true)) : null, xg = xs(false).length ? Math.max(...xs(false)) : null;
      stretch((x1, x2, look, added, both) => path("product", `M${x1},${y} H${x2}`, null, tip, look, added, both),
              gap, xr, xg, strongest(ids.map(stateTo)));
      for (const id of ids) path("product", `M${pos[id].x},${y} V${top(id) - 2}`, "product", tip, stateTo(id), reasonedTo(id));
      if (xr !== null) reach.r.push(y);
      if (xg !== null) reach.g.push(y);
      joins.push(y);
    }
    // The vertical joining the lanes, above and below the out channel, in parts by the kinds that reach them
    if (joins.length > 1) {
      for (const side of [ys => ys.filter(y => y < out), ys => ys.filter(y => y > out)]) {
        const r = side(reach.r), g = side(reach.g);
        const end = ys => ys.length ? ys.reduce((a, b) => Math.abs(b - out) > Math.abs(a - out) ? b : a) : null;
        if (r.length || g.length)
          stretch((y1, y2, look, added, both) => path("product", `M${gap},${y1} V${y2}`, null, tip, look, added, both),
                  out, end(r), end(g), trunk);
      }
    }
    // A product leaving from here is labelled at its exit instead
    if (!(exits[src + "\u0000" + product] && trunkFaded))
      once(src + "\u0000" + product, (all, mixed) => label(product, (pos[src].x + gap) / 2, out + 11, "middle", trunkFaded || !derived(src), all, mixed));
  }

  // Steps, each with the nodes that necessitate it, and its forecast where the project shown has one; once
  // executed, its recorded value beside its forecast. A step executing, or executed, is hatched as far as
  // it has got.
  for (const s of steps) {
    const { x, y } = pos[s.id];
    const nodes = necessitating(M, s.id);
    const shown = values(s.id).join(", ");
    const tip = `${s.name}\njob: ${M.G.jobs[s.job].name}\nnecessitated by: ${nodes.join(", ") || "none"}` +
                (shown ? (view?.recorded?.[s.id] ? `\nrecorded / forecast: ${shown}` : `\nforecast at r ${view.r}: ${shown}`) : "");
    const g = box("step", x, y, nodeW, nodeH, text[s.id], tip, s.id, fadedStep(s.id));
    const done = view?.progress?.[s.id];
    if (done !== undefined) {
      g.querySelector("rect").after(svgEl("rect", { class: "hatch", "data-id": s.id, "data-w": nodeW,
        x: x - nodeW / 2, y: y - nodeH / 2, width: nodeW * done, height: nodeH, rx: 3, fill: "url(#hatch)" }));
    }
    if (view?.late?.has(s.id)) {
      const [l, r, t, b] = [x - nodeW / 2 + 4, x + nodeW / 2 - 4, y - nodeH / 2 + 3, y + nodeH / 2 - 3];
      g.append(svgEl("path", { class: "late", d: `M${l},${t} L${r},${b} M${l},${b} L${r},${t}` }));
      g.querySelector("title").textContent += "\nwould come before steps already executed, so the extension cannot add it";
    }
    svg.append(g);
  }
  throughSteps();
  svg.append(squiggles);
  // The labels of the skipped steps a squiggle runs through, again over it, haloed so it breaks around them
  const halos = svgEl("g", { class: "node faded" });
  for (const id of Object.keys(arrivals)) {
    for (const t of svg.querySelectorAll(`.node.faded[data-id="${id}"] text`)) {
      const c = t.cloneNode(true);
      c.classList.add("halo");
      halos.append(c);
    }
  }
  svg.append(halos);

  // The project's own value, in the panel's header
  const value = document.querySelector("#process .project-value");
  value.textContent = view?.delivered
    ? "Delivered: " + Object.entries(view.delivered).map(([m, v]) =>
        `${m} ${+v.toFixed(2)}` + (view.values?.[m] !== undefined
          ? `, against ${+view.values[m].toFixed(2)} forecast` + error(v, view.values[m]).map(e => ` (${e})`).join("") : "")).join("; ") + (view.values ? ` at r ${view.r}` : "")
    : view?.values
    ? "Project: " + Object.entries(view.values).map(([m, v]) => `${m} ${+v.toFixed(2)}`).join(", ") + ` at r ${view.r}`
    : "";

  const labelBox = el("div", "labels"), graphBox = el("div", "graph");
  panel.querySelector(".line-key").hidden = !arcs.some(reasoned);   // a key wherever an importer added lines
  if (whole) {
    // One picture: the lane labels, the graph beside them, and in its top right corner, above the first lane's
    // boxes, the key, in the report's words: the line's style, where it runs (every arc carries a product; dashed
    // between jobs, labelled with it), then its colour, where it came from (recorded by the source, or reasoned);
    // a kind hidden in the drawing, or not in it, left out
    const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    const showing = e => !panel.classList.contains(reasoned(e) ? "hide-added" : "hide-given");
    const drawn = arcs.filter(showing), ink = "#555";
    const shown = [
      ...(drawn.some(e => !crossing.includes(e)) ? [["within a job", [[ink, 1.2, ""]]]] : []),
      ...(drawn.some(e => crossing.includes(e)) ? [["between jobs", [[ink, 1, "4 2"]]]] : []),
      ...(drawn.some(e => !reasoned(e)) ? [["recorded", [[css("--node-stroke"), 1.2, ""], [css("--product"), 1.2, ""]]]] : []),
      ...(drawn.some(reasoned) ? [["reasoned", [["#a3a3a3", 1.2, ""]]]] : [])];
    const image = svgEl("svg", { class: "whole-image", width: labelW + graphW, height: graphH });
    const left = svgEl("g"), right = svgEl("g", { transform: `translate(${labelW},0)` });
    left.append(...labels.childNodes);
    right.append(...svg.childNodes);
    image.append(left, right);
    if (shown.length) {
      const widths = shown.map(([text]) => 28 + measure(text));
      const keyW = widths.reduce((a, b) => a + b, 0) + 18 * (shown.length - 1) + 16;
      const key = svgEl("g", { class: "whole-key", transform: `translate(${labelW + graphW - keyW - 8},6)` });
      key.append(svgEl("rect", { width: keyW, height: 20, rx: 3, fill: "#fff", stroke: "#e6e4e0" }));
      let x = 8;
      shown.forEach(([text, samples], n) => {
        const w = 22 / samples.length;                   // "recorded" in both its colours, side by side
        samples.forEach(([colour, width, dash], k) =>
          key.append(svgEl("line", { x1: x + k * w, y1: 10, x2: x + (k + 1) * w, y2: 10, stroke: colour,
                                     "stroke-width": width + .4, ...(dash ? { "stroke-dasharray": dash } : {}) })));
        const t = svgEl("text", { x: x + 28, y: 10, "dominant-baseline": "middle" });
        t.textContent = text;
        key.append(t);
        x += widths[n] + 18;
      });
      image.append(key);
    }
    graphBox.append(image);
    body.replaceChildren(labelBox, graphBox);           // labelBox empty: the run's tokens read where it begins
    return;
  }
  labelBox.append(labels);
  graphBox.append(svg);
  graphBox.addEventListener("scroll", () => { labelBox.scrollTop = graphBox.scrollTop; });
  body.replaceChildren(labelBox, graphBox);
  // The graph's horizontal scrollbar takes some of its height: the labels leave as much room at their
  // foot, so the two scroll together all the way down
  labelBox.style.paddingBottom = `${graphBox.offsetHeight - graphBox.clientHeight}px`;
}
