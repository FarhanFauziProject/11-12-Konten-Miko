// Shot plan for "The Scratch That Robbed Monte Carlo" — timed to Raw/voice_tight.wav (96.28 s, 30 fps, whisper word frames).
// Sets (one world, X offsets): CASINO hall x∈[-20,20] z∈[-12,12] h 9 · PLAZA outside x∈[20,40] · MILL x∈[-82,-58] · HOME x∈[-118,-102] · WATCH room x∈[60,80].
import { M, clamp, lerp, lerp3, ramp, spline, blinkAt, walk, q } from './motion.js';

export const FPS = 30, TOTAL = 2890;
// table centres (felt top y=0.9), wheel sits at the +x end of each table
export const TABLES = [[-10, -4], [0, -4], [10, -4], [-10, 5], [0, 5], [10, 5]];
export const WHEEL = (i) => [TABLES[i][0] + 1.1, 0.95, TABLES[i][1]];

export const SHOTS = [
  { id: 'hook', a: 0, b: 201, light: 'casino' },
  { id: 'million', a: 202, b: 305, light: 'casino' },
  { id: 'mill', a: 306, b: 601, light: 'mill' },
  { id: 'send', a: 602, b: 689, light: 'mill' },
  { id: 'sits', a: 690, b: 890, light: 'casino' },
  { id: 'laugh', a: 891, b: 1025, light: 'casino' },
  { id: 'weeks', a: 1026, b: 1275, light: 'casino' },
  { id: 'bets', a: 1276, b: 1453, light: 'casino' },
  { id: 'night', a: 1454, b: 1690, light: 'night' },
  { id: 'loses', a: 1691, b: 1859, light: 'morning' },
  { id: 'swap', a: 1860, b: 1964, light: 'night' },
  { id: 'chair', a: 1965, b: 2151, light: 'home' },
  { id: 'scratch', a: 2152, b: 2324, light: 'casino' },
  { id: 'rebuild', a: 2325, b: 2554, light: 'casino' },
  { id: 'out', a: 2555, b: 2647, light: 'plaza' },
  { id: 'today', a: 2648, b: 2889, light: 'modern' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---------- lights (bright, saturated; night = readable blue through windows, warm lamps inside) ----------
const base = { az: 120, el: 55, hemi: 1.25, sunI: 2.1, fogNear: 30, fogFar: 260, sat: 1.12, vig: 0.18, shadowExt: 16,
  waterDeep: '#2c6c8c', waterShal: '#5aaec4', glint: '#effaff' };
export const LIGHTS = {
  casino: { ...base, sky: '#fff4e0', ground: '#9a6a50', sun: '#fff0d8', fog: '#f3dcc0', skyTop: '#5d9be0', skyHor: '#cfe4f7', win: '#bfe3ff' },
  night: { ...base, sky: '#f6e2c8', ground: '#6a4a5a', sun: '#ffd9a8', sunI: 1.8, hemi: 1.15, fog: '#c9b8d8', skyTop: '#1f3f9a', skyHor: '#3f6fd0', win: '#2f5fd8', gain: '#fff6ee' },
  morning: { ...base, az: 20, el: 20, sky: '#fff1dc', ground: '#a07a5a', sun: '#ffd8a0', sunI: 2.4, fog: '#ffe2c4', skyTop: '#7fb2ea', skyHor: '#ffd9b0', win: '#ffe3b8' },
  mill: { ...base, az: 200, el: 40, sky: '#eef0f4', ground: '#7a6a5a', sun: '#fff4e6', fog: '#d8d4cc', skyTop: '#8fb0d0', skyHor: '#dfe6ee', win: '#dfeaf2', sat: 1.06 },
  home: { ...base, sky: '#fff0dc', ground: '#a0704a', sun: '#ffe6c0', fog: '#f0d8bc', skyTop: '#6aa0e0', skyHor: '#d6e8f6', win: '#cfe8ff' },
  plaza: { ...base, az: 160, el: 14, sky: '#c9b6f0', ground: '#6a5070', sun: '#ffb47a', sunI: 2.6, fog: '#e8b8b0', skyTop: '#4c5fc0', skyHor: '#ffb98c', sunDisc: '#fff0c8', sunSize: 0.004, win: '#ffd890' },
  modern: { ...base, sky: '#e6f2ff', ground: '#4a5a70', sun: '#f4fbff', fog: '#c8d8ea', skyTop: '#3b6fd0', skyHor: '#b8d4f0', win: '#9fd0ff', sat: 1.1 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'sits' && f > 845) { const t = M.smooth(ramp(f, 850, 885)); L.win = t > 0.5 ? LIGHTS.night.win : L.win; L.skyTop = t > 0.5 ? LIGHTS.night.skyTop : L.skyTop; }
  return L;
};

// ---------- cameras ----------
// Compositions: {f, pos, look, fov, roll}. Each one arrives with a fast eased move (MOVE frames), then drifts by `d` (metres over the comp) with a slow roll.
const MOVE = 13;
const C = (f, pos, look, fov = 40, o = {}) => ({ f, pos, look, fov, ...o });
const COMPS = [
  // hook: clerks scribbling at six tables, never betting
  C(0, [-7.6, 1.5, 8.4], [-9.0, 1.25, 6.1], 40, { d: [2.4, 0.3, 0.6], roll: -2, move: 1 }),
  C(36, [-1.5, 2.3, 10.6], [-2.5, 1.2, 5.6], 46, { d: [3, 0.5, 0], roll: 1.5 }),
  C(74, [0, 6.6, 11.2], [0, 0.4, 0.2], 54, { d: [1.6, -0.4, -0.3], roll: -1 }),
  C(107, [1.9, 1.55, 8.7], [0.9, 1.2, 6.1], 38, { d: [-0.4, 0, -0.3], roll: 2 }),
  C(150, [1.7, 1.95, 8.4], [0.95, 1.65, 6.35], 36, { d: [-0.15, 0.05, -0.1], roll: -2 }),
  // two million francs
  C(202, [12.8, 1.7, 9.6], [10.6, 1.6, 6.0], 42, { d: [-0.6, 0.2, -0.4], roll: 2, kick: 0.05 }),
  C(249, [11.2, 4.0, 10.6], [10.4, 2.4, 5.0], 48, { d: [0.8, 0.8, 0], roll: -2, kick: 0.06 }),
  // mill, 1873
  C(306, [-66.2, 3.1, 4.8], [-68.0, 3.6, -7.5], 34, { d: [-0.8, -0.3, 0.6], roll: 1.5 }),
  C(362, [-67.3, 1.65, 2.4], [-70.0, 1.35, 1.5], 40, { d: [-0.8, 0, -0.3], roll: -1.5 }),
  C(415, [-74.4, 2.0, 2.3], [-70.0, 1.2, 1.2], 44, { d: [0.8, 0.3, 0.3], roll: 1.5 }),
  C(470, [-68.0, 1.8, 2.75], [-70.0, 1.6, 1.6], 44, { d: [0.3, 0, -0.2], roll: -2 }),
  C(530, [-68.3, 1.8, 2.6], [-69.5, 1.25, -1.0], 38, { d: [0.25, 0.05, 0.1], roll: 3 }),
  C(570, [-66.6, 1.8, 2.6], [-70.0, 1.3, 1.4], 42, { d: [-0.5, 0.2, 0.3], roll: -1 }),
  // sends six clerks
  C(602, [-61.5, 1.8, 5.2], [-59.5, 1.4, 0.0], 46, { d: [-0.8, 0, 0], roll: 1.5 }),
  C(644, [30.5, 2.0, 6.2], [21.0, 3.0, 0.0], 48, { d: [-1.2, 0.3, -0.4], roll: -1.5, kick: 0.04 }),
  // each one sits at a wheel with a pencil; every spin, every number, all day
  C(690, [-12.0, 4.4, 10.5], [-6.0, 0.8, 1.0], 48, { d: [9, 0, 0], roll: 1 }),
  C(726, [1.95, 1.5, -2.6], [1.1, 0.95, -4.0], 34, { d: [-0.3, 0.1, 0.2], roll: -3 }),
  C(749, [0.25, 1.6, -1.3], [0.9, 1.3, -2.8], 36, { d: [0.3, 0, 0.1], roll: 2 }),
  C(775, [1.6, 2.1, -1.0], [1.1, 0.95, -4.0], 32, { d: [0.2, 0.2, 0.2], roll: -2 }),
  C(814, [-1.4, 1.7, -0.9], [0.4, 1.3, -2.8], 40, { d: [0.5, 0, 0], roll: 2 }),
  C(850, [-13.0, 3.2, 8.8], [-5.0, 3.6, -11.5], 50, { d: [1.4, 0.2, 0], roll: -1 }),
  // gamblers laugh: "Mate, the wheel doesn't read your homework."
  C(891, [2.7, 1.75, 0.9], [-0.2, 1.4, -2.5], 42, { d: [-0.5, 0, -0.2], roll: 1.5 }),
  C(940, [-0.3, 1.75, 0.2], [-1.0, 1.6, -2.2], 36, { d: [0.3, 0, -0.1], roll: -2 }),
  C(984, [1.9, 1.6, -0.6], [0.9, 1.45, -2.9], 34, { d: [-0.2, 0, -0.1], roll: 2 }),
  // weeks later: notebooks; one wheel lopsided; nine numbers
  C(1026, [-13.4, 2.3, -5.5], [-16.0, 1.9, -10.8], 40, { d: [-0.5, -0.3, 0.2], roll: -1.5 }),
  C(1060, [-14.5, 1.6, -6.9], [-16.0, 1.35, -9.1], 36, { d: [0.2, 0.1, 0.3], roll: 2 }),
  C(1112, [11.7, 1.7, 6.5], [11.1, 0.95, 5.0], 30, { d: [0.3, 0.2, 0], roll: -3 }),
  C(1180, [11.1, 2.55, 5.75], [11.1, 0.95, 5.0], 34, { d: [0, -0.4, 0], roll: 6 }),
  C(1230, [13.8, 2.4, 10.4], [11.2, 1.2, 5.4], 44, { d: [-0.4, 0, 0.2], roll: -1 }),
  // sits down, bets, wins, again, again
  C(1276, [12.6, 1.5, 8.3], [10.7, 1.25, 6.0], 42, { d: [-0.3, 0, -0.2], roll: 1.5 }),
  C(1316, [10.4, 1.5, 7.0], [10.3, 0.95, 5.6], 34, { d: [0.2, 0, 0], roll: -2 }),
  C(1350, [7.8, 2.6, 10.2], [10.5, 1.3, 5.0], 46, { d: [0.6, 0.2, 0], roll: 1.5, kick: 0.04 }),
  C(1390, [11.4, 1.7, 7.6], [10.6, 1.4, 4.6], 36, { d: [-0.3, 0, 0], roll: -2, kick: 0.04 }),
  C(1422, [13.6, 2.0, 2.4], [10.4, 1.3, 5.6], 42, { d: [0, 0.2, -0.5], roll: 2, kick: 0.05 }),
  // by the first night, 350,000 francs; croupiers sweating more than the champagne glasses
  C(1454, [3.6, 4.2, 10.9], [10.0, 1.5, 3.0], 46, { d: [1.0, -0.4, 0], roll: -1 }),
  C(1490, [11.9, 2.2, 8.6], [10.4, 1.9, 5.2], 40, { d: [0.2, 0.6, 0.2], roll: 2, kick: 0.05 }),
  C(1545, [8.4, 1.9, 8.8], [10.4, 1.5, 4.8], 44, { d: [0.5, 0, 0], roll: -1.5 }),
  C(1578, [12.4, 1.8, 6.6], [11.3, 1.55, 3.85], 36, { d: [-0.2, 0, 0.1], roll: 2 }),
  C(1634, [9.4, 1.4, 6.9], [9.05, 1.05, 5.9], 30, { d: [0.2, 0.05, 0.1], roll: -3 }),
  // morning: loses, and loses; wait, did the math break?
  C(1691, [7.9, 2.5, 10.1], [10.5, 1.2, 5.0], 44, { d: [0.5, 0, -0.2], roll: 1.5 }),
  C(1716, [11.2, 1.9, 8.6], [10.4, 1.2, 5.6], 38, { d: [0.2, 0, 0], roll: -2 }),
  C(1757, [11.2, 1.85, 8.7], [10.25, 1.6, 6.2], 36, { d: [0, 0, 0.2], roll: 2, kick: 0.04 }),
  C(1797, [8.7, 1.95, 7.9], [10.2, 1.65, 6.2], 38, { d: [0.2, 0.1, 0.6], roll: -5 }),
  // "No." the casino swapped the wheels overnight
  C(1860, [0, 6.2, 11.2], [0, 0.8, 0.0], 56, { d: [0.6, -0.2, 0], roll: 1, kick: 0.05 }),
  C(1905, [3.0, 3.4, 9.0], [0, 2.4, 0.5], 46, { d: [-5, 0, 0], roll: -2 }),
  // like your favourite chair; someone moves it; you still know it by the wobble
  C(1965, [-107.4, 1.8, 3.9], [-110.0, 1.0, -1.5], 42, { d: [-0.6, 0, -0.2], roll: 1.5 }),
  C(2005, [-107.0, 1.6, 3.3], [-109.5, 1.0, -0.6], 52, { d: [-0.3, 0.1, 0], roll: -2 }),
  C(2046, [-106.0, 2.2, 4.1], [-109.0, 0.9, -1.2], 44, { d: [-0.6, 0, 0], roll: 1.5 }),
  C(2087, [-108.7, 1.45, 2.3], [-109.6, 1.05, -0.9], 36, { d: [0.2, 0, -0.2], roll: -2 }),
  C(2120, [-111.4, 1.6, 2.4], [-109.6, 1.0, -0.9], 38, { d: [0.3, 0, 0], roll: 2 }),
  // Jagger walks the room, spots a tiny scratch; his wheel
  C(2152, [8.2, 1.9, 3.2], [5.0, 1.3, 0.6], 44, { d: [-6.5, 0, -0.6], roll: -1.5 }),
  C(2200, [-5.0, 1.9, 1.3], [-8.0, 1.2, -2.6], 40, { d: [-0.4, -0.2, -0.3], roll: 2 }),
  C(2222, [-8.15, 1.38, -2.95], [-8.54, 1.03, -3.62], 26, { d: [0.05, 0.02, 0.05], roll: -4 }),
  C(2284, [-7.0, 1.7, -1.1], [-8.5, 1.4, -2.9], 38, { d: [0.3, 0, 0.2], roll: 2 }),
  // he wins again; until the casino rebuilds every wheel and moves the dividers every single day
  C(2325, [-6.4, 2.3, -0.3], [-8.6, 1.2, -3.4], 44, { d: [0.4, 0.3, 0], roll: -1.5, kick: 0.05 }),
  C(2372, [-12.6, 2.0, 0.2], [-10.0, 1.3, -3.8], 44, { d: [0.6, 0, 0], roll: 1.5 }),
  C(2420, [-5.4, 2.4, -1.2], [-9.0, 1.3, -4.0], 42, { d: [0, 0.2, -0.4], roll: -2 }),
  C(2452, [-8.2, 1.5, -3.0], [-8.7, 0.98, -3.75], 32, { d: [0.1, 0.05, 0.1], roll: 3 }),
  C(2488, [-13.5, 2.6, -6.6], [-16.0, 2.8, -11.5], 36, { d: [-0.3, 0, 0.3], roll: -2 }),
  // walks out with two million francs (biggest spectacle)
  C(2555, [29.2, 1.8, 5.2], [22.0, 2.0, 0.0], 48, { d: [-0.8, 0, 0], roll: 1.5 }),
  C(2600, [31.0, 5.2, 8.2], [22.0, 2.6, 0.0], 54, { d: [0.6, 0.8, 0.2], roll: -2, kick: 0.05 }),
  // today: every casino pays people to sit and watch the wheels... only now, they work for the casino
  C(2648, [73.2, 2.0, 4.6], [70.0, 2.3, -5.5], 48, { d: [-0.6, 0, -0.4], roll: 1.5 }),
  C(2706, [71.7, 1.8, 1.6], [70.2, 1.5, -2.0], 38, { d: [-0.2, 0, -0.2], roll: -2 }),
  C(2760, [70.6, 2.3, -2.4], [70.4, 2.3, -5.6], 44, { d: [0.1, 0, 0.2], roll: 2 }),
  C(2806, [74.2, 2.7, 5.3], [70.0, 2.0, -3.0], 52, { d: [-0.4, -0.2, -0.4], roll: -1.5 }),
  C(2842, [71.1, 1.75, 0.6], [70.2, 1.6, -1.9], 34, { d: [-0.1, 0, -0.2], roll: 2 }),
];
// cuts: comps that start on a new set get a hard cut on the word onset only where the set changes and no move can bridge it (≤ 2)
const CUT = new Set([306, 1965]);
// set changes that are not hard cuts: main.js renders these as a whip-pan with an 8-frame smear
export const WHIPS = COMPS.filter((c, k) => k > 0 && !CUT.has(c.f) && Math.abs(COMPS[k - 1].pos[0] - c.pos[0]) >= 40).map((c) => c.f);
const noise = (f, s) => Math.sin(f * 0.21 + s) * 0.6 + Math.sin(f * 0.077 + s * 2.3) * 0.4;
export const camAt = (f) => {
  let i = COMPS.length - 1; for (let k = 0; k < COMPS.length; k++) if (COMPS[k].f > f) { i = k - 1; break; }
  i = Math.max(0, i);
  const A = COMPS[i], nxt = COMPS[i + 1], end = nxt ? nxt.f : TOTAL, len = Math.max(1, end - A.f);
  const u = (f - A.f) / len, d = A.d || [0, 0, 0];
  const drift = (P, t) => P.map((v, k) => v + d[k] * t);
  let pos = drift(A.pos, u), look = drift(A.look, u * 0.6), fov = A.fov * (1 - 0.04 * u), roll = (A.roll || 0) * (2 * u - 1);
  // arrival move from the previous comp's end state (fast eased, slight overshoot)
  const P = COMPS[i - 1];
  if (P && !CUT.has(A.f) && Math.abs(P.pos[0] - A.pos[0]) < 40) {
    const t = clamp((f - A.f) / MOVE);
    if (t < 1) {
      const e = M.easeOut(t), pd = P.d || [0, 0, 0];
      const p0 = P.pos.map((v, k) => v + pd[k]), l0 = P.look.map((v, k) => v + pd[k] * 0.6);
      const mid = lerp3(p0, pos, 0.5); mid[1] += 0.25 * Math.hypot(pos[0] - p0[0], pos[2] - p0[2]) / 6;
      pos = spline([p0, mid, pos], e); look = lerp3(l0, look, e); fov = lerp(P.fov * 0.96, fov, e); roll = lerp(P.roll || 0, roll, e);
    }
  } else if (P && !CUT.has(A.f)) {
    // set change without a cut: speed-whip (blurred by the fast pan + flash-free)
    const t = clamp((f - A.f) / 8); if (t < 1) { roll += (1 - t) * 14; fov += (1 - t) * 10; pos = pos.map((v, k) => v + (k === 0 ? (1 - M.easeOut(t)) * 2.2 : 0)); }
  }
  // handheld
  const h = 0.012; pos = [pos[0] + noise(f, 1) * h, pos[1] + noise(f, 2) * h, pos[2] + noise(f, 3) * h];
  look = [look[0] + noise(f, 4) * h * 0.8, look[1] + noise(f, 5) * h * 0.8, look[2]];
  roll += noise(f, 6) * 0.4;
  // impact kick
  for (const k of COMPS) if (k.kick) { const dk = f - k.f - 2; if (dk >= 0 && dk < 8) { const s = (dk % 2 ? -1 : 1) * k.kick * (1 - dk / 8); look = [look[0], look[1] + s * 2, look[2] + s]; roll += s * 18; } }
  return { pos, look, fov, roll, flash: 0, comp: i };
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const c = camAt(f), dd = dist(c.pos, c.look);
  return { focus: dd, cinf: c.fov < 33 ? 12 : c.fov < 42 ? 8 : 5, near: 1 };
};

// ---------- world state (read by main.js) ----------
export const BEAT = { coin: 167, mil: 249, wins: [1354, 1392, 1427, 2330], lose: [1723, 1761], swap: [1899, 1950], move: 2057, scratch: 2225, frets: 2459, out: 2564 };
export const worldAt = (f) => ({ f, shot: shotAt(f).id });

// ---------- actors (2D cards drawn with the locked rick() renderer) ----------
const LOOK = {
  jagger: { outfit: 'waistcoat', top: '#7a5a3a', tie: '#2f5d8a', hat: 'chops', hair: '#8a4b2a', moustache: '#8a4b2a' },
  clerk1: { outfit: 'clerk', hat: 'eyeshade', hair: '#3a2a22', glasses: 'round' },
  clerk2: { outfit: 'clerk', top: '#4a3a5e', garter: '#2f6fb5', hat: 'eyeshade', hair: '#c9862f' },
  clerk3: { outfit: 'clerk', top: '#3d4a3a', hat: 'eyeshade', hairStyle: 'bald', hair: '#b8b2a6', moustache: '#9a958c' },
  clerk4: { outfit: 'clerk', top: '#5e3a3a', garter: '#e5c158', hat: 'eyeshade', hair: '#1e1714', glasses: 'round' },
  clerk5: { outfit: 'clerk', top: '#2f4a5e', hat: 'eyeshade', hair: '#6b4226' },
  clerk6: { outfit: 'clerk', top: '#4a4a2f', garter: '#2f9a5a', hat: 'eyeshade', hair: '#e2c48a' },
  croupier: { outfit: 'tails', hat: 'slick', moustache: '#1e1a1c' },
  croupier2: { outfit: 'tails', bow: '#2f6fb5', hat: 'slick', hair: '#5a3524' },
  baron: { outfit: 'suit', top: '#5b2f5e', tie: '#e5c158', hat: 'tophat', moustache: '#f2f0ea', glasses: 'round' },
  lady: { outfit: 'dress', top: '#2f8a8a', hat: 'feather', hair: '#6b3a22', hatCol: '#b5413a' },
  director: { outfit: 'suit', top: '#5c6470', tie: '#b52a32', hairStyle: 'bald', hair: '#8d8780', moustache: '#5a4a40' },
  watcher: { outfit: 'polo', hat: 'headset', hair: '#2b211c' },
  guest1: { outfit: 'suit', top: '#2f5d3a', tie: '#c0392b', hat: 'bowler', hatCol: '#3a2a22' },
  guest2: { outfit: 'dress', top: '#c06a2a', hairStyle: 'bun', hair: '#2b211c' },
  guest3: { outfit: 'suit', top: '#7a2f2f', tie: '#f2c14e', hair: '#3a2a22', beard: '#5a3a24' },
};
const HATX = { tophat: 250, feather: 160, bowler: 120, slick: 40 };
const CLERKS = ['clerk1', 'clerk2', 'clerk3', 'clerk4', 'clerk5', 'clerk6'];
// one actor card: pose/expression/props + world position; 2D only, always unlit white faces
const A = (T, who, opts, pos, extra = {}) => {
  const o = LOOK[who], sc = Math.min(1.22, 930 / (660 + (HATX[o.hat] ?? 30)));
  const op = { ...opts }; for (const k of ['headTilt', 'look', 'squash', 'walk']) if (op[k] != null) op[k] = q(op[k], 2);
  const flip = op.flip; delete op.flip;
  return { key: who + JSON.stringify(op), draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(sc, sc); T.rick(g, o, op); g.restore(); },
    x: pos[0], y: pos[1] ?? 0, z: pos[2], flip, ...extra };
};
// expression track: [[frame, expr], ...] -> expr at f
const ex = (f, track) => { let e = track[0][1]; for (const [k, v] of track) if (f >= k) e = v; return e; };
const life = (f, seed, o = {}) => ({ blink: blinkAt(f, seed) > 0.5, headTilt: 3 * Math.sin((f + seed * 9) * 0.09) + (o.tilt || 0), look: o.look ?? 0.35 * Math.sin((f + seed * 5) * 0.045) });
const bob = (f, seed, a = 0.012) => a * Math.abs(Math.sin((f + seed * 7) * 0.16));
const talk = (f, a, b) => (f >= a && f <= b ? ((f >> 1) % 3 === 0 ? 0.8 : (f >> 1) % 3 === 1 ? 0.3 : 0) : 0);
// arm blend helper: from pose a to b over frames f0..f1
const arm = (f, a, b, f0, f1) => { const t = M.smooth(ramp(f, f0, f1)); return t <= 0.02 ? a : t >= 0.98 ? b : { a, b, t: q(t, 2) }; };
// scribbling hand for clerks (pencil writing)
const scribble = (f, s) => ({ a: 'hold', b: 'holdUp', t: q(0.15 + 0.12 * Math.abs(Math.sin((f + s * 11) * 0.5)), 2) });

const clerkRow = (T, f, out, opts = {}) => CLERKS.forEach((c, i) => {
  const [tx, tz] = TABLES[i], s = i + 2;
  const nod = Math.sin((f + i * 13) * 0.12);
  const eTrack = [[0, 'think'], [30 + i * 9, 'bored'], [80 + i * 7, 'think'], [140, i === 4 ? 'smug' : 'bored']];
  out.push(A(T, c, { ...life(f, s, { tilt: nod * 4 }), expr: opts.expr ?? ex(f % 200, eTrack).replace('smug', 'smirk'), R: scribble(f, s), propR: 'notebook', L: 'hang', pose: 'sit' }, [tx + 0.9, 0.66 + bob(f, s, 0.006), tz + 1.35]));
});
const croupiers = (T, f, out, skip = -1) => TABLES.forEach(([tx, tz], i) => {
  if (i === skip) return; const s = 20 + i;
  out.push(A(T, i % 2 ? 'croupier2' : 'croupier', { ...life(f, s), expr: 'stern', L: 'hold', propL: 'rake', R: arm(f, 'hang', 'point', 0, 0) }, [tx + 1.2, 0, tz - 1.15]));
});
const guests = (T, f, out, spots, exprs = ['smile', 'grin', 'think']) => spots.forEach(([x, z, who, e], i) => {
  const s = 40 + i; out.push(A(T, who, { ...life(f, s), expr: e ?? exprs[i % exprs.length], L: i % 2 ? 'hip' : 'hold', R: i % 3 ? 'hang' : 'hold', propL: i % 2 ? null : 'champagne' }, [x, bob(f, s, 0.008), z]));
});

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  switch (S.id) {
    case 'hook': {
      clerkRow(T, f, out);
      croupiers(T, f, out);
      // the T5 clerk is offered a coin and pockets it instead of betting
      const coinUp = f >= 133 && f < 175;
      out[4] = A(T, 'clerk5', { ...life(f, 6, { look: 0.6 }), expr: ex(f, [[0, 'think'], [133, 'smirk'], [158, 'wink']]), R: f >= 140 ? arm(f, 'holdUp', 'hip', 140, 160) : scribble(f, 6), propR: f >= 140 ? null : 'notebook', L: coinUp ? 'holdUp' : 'hang', propL: coinUp ? 'coin' : null, headTilt: f > 150 ? -6 : 0, pose: 'sit' }, [0.9, 0.66, 6.35]);
      guests(T, f, out, [[-4.5, 8.5, 'guest1'], [5.2, 8.2, 'guest2', 'shock'], [-14, 1, 'guest3']]);
      break;
    }
    case 'million': {
      const k = M.easeOut(ramp(f, 210, 240));
      out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.5 }), expr: ex(f, [[202, 'smirk'], [240, 'beam'], [275, 'grin']]), L: arm(f, 'hip', 'up', 236, 250), R: arm(f, 'hang', 'up', 240, 254), squash: f > 249 && f < 256 ? 0.06 : 0 }, [10.2, bob(f, 1, 0.03), 6.2]));
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[202, 'stern'], [252, 'shock']]), L: arm(f, 'cross', 'hang', 250, 258), R: arm(f, 'cross', 'mouth', 250, 262) }, [12.6, 0, 6.6]));
      out.push(A(T, 'croupier', { ...life(f, 20), expr: ex(f, [[202, 'nervous'], [257, 'shock']]), L: 'hold', propL: 'rake', R: 'hang' }, [11.3, 0, 3.85]));
      guests(T, f, out, [[8.2, 7.4, 'baron', 'shock'], [8.9, 8.6, 'lady', 'shock'], [13.4, 4.6, 'guest1', 'shock'], [7.4, 5.6, 'guest2', 'shock']]);
      break;
    }
    case 'mill': {
      const point = f >= 538;
      out.push(A(T, 'jagger', { ...life(f, 1, { look: f < 486 ? -0.5 : 0.2 }), expr: ex(f, [[306, 'think'], [390, 'smile'], [430, 'think'], [486, 'smirk'], [538, 'sly'], [570, 'grin']]),
        R: point ? arm(f, 'hold', 'point', 538, 552) : { a: 'hold', b: 'holdUp', t: q(0.3 + 0.3 * Math.sin(f * 0.4), 2) }, propR: point ? null : 'wrench', L: f > 486 && f < 538 ? 'up' : 'hip' }, [-70.0, 0, 1.6]));
      out.push(A(T, 'clerk1', { ...life(f, 3), expr: 'bored', L: 'hang', R: 'hold', propR: 'clipboard' }, [-73.8, 0, 1.0]));
      out.push(A(T, 'clerk3', { ...life(f, 4), expr: ex(f, [[306, 'sleepy'], [540, 'shock']]), L: 'hang', R: 'hang' }, [-66.4, 0, -0.6]));
      break;
    }
    case 'send': {
      // six clerks march to the door; then arrive at the casino doors
      CLERKS.forEach((c, i) => {
        if (f < 644) { const w = walk(f, 602 - i * 6, 1.6, 0.6); out.push(A(T, c, { ...life(f, i + 2), expr: i % 2 ? 'grin' : 'smile', walk: w.phase, L: 'hold', propL: 'notebook', R: 'hang' }, [-66 + i * 0.85 + w.dist, bob(f, i, 0.03), 0.2 + (i % 2) * 0.9])); }
        else { const w = walk(f, 644, 1.5, 0.6); out.push(A(T, c, { ...life(f, i + 2), expr: ex(f, [[644, 'shock'], [662, 'grin']]), walk: w.phase, L: 'hold', propL: 'notebook', R: 'wave' }, [29.5 - i * 0.9 - w.dist, bob(f, i, 0.03), 0.4 + (i % 2) * 1.1])); }
      });
      if (f < 644) out.push(A(T, 'jagger', { ...life(f, 1), expr: 'beam', L: 'wave', R: 'hip' }, [-61.2, 0, -1.2]));
      else out.push(A(T, 'director', { ...life(f, 9), expr: 'think', L: 'cross', R: 'cross' }, [22.4, 0, -2.4]));
      break;
    }
    case 'sits': case 'laugh': {
      clerkRow(T, f, out, S.id === 'laugh' ? { expr: 'bored' } : {});
      croupiers(T, f, out);
      if (S.id === 'laugh') {
        const lb = (s) => q(0.025 * Math.abs(Math.sin((f + s) * 0.5)), 3);
        out.push(A(T, 'baron', { ...life(f, 31), expr: f >= 944 && f < 1012 ? 'grin' : 'laugh', talk: talk(f, 944, 1010), L: 'hold', propL: 'champagne', R: f >= 944 ? 'point' : 'hip', headTilt: 6 * Math.sin(f * 0.4) }, [-0.9, lb(0), -2.2]));
        out.push(A(T, 'lady', { ...life(f, 32), expr: 'laugh', R: 'mouth', L: 'hang', headTilt: -5 * Math.sin(f * 0.45) }, [-1.9, lb(4), -1.6]));
        out.push(A(T, 'guest3', { ...life(f, 33), expr: f > 960 ? 'laugh' : 'smile', L: 'hip', R: 'point' }, [-2.6, lb(7), -3.2]));
        // the T2 clerk does not even look up (deadpan reaction)
        out[1] = A(T, 'clerk2', { ...life(f, 3, { look: f > 1000 ? -0.6 : 0 }), expr: ex(f, [[891, 'bored'], [1001, 'smirk']]), R: scribble(f, 3), propR: 'notebook', L: 'hang', pose: 'sit' }, [0.9, 0.66, -2.65]);
      } else {
        guests(T, f, out, [[-4.5, 8.5, 'guest1'], [5.2, 8.2, 'guest2'], [-14, 1, 'guest3'], [14, 1, 'baron', 'smirk']]);
        // evening: the clerk at T2 yawns on "all day"
        if (f > 852) out[1] = A(T, 'clerk2', { ...life(f, 3), expr: f > 862 && f < 885 ? 'sleepy' : 'bored', R: scribble(f, 3), propR: 'notebook', L: f > 862 && f < 885 ? 'mouth' : 'hang', pose: 'sit' }, [0.9, 0.66, -2.65]);
      }
      break;
    }
    case 'weeks': {
      if (f < 1112) {
        out.push(A(T, 'jagger', { ...life(f, 1, { look: -0.3 }), expr: ex(f, [[1026, 'think'], [1071, 'nervous'], [1090, 'think']]), pose: 'sit', L: 'chin', R: 'hold', propR: 'notebook' }, [-16.0, 0.55, -9.1]));
        out.push(A(T, 'clerk6', { ...life(f, 7), expr: 'sleepy', L: 'hold', propL: 'notebook', R: 'hang' }, [-14.6, 0, -9.8]));
      } else {
        clerkRow(T, f, out, { expr: 'think' });
        out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.4 }), expr: ex(f, [[1112, 'think'], [1148, 'shock'], [1187, 'sly'], [1240, 'grin']]), L: 'hold', propL: 'notebook', R: f > 1187 ? 'point' : 'chin' }, [12.6, 0, 6.6]));
      }
      break;
    }
    case 'bets': case 'night': {
      const wins = BEAT.wins.filter((w) => f >= w).length;
      const won = (w) => f >= w && f < w + 14;
      const jump = BEAT.wins.some(won) ? 0.06 * Math.sin((f % 14) / 14 * Math.PI) : 0;
      const sit = S.id === 'bets' && f < 1318;
      out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.3 }), expr: S.id === 'night' ? ex(f, [[1454, 'beam'], [1491, 'grin'], [1576, 'smugsmile']]) : ex(f, [[1276, 'smirk'], [1318, 'sly'], [1354, 'beam'], [1380, 'smirk'], [1392, 'grin'], [1410, 'smirk'], [1427, 'laugh']]),
        L: f >= 1318 && f < 1340 ? 'point' : wins ? arm(f, 'hip', 'up', 1354, 1362) : 'hip', R: S.id === 'night' ? 'thumb' : 'hold', propR: 'chips', squash: jump ? -0.04 : 0, pose: sit ? 'stand' : 'stand' }, [10.2, jump, 6.2]));
      const sweat = S.id === 'night' && f > 1576;
      out.push(A(T, 'croupier', { ...life(f, 20), expr: S.id === 'night' ? (sweat ? 'nervous' : 'shock') : ex(f, [[1276, 'stern'], [1354, 'shock'], [1380, 'stern'], [1392, 'nervous']]), L: 'hold', propL: 'rake', R: f >= 1354 ? 'mouth' : 'hang', headTilt: sweat ? 4 * Math.sin(f * 0.7) : 0 }, [11.3, 0, 3.85]));
      out.push(A(T, 'croupier2', { ...life(f, 21), expr: sweat ? 'nervous' : 'stern', L: 'hold', R: 'hold', propR: 'champagne' }, [8.6, 0, 4.4]));
      out.push(A(T, 'director', { ...life(f, 9), expr: S.id === 'night' ? 'angry' : 'stern', L: 'cross', R: 'cross' }, [13.4, 0, 3.6]));
      const crowd = [[8.0, 7.4, 'baron', wins ? 'shock' : 'smirk'], [8.9, 8.6, 'lady', wins > 1 ? 'shock' : 'smile'], [12.9, 7.8, 'guest1', wins ? 'grin' : 'think'], [7.2, 6.0, 'guest2', 'shock'], [12.0, 8.9, 'guest3', 'laugh']];
      guests(T, f, out, crowd.slice(0, 2 + Math.min(3, wins + (S.id === 'night' ? 3 : 0))));
      break;
    }
    case 'loses': {
      const rakeT = (w) => M.smooth(ramp(f, w, w + 16));
      out.push(A(T, 'jagger', { ...life(f, 1, { look: f > 1799 ? -0.4 : 0.3 }), expr: ex(f, [[1691, 'smirk'], [1723, 'shock'], [1745, 'nervous'], [1761, 'shock'], [1799, 'think']]), L: f > 1799 ? 'chin' : 'hip', R: f > 1799 ? 'hold' : 'hold', propR: f > 1799 ? 'notebook' : 'chips', headTilt: f > 1799 ? 8 : 0 }, [10.2, 0, 6.2]));
      out.push(A(T, 'croupier', { ...life(f, 20), expr: f > 1723 ? 'smugsmile' : 'stern', L: 'hold', propL: 'rake', R: arm(f, 'hang', 'point', 1723, 1730) }, [11.3, 0, 3.85]));
      out.push(A(T, 'director', { ...life(f, 9), expr: f > 1723 ? 'smirk' : 'stern', L: 'cross', R: 'cross' }, [13.4, 0, 3.6]));
      guests(T, f, out, [[8.0, 7.4, 'baron', f > 1761 ? 'laugh' : 'think'], [12.9, 7.8, 'guest1', 'think']]);
      break;
    }
    case 'swap': {
      // night: director orders, two croupiers carry the wheels across the hall
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[1860, 'sly'], [1899, 'smirk']]), L: 'point', R: 'hip' }, [0, 0, 1.6]));
      const t = M.smooth(ramp(f, 1899, 1950));
      const pA = lerp3([11.1, 0, 4.2], [-8.9, 0, -3.2], t), pB = lerp3([-8.9, 0, -3.2], [11.1, 0, 4.2], t);
      const w = walk(f, 1899, 2, 0.6);
      out.push(A(T, 'croupier', { ...life(f, 20), expr: 'nervous', walk: t > 0 && t < 1 ? w.phase : null, L: 'holdUp', R: 'holdUp' }, [pA[0], 0, pA[2] + 0.5]));
      out.push(A(T, 'croupier2', { ...life(f, 21), expr: 'sly', walk: t > 0 && t < 1 ? (w.phase + 0.5) % 1 : null, L: 'holdUp', R: 'holdUp' }, [pB[0], 0, pB[2] + 0.5]));
      break;
    }
    case 'chair': {
      const moved = M.smooth(ramp(f, 2057, 2075));
      const sitT = f >= 2087;
      out.push(A(T, 'lady', { ...life(f, 32), expr: ex(f, [[1965, 'smile'], [2048, 'sly'], [2075, 'smirk']]), L: f > 2048 && f < 2080 ? 'point' : 'hip', R: f > 2048 && f < 2080 ? 'point' : 'hang', walk: f > 2048 && f < 2080 ? ((f - 2048) / 16) % 1 : null }, [-108.6 - moved * 1.4, 0, -0.2]));
      if (!sitT) out.push(A(T, 'clerk3', { ...life(f, 4, { look: -0.4 }), expr: ex(f, [[1965, 'smile'], [2005, 'beam'], [2060, 'shock']]), L: 'hang', R: 'hold', propR: 'book' }, [-111.9, 0, 0.6]));
      else { const wob = Math.sin((f - 2087) * 0.9) * Math.exp(-(f - 2087) / 40); out.push(A(T, 'clerk3', { ...life(f, 4), expr: ex(f, [[2087, 'shock'], [2100, 'smugsmile'], [2123, 'beam']]), pose: 'sit', L: 'hip', R: 'thumb', headTilt: wob * 10 }, [-110 - 1.4, 0.55 + Math.abs(wob) * 0.03, -1.5])); }
      break;
    }
    case 'scratch': {
      const w = walk(f, 2152, 1.25, 0.55), t = clamp((f - 2152) / 60);
      const p = f < 2212 ? lerp3([6.2, 0, 0.6], [-7.6, 0, -2.4], t) : [-7.6, 0, -2.4];
      out.push(A(T, 'jagger', { ...life(f, 1, { look: f < 2212 ? -0.6 : -0.3 }), expr: ex(f, [[2152, 'think'], [2203, 'shock'], [2225, 'think'], [2288, 'sly'], [2298, 'smirk']]), walk: f < 2212 ? w.phase : null, L: f > 2203 ? 'hold' : 'hip', propL: f > 2203 ? 'magnifier' : null, R: f >= 2288 ? 'point' : 'hang' }, p));
      croupiers(T, f, out, 3);
      out.push(A(T, 'croupier', { ...life(f, 22), expr: f > 2225 ? 'nervous' : 'stern', L: 'hold', propL: 'rake' }, [-8.8, 0, -5.15]));
      guests(T, f, out, [[-2.0, 2.0, 'baron', 'think'], [3.0, 2.4, 'guest2', 'smile'], [-12.2, -1.6, 'guest1', 'think']]);
      break;
    }
    case 'rebuild': {
      const won = f >= 2330 && f < 2372;
      out.push(A(T, 'jagger', { ...life(f, 1), expr: ex(f, [[2325, 'beam'], [2374, 'smirk'], [2452, 'shock'], [2490, 'think']]), L: won ? 'up' : 'hip', R: won ? 'up' : 'hold', propR: won ? null : 'chips', squash: won && f < 2340 ? -0.05 : 0 }, [-7.6, won ? 0.04 * Math.abs(Math.sin(f * 0.4)) : 0, -2.4]));
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[2325, 'shock'], [2374, 'angry'], [2414, 'stern']]), L: f > 2374 ? 'point' : 'cross', R: 'cross', headTilt: f > 2374 && f < 2400 ? 6 * Math.sin(f * 0.8) : 0 }, [-11.2, 0, -2.2]));
      out.push(A(T, 'croupier2', { ...life(f, 21), expr: 'nervous', L: 'hold', propL: 'wrench', R: { a: 'hold', b: 'holdUp', t: q(0.4 + 0.4 * Math.sin(f * 0.6), 2) } }, [-9.6, 0, -5.1]));
      out.push(A(T, 'croupier', { ...life(f, 20), expr: 'stern', L: 'hold', propL: 'wrench', R: 'hang' }, [-1.0, 0, -5.1]));
      guests(T, f, out, [[-5.0, -0.4, 'baron', 'shock'], [-5.8, 0.8, 'lady', 'shock']]);
      break;
    }
    case 'out': {
      const w = walk(f, 2555, 1.1, 0.5);
      out.push(A(T, 'jagger', { ...life(f, 1), expr: ex(f, [[2555, 'beam'], [2588, 'laugh'], [2620, 'smugsmile']]), walk: w.phase, L: 'hold', propL: 'cash', R: 'wave' }, [21.8 + w.dist, bob(f, 1, 0.03), 0.4]));
      CLERKS.forEach((c, i) => { const wc = walk(f, 2560 + i * 4, 1.1, 0.5); out.push(A(T, c, { ...life(f, i + 2), expr: i % 2 ? 'laugh' : 'beam', walk: wc.phase, L: i % 2 ? 'up' : 'hold', propL: i % 2 ? null : 'cash', R: 'up' }, [21.2 + wc.dist - i * 0.8, bob(f, i, 0.03), -1.2 + (i % 3) * 1.0])); });
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[2555, 'shock'], [2600, 'nervous']]), L: 'mouth', R: 'hang' }, [21.0, 0, -3.0]));
      guests(T, f, out, [[27.5, 3.5, 'baron', 'shock'], [26.2, -3.4, 'lady', 'shock'], [31.5, -2.0, 'guest1', 'grin'], [32.5, 2.6, 'guest2', 'shock']]);
      break;
    }
    case 'today': {
      out.push(A(T, 'watcher', { ...life(f, 50, { look: f > 2842 ? 0 : -0.3 }), expr: ex(f, [[2648, 'think'], [2710, 'bored'], [2756, 'think'], [2808, 'smirk'], [2842, 'smugsmile']]), pose: 'sit', L: f > 2842 ? 'thumb' : 'chin', R: 'hold', propR: 'coffee' }, [70.2, 0.5, -1.9]));
      out.push(A(T, 'clerk4', { ...life(f, 51), expr: ex(f, [[2648, 'bored'], [2808, 'sly']]), L: 'hold', propL: 'phone', R: 'hang' }, [67.6, 0, -2.4]));
      out.push(A(T, 'guest3', { ...life(f, 52), expr: 'think', pose: 'sit', L: 'chin', R: 'hold', propR: 'coffee' }, [73.0, 0.5, -2.2]));
      break;
    }
  }
  return out;
};
export const fxAt = () => [];
