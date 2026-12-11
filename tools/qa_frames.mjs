// Full-frame QA: node tools/qa_frames.mjs <project>/web out.json [from-to]
// Steps every frame (no rendering) and records faces, principals, crops, sizes, collisions, occlusion, seats, floor, teleports, props.
import fs from 'fs'; import { openPage } from './qa_page.mjs';
const [, , web, out, range = '0-2889'] = process.argv;
const [a, b] = range.split('-').map(Number);
const { pg, close } = await openPage(web);
const rows = await pg.evaluate(([a, b]) => { const r = []; for (let f = a; f <= b; f++) r.push(window.qaFrame(f)); return r; }, [a, b]);
fs.writeFileSync(out, JSON.stringify(rows));
const count = {}; rows.forEach((r) => r.issues.forEach((i) => { count[i.type] = (count[i.type] || 0) + 1; }));
console.log('frames', rows.length, 'issue-frames by type', count);
await close();
