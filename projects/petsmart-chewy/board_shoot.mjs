// node board_shoot.mjs <outdir> [i,j,k | all] [--gpu]   -> outdir/p###.jpg + panels.json   (serves the repo root)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../..');
const require = createRequire(path.join(root, 'tools', 'package.json')); const { chromium } = require('playwright');
const out = path.resolve(process.argv[2] || 'board'); const sel = process.argv[3] || 'all'; const gpu = process.argv.includes('--gpu'); fs.mkdirSync(out, { recursive: true });
const types = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.mjs': 'text/javascript' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const port = srv.address().port;
const args = gpu ? ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force_high_performance_gpu'] : [];
let b; try { b = await chromium.launch(gpu ? { channel: 'msedge', args } : { args }); } catch { b = await chromium.launch({ args }); }
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', (e) => console.log('PAGEERR', e.message)); p.on('console', (m) => { if (m.type() === 'error' || m.text().startsWith('ERR')) console.log(m.text()); });
await p.goto(`http://localhost:${port}/projects/petsmart-chewy/web/board.html`); await p.waitForFunction('(window.ready && window.boardReady) || window.err', null, { timeout: 120000 });
const err = await p.evaluate('window.err'); if (err) { console.log('ERR', err); process.exit(1); }
const panels = await p.evaluate('window.PANELS'); fs.writeFileSync(path.join(out, 'panels.json'), JSON.stringify(panels, null, 1));
const idx0 = sel === 'all' ? panels.map((x) => x.i) : sel.split(',').map(Number); const idx = idx0;
if (process.argv.includes('--check')) { const rep = []; for (const i of idx) { const r = await p.evaluate((i) => window.check(i), i); const pr = panels[i]; const bad = [];
  if (!r.camInSet) bad.push('CAM-OUT-OF-SET');
  r.faces.forEach((f, k) => { const tag = (k === 0 ? 'principal ' : '') + f.who; if (!f.inFrame) bad.push(`${tag} OUT(${f.x},${f.y})`); if (f.occluded >= 0.5) bad.push(`${tag} OCCL ${f.occluded}`); if (k === 0 && !pr.wide && f.faceH < 0.05) bad.push(`${tag} SMALL ${f.faceH}`); if (f.faceH > 0.34) bad.push(`${tag} BIG ${f.faceH}`); });
  rep.push({ i, id: pr.id, bad, faces: r.faces }); if (bad.length) console.log(pr.id, `#${i}`, pr.set, bad.join(' | ')); }
  fs.writeFileSync(path.join(out, 'check.json'), JSON.stringify(rep, null, 1)); console.log('panels with issues:', rep.filter((x) => x.bad.length).length, '/', rep.length); await b.close(); srv.close(); process.exit(0); }
const t0 = Date.now();
for (const i of idx) { const url = await p.evaluate((i) => window.panel(i), i); fs.writeFileSync(path.join(out, `p${String(i).padStart(3, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64')); process.stdout.write(`${i} `); }
console.log(`\n${idx.length} panels in ${((Date.now() - t0) / 1000).toFixed(1)} s`); await b.close(); srv.close();
