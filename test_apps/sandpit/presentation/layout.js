// The relational layout: where each part of the model sits, from its relations alone, as abstract coordinates, with
// no units, sizes or drawing. A view maps these to space as it chooses: the 2D panels to x and y on the page, a 3D
// view to the ground and the height above it.

// The master process. Each step's
//   order      its place along the flow: the longest path of products from the start, so a step comes after every
//              step it draws from, and steps on parallel paths share an order
//   lane       its job, by the jobs' listed order
//   parallel   its index among the steps of its lane at the same order, and how many there are, {index, of}, in
//              the steps' listed order
// and each lane's rows, the most steps of it sharing an order; and orders, how many there are.
// Products are not placed: they run between their steps' places.
export function processLayout(G) {
  const supplies = new Map(G.steps.map(s => [s.id, []]));
  for (const e of G.arcs) if (e.src !== null && e.tgt !== null) supplies.get(e.tgt).push(e.src);
  const lane = Object.fromEntries(G.jobs.map((j, i) => [j.id, i]));
  const order = {};
  const visiting = new Set();
  const place = s => {
    if (s in order) return order[s];
    if (visiting.has(s)) throw new Error(`the products form a cycle through ${s}`);
    visiting.add(s);
    order[s] = Math.max(-1, ...supplies.get(s).map(place)) + 1;
    visiting.delete(s);
    return order[s];
  };
  G.steps.forEach(s => place(s.id));

  const steps = {}, rows = G.jobs.map(() => 1);
  for (const s of G.steps) {
    const L = lane[s.job];
    const sharing = G.steps.filter(x => lane[x.job] === L && order[x.id] === order[s.id]);
    steps[s.id] = { order: order[s.id], lane: L, parallel: { index: sharing.indexOf(s), of: sharing.length } };
    rows[L] = Math.max(rows[L], sharing.length);
  }
  return { steps, lanes: G.jobs.map((j, i) => ({ job: j.id, rows: rows[i] })),
           orders: Math.max(0, ...Object.values(order)) + 1 };
}

// The master specification, a tree of nodes, each with its children. Each node's
//   depth      how far it is from the root, the root 0
//   index      its place in the tree read depth first, the root 0, so each node comes after its parent
// and nodes, how many there are.
export function specificationLayout(T) {
  const nodes = {};
  let next = 0;
  const walk = (n, depth) => {
    nodes[n.id] = { depth, index: next++ };
    for (const c of n.children ?? []) walk(c, depth + 1);
  };
  walk(T, 0);
  return { nodes, count: next };
}
