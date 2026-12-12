// Moving proxy for the QA gate: node proxy_shoot.mjs <outdir> <from> <to> [#proxy]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, 'web');
const req = createRequire(path.join(here, '..', '..', 'tools', 'package.json')); const { chromium } = req('playwright');
const [, , out, a, b, hash = '#proxy'] = process.argv; fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, s) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'text/html' }); fs.createReadStream(p).pipe(s); }).listen(0);
await new Promise((r) => srv.on('listening', r));
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await br.newPage({ viewport: { width: 640, height: 360 } }); pg.on('pageerror', (e) => console.log('ERR', e.message));
await pg.goto(`http://localhost:${srv.address().port}/index.html${hash}`); await pg.waitForFunction(() => window.ready || window.err, null, { timeout: 180000 });
const t0 = Date.now();
for (let f = +a; f <= +b; f++) { const fn = path.join(out, `f${String(f).padStart(4, '0')}.jpg`); if (fs.existsSync(fn)) continue;
  const d = await pg.evaluate((f) => { window.renderFrame(f); return document.getElementById('c').toDataURL('image/jpeg', 0.85); }, f);
  fs.writeFileSync(fn, Buffer.from(d.split(',')[1], 'base64')); }
console.log(`done ${a}-${b} ${((Date.now() - t0) / 1000).toFixed(0)} s`); await br.close(); srv.close();
