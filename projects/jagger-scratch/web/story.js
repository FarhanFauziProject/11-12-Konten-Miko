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
const mixHex = (a, b, t) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, k) => Math.round(v + (B[k] - v) * t).toString(16).padStart(2, '0')).join(''); };
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'sits' && f > 845) { const t = M.smooth(ramp(f, 850, 885)); L.win = mixHex(L.win, LIGHTS.night.win, t); L.skyTop = mixHex(L.skyTop, LIGHTS.night.skyTop, t); } // dusk fades in, never pops
  return L;
};

// ---------- seats (anchors shared with main.js; a seated actor must sit on one of these) ----------
// stool tops on the player side of every table: x = table x + {-1.0, 0.0, 0.9}, z = table z + 1.35, top y 0.66
export const STOOL = (i, k = 2) => [TABLES[i][0] + [-1.0, 0.0, 0.9][k], 0.66, TABLES[i][1] + 1.35];
export const BEAT = { coin: 167, mil: 249, pay: 38, wins: [1354, 1392, 1427, 2330], bets: [1320, 1378, 1412], lose: [1723, 1761], swap: [1891, 1903, 1951, 1963], move: 2050, sit2: 2087, scratch: 2225, rebuild: [2392, 2448], frets: 2459, out: 2564, write: 2808 };
const homeChairX = (f) => -110 + 1.4 * M.smooth(ramp(f, BEAT.move, BEAT.move + 22));
export const SEATS = {
  desk: () => [-16.0, 0.5, -8.45],
  home: (f) => [homeChairX(f), 0.63, -1.42],
  watch1: () => [70.2, 0.5, -1.9],
  watch2: () => [73.0, 0.5, -2.2],
};
export { homeChairX };

// ---------- paths: arc-length polylines, walk phase locked to the distance travelled ----------
const pathAt = (pts, d) => {
  let acc = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], L = Math.hypot(b[0] - a[0], b[2] - a[2]);
    if (d <= acc + L || i === pts.length - 2) { const t = clamp((d - acc) / (L || 1)); return lerp3(a, b, t); }
    acc += L;
  }
  return pts[pts.length - 1];
};
const pathLen = (pts) => pts.slice(1).reduce((s, b, i) => s + Math.hypot(b[0] - pts[i][0], b[2] - pts[i][2]), 0);
/** walk along pts between frames f0..f1 (eased start/stop); returns { p, phase (stride-locked), moving } */
export const travel = (f, pts, f0, f1, stride = 0.62) => {
  const L = pathLen(pts), t = M.smooth(ramp(f, f0, f1)), d = t * L;
  return { p: pathAt(pts, d), phase: (d / (2 * stride)) % 1, moving: f > f0 && f < f1 };
};

// the overnight swap: the croupiers lift, carry (time-lapse) and set the two wheels down
const SW_A = [[11.1, 0, 3.9], [9.4, 0, 1.3], [-7.2, 0, 1.3], [-8.9, 0, -2.6]];
const SW_B = [[-8.9, 0, -2.6], [-7.2, 0, -0.2], [9.4, 0, -0.2], [11.1, 0, 3.9]];
export const swapState = (f) => {
  const [l0, w0, w1, s1] = BEAT.swap;
  const a = travel(f, SW_A, w0, w1, 0.9), b = travel(f, SW_B, w0, w1, 0.9);
  const up = M.smooth(ramp(f, l0, w0)), down = M.smooth(ramp(f, w1, s1));
  return { a, b, carry: f >= l0 && f < s1, up, down };
};

// ---------- cameras ----------
// Compositions: {f, pos, look, fov, roll}. Each one arrives with a fast eased move (MOVE frames), then drifts by `d` (metres over the comp) with a slow roll.
// Safety metadata (camsafe.js): subj = principal actors whose faces must stay fully inside the safe area; macro = named object
// in action (no face needed); wide = establishing group shot; closeup = approved reaction close-up; keep = props that may not be cut;
// track = actor id whose face the look target follows; dolly = the camera body also follows that actor.
const MOVE = 13;
const C = (f, pos, look, fov = 40, o = {}) => ({ f, pos, look, fov, ...o });
export const COMPS = [
  // hook: clerks scribbling at six tables; the engineer pays them; they never bet
  C(0, [-7.6, 1.5, 8.4], [-9.0, 1.25, 6.1], 40, { d: [1.5, 0.3, 0.4], roll: -2, subj: ['clerk4'] }),
  C(36, [-5.8, 1.85, 10.9], [-1.4, 1.35, 7.3], 46, { d: [0.8, 0.2, 0], roll: 1.5, subj: ['jagger', 'clerk5'], need: { coin: 0.012 } }),
  C(74, [-4.6, 2.5, 11.8], [2.6, 1.1, 1.6], 50, { d: [1.0, -0.2, -0.3], roll: -1, wide: true, need: { coin: 0.008 } }),
  C(107, [2.9, 1.7, 9.6], [1.0, 1.25, 6.3], 40, { d: [-0.4, 0, -0.3], roll: 2, subj: ['clerk5'] }),
  C(150, [2.4, 1.85, 9.1], [0.95, 1.5, 6.35], 38, { d: [-0.15, 0.05, -0.1], roll: -2, subj: ['clerk5'], closeup: true }),
  // two million francs
  C(202, [13.6, 1.8, 10.4], [10.8, 1.5, 6.2], 42, { d: [-0.6, 0.2, -0.4], roll: 2, kick: 0.05, subj: ['jagger'] }),
  C(249, [11.2, 4.0, 10.6], [10.4, 2.0, 5.2], 48, { d: [0.8, 0.8, 0], roll: -2, kick: 0.06, wide: true }),
  // mill, 1873
  C(306, [-66.2, 3.1, 4.8], [-68.0, 3.6, -7.5], 34, { d: [-0.8, -0.3, 0.6], roll: 1.5, wide: true }),
  C(362, [-66.8, 1.7, 2.6], [-69.6, 1.25, 0.2], 42, { d: [-0.6, 0, -0.2], roll: -1.5, subj: ['jagger'] }),
  C(410, [-67.4, 1.65, 1.9], [-69.8, 1.15, -0.7], 42, { d: [0.45, 0.1, -0.15], roll: 1.5, subj: ['jagger'], need: { wrench: 0.08 } }),
  C(446, [-72.6, 1.9, 2.2], [-69.9, 1.2, -0.6], 44, { d: [0.5, 0, 0.2], roll: -2, subj: ['jagger'], need: { wrench: 0.06 } }),
  C(486, [-68.4, 1.6, 2.4], [-69.8, 1.35, -0.4], 40, { d: [0.3, 0, -0.2], roll: 2, subj: ['jagger'] }),
  C(530, [-68.9, 1.65, 0.05], [-69.7, 1.25, -1.3], 40, { d: [0.25, 0.05, 0.1], roll: 3, macro: true }),
  C(570, [-66.9, 1.8, 2.7], [-69.6, 1.3, -0.4], 44, { d: [-0.5, 0.2, 0.3], roll: -1, subj: ['jagger'] }),
  // sends six clerks
  C(602, [-62.4, 1.8, 6.4], [-60.2, 1.3, 1.6], 46, { d: [-0.8, 0, 0], roll: 1.5, subj: ['jagger'], whip: true }),
  C(644, [31.2, 2.1, 6.8], [22.5, 2.4, 0.2], 50, { d: [-1.2, 0.3, -0.4], roll: -1.5, kick: 0.04, wide: true }),
  // each one sits at a wheel with a pencil; every spin, every number, all day
  C(690, [-12.0, 4.4, 10.5], [-6.0, 0.8, 1.0], 48, { d: [9, 0, 0], roll: 1, wide: true }),
  C(712, [3.6, 1.7, -0.3], [0.8, 1.1, -3.0], 42, { d: [-0.3, 0.1, 0.2], roll: -3, subj: ['clerk2'] }),
  C(745, [2.35, 1.6, -1.55], [0.9, 1.0, -3.15], 42, { d: [0.25, 0, 0.1], roll: 2, subj: ['clerk2'] }),
  C(775, [3.0, 1.75, -1.7], [1.05, 1.05, -3.7], 42, { d: [0.2, 0.2, 0.2], roll: -2, subj: ['clerk2'] }),
  C(814, [1.22, 1.5, -2.9], [0.9, 0.96, -3.36], 34, { d: [0.12, 0, 0.05], roll: 2, macro: true, aim: 'nbT2', need: { nbT2: 0.22 } }),
  C(850, [-13.0, 3.2, 8.8], [-5.0, 3.6, -11.5], 50, { d: [1.4, 0.2, 0], roll: -1, wide: true }),
  // gamblers laugh: "Mate, the wheel doesn't read your homework."
  C(891, [3.4, 1.8, 1.6], [-0.6, 1.35, -2.4], 44, { d: [-0.5, 0, -0.2], roll: 1.5, subj: ['baron', 'lady'] }),
  C(940, [0.6, 1.75, 0.4], [-1.0, 1.55, -2.2], 40, { d: [0.3, 0, -0.1], roll: -2, subj: ['baron'], closeup: true }),
  C(984, [2.6, 1.6, 0.0], [0.9, 1.25, -2.65], 40, { d: [-0.2, 0, -0.1], roll: 2, subj: ['clerk2'] }),
  // weeks later: notebooks; one wheel lopsided; nine numbers
  C(1026, [-13.4, 2.3, -5.5], [-16.0, 2.2, -10.8], 40, { d: [-0.5, -0.3, 0.2], roll: -1.5, macro: true }),
  C(1058, [-13.4, 1.55, -6.9], [-16.0, 1.05, -8.8], 42, { d: [0.25, 0.05, 0.25], roll: 2, subj: ['jagger'] }),
  C(1090, [-14.6, 1.6, -6.8], [-15.7, 0.95, -9.0], 46, { d: [-0.2, 0, 0.1], roll: -2, subj: ['jagger'], need: { nbDesk: 0.07 } }),
  C(1120, [12.1, 1.12, 6.0], [11.1, 0.98, 5.0], 30, { d: [0.15, 0.03, 0], roll: -2, macro: true, aim: 'biasWheel', need: { biasWheel: 0.28 } }),
  C(1180, [11.15, 3.0, 6.75], [11.1, 1.15, 4.95], 40, { d: [0, -0.3, 0], roll: 6, macro: true, keep: ['tiles'] }),
  C(1230, [13.9, 2.3, 10.6], [11.0, 1.3, 5.6], 44, { d: [-0.4, 0, 0.2], roll: -1, subj: ['jagger'], whip: true }),
  // sits down, bets, wins, again, again
  C(1276, [13.0, 1.6, 8.9], [10.2, 1.1, 6.2], 42, { d: [-0.3, 0, -0.2], roll: 1.5, subj: ['jagger'], whip: true }),
  C(1316, [11.2, 1.65, 6.35], [10.4, 1.0, 5.32], 34, { d: [0.1, 0, 0.1], roll: -2, macro: true, aim: 'felt', need: { bet: 0.035 }, whip: true }),
  C(1350, [7.8, 2.6, 10.6], [10.3, 1.3, 5.4], 46, { d: [0.6, 0.2, 0], roll: 1.5, kick: 0.04, subj: ['jagger'] }),
  C(1388, [12.7, 1.95, 9.2], [10.5, 1.3, 5.3], 44, { d: [-0.3, 0, 0], roll: -2, kick: 0.04, subj: ['jagger'] }),
  C(1420, [13.4, 2.1, 2.0], [10.4, 1.25, 5.8], 44, { d: [0, 0.2, -0.5], roll: 2, kick: 0.05, subj: ['jagger', 'croupier'] }),
  // by the first night, 350,000 francs; croupiers sweating more than the champagne glasses
  C(1454, [3.6, 4.2, 10.9], [10.0, 1.5, 3.0], 46, { d: [1.0, -0.4, 0], roll: -1, wide: true }),
  C(1486, [12.9, 2.25, 10.2], [10.2, 1.85, 5.4], 44, { d: [0.2, 0.3, 0.2], roll: 2, kick: 0.05, subj: ['jagger'], keep: ['plaque'] }),
  C(1540, [11.6, 2.1, 10.4], [10.2, 1.7, 5.2], 46, { d: [0.5, 0, 0], roll: -1.5, subj: ['jagger'], keep: ['plaque'] }),
  C(1578, [12.9, 1.85, 6.9], [11.3, 1.5, 3.85], 40, { d: [-0.2, 0, 0.1], roll: 2, subj: ['croupier'] }),
  C(1634, [9.6, 1.35, 6.75], [9.05, 1.05, 5.85], 32, { d: [0.15, 0.03, 0.08], roll: -3, macro: true, aim: 'champagneTray', need: { champagneTray: 0.16 } }),
  // morning: loses, and loses; wait, did the math break?
  C(1691, [7.9, 2.5, 10.4], [10.4, 1.2, 5.2], 44, { d: [0.5, 0, -0.2], roll: 1.5, subj: ['jagger'], whip: true }),
  C(1716, [10.0, 1.85, 7.0], [9.8, 1.1, 5.62], 42, { d: [0.15, 0, 0], roll: -2, macro: true, aim: 'pile', aimTrack: true, aimDolly: 0, need: { pile: 0.08 }, whip: true }),
  C(1757, [12.6, 2.2, 8.8], [10.4, 1.25, 5.7], 44, { d: [0, 0, 0.2], roll: 2, kick: 0.04, subj: ['jagger'], need: { pile: 0.04 }, whip: true }),
  C(1797, [8.8, 1.95, 8.6], [10.1, 1.6, 6.6], 40, { d: [0.2, 0.1, 0.4], roll: -5, subj: ['jagger'], closeup: true }),
  // "No." the casino swapped the wheels overnight (time-lapse carry, camera follows the scratched wheel)
  C(1860, [0, 6.2, 11.2], [0, 0.8, 0.0], 56, { d: [0.6, -0.2, 0], roll: 1, kick: 0.05, wide: true, whip: true }),
  C(1891, [12.8, 2.0, 7.4], [11.1, 1.1, 5.0], 42, { roll: -2, subj: ['croupier'], aim: 'biasWheel', aimTrack: true, aimDolly: 0, need: { biasWheel: 0.05 } }),
  C(1915, [8.6, 3.0, 5.6], [6.0, 1.2, 1.3], 46, { roll: 2, subj: ['croupier'], track: 'croupier', dolly: 'croupier', dollyK: 0.55, tOff: [0, -0.35, 0], need: { biasWheel: 0.035 } }),
  C(1945, [-7.2, 2.0, -1.4], [-8.9, 1.05, -4.0], 42, { whip: true, roll: -1.5, subj: ['croupier'], aim: 'biasWheel', aimTrack: true, aimDolly: 0, need: { biasWheel: 0.05 } }),
  // like your favourite chair; someone moves it; you still know it by the wobble
  C(1965, [-106.4, 1.75, 3.6], [-110.0, 1.0, -1.2], 44, { d: [-0.6, 0, -0.2], roll: 1.5, subj: ['clerk3'] }),
  C(2003, [-106.6, 1.7, 3.9], [-109.0, 1.0, -0.8], 46, { d: [-0.3, 0.1, 0], roll: -2, subj: ['clerk3'], track: 'clerk3', tOff: [-0.6, -0.4, 0] }),
  C(2046, [-107.6, 2.1, 4.6], [-109.1, 0.9, -1.2], 48, { d: [0.6, 0, 0], roll: 1.5, subj: ['lady', 'clerk3'], keep: ['chair'] }),
  C(2080, [-105.6, 1.75, 3.2], [-108.4, 1.0, -1.1], 44, { d: [0.2, 0, -0.2], roll: -2, subj: ['clerk3'], track: 'clerk3', tOff: [0, -0.3, 0] }),
  C(2118, [-106.5, 1.55, 2.4], [-108.6, 1.0, -1.3], 42, { d: [0.3, 0, 0], roll: 2, subj: ['clerk3'], closeup: true }),
  // Jagger walks the room, spots a tiny scratch; his wheel
  C(2152, [1.8, 1.9, 3.6], [-1.6, 1.3, 0.2], 46, { roll: -1.5, subj: ['jagger'], track: 'jagger', dolly: 'jagger', tOff: [0, -0.2, 0] }),
  C(2203, [-5.2, 1.8, 0.6], [-7.6, 1.25, -2.3], 44, { d: [-0.3, -0.1, -0.2], roll: 2, subj: ['jagger'] }),
  C(2222, [-8.25, 1.4, -3.0], [-8.55, 1.03, -3.61], 30, { d: [0.03, 0.02, 0.03], roll: -4, macro: true, aim: 'scratch', need: { scratch: 0.14 }, whip: true }),
  C(2252, [-6.2, 1.7, -5.1], [-7.5, 1.2, -2.6], 46, { d: [0.2, 0, 0.2], roll: 2, subj: ['jagger'], whip: true }),
  C(2284, [-5.6, 1.8, 0.2], [-7.9, 1.25, -2.8], 44, { d: [0.3, 0, 0.2], roll: -2, subj: ['jagger'], whip: true }),
  // he wins again; until the casino rebuilds every wheel and moves the dividers every single day
  C(2325, [-5.8, 2.3, 0.4], [-8.4, 1.25, -3.0], 46, { d: [0.4, 0.3, 0], roll: -1.5, kick: 0.05, subj: ['jagger'] }),
  C(2372, [-13.2, 2.0, 0.6], [-10.6, 1.35, -2.6], 44, { d: [0.6, 0, 0], roll: 1.5, subj: ['director'] }),
  C(2390, [-7.4, 2.1, -0.6], [-10.6, 1.3, -4.2], 44, { d: [0.3, 0.1, 0], roll: -2, subj: ['croupier2'] }),
  C(2420, [1.9, 2.0, -1.2], [0.6, 1.3, -4.4], 42, { d: [0, 0.2, -0.4], roll: 2, subj: ['croupier'], whip: true }),
  C(2452, [-8.66, 1.5, -3.43], [-8.78, 1.08, -3.73], 30, { d: [0.04, 0, 0.04], roll: 3, macro: true, aim: 'biasWheel', lookOff: [0.12, 0.03, 0.27], need: { frets: 0.3 } }),
  C(2488, [-13.5, 2.6, -6.6], [-16.0, 2.8, -11.5], 36, { d: [-0.3, 0, 0.3], roll: -2, macro: true }),
  // walks out with two million francs (biggest spectacle)
  C(2555, [25.4, 1.85, 4.4], [22.4, 1.45, 0.4], 46, { roll: 1.5, subj: ['jagger'], track: 'jagger', dolly: 'jagger', tOff: [0.3, -0.25, 0], need: { sacks: 0.04 }, whip: true }),
  C(2600, [31.5, 3.6, 8.6], [26.0, 1.9, 0.0], 50, { d: [2.2, 1.6, 1.6], roll: -2, kick: 0.05, wide: true }),
  // today: every casino pays people to sit and watch the wheels... only now, they work for the casino
  C(2648, [74.6, 2.3, 4.8], [71.0, 1.7, -3.0], 48, { d: [-0.6, 0, -0.4], roll: 1.5, wide: true }),
  C(2706, [72.6, 1.75, 2.0], [70.8, 1.2, -2.1], 44, { d: [-0.2, 0, -0.2], roll: -2, subj: ['watcher'] }),
  C(2756, [70.9, 2.0, -0.6], [70.4, 2.2, -5.6], 46, { d: [0.1, 0, 0.2], roll: 2, macro: true }),
  C(2806, [71.4, 1.62, -2.42], [70.85, 0.9, -2.7], 36, { d: [0.08, 0, 0.04], roll: -2, macro: true, aim: 'nbWatch', need: { nbWatch: 0.22 } }), // insert: the pencil writes the numbers
  C(2842, [71.8, 1.75, 1.0], [70.3, 1.2, -2.1], 42, { d: [-0.1, 0, -0.2], roll: 2, subj: ['watcher'], need: { nbWatch: 0.04 } }),
];
// cuts: comps that start on a new set get a hard cut on the word onset only where the set changes and no move can bridge it (≤ 2)
const CUT = new Set([306, 1965]);
// set changes that are not hard cuts: main.js renders these as a whip-pan with an 8-frame smear
const isWhip = (c, k) => k > 0 && !CUT.has(c.f) && (c.whip || Math.abs(COMPS[k - 1].pos[0] - c.pos[0]) >= 40);
export const WHIPS = COMPS.filter(isWhip).map((c) => c.f);
// per-composition corrections computed by the camera safety solver (tools/camsolve.mjs -> camfix.js)
let FIX = {}, AIM = null;
export const setAim = (fn) => { AIM = fn; };
export const setCamFix = (t) => { FIX = t || {}; };
const fixed = (A) => { const x = FIX[A.f]; if (!x) return A; return { ...A, pos: A.pos.map((v, k) => v + x.dpos[k]), look: A.look.map((v, k) => v + x.dlook[k]), fov: A.fov + (x.dfov || 0) }; };
export const compIndex = (f) => { let i = COMPS.length - 1; for (let k = 0; k < COMPS.length; k++) if (COMPS[k].f > f) { i = k - 1; break; } return Math.max(0, i); };
export const compAt = (f) => COMPS[compIndex(f)];
const noise = (f, s) => Math.sin(f * 0.21 + s) * 0.6 + Math.sin(f * 0.077 + s * 2.3) * 0.4;
// actor face position (for tracking cameras): head centre of the named actor at frame f

export const actorHead = (f, id) => {
  const a = actorsAt(f, null).find((x) => x.id === id); if (!a) return null;
  return [a.x, a.y + (a.sit ? 287 : 542) * a.face.sc * 0.00225, a.z];
};
const basePose = (A, f) => {
  // the composition's own pose at frame f (fix applied, drift, tracking)
  const nxt = COMPS[COMPS.indexOf(A) + 1], end = nxt ? nxt.f : TOTAL, len = Math.max(1, end - A.f), u = (f - A.f) / len, d = A.d || [0, 0, 0];
  const F = fixed(A);
  let pos = F.pos.map((v, k) => v + d[k] * u), look = F.look.map((v, k) => v + d[k] * u * 0.6);
  // aim: the look target is the ACTUAL world position of a named prop (main.js registers the provider and updates the
  // world matrices for frame f first). The camera keeps its authored offset from that prop, so a moved or animated prop
  // can never leave the shot. aimTrack follows the prop every frame; otherwise the prop's position at the comp's start is used.
  if (A.aim && AIM) {
    const o = AIM(A.aim, A.aimTrack ? f : A.f + 1), o0 = A.aimTrack ? AIM(A.aim, A.f + 1) : o;
    if (o) { const lo = A.lookOff || [0, 0, 0], dl = look.map((v, k) => v - F.look[k]), dp = pos.map((v, k) => v - F.pos[k]);
      const anchor = (A.aimTrack ? o0 : o).map((v, k) => v + lo[k]);
      look = anchor.map((v, k) => v + (F.look[k] - A.look[k]) + dl[k] + (o[k] - (A.aimTrack ? o0 : o)[k]));
      pos = A.pos.map((v, k) => anchor[k] + (v - A.look[k]) + (F.pos[k] - A.pos[k]) + dp[k] + (o[k] - (A.aimTrack ? o0 : o)[k]) * (A.aimDolly ?? 1)); }
  }
  if (A.track) { const h = actorHead(f, A.track), h0 = actorHead(A.f, A.track); if (h && h0) { const o = A.tOff || [0, 0, 0]; look = h.map((v, k) => v + o[k] + (F.look[k] - A.look[k])); if (A.dolly) pos = pos.map((v, k) => v + (h[k] - h0[k]) * (k === 1 ? 0 : A.dollyK ?? 1)); } }
  return { pos, look, fov: F.fov * (1 - 0.04 * u), roll: (A.roll || 0) * (2 * u - 1) };
};
// heads near an arrival path push the path's midpoint away (keeps the lens out of faces during moves)
const headCache = new Map();
const headsAt = (i) => { if (!headCache.has(i)) headCache.set(i, actorsAt(COMPS[i].f, null).map((a) => [a.x, a.y + (a.sit ? 287 : 542) * a.face.sc * 0.00225, a.z])); return headCache.get(i); };
const avoidHeads = (i, p0, mid, p1) => {
  const H = headsAt(i), R = 1.1;
  for (let it = 0; it < 4; it++) {
    let push = [0, 0, 0], hit = false;
    for (let k = 1; k < 10; k++) { const u = k / 10, s = spline([p0, mid, p1], u);
      for (const h of H) { const d = [s[0] - h[0], s[1] - h[1], s[2] - h[2]], L = Math.hypot(...d); if (L < R && Math.hypot(h[0] - p1[0], h[2] - p1[2]) > 1.4 && Math.hypot(h[0] - p0[0], h[2] - p0[2]) > 1.4) { hit = true; const w = (R - L) / (L || 0.01); push = [push[0] + d[0] * w, push[1] + Math.abs(d[1] * w) + (R - L) * 0.6, push[2] + d[2] * w]; } } }
    if (!hit) break; for (let k = 0; k < 3; k++) mid[k] += push[k] * 0.9;
  }
};
export const camAt = (f) => {
  const i = compIndex(f), A = COMPS[i];
  let { pos, look, fov, roll } = basePose(A, f);
  // arrival move from the previous comp's end state (fast eased, slight overshoot)
  const P = COMPS[i - 1];
  if (P && !isWhip(A, i) && !CUT.has(A.f)) {
    const t = clamp((f - A.f) / MOVE);
    if (t < 1) {
      const e = M.easeOut(t), E = basePose(P, A.f);
      const p0 = E.pos, l0 = E.look;
      const mid = lerp3(p0, pos, 0.5); mid[1] += 0.25 * Math.hypot(pos[0] - p0[0], pos[2] - p0[2]) / 6;
      avoidHeads(i, p0, mid, pos); const pEnd = pos;
      pos = spline([p0, mid, pos], e); look = lerp3(l0, look, e); fov = lerp(E.fov, fov, fov < E.fov ? e * e : e); // narrowing lags the dolly so faces do not swell mid-move roll = lerp(E.roll, roll, e);
      // never nearer to a face mid-move than at either end of the move (no face swelling during transitions)
      for (const h of headsAt(i)) { const lim = 0.225 * 1.22 / (0.21 * Math.tan(fov * Math.PI / 360)), d0 = dist(pos, h), vd = [pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]], vl = Math.hypot(...vd) || 1;
        const toH = [h[0] - pos[0], h[1] - pos[1], h[2] - pos[2]], fwd = -(toH[0] * vd[0] + toH[1] * vd[1] + toH[2] * vd[2]) / vl;
        if (fwd > 0.2 && d0 < lim) { const push = Math.min(0.9, lim - d0); pos = pos.map((v, k) => v + vd[k] / vl * push); } }
      for (const h of headsAt(i)) { const m = Math.min(dist(p0, h), dist(pEnd, h)) * 0.97, d = dist(pos, h); if (d < m && d > 1e-3) pos = pos.map((v, k) => clamp(h[k] + (v - h[k]) * (m / d), Math.min(p0[k], pEnd[k]) - 0.25, Math.max(p0[k], pEnd[k]) + 0.25)); }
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

export const worldAt = (f) => ({ f, shot: shotAt(f).id });

// ---------- actors (2D cards drawn with the locked rick() renderer) ----------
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
// raised ground: the casino steps on the plaza (top 0.15)
const groundAt = (x, z) => (x > 21.1 && x < 23.7 && Math.abs(z) < 3 ? 0.15 : 0);
const HATX = { tophat: 250, feather: 160, bowler: 120, slick: 40 };
const CLERKS = ['clerk1', 'clerk2', 'clerk3', 'clerk4', 'clerk5', 'clerk6'];
// one actor card: pose/expression/props + world position; 2D only, always unlit white faces.
// Records carry what the safety/QA systems need: id (persistent identity), who, face.sc (card scale), sit, seat.
const A = (T, who, opts, pos, extra = {}) => {
  const o = LOOK[who], sc = Math.min(1.22, 930 / (660 + (HATX[o.hat] ?? 30)));
  const op = { ...opts }; for (const k of ['headTilt', 'look', 'squash', 'walk']) if (op[k] != null) op[k] = q(op[k], 2);
  const flip = op.flip; delete op.flip;
  return { id: extra.id ?? who, who, key: who + JSON.stringify(op), draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(sc, sc); T.rick(g, o, op); g.restore(); },
    x: pos[0], y: (pos[1] ?? 0) + (op.pose === 'sit' ? 0 : groundAt(pos[0], pos[2])), z: pos[2], flip, sit: op.pose === 'sit', walking: op.walk != null, face: { sc }, ...extra };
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
// sitting down / standing up: a 5-frame crouch on the stand pose, then the seat pose with a small settle
const sitDown = (f, f0, standP, seatP) => {
  if (f < f0) return { pose: 'stand', p: standP, squash: 0 };
  if (f < f0 + 6) { const t = M.smooth((f - f0) / 6); return { pose: 'stand', p: [lerp(standP[0], seatP[0], t), 0, lerp(standP[2], seatP[2], t)], squash: 0.12 * t }; }
  return { pose: 'sit', p: seatP, squash: -0.06 * (1 - clamp((f - f0 - 6) / 6)) };
};
const standUp = (f, f0, seatP, standP) => {
  if (f < f0) return { pose: 'sit', p: seatP, squash: 0 };
  if (f < f0 + 4) return { pose: 'sit', p: seatP, squash: 0.1 * (f - f0) / 4 };
  const t = clamp((f - f0 - 4) / 8), e = M.smooth(t); return { pose: 'stand', p: [lerp(seatP[0], standP[0], e), 0.08 * Math.sin(t * Math.PI), lerp(seatP[2], standP[2], e)], squash: -0.06 * (1 - t) };
};
// chair wobble (home analogy): the short leg rocks the chair and whoever sits in it
export const chairWob = (f) => (f >= BEAT.sit2 + 6 ? 0.12 * Math.sin((f - BEAT.sit2 - 6) * 0.8) * Math.exp(-(f - BEAT.sit2 - 6) / 60) : f >= 1985 && f < 2000 ? 0.05 * Math.sin((f - 1985) * 0.9) : 0);
// payment order (hook): near row first, then the far row
export const PAY = [3, 4, 5, 0, 1, 2].map((i, k) => ({ i, f0: BEAT.pay + k * 8, f1: BEAT.pay + k * 8 + 24 })); // slower arcs: each coin readable in flight

const clerkRow = (T, f, out, opts = {}) => CLERKS.forEach((c, i) => {
  const s = i + 2, seat = STOOL(i, 2);
  const nod = Math.sin((f + i * 13) * 0.12);
  const eTrack = [[0, 'think'], [30 + i * 9, 'bored'], [80 + i * 7, 'think'], [140, i === 4 ? 'smug' : 'bored']];
  const pay = opts.pay && PAY.find((p) => p.i === i), caught = pay && f >= pay.f1 && f < pay.f1 + 10;
  out.push(A(T, c, { ...life(f, s, { tilt: nod * 4 }), expr: caught ? 'smile' : opts.expr ?? ex(f % 200, eTrack).replace('smug', 'smirk'), R: scribble(f, s), propR: 'notebook', L: caught ? 'up' : 'hang', propL: caught ? 'coin' : null, pose: 'sit' }, [seat[0], seat[1] + bob(f, s, 0.006), seat[2]]));
});
const croupiers = (T, f, out, skip = -1) => TABLES.forEach(([tx, tz], i) => {
  if (i === skip) return; const s = 20 + i;
  out.push(A(T, i % 2 ? 'croupier2' : 'croupier', { ...life(f, s), expr: 'stern', L: 'hold', propL: 'rake', R: 'hang' }, [tx + 1.2, 0, tz - 1.15], { id: 'crowdCroupier' + i }));
});
const guests = (T, f, out, spots, exprs = ['smile', 'grin', 'think']) => spots.forEach(([x, z, who, e], i) => {
  const s = 40 + i; out.push(A(T, who, { ...life(f, s), expr: e ?? exprs[i % exprs.length], L: i % 2 ? 'hip' : 'hold', R: i % 3 ? 'hang' : 'hold', propL: i % 2 ? null : 'champagne' }, [x, bob(f, s, 0.008), z]));
});
// Jagger at table 6: walks in, sits on the middle stool, bets seated, jumps up on the first win, stands from then on
const J_SEAT = STOOL(5, 1), J_STAND = [10.0, 0, 6.9];
const jaggerT6 = (f) => {
  if (f < 1288) { const w = travel(f, [[8.9, 0, 7.9], J_STAND], 1276, 1288); return { pose: 'stand', p: w.p, squash: 0, walk: w.moving ? w.phase : null }; }
  if (f < BEAT.wins[0]) return sitDown(f, 1288, J_STAND, J_SEAT);
  return standUp(f, BEAT.wins[0], J_SEAT, J_STAND);
};
const betArm = (f) => { for (const b of BEAT.bets) if (f >= b - 2 && f < b + 12) return arm(f, 'hold', 'point', b - 2, b + 3); return null; };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  switch (S.id) {
    case 'hook': {
      clerkRow(T, f, out, { pay: true });
      croupiers(T, f, out);
      // the engineer tosses a coin to each clerk (3D coins in main.js), then steps back
      const toss = PAY.find((p) => f >= p.f0 - 3 && f < p.f0 + 3);
      out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.4 }), expr: ex(f, [[0, 'smirk'], [36, 'beam'], [90, 'sly']]), L: 'hold', propL: 'coin', R: toss ? 'up' : 'hold' }, [-3.4, 0, 8.7]));
      // the T5 clerk is offered a coin and pockets it instead of betting
      const coinUp = f >= 133 && f < 175, k5 = out.findIndex((a) => a.who === 'clerk5'), s5 = STOOL(4, 2);
      out[k5] = A(T, 'clerk5', { ...life(f, 6, { look: 0.6 }), expr: ex(f, [[0, 'think'], [133, 'smirk'], [158, 'wink']]), R: f >= 140 ? arm(f, 'holdUp', 'hip', 140, 160) : scribble(f, 6), propR: f >= 140 ? null : 'notebook', L: coinUp ? 'holdUp' : 'hang', propL: coinUp ? 'coin' : null, headTilt: f > 150 ? -6 : 0, pose: 'sit' }, s5);
      guests(T, f, out, [[-6.2, 9.6, 'guest1'], [5.2, 8.2, 'guest2', 'shock'], [-14, 1, 'guest3']]);
      break;
    }
    case 'million': {
      out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.5 }), expr: ex(f, [[202, 'smirk'], [240, 'beam'], [275, 'grin']]), L: arm(f, 'hip', 'up', 236, 250), R: arm(f, 'hang', 'up', 240, 254), squash: f > 249 && f < 256 ? 0.06 : 0 }, [10.2, bob(f, 1, 0.03), 6.4]));
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[202, 'stern'], [252, 'shock']]), L: arm(f, 'cross', 'hang', 250, 258), R: arm(f, 'cross', 'mouth', 250, 262) }, [12.6, 0, 6.6]));
      out.push(A(T, 'croupier', { ...life(f, 20), expr: ex(f, [[202, 'nervous'], [257, 'shock']]), L: 'hold', propL: 'rake', R: 'hang' }, [11.3, 0, 3.85]));
      guests(T, f, out, [[8.2, 7.4, 'baron', 'shock'], [8.6, 8.4, 'lady', 'shock'], [13.4, 4.6, 'guest1', 'shock'], [7.4, 5.9, 'guest2', 'shock']]);
      break;
    }
    case 'mill': {
      // Jagger fixes the wobbling spinning frame with a wrench (contact sparks in main.js), then points: nothing spins perfectly
      const point = f >= 538, fixing = f >= 410 && f < 486;
      out.push(A(T, 'jagger', { ...life(f, 1, { look: fixing ? -0.6 : f < 486 ? 0.2 : 0.4 }), expr: ex(f, [[306, 'think'], [390, 'smile'], [410, 'think'], [486, 'smirk'], [538, 'sly'], [570, 'grin']]),
        R: point ? arm(f, 'hold', 'point', 538, 552) : fixing ? { a: 'hold', b: 'holdUp', t: q(0.3 + 0.3 * Math.sin(f * 0.4), 2) } : 'hold', propR: point ? null : 'wrench', L: f > 486 && f < 538 ? 'up' : 'hip', headTilt: fixing ? -8 : 0 }, [-69.55, 0, -0.38]));
      out.push(A(T, 'clerk1', { ...life(f, 3), expr: 'bored', L: 'hang', R: 'hold', propR: 'clipboard' }, [-73.8, 0, 1.0]));
      out.push(A(T, 'clerk3', { ...life(f, 4), expr: ex(f, [[306, 'sleepy'], [540, 'shock']]), L: 'hang', R: 'hang' }, [-65.9, 0, -0.5]));
      break;
    }
    case 'send': {
      // six clerks march out of the mill door; then arrive at the casino doors
      CLERKS.forEach((c, i) => {
        const z = 0.2 + (i % 2) * 0.9;
        if (f < 644) { const w = travel(f, [[-67.6 + i * 0.85, 0, z], [-60.2 + i * 0.85, 0, z]], 600, 668); out.push(A(T, c, { ...life(f, i + 2), expr: i % 2 ? 'grin' : 'smile', walk: w.phase, L: 'hold', propL: 'notebook', R: 'hang' }, [w.p[0], bob(f, i, 0.03), z])); }
        else { const zz = 0.4 + (i % 2) * 1.1, w = travel(f, [[30.2 - i * 0.9, 0, zz], [24.6 - i * 0.6, 0, zz]], 640, 700); out.push(A(T, c, { ...life(f, i + 2), expr: ex(f, [[644, 'shock'], [662, 'grin']]), walk: w.moving ? w.phase : null, L: 'hold', propL: 'notebook', R: 'wave' }, [w.p[0], bob(f, i, 0.03), zz])); }
      });
      if (f < 644) out.push(A(T, 'jagger', { ...life(f, 1), expr: 'beam', L: 'wave', R: 'hip' }, [-59.4, 0, 2.7]));
      else out.push(A(T, 'director', { ...life(f, 9), expr: 'think', L: 'cross', R: 'cross' }, [22.4, 0, -2.4]));
      break;
    }
    case 'sits': case 'laugh': {
      clerkRow(T, f, out, S.id === 'laugh' ? { expr: 'bored' } : {});
      croupiers(T, f, out);
      const k2 = out.findIndex((a) => a.who === 'clerk2'), s2 = STOOL(1, 2);
      if (S.id === 'laugh') {
        const lb = (s) => q(0.025 * Math.abs(Math.sin((f + s) * 0.5)), 3);
        out.push(A(T, 'baron', { ...life(f, 31), expr: f >= 944 && f < 1012 ? 'grin' : 'laugh', talk: talk(f, 944, 1010), L: 'hold', propL: 'champagne', R: f >= 944 ? 'point' : 'hip', headTilt: 6 * Math.sin(f * 0.4) }, [-0.9, lb(0), -2.05]));
        out.push(A(T, 'lady', { ...life(f, 32), expr: 'laugh', R: 'mouth', L: 'hang', headTilt: -5 * Math.sin(f * 0.45) }, [-2.0, lb(4), -1.5]));
        out.push(A(T, 'guest3', { ...life(f, 33), expr: f > 960 ? 'laugh' : 'smile', L: 'hip', R: 'point' }, [-2.7, lb(7), -2.9]));
        // the T2 clerk does not even look up (deadpan reaction)
        out[k2] = A(T, 'clerk2', { ...life(f, 3, { look: f > 1000 ? -0.6 : 0 }), expr: ex(f, [[891, 'bored'], [1001, 'smirk']]), R: scribble(f, 3), propR: 'notebook', L: 'hang', pose: 'sit' }, s2);
      } else {
        guests(T, f, out, [[-4.5, 8.5, 'guest1'], [5.2, 8.2, 'guest2'], [-14, 1, 'guest3'], [14, 1, 'baron', 'smirk']]);
        // the T2 clerk arrives late and sits down on "sits", eyes on the wheel, pencil ready
        const sd = sitDown(f, 700, [s2[0] + 0.55, 0, s2[2] + 0.45], s2);
        const yawn = f > 862 && f < 885;
        out[k2] = A(T, 'clerk2', { ...life(f, 3, { look: f > 760 && f < 850 ? -0.5 : 0.2 }), expr: yawn ? 'sleepy' : f < 712 ? 'smile' : 'think', R: f < 706 ? 'hold' : scribble(f, 3), propR: 'notebook', L: yawn ? 'mouth' : 'hang', pose: sd.pose, squash: sd.squash }, sd.p);
      }
      break;
    }
    case 'weeks': {
      if (f < 1127) {
        // reading the notebooks at the desk: eyes sweep the lines, a page turns every ~0.8 s (3D page in main.js)
        const read = -0.55 + 0.45 * ((f % 18) / 18), seat = SEATS.desk();
        out.push(A(T, 'jagger', { ...life(f, 1, { look: q(read, 2), tilt: -6 }), expr: ex(f, [[1026, 'think'], [1071, 'nervous'], [1090, 'think']]), pose: 'sit', L: 'chin', R: { a: 'hold', b: 'point', t: q(0.5 + 0.5 * Math.sin(f * 0.35), 2) } }, seat));
        out.push(A(T, 'clerk6', { ...life(f, 7), expr: 'sleepy', L: 'hold', propL: 'notebook', R: 'hang' }, [-14.3, 0, -8.3]));
      } else {
        clerkRow(T, f, out, { expr: 'think' });
        out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.4 }), expr: ex(f, [[1112, 'think'], [1148, 'shock'], [1187, 'sly'], [1240, 'grin']]), L: 'hold', propL: 'notebook', R: f > 1187 ? 'point' : 'chin' }, [12.6, 0, 6.8]));
      }
      break;
    }
    case 'bets': case 'night': {
      const wins = BEAT.wins.filter((w) => f >= w).length;
      const won = (w) => f >= w && f < w + 14;
      const J = jaggerT6(f), jump = BEAT.wins.slice(1).some(won) ? 0.06 * Math.sin((f % 14) / 14 * Math.PI) : 0;
      const ba = betArm(f), holding = f < BEAT.bets[0];
      out.push(A(T, 'jagger', { ...life(f, 1, { look: 0.3 }), expr: S.id === 'night' ? ex(f, [[1454, 'beam'], [1491, 'grin'], [1576, 'smugsmile']]) : ex(f, [[1276, 'smirk'], [1318, 'sly'], [1354, 'beam'], [1380, 'smirk'], [1392, 'grin'], [1410, 'smirk'], [1427, 'laugh']]),
        L: wins ? arm(f, 'hip', 'up', 1354, 1362) : 'hip', R: ba ?? (S.id === 'night' ? 'thumb' : 'hold'), propR: holding || (ba && !ba.b) ? 'chips' : null, squash: J.squash + (jump ? -0.04 : 0), pose: J.pose, walk: J.walk }, [J.p[0], J.p[1] + jump, J.p[2]]));
      const sweat = S.id === 'night' && f > 1576;
      const paying = BEAT.wins.some((w) => f >= w + 2 && f < w + 20);
      out.push(A(T, 'croupier', { ...life(f, 20), expr: S.id === 'night' ? (sweat ? 'nervous' : 'shock') : ex(f, [[1276, 'stern'], [1354, 'shock'], [1380, 'stern'], [1392, 'nervous']]), L: 'hold', propL: paying ? null : 'rake', R: paying ? 'point' : f >= 1354 ? 'mouth' : 'hang', headTilt: sweat ? 4 * Math.sin(f * 0.7) : 0 }, [11.3, 0, 3.85]));
      out.push(A(T, 'croupier2', { ...life(f, 21), expr: sweat ? 'nervous' : 'stern', L: 'hold', R: 'hold', propR: 'champagne' }, [12.8, 0, 4.2]));
      out.push(A(T, 'director', { ...life(f, 9), expr: S.id === 'night' ? 'angry' : 'stern', L: 'cross', R: 'cross' }, [13.4, 0, 3.6]));
      const crowd = [[8.0, 7.6, 'baron', wins ? 'shock' : 'smirk'], [8.4, 8.4, 'lady', wins > 1 ? 'shock' : 'smile'], [12.9, 7.8, 'guest1', wins ? 'grin' : 'think'], [7.4, 6.2, 'guest2', 'shock'], [14.2, 7.0, 'guest3', 'laugh']];
      guests(T, f, out, crowd.slice(0, 2 + Math.min(3, wins + (S.id === 'night' ? 3 : 0))));
      break;
    }
    case 'loses': {
      // the croupier rakes Jagger's pile away (3D rake + sliding chips in main.js)
      const raking = BEAT.lose.some((w) => f >= w && f < w + 20);
      out.push(A(T, 'jagger', { ...life(f, 1, { look: f > 1799 ? -0.4 : 0.3 }), expr: ex(f, [[1691, 'smirk'], [1723, 'shock'], [1745, 'nervous'], [1761, 'shock'], [1799, 'think']]), L: f > 1799 ? 'chin' : raking ? 'up' : 'hip', R: 'hold', propR: f > 1799 ? 'notebook' : null, headTilt: f > 1799 ? 8 : 0 }, J_STAND));
      out.push(A(T, 'croupier', { ...life(f, 20), expr: f > 1723 ? 'smugsmile' : 'stern', L: 'hold', propL: raking ? null : 'rake', R: raking ? 'point' : 'hang' }, [11.3, 0, 3.85]));
      out.push(A(T, 'director', { ...life(f, 9), expr: f > 1723 ? 'smirk' : 'stern', L: 'cross', R: 'cross' }, [13.4, 0, 3.6]));
      guests(T, f, out, [[8.0, 7.6, 'baron', f > 1761 ? 'laugh' : 'think'], [12.9, 7.8, 'guest1', 'think']]);
      break;
    }
    case 'swap': {
      // night: the director orders; two croupiers lift the wheels, carry them across (time-lapse) and set them down
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[1860, 'sly'], [1899, 'smirk']]), L: f < 1899 ? 'point' : 'hip', R: 'hip' }, [12.8, 0, 1.6]));
      const s = swapState(f), hands = s.carry ? 'holdUp' : 'hold';
      out.push(A(T, 'croupier', { ...life(f, 20), expr: s.carry ? 'nervous' : 'sly', walk: s.a.moving ? s.a.phase : null, L: hands, R: hands }, s.a.p));
      out.push(A(T, 'croupier2', { ...life(f, 21), expr: 'sly', walk: s.b.moving ? s.b.phase : null, L: hands, R: hands }, s.b.p));
      break;
    }
    case 'chair': {
      // clerk3 reads in his favourite chair, gets up, the lady moves the chair, he comes back, sits, and knows it by the wobble
      const seat = SEATS.home(f), wob = chairWob(f);
      let c3;
      if (f < 2000) c3 = { pose: 'sit', p: SEATS.home(f), squash: 0, walk: null };
      else if (f < 2012) { const u = standUp(f, 2000, SEATS.home(1999), [-109.3, 0, -0.7]); c3 = { ...u, walk: null }; }
      else if (f < 2066) { const w = travel(f, [[-109.3, 0, -0.7], [-107.2, 0, 0.7]], 2012, 2036); c3 = { pose: 'stand', p: w.p, squash: 0, walk: w.moving ? w.phase : null }; }
      else if (f < BEAT.sit2) { const w = travel(f, [[-107.2, 0, 0.7], [-108.0, 0, 0.4], [-108.5, 0, -0.5]], 2066, BEAT.sit2); c3 = { pose: 'stand', p: w.p, squash: 0, walk: w.moving ? w.phase : null }; }
      else { const d = sitDown(f, BEAT.sit2, [-108.5, 0, -0.5], seat); c3 = { ...d, walk: null }; }
      const seated = c3.pose === 'sit';
      out.push(A(T, 'clerk3', { ...life(f, 4, { look: f < 2000 ? -0.4 : 0.2 }), expr: ex(f, [[1965, 'smile'], [2003, 'beam'], [2060, 'shock'], [2093, 'shock'], [2105, 'smugsmile'], [2123, 'beam']]), L: seated && f > 2093 ? 'hip' : 'hang', R: seated && f > 2100 ? 'thumb' : 'hold', propR: f < 2100 ? 'book' : null, pose: c3.pose, squash: c3.squash, walk: c3.walk, headTilt: wob * 60 },
        [c3.p[0], c3.p[1] + (seated ? Math.abs(wob) * 0.25 : 0), c3.p[2]], { roll: seated ? wob : 0 }));
      // the lady walks in and pushes the chair to its new spot
      const ly = f < BEAT.move ? travel(f, [[-113.6, 0, 0.6], [homeChairX(BEAT.move) - 0.95, 0, -0.75]], 2024, BEAT.move) : null;
      const back = f >= BEAT.move + 22 ? travel(f, [[homeChairX(BEAT.move + 22) - 0.95, 0, -0.75], [-111.6, 0, 0.4], [-114.6, 0, 1.2]], BEAT.move + 22, BEAT.move + 80) : null;
      const lp = ly ? ly.p : back ? back.p : [homeChairX(f) - 0.95, 0, -0.75], pushing = f >= BEAT.move && f < BEAT.move + 22;
      out.push(A(T, 'lady', { ...life(f, 32), expr: ex(f, [[1965, 'smile'], [2040, 'sly'], [2075, 'smirk']]), L: pushing ? 'point' : 'hip', R: pushing ? 'point' : 'hang', walk: ly?.moving ? ly.phase : back?.moving ? back.phase : pushing ? ((homeChairX(f) + 110) / 1.24) % 1 : null }, lp));
      break;
    }
    case 'scratch': {
      const w = travel(f, [[-2.6, 0, 0.6], [-5.6, 0, -0.6], [-7.6, 0, -2.4]], 2152, 2212);
      out.push(A(T, 'jagger', { ...life(f, 1, { look: f < 2212 ? -0.6 : -0.3 }), expr: ex(f, [[2152, 'think'], [2203, 'shock'], [2225, 'think'], [2252, 'shock'], [2270, 'sly'], [2298, 'smirk']]), walk: w.moving ? w.phase : null, L: f > 2203 ? 'hold' : 'hip', propL: f > 2203 ? 'magnifier' : null, R: f >= 2288 ? 'point' : 'hang' }, w.p));
      croupiers(T, f, out, 0);
      out.push(A(T, 'croupier2', { ...life(f, 22), expr: f > 2225 ? 'nervous' : 'stern', L: 'hold', propL: 'rake' }, [-11.5, 0, -4.4]));
      guests(T, f, out, [[-4.6, -6.0, 'baron', 'think'], [3.4, -6.2, 'guest2', 'smile'], [-12.6, -1.0, 'guest1', 'think']]);
      break;
    }
    case 'rebuild': {
      const won = f >= 2330 && f < 2372, [r0, r1] = BEAT.rebuild, tool = (s) => f >= r0 + s && f < r1 + s ? { a: 'hold', b: 'holdUp', t: q(0.4 + 0.4 * Math.sin(f * 0.6 + s), 2) } : 'hold';
      out.push(A(T, 'jagger', { ...life(f, 1), expr: ex(f, [[2325, 'beam'], [2374, 'smirk'], [2452, 'shock'], [2490, 'think']]), L: won ? 'up' : 'hip', R: won ? 'up' : 'hold', propR: won ? null : 'chips', squash: won && f < 2340 ? -0.05 : 0 }, [-7.6, won ? 0.04 * Math.abs(Math.sin(f * 0.4)) : 0, -2.4]));
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[2325, 'shock'], [2374, 'angry'], [2414, 'stern']]), L: f > 2374 ? 'point' : 'cross', R: 'cross', headTilt: f > 2374 && f < 2400 ? 6 * Math.sin(f * 0.8) : 0 }, [-11.2, 0, -2.2]));
      out.push(A(T, 'croupier2', { ...life(f, 21), expr: 'nervous', L: 'hold', propL: 'wrench', R: tool(0) }, [-11.5, 0, -4.4]));
      out.push(A(T, 'croupier', { ...life(f, 20), expr: 'stern', L: 'hold', propL: 'wrench', R: tool(12) }, [0.2, 0, -5.15]));
      guests(T, f, out, [[-4.6, -6.0, 'baron', 'shock'], [-5.8, 0.8, 'lady', 'shock']]);
      break;
    }
    case 'out': {
      const w = travel(f, [[21.8, 0, 0.4], [29.6, 0, 0.4]], 2555, 2660);
      out.push(A(T, 'jagger', { ...life(f, 1), expr: ex(f, [[2555, 'beam'], [2588, 'laugh'], [2620, 'smugsmile']]), walk: w.phase, L: 'hold', propL: 'cash', R: 'wave' }, [w.p[0], bob(f, 1, 0.03), 0.4]));
      CLERKS.forEach((c, i) => { const wc = travel(f, [[21.2 - i * 0.8, 0, 0], [28.4 - i * 0.8, 0, 0]], 2560 + i * 4, 2665 + i * 4); out.push(A(T, c, { ...life(f, i + 2), expr: i % 2 ? 'laugh' : 'beam', walk: wc.phase, L: i % 2 ? 'holdUp' : 'hold', propL: i % 2 ? null : 'cash', R: i % 2 ? 'holdUp' : 'up' }, [wc.p[0], bob(f, i, 0.03), -1.2 + (i % 3) * 1.0])); });
      out.push(A(T, 'director', { ...life(f, 9), expr: ex(f, [[2555, 'shock'], [2600, 'nervous']]), L: 'mouth', R: 'hang' }, [19.6, 0, -3.4])); // stands aside, out of the victory corridor
      guests(T, f, out, [[24.2, -4.4, 'baron', 'shock'], [26.6, -4.0, 'lady', 'shock'], [31.5, -3.2, 'guest1', 'grin'], [33.4, -2.2, 'guest2', 'shock']]); // extras stay off the camera corridor (hero priority)
      break;
    }
    case 'today': {
      // the callback: a modern watcher writes every number in a notebook, exactly like the clerks in the opening
      const writing = f >= BEAT.write;
      out.push(A(T, 'watcher', { ...life(f, 50, { look: f > 2842 ? 0 : -0.3 }), expr: ex(f, [[2648, 'think'], [2710, 'bored'], [2756, 'think'], [2808, 'smirk'], [2842, 'smugsmile']]), pose: 'sit', L: f > 2842 ? 'thumb' : writing ? 'hang' : 'chin', R: writing ? scribble(f, 50) : 'hold', propR: writing ? null : 'coffee' }, SEATS.watch1())); // writes on the 3D desk notebook
      out.push(A(T, 'clerk4', { ...life(f, 51), expr: ex(f, [[2648, 'bored'], [2808, 'sly']]), L: 'hold', propL: 'phone', R: 'hang' }, [67.4, 0, -1.6]));
      out.push(A(T, 'guest3', { ...life(f, 52), expr: 'think', pose: 'sit', L: 'chin', R: 'hold', propR: 'coffee' }, SEATS.watch2()));
      break;
    }
  }
  return out;
};
export const fxAt = () => [];
