// The demo, viewed only: every dataset tab chosen in turn, in a browser driven over the DevTools protocol, and for
// each, the four panels filled, the process drawn and the whole view drawn and left, with every console error and
// uncaught exception reported. Nothing is saved or run.
//
//    py app.py 8765          (a demo of its own, apart from one in use)
//    msedge --headless=new --remote-debugging-port=9333 --user-data-dir=<a folder of its own>
//    node simulation/demo_smoke.mjs [http://localhost:8765] [9333]

const page = process.argv[2] ?? "http://localhost:8765";
const port = process.argv[3] ?? "9333";
const target = await (await fetch(`http://localhost:${port}/json/new?about:blank`, { method: "PUT" })).json();
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(ok => ws.addEventListener("open", ok, { once: true }));

let next = 0;
const waiting = new Map(), errors = [];
ws.addEventListener("message", ({ data }) => {
  const m = JSON.parse(data);
  if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); }
  if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
  if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") errors.push(m.params.args.map(a => a.value ?? a.description).join(" "));
  if (m.method === "Log.entryAdded" && m.params.entry.level === "error") errors.push(`${m.params.entry.text} ${m.params.entry.url ?? ""}`);
});
const send = (method, params = {}) => new Promise(ok => { const id = ++next; waiting.set(id, ok); ws.send(JSON.stringify({ id, method, params })); });
const value = async expression => (await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true })).result?.result?.value;
const pause = ms => new Promise(ok => setTimeout(ok, ms));
async function until(expression, ms) {
  for (const end = Date.now() + ms; Date.now() < end; await pause(250)) if (await value(expression)) return true;
  return false;
}

await send("Runtime.enable");
await send("Log.enable");
await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
await send("Page.navigate", { url: page });
await until(`document.querySelectorAll(".tab").length > 0`, 30000);
const ids = await value(`[...document.querySelectorAll(".tab")].map(t => t.dataset.id)`);
console.log(`${ids.length} dataset tabs`);

// A panel is filled when its body has content besides notes (a refusal, or a note such as skillsets not shown)
const filled = `["agents", "resources", "specification", "process"].every(p => {
  const b = document.querySelector("#" + p + " .body");
  return b && [...b.children].some(c => !c.classList.contains("empty"));
}) && document.querySelector("#process .body svg")`;
let failed = 0;
for (const id of ids) {
  const before = errors.length, start = Date.now();
  await value(`document.querySelector('.tab[data-id="${id}"]').click()`);
  const shown = await until(`document.querySelector('.tab[data-id="${id}"]').getAttribute("aria-selected") === "true" && (${filled})`, 120000);
  const refused = shown ? null : await value(`document.querySelector(".panel .body > .empty")?.textContent ?? null`);
  let whole = false;
  if (shown) {
    await value(`document.querySelector(".whole-toggle").click()`);
    whole = await until(`document.querySelector(".whole-toggle").getAttribute("aria-pressed") === "true" && document.querySelector("#process svg")`, 20000);
    await value(`document.querySelector(".whole-toggle").click()`);
    await until(`document.querySelector(".whole-toggle").getAttribute("aria-pressed") === "false"`, 10000);
  }
  await pause(500);                                      // late errors from this tab land with it
  const mine = errors.slice(before);
  const ok = shown && whole && mine.length === 0;
  failed += !ok;
  console.log(`${ok ? "ok  " : "FAIL"} ${id} in ${((Date.now() - start) / 1000).toFixed(1)}s`
              + (shown ? "" : `: panels not filled${refused ? ` (${refused})` : ""}`)
              + (shown && !whole ? ": whole view not drawn" : "")
              + mine.map(e => `\n       ${e}`).join(""));
}
console.log(failed ? `${failed} of ${ids.length} tabs failed` : `all ${ids.length} tabs ok`);
await fetch(`http://localhost:${port}/json/close/${target.id}`);
ws.close();
process.exit(failed ? 1 : 0);
