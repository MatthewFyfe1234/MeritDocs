// Word count of a paper as rendered, per section, with the grey (paper-todo) share.
// Needs the dev server running (npm run dev). Usage, from the repo root:
//   node src/app/documents/papers/helpers/wordcount.mjs [doc-key] [port] [--sub]
// --sub breaks each section down by its subsections (h3) as well.
// doc-key defaults to trace-based-production; others: stigmergic-project-delivery, stigmergic-neural-network, ...
// Counts paragraphs, list items, captions and table cells; skips the abstract, headings and references.
import { existsSync } from 'node:fs';
import puppeteer from 'puppeteer';

const args = process.argv.slice(2).filter((a) => a !== '--sub');
const sub = process.argv.includes('--sub');
const doc = args[0] ?? 'trace-based-production';
const port = args[1] ?? '5173';
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe']
  .find((p) => existsSync(p));

const browser = await puppeteer.launch({ headless: 'new', ...(chrome ? { executablePath: chrome } : {}) });
try {
  const page = await browser.newPage();
  await page.goto(`http://localhost:${port}/?doc=${doc}`, { waitUntil: 'networkidle0', timeout: 60000 });
  await new Promise((r) => setTimeout(r, 1500));
  const sections = await page.evaluate(() => {
    const out = [];
    let cur = null, part = null;
    for (const el of document.querySelectorAll('h2, h3, p, li, figcaption, td')) {
      if (el.tagName === 'H2') {
        cur = { name: el.textContent.trim(), words: 0, grey: 0, parts: [] };
        part = null;
        out.push(cur);
        continue;
      }
      if (!cur || /^references$/i.test(cur.name)) continue;
      if (el.tagName === 'H3') {
        part = { name: el.textContent.trim(), words: 0, grey: 0 };
        cur.parts.push(part);
        continue;
      }
      // A paragraph inside a table cell or list item is counted with its container.
      if (el.parentElement?.closest('td, li') && el.tagName === 'P') continue;
      const n = (el.textContent.match(/\S+/g) || []).length;
      const g = el.closest('.paper-todo') ? n : 0;
      cur.words += n; cur.grey += g;
      if (part) { part.words += n; part.grey += g; }
    }
    return out;
  });
  if (!sections.length) throw new Error(`No sections found for ?doc=${doc}. Is the key right and the server up?`);
  const pad = (v) => String(v).padStart(7);
  console.log(`${pad('words')}${pad('grey')}  section`);
  let words = 0, grey = 0;
  for (const s of sections) {
    words += s.words; grey += s.grey;
    console.log(`${pad(s.words)}${pad(s.grey)}  ${s.name}`);
    if (sub) for (const p of s.parts) console.log(`${pad(p.words)}${pad(p.grey)}      ${p.name}`);
  }
  console.log(`${pad(words)}${pad(grey)}  total`);
} finally {
  await browser.close();
}
