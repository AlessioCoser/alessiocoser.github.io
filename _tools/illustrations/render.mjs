import { chromium } from 'playwright';
import { readdirSync, readFileSync } from 'node:fs';
const [dir, outDir, contact] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 730, height: 383 }, deviceScaleFactor: 2 });
const files = readdirSync(dir).filter(f => f.endsWith('.svg')).sort();
const head = `<link href="https://fonts.googleapis.com/css2?family=PT+Mono&family=PT+Sans:wght@400;700&display=block" rel="stylesheet"><style>body{margin:0}svg{display:block}</style>`;
for (const f of files) {
  await p.setContent(head + readFileSync(`${dir}/${f}`, 'utf8'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: `${outDir}/${f.replace('.svg', '.png')}` });
}
if (contact) {
  const q = await b.newPage({ viewport: { width: 1500, height: 1220 } });
  const imgs = files.map(f => `<img src="data:image/png;base64,${readFileSync(`${outDir}/${f.replace('.svg','.png')}`).toString('base64')}" style="width:730px;margin:6px">`).join('');
  await q.setContent(`<body style="margin:0;display:flex;flex-wrap:wrap">${imgs}</body>`);
  await q.screenshot({ path: contact, fullPage: true });
}
await b.close();
