// Playing a run back on the board: agents as tokens taking their contracts and moving from step to step,
// each step hatched as it executes, the experience it gives rising from it, and the project delivered.

import { el, wait } from "./util.js";
import { state, tokenOf, crewOf, PLAY_MS, executionsIn } from "./state.js";
import { dialog } from "./dialog.js";
import { renderAgents } from "./panels.js";
import { renderProcess } from "./process.js";

// Where each token stands: what it stands by, found afresh each time as the panels redraw, where by it,
// and how far down from there, so a token follows its step when the board redraws or scrolls
const placed = new WeakMap();
const put = (token, find, at, dy = 0) => {
  const target = find();
  if (!target) return;
  const [x, y] = at(target.getBoundingClientRect());
  const to = [x - token.offsetWidth / 2, y + dy - token.offsetHeight / 2];
  placed.set(token, { find, at, dy, to });
  token.style.transform = `translate(${to[0]}px, ${to[1]}px)`;
};
// Each token on the board back by what it stands by, where that has moved: at once, not walked
export const reposition = () => {
  for (const t of document.querySelectorAll(".tokens .token:not(.home)")) {
    const p = placed.get(t), target = p?.find();
    if (!target) continue;
    const [x, y] = p.at(target.getBoundingClientRect());
    const to = [x - t.offsetWidth / 2, y + p.dy - t.offsetHeight / 2];
    if (Math.abs(to[0] - p.to[0]) < 1 && Math.abs(to[1] - p.to[1]) < 1) continue;
    const walking = t.style.transition;
    t.style.transition = "none";
    put(t, p.find, p.at, p.dy);
    t.getBoundingClientRect();
    t.style.transition = walking;
  }
};
window.addEventListener("scroll", reposition, true);
window.addEventListener("resize", reposition);

// Takes the tokens off the board: a gain still rising stays, and a token going home finishes its way
export const clearTokens = () => {
  for (const t of document.querySelectorAll(".tokens .token:not(.home)")) t.remove();
  for (const j of Object.keys(tokenOf)) delete tokenOf[j];
  for (const j of Object.keys(crewOf)) delete crewOf[j];
};

// Plays back the part of a run just executed, as a board game. Each job newly taken has its agent, a
// token, self-select the contract, moving from the Agents panel to its lane. Then the project's time runs
// over the steps executed, at PLAY_MS[speed] for the whole project: each token moves to its job's next
// step, waiting there until the step's inputs arrive, and the step is hatched as it executes, its start
// and finish those the model accumulates from the recorded values. The tokens stay on the board while the
// project is in progress, and leave once it is delivered. The dialog follows the run's events.
//
// In a replay, everyone recorded on a job's steps comes on with its holder, all to the job's starting
// line together, one below another; the holder's token carries the contract and moves to each of the
// job's steps, each other token to the steps its agent is recorded on, going home after its last.
export async function animate(run, fresh = true) {
  const mine = state.runs;                               // stops where a Reset changes runs
  const later = ["taken", "recorded", "delivered"];
  if (fresh) dialog.state(run.events.filter(e => !later.includes(e.kind)));   // later waves add to it
  const tokens = document.querySelector(".tokens");
  const STACK = 18;                                      // a job's tokens one below another, this far apart
  const crew = j => (run.crew?.[j] ?? []).filter(a => a !== run.taken[j]);   // the others on job j, in order
  const slot = (j, agent) => STACK * (crew(j).indexOf(agent) + 1);
  const beside = r => [document.querySelector("#process .labels").getBoundingClientRect().left + 18,
    r.top + r.height / 2];                                          // at the left of a lane's label
  const corner = r => [r.left + 4, r.top + 2];                      // on a step's top-left corner
  const centre = r => [r.left + r.width / 2, r.top + r.height / 2];
  const laneLabel = j => () => document.querySelector(`#process .lane-label[data-id="${j}"]`);
  const stepBox = s => () => document.querySelector(`#process .node.step[data-id="${s}"] rect`);
  const chipOf = (j, a) => () => document.querySelector(`#agents .type[data-id="${j}"] .instance[data-id="${a}"]`);
  const redraw = () => { renderAgents(state.model); renderProcess(state.model); reposition(); };   // tokens follow

  // The project as it now stands, grown by any extension, with the steps executed so far
  const executed = run.executed;
  Object.assign(state.view, {
    steps: new Set(run.process.steps), carried: new Set(run.process.carried), leaving: new Set(run.process.leaving),
    taken: state.view.taken ?? {}, crew: state.view.crew ?? {}, recorded: state.view.recorded ?? {},
    progress: state.view.progress ?? {},
  });
  for (const s of executed) state.view.progress[s] = 0;
  redraw();

  // Tokens: those already on the board where the page was reloaded, then the contracts newly taken, one
  // job after another. A job that has ended has gone home, unless an extension has given it more steps.
  const jobOf = s => state.model.G.steps[s].job;
  const ended = j => [...state.view.steps].filter(s => jobOf(s) === j).every(s => s in state.view.recorded);
  // A token carries its agent's experience in the job, executions so far, as its chip does
  const token = (j, agent) => {
    const t = el("span", "instance token", agent);
    t.append(el("small", "count", executionsIn(state.model, agent, j)));
    return tokens.appendChild(t);
  };
  // A handover: the agent no longer eligible at the steps added goes home, and the new holder comes on
  for (const [j, agent] of Object.entries(run.taken)) {
    const before = state.view.taken[j];
    if (!before || before === agent) continue;
    const t = tokenOf[j];
    delete tokenOf[j];
    delete state.view.taken[j];
    run.events.filter(e => e.kind === "handed over" && e.refs[0] === j).forEach(e => dialog.add(e));
    if (!t) continue;
    t.classList.add("home");
    t.style.transition = "transform 1s ease, opacity 1s ease";
    put(t, chipOf(j, before), centre);
    t.style.opacity = 0;
    setTimeout(() => t.remove(), 1000);
  }
  for (const [j, agent] of Object.entries(state.view.taken)) {
    if (tokenOf[j] || ended(j)) continue;
    const t = tokenOf[j] = token(j, agent);
    t.style.transition = "none";
    put(t, laneLabel(j), beside);
    t.getBoundingClientRect();
    t.style.transition = "";
  }
  // The contracts newly taken: every job's holder, and everyone else recorded on it, from their chips to its
  // starting line at once, so the walk on takes the same time however many jobs the project has. One with
  // no chip in the job, not listed under it, comes on at the starting line.
  const newly = Object.entries(run.taken).filter(([j]) => !state.view.taken[j]);
  const walk = (j, a, dy) => {
    const t = token(j, a);
    t.style.transition = "none";
    if (chipOf(j, a)()) put(t, chipOf(j, a), centre);
    else put(t, laneLabel(j), beside, dy);
    t.getBoundingClientRect();                                       // settles the start before moving
    t.style.transition = "";
    put(t, laneLabel(j), beside, dy);
    return t;
  };
  for (const [j, agent] of newly) {
    tokenOf[j] = walk(j, agent, 0);
    for (const a of crew(j)) (crewOf[j] ??= {})[a] = walk(j, a, slot(j, a));
  }
  if (newly.length) {
    await wait(550);
    if (state.runs !== mine) return;                                 // Reset stops the run here
    for (const [j, agent] of newly) {
      state.view.taken[j] = agent;
      if (crew(j).length) state.view.crew[j] = crew(j);
      run.events.filter(e => e.kind === "taken" && e.refs[0] === j).forEach(e => dialog.add(e));
    }
    redraw();
    await wait(300);
  }
  if (state.runs !== mine) return;
  if (!executed.length) return deliver();                // nothing left to execute: straight to delivery

  // Execution: when each step executed now starts and finishes, in the project's time, its share of the
  // project's whole time played over PLAY_MS[speed]. The whole is the delivered time once the project is
  // delivered, so a whole project always plays in PLAY_MS[speed], however far it ran from its forecast; a
  // part played before delivery takes its share of the forecast, the only whole then known.
  const m = Object.keys(run.delivery.accumulated)[0];
  const start = {}, finish = {};
  const timed = m !== undefined && executed.every(s => s in run.delivery.accumulated[m]);
  if (timed) {
    for (const s of executed) [start[s], finish[s]] = [run.delivery.arrived[m][s], run.delivery.accumulated[m][s]];
  } else {
    executed.forEach((s, k) => { start[s] = k; finish[s] = k + 1; });    // no time metric: one by one
  }
  const t0 = Math.min(...executed.map(s => start[s])), t1 = Math.max(...executed.map(s => finish[s]));
  const whole = !timed ? state.view.steps.size || executed.length
    : run.done && run.delivery.value?.[m] > 0 ? run.delivery.value[m]
    : run.offer?.values?.[m] > 0 ? run.offer.values[m] : t1 - t0 || 1;
  const sequence = Object.fromEntries(Object.keys(run.taken).map(j =>
    [j, executed.filter(s => jobOf(s) === j).sort((a, b) => start[a] - start[b])]).filter(([, steps]) => steps.length));
  const at = {};
  const finished = new Set();
  // Each step that finishes adds to its agent's experience there, on the board where the work is: the gain
  // rises from the step, executions first, then any floor's measure, and the token's count and the chip's
  // take it, the model's own figures reloaded once the run stops
  // Each agent recorded on the step gains its experience there, the holder where none is recorded
  const gain = s => {
    const j = jobOf(s);
    const agents = [].concat(run.agents?.[s] ?? state.view.taken[j]);
    let text = "";
    for (const agent of agents) {
      const amounts = run.delivery.gained[agent]?.[s] ?? {};
      const shown = ((state.experience[agent] ??= {})[s] ??= {});
      for (const [m, v] of Object.entries(amounts)) shown[m] = (shown[m] ?? 0) + v;
      const t = agent === state.view.taken[j] ? tokenOf[j] : crewOf[j]?.[agent];
      const count = t?.querySelector(".count");
      if (count) count.textContent = executionsIn(state.model, agent, j);
      text ||= Object.entries(amounts).sort(([a], [b]) => (b === "executions") - (a === "executions"))
        .map(([m, v]) => m === "executions" ? `+${v}` : `+${+v.toFixed(2)} ${m.split(".").pop()}`).join(" · ");
    }
    renderAgents(state.model);
    reposition();
    const r = stepBox(s)()?.getBoundingClientRect();
    if (!r || !text) return;
    const pop = tokens.appendChild(el("span", "gain", text));
    Object.assign(pop.style, { left: `${r.left + r.width / 2}px`, top: `${r.top - 4}px` });
    setTimeout(() => pop.remove(), 3300);
  };
  // A token goes quietly home to its agent's chip: the holder's once its job's steps are all executed,
  // another's after the last step it is recorded on
  const sendHome = async (j, agent, t) => {
    t.classList.add("home");
    t.style.transition = "transform 1s ease, opacity 1s ease";
    put(t, chipOf(j, agent), centre);
    t.style.opacity = 0;
    await wait(1000);
    t.remove();
  };
  const goHome = j => {
    const t = tokenOf[j];
    delete tokenOf[j];
    sendHome(j, state.view.taken[j], t);
    for (const [a, c] of Object.entries(crewOf[j] ?? {})) sendHome(j, a, c);
    delete crewOf[j];
  };
  await new Promise(resolve => {
    let last = performance.now(), share = 0;             // share: how much of this part has played
    const frame = now => {
      if (state.runs !== mine) return resolve();
      const span = Math.max(t1 - t0, 1e-9);
      share = Math.min(1, share + (now - last) / (PLAY_MS[state.speed] * span / whole));   // a faster speed carries on
      last = now;
      const t = t0 + share * span;
      let changed = false;
      for (const s of executed) {
        const span = finish[s] - start[s];
        const done = span > 0 ? Math.max(0, Math.min(1, (t - start[s]) / span)) : t >= start[s] ? 1 : 0;
        state.view.progress[s] = done;
        const hatch = document.querySelector(`#process .hatch[data-id="${s}"]`);
        if (hatch) hatch.setAttribute("width", hatch.dataset.w * done);
        if (done >= 1 && !finished.has(s)) {
          finished.add(s);
          state.view.recorded[s] = run.delivery.recorded[s];
          run.events.filter(e => e.kind === "recorded" && e.refs[0] === s).forEach(e => dialog.add(e));
          changed = true;
          gain(s);
          if (tokenOf[jobOf(s)] && ended(jobOf(s))) goHome(jobOf(s));
        }
      }
      if (changed) { renderProcess(state.model); reposition(); }
      for (const [j, steps] of Object.entries(sequence)) {
        if (!tokenOf[j]) continue;                       // gone home: its job has ended
        const next = steps.find(s => !finished.has(s)) ?? steps[steps.length - 1];
        if (at[j] !== next) {
          at[j] = next;
          put(tokenOf[j], stepBox(next), corner);
        }
        // The others on the job, each at the next step it is recorded on, below the holder's place, home
        // after its last
        for (const [a, c] of Object.entries(crewOf[j] ?? {})) {
          const onSteps = steps.filter(s => [].concat(run.agents?.[s] ?? []).includes(a));
          const own = onSteps.find(s => !finished.has(s));
          if (own === undefined) {
            delete crewOf[j][a];
            sendHome(j, a, c);
          } else if (at[`${j} ${a}`] !== own) {
            at[`${j} ${a}`] = own;
            put(c, stepBox(own), corner, slot(j, a));
          }
        }
      }
      if (finished.size < executed.length) requestAnimationFrame(frame);
      else resolve();
    };
    requestAnimationFrame(frame);
  });
  return deliver();

  // Delivery: the tokens leave, and the project's value is read against its forecast. In progress, the
  // tokens stay where they are.
  async function deliver() {
    if (state.runs !== mine || !run.done) return;
    await wait(400);
    if (state.runs !== mine) return;
    for (const t of Object.values(tokenOf)) t.style.opacity = 0;
    for (const c of Object.values(crewOf)) for (const t of Object.values(c)) t.style.opacity = 0;
    state.view.delivered = run.delivery.value;
    run.events.filter(e => e.kind === "delivered").forEach(e => dialog.add(e));
    await wait(400);
    clearTokens();
  }
}
