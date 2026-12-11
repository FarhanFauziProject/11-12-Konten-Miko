// Full exploration plan: every concept gets the same panels on the same stage, camera rules and light.
import { FAMILY, TURN, EXPRS, COSTUMES, GENRES, crowdMember } from '../cast.js';
import { CONCEPTS } from '../concepts.js';

const Z = -1.4;                                     // actors stand on the casino aisle in front of TABLE 2
const PAIR_CAM = { pos: [0.15, 1.45, 2.9], look: [0, 0.85, Z], fov: 42 };
const TRIO_CAM = { pos: [0.2, 1.5, 3.4], look: [0, 0.85, Z], fov: 50 };
const FACE_CAM = { pos: [0.05, 1.3, 1.6], look: [0, 1.12, Z], fov: 40 };
const pair = (c, a, b, sp = 0.95) => [{ concept: c, x: -sp / 2, z: Z, spec: a }, { concept: c, x: sp / 2, z: Z, spec: b }];
const trio = (c, list, sp = 0.85) => list.map((s, i) => ({ concept: c, x: (i - 1) * sp, z: Z, spec: s }));
const seedOf = (c) => CONCEPTS.findIndex((x) => x.id === c) + 1;

// crowd: named supporting cast in front, seeded background citizens behind, stitched from three parallel camera positions
const CROWD_X = [-2.5, 0, 2.5];
function crowdActors(c) {
  const A = [];
  const front = [GENRES[0].cast[0], GENRES[1].cast[1], GENRES[2].cast[0], GENRES[3].cast[2], GENRES[4].cast[2], GENRES[3].cast[1]];
  front.forEach((s, i) => A.push({ concept: c, x: -3.3 + i * 1.32, z: Z + 0.5 + (i % 2) * 0.25, spec: { ...s, seed: i + 1 } }));
  for (let i = 0; i < 16; i++) { const r = crowdMember(i, 5); A.push({ concept: c, x: -4.2 + (i % 8) * 1.15 + (i > 7 ? 0.55 : 0), z: Z - 0.75 - (i > 7 ? 0.7 : 0), spec: r }); }
  return A;
}

export const jobs = [];
for (const C of CONCEPTS) {
  const c = C.id, F = FAMILY.map((s, i) => ({ ...s, seed: i + seedOf(c) }));
  jobs.push({ name: `${c}__fam1`, actors: pair(c, F[0], F[1]), cam: PAIR_CAM });
  jobs.push({ name: `${c}__fam2`, actors: pair(c, F[2], F[3], 0.85), cam: PAIR_CAM });
  jobs.push({ name: `${c}__fam3`, actors: pair(c, F[4], F[5], 1.05), cam: PAIR_CAM });
  jobs.push({ name: `${c}__turn1`, actors: pair(c, { ...TURN, view: 'front' }, { ...TURN, view: 'q' }), cam: PAIR_CAM });
  jobs.push({ name: `${c}__turn2`, actors: pair(c, { ...TURN, view: 'side' }, { ...TURN, view: 'back' }), cam: PAIR_CAM });
  for (let k = 0; k < 3; k++) jobs.push({ name: `${c}__expr${k + 1}`, actors: pair(c, { ...TURN, expr: EXPRS[k * 2] }, { ...TURN, expr: EXPRS[k * 2 + 1] }, 0.62), cam: FACE_CAM });
  for (let k = 0; k < 3; k++) jobs.push({ name: `${c}__cost${k + 1}`, actors: pair(c, { ...COSTUMES[k * 2], seed: 1 }, { ...COSTUMES[k * 2 + 1], seed: 2 }), cam: PAIR_CAM });
  const crowd = crowdActors(c);
  CROWD_X.forEach((x, k) => jobs.push({ name: `${c}__crowd${k + 1}`, actors: crowd, cam: { pos: [x, 1.7, 3.4], look: [x, 0.9, Z], fov: 46 } }));
  GENRES.forEach((G, k) => jobs.push({ name: `${c}__genre${k + 1}`, actors: trio(c, G.cast.map((s, i) => ({ ...s, seed: i + 7 }))), cam: TRIO_CAM }));
}
// cross-concept comparison lineup: adult man + adult woman of every concept, same camera
for (const C of CONCEPTS) jobs.push({ name: `cmp__${C.id}`, actors: pair(C.id, { ...FAMILY[0], seed: 2 }, { ...FAMILY[1], seed: 3 }, 0.9), cam: PAIR_CAM });
// regression probes: production frames rendered in the same page after the lab was used
for (const f of [0, 800, 1400, 2200]) jobs.push({ name: `probe__f${String(f).padStart(4, '0')}`, actors: [], thenFrame: f });
if (process.env.ONLY) { const keep = process.env.ONLY.split(','); const k = jobs.filter((j) => keep.some((p) => j.name.startsWith(p))); jobs.length = 0; jobs.push(...k); }
