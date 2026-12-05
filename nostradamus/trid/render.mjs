// Рендер кадров 3D-контейнера без окна (Chrome + программный WebGL) → trid/frames/<key>/NNNNN.jpg
import puppeteer from 'puppeteer';
import fs from 'node:fs';
const KEY = process.env.KEY, SPEC = process.env.SPEC;            // SPEC — url spec.json относительно сервера
const OUT = `trid/frames/${KEY}`; fs.mkdirSync(OUT, { recursive: true });
const browser = await puppeteer.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl', '--window-size=1920,1080', '--disable-gpu-vsync'] });
const page = await browser.newPage();
page.on('console', m => console.log('[page]', m.text()));
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
await page.goto(`http://localhost:8000/trid/index.html?spec=${encodeURIComponent(SPEC)}`, { waitUntil: 'load', timeout: 180000 });
await page.waitForFunction('window.READY === true', { timeout: 180000 });
const total = await page.evaluate('window.TOTAL_FRAMES');
console.log(`углы кадра 0:`, JSON.stringify(await page.evaluate('window.corners(0)')), `· кадров ${total}`);
const t0 = Date.now();
for (let n = 0; n < total; n++) {
  const data = await page.evaluate(n => window.renderFrame(n), n);
  fs.writeFileSync(`${OUT}/${String(n).padStart(5, '0')}.jpg`, Buffer.from(data.split(',')[1], 'base64'));
  if (n % 60 === 0 || n === total - 1) console.log(`кадр ${n}/${total}, прошло ${((Date.now() - t0) / 1000).toFixed(0)} с`);
}
await browser.close();
