// The 3D view of the model, combined, drawn from the same relational layout (layout.js) as the 2D panels: the
// process lies flat on the ground, each step a tile at its order along x and its row across z, the products as lines
// on the ground between them; the master specification stands upright at the start of the process, at 90 degrees to
// it, each node linked down to the steps it necessitates; the agents stand on the same ground beyond the process; and
// on each step and each agent stands its stack, the height free for data.
// Drag to orbit, scroll to zoom; hovering a stack's segment says what it is.

import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const ORDER = 4.5, ROW = 3, LANE_GAP = 1.5;     // ground spacing: between orders, rows and lanes
const TILE = 2, TILE_H = 0.2, STACK = 6;        // a step's tile, its thickness, and the tallest stack
const WALL = -3.5;                              // where the specification stands, before the first order
const AGENTS = 3.5;                             // how far beyond the process's far edge the agents stand

let view = null;                                // {renderer, scene, camera, controls, tip, pickable}

// Draws, or redraws, the view in container: the model M, its layouts, the stacks' data {step: {agent: value}}, the
// worker colours and a description of what the stacks show
export function render3D(container, { M, process: P, specification: S, stacks, colour, units }) {
  if (!view || view.container !== container) view = setup(container);
  const { scene } = view;
  scene.clear();
  view.pickable = [];
  scene.add(new THREE.AmbientLight(0xffffff, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.8);
  sun.position.set(-6, 14, 10);
  scene.add(sun);

  // Ground places: each lane's rows across z, its steps centred on them
  const laneZ = [];
  let z = 0;
  for (const lane of P.lanes) { laneZ.push(z); z += lane.rows * ROW + LANE_GAP; }
  const depthZ = z - LANE_GAP;
  const at = {};
  for (const s of M.G.steps) {
    const { order, lane, parallel } = P.steps[s.id];
    const row = parallel.index + (P.lanes[lane].rows - parallel.of) / 2;
    at[s.id] = new THREE.Vector3(order * ORDER, 0, laneZ[lane] + row * ROW + ROW / 2);
  }
  const width = (P.orders - 1) * ORDER;

  // The ground and the lanes on it
  P.lanes.forEach((lane, i) => {
    const strip = new THREE.Mesh(new THREE.BoxGeometry(width + ORDER * 1.5 - WALL, 0.02, lane.rows * ROW),
                                 new THREE.MeshLambertMaterial({ color: i % 2 ? 0xf3f1ec : 0xfaf9f7 }));
    strip.position.set((WALL + width + ORDER * 0.75) / 2, -0.01, laneZ[i] + lane.rows * ROW / 2);
    scene.add(strip);
    const job = M.G.jobs.find(j => j.id === lane.job);
    scene.add(label(job.name, new THREE.Vector3(width + ORDER * 0.6, 0.05, laneZ[i] + lane.rows * ROW / 2), 0.5, "#999", true));
  });

  // The steps, as tiles
  for (const s of M.G.steps) {
    const tile = new THREE.Mesh(new THREE.BoxGeometry(TILE, TILE_H, TILE),
                                new THREE.MeshLambertMaterial({ color: 0xefe9e0 }));
    tile.position.copy(at[s.id]).setY(TILE_H / 2);
    scene.add(tile);
    scene.add(edges(tile, 0x8a6d4a));
    scene.add(label(s.name, at[s.id].clone().add(new THREE.Vector3(0, TILE_H + 0.01, TILE / 2 + 0.45)), 0.45, "#4a3c28", true));
  }

  // The products, as lines on the ground: between steps, along a row or turning midway between orders; into and out
  // of the process, short lines in from before and out to after
  const y = 0.03;
  for (const e of M.G.arcs) {
    if (e.src !== null && e.tgt !== null) {
      const a = at[e.src], b = at[e.tgt], turn = a.x + ORDER / 2;
      line([[a.x + TILE / 2, y, a.z], [turn, y, a.z], [turn, y, b.z], [b.x - TILE / 2, y, b.z]], 0x8a6d4a);
    } else if (e.src === null) {
      const b = at[e.tgt];
      line([[b.x - TILE / 2 - 1.4, y, b.z], [b.x - TILE / 2, y, b.z]], 0x157f8f);
    } else {
      const a = at[e.src];
      line([[a.x + TILE / 2, y, a.z], [a.x + TILE / 2 + 1.4, y, a.z]], 0x157f8f);
    }
  }

  // The master specification, upright at the start of the process: a wall facing along the flow, each node a tile
  // on it, by its index down the wall and its depth across, linked down to each step it necessitates
  const wallH = Math.max(3, S.count * 1.2 + 1.5);
  const wall = new THREE.Mesh(new THREE.BoxGeometry(0.1, wallH, depthZ),
                              new THREE.MeshLambertMaterial({ color: 0xe8f5ea, transparent: true, opacity: 0.6 }));
  wall.position.set(WALL, wallH / 2, depthZ / 2);
  scene.add(wall);
  const nodes = [];
  const walk = n => { nodes.push(n); (n.children ?? []).forEach(walk); };
  walk(M.T);
  for (const n of nodes) {
    const { depth, index } = S.nodes[n.id];
    const p = new THREE.Vector3(WALL + 0.12, wallH - 1 - index * 1.2, 1 + depth * 1.2);
    const tile = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.8, 1.4), new THREE.MeshLambertMaterial({ color: 0xefe9e0 }));
    tile.position.copy(p);
    scene.add(tile);
    scene.add(edges(tile, 0x8a6d4a));
    scene.add(label(n.name, p.clone().add(new THREE.Vector3(0.1, 0, 0)), 0.45, "#4a3c28"));
    for (const s of n.steps) if (at[s]) line([[p.x + 0.05, p.y, p.z], [at[s].x, TILE_H, at[s].z]], 0x999999, true);
  }

  // The stacks: on each step, a segment for each worker, in their colour, the tallest stack STACK high; its total
  // labelled above it
  const totals = Object.fromEntries(M.G.steps.map(s => [s.id, Object.values(stacks[s.id] ?? {}).reduce((a, b) => a + b, 0)]));
  const most = Math.max(0, ...Object.values(totals));
  const fix = v => v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toFixed(2);
  for (const s of M.G.steps) {
    if (!most) break;
    let h0 = TILE_H;
    for (const a of M.agents) {
      const v = stacks[s.id]?.[a.id];
      if (v === undefined) continue;
      const h = v / most * STACK;
      const seg = new THREE.Mesh(new THREE.BoxGeometry(TILE * 0.55, h, TILE * 0.55),
                                 new THREE.MeshLambertMaterial({ color: colour(a.id) }));
      seg.position.set(at[s.id].x, h0 + h / 2, at[s.id].z);
      seg.userData.tip = `${a.name} at ${s.name}: ${fix(v)}, ${units}`;
      scene.add(seg);
      scene.add(edges(seg, 0xffffff));
      view.pickable.push(seg);
      h0 += h;
    }
    scene.add(label(fix(totals[s.id]), new THREE.Vector3(at[s.id].x, h0 + 0.4, at[s.id].z), 0.4, "#4a3c28"));
  }

  // The agents, on the same ground beyond the process, where the Agents panel stands above it in 2D: a row of
  // columns, each in its agent's colour, as tall as the sum of their segments across the steps, on the stacks' scale,
  // named and with their total
  const row = -AGENTS;
  const span = Math.max(width, (M.agents.length - 1) * 2.2);
  const band = new THREE.Mesh(new THREE.BoxGeometry(span + ORDER, 0.02, 2.6), new THREE.MeshLambertMaterial({ color: 0xe6f0fb }));
  band.position.set(span / 2, -0.01, row);
  scene.add(band);
  M.agents.forEach((a, k) => {
    const total = M.G.steps.reduce((sum, s) => sum + (stacks[s.id]?.[a.id] ?? 0), 0);
    const x = M.agents.length > 1 ? k * span / (M.agents.length - 1) : span / 2;
    scene.add(label(a.name, new THREE.Vector3(x, 0.03, row + 1.0), 0.45, "#2f5f9e", true));
    if (!most || !total) return;
    const h = total / most * STACK;
    const column = new THREE.Mesh(new THREE.BoxGeometry(1.1, h, 1.1), new THREE.MeshLambertMaterial({ color: colour(a.id) }));
    column.position.set(x, h / 2, row);
    column.userData.tip = `${a.name}, across the steps: ${fix(total)}, ${units}`;
    scene.add(column);
    scene.add(edges(column, 0xffffff));
    view.pickable.push(column);
    scene.add(label(fix(total), new THREE.Vector3(x, h + 0.4, row), 0.4, "#2f5f9e"));
  });

  // Looking at the middle of the process from in front, to one side and above, the first time only
  const centre = new THREE.Vector3((WALL + width) / 2, 1.5, (depthZ - AGENTS) / 2);
  if (!view.aimed) {
    view.camera.position.set(centre.x + 3, 11, centre.z + width + 12);
    view.controls.target.copy(centre);
    view.aimed = true;
  }
  resize3D();
}

// Fits the view to its container's size
export function resize3D() {
  if (!view) return;
  const { renderer, camera, container } = view;
  const w = container.clientWidth, h = container.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}

// Stops drawing, once the view is left
export function stop3D() {
  if (!view) return;
  view.renderer.setAnimationLoop(null);
  view.renderer.dispose();
  view.tip.remove();
  view = null;
}

function setup(container) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(devicePixelRatio);
  renderer.setClearColor(0xffffff);
  renderer.domElement.className = "view3d";
  container.replaceChildren(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 500);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.maxPolarAngle = Math.PI / 2 - 0.05;  // never below the ground
  const tip = document.createElement("div");
  tip.className = "tip3d";
  tip.hidden = true;
  document.body.append(tip);
  const v = { container, renderer, scene, camera, controls, tip, pickable: [], aimed: false };

  const ray = new THREE.Raycaster(), pointer = new THREE.Vector2();
  renderer.domElement.addEventListener("pointermove", event => {
    const r = renderer.domElement.getBoundingClientRect();
    pointer.set((event.clientX - r.left) / r.width * 2 - 1, -(event.clientY - r.top) / r.height * 2 + 1);
    ray.setFromCamera(pointer, camera);
    const hit = ray.intersectObjects(v.pickable)[0];
    tip.hidden = !hit;
    if (hit) {
      tip.textContent = hit.object.userData.tip;
      tip.style.left = event.clientX + 12 + "px";
      tip.style.top = event.clientY + 12 + "px";
    }
  });
  renderer.domElement.addEventListener("pointerleave", () => { tip.hidden = true; });
  renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
  return v;
}

function line(points, color, dashed = false) {
  const geometry = new THREE.BufferGeometry().setFromPoints(points.map(p => new THREE.Vector3(...p)));
  const material = dashed ? new THREE.LineDashedMaterial({ color, dashSize: 0.25, gapSize: 0.18 })
                          : new THREE.LineBasicMaterial({ color });
  const l = new THREE.Line(geometry, material);
  if (dashed) l.computeLineDistances();
  view.scene.add(l);
}

function edges(mesh, color) {
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry), new THREE.LineBasicMaterial({ color }));
  e.position.copy(mesh.position);
  return e;
}

// Text: facing the viewer, or lying flat on the ground
function label(text, position, size, color, flat = false) {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  const px = 64;
  ctx.font = `${px}px system-ui, sans-serif`;
  canvas.width = Math.ceil(ctx.measureText(text).width) + 8;
  canvas.height = px * 1.3;
  ctx.font = `${px}px system-ui, sans-serif`;
  ctx.fillStyle = color;
  ctx.textBaseline = "middle";
  ctx.fillText(text, 4, canvas.height / 2);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  const w = size * canvas.width / canvas.height;
  if (flat) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, size), new THREE.MeshBasicMaterial({ map: texture, transparent: true }));
    m.rotation.x = -Math.PI / 2;
    m.position.copy(position);
    return m;
  }
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true }));
  s.scale.set(w, size, 1);
  s.position.copy(position);
  return s;
}
