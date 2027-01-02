// usage: node stills.mjs page.html out.png t1,t2,... [w]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
const [page_, out, ts, w = '360'] = process.argv.slice(2);
const W = +w, H = Math.round(W * 16 / 9);
const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const p = await b.newPage();
const errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
await p.goto('file://' + fs.realpathSync(page_) + `?w=${W}&h=${H}&capture=1`);
try { await p.evaluate(() => window.READY); } catch (e) { errs.push('READY ' + e); }
const times = ts.split(',').map(Number), urls = [];
for (const t of times) urls.push(await p.evaluate((f) => window.captureFrame(f, 'image/jpeg', 0.85), Math.round(t * 24)).catch((e) => { errs.push(String(e)); return null; }));
const html = `<body style="margin:0;background:#fff;display:flex">${urls.filter(Boolean).map((u) => `<img src="${u}" width="${W}">`).join('')}</body>`;
await p.setViewportSize({ width: W * times.length, height: H }); await p.setContent(html); await p.screenshot({ path: out });
console.log(errs.length ? 'ERRORS:\n' + errs.slice(0, 8).join('\n') : 'ok ' + out); await b.close();
})();
