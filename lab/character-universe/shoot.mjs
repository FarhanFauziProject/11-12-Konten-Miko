// Lab still driver. usage: node shoot.mjs <page.html> <outdir> <plan.mjs> [--gpu]
// Serves the repo root, opens the lab page, then for every job in plan.mjs calls window.labJob(job) in the page and writes the image.
// --gpu: laptop/PC mode (RTX): same flags as tools/render_pc.mjs. Default: cloud preview (SwiftShader).
import { chromium } from 'playwright'; import http from 'http'; import fs from 'fs'; import path from 'path'; import url from 'url';
const [,, page, outdir, planFile, flag] = process.argv;
const here = path.dirname(url.fileURLToPath(import.meta.url)), root = path.resolve(here, '../..');
const { jobs } = await import(url.pathToFileURL(path.resolve(planFile)).href);
fs.mkdirSync(outdir, { recursive: true });
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, s) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(s); }).listen(0);
await new Promise((r) => srv.on('listening', r));
const gpu = flag === '--gpu';
const ARGS = gpu ? ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force_high_performance_gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
let br = null; if (gpu) { try { br = await chromium.launch({ channel: 'msedge', args: ARGS }); } catch (e) {} }
if (!br) br = await chromium.launch({ args: ARGS });
const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on('console', (m) => { const t = m.text(); if (/ERR|rror/.test(t)) console.log('PAGE', t); }); pg.on('pageerror', (e) => console.log('ERR', e.message));
await pg.goto(`http://localhost:${srv.address().port}/lab/character-universe/${page}`);
await pg.waitForFunction(() => window.labReady || window.err, null, { timeout: 180000 });
if (await pg.evaluate(() => window.err)) { console.log('page error', await pg.evaluate(() => window.err)); process.exit(1); }
if (gpu) console.log('GPU:', await pg.evaluate(() => { const g = document.createElement('canvas').getContext('webgl'); const d = g && g.getExtension('WEBGL_debug_renderer_info'); return d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : 'unknown'; }));
const t0 = Date.now();
for (const j of jobs) {
  const d = await pg.evaluate((j) => window.labJob(j), j);
  if (!d) { console.log('no image for', j.name); continue; }
  fs.writeFileSync(path.join(outdir, j.name + (d.startsWith('data:image/png') ? '.png' : '.jpg')), Buffer.from(d.split(',')[1], 'base64'));
}
console.log(`done ${jobs.length} stills in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
await br.close(); srv.close();
