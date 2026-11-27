// Loads a page headlessly and prints console errors, page errors and a short text sample.
// Usage: node scripts/check-page.mjs "<url>"
import puppeteer from 'puppeteer';

const url = process.argv[2];
const browser = await puppeteer.launch({
  headless: 'new',
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
});
const page = await browser.newPage();
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log(`[${m.type()}]`, m.text()); });
page.on('pageerror', e => console.log('[pageerror]', e.message));
page.on('response', r => { if (r.status() >= 400) console.log('[http]', r.status(), r.url()); });
await page.goto(url, { waitUntil: 'networkidle0', timeout: 60000 });
await new Promise(r => setTimeout(r, 2000));
const text = await page.evaluate(() => document.body.innerText);
console.log('--- text sample ---\n' + text.slice(0, 8000));
await page.screenshot({ path: process.argv[3] ?? 'page.png', fullPage: false });
await browser.close();
