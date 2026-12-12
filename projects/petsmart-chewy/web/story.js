// PetSmart × Chewy — production timeline. The approved storyboard (storyboard.js) is the single source of panels:
// every panel becomes a shot with one or two camera compositions, living actors and an animated world state.
// Timing is the storyboard estimate (3.7 words/s) until the VO exists; then storyboard.js t0/t1 are re-timed from words.json
// and everything here follows automatically.
import { PANELS, TOTAL as TT, clampCam } from './storyboard.js';
import { A } from './actors.js';
import { M, clamp, lerp, lerp3, ramp, spline, blinkAt, q } from './motion.js';

export const FPS = 30, TOTAL = TT;
const setOfPanel = (p) => (p.set === 'STREETDAY' ? 'STREET' : p.set);
export const SHOTS = PANELS.map((p, i) => ({ id: p.id, i, a: p.t0, b: p.t1 - 1, set: setOfPanel(p), light: p.lightKey || p.set, lightX: p.light }));
export const panelAt = (f) => { let i = PANELS.length - 1; for (let k = 0; k < PANELS.length; k++) if (PANELS[k].t1 > f) { i = k; break; } return i; };
export const shotAt = (f) => SHOTS[panelAt(f)];

// ---------- transitions between panels ----------
// different set  -> speed whip (main.js smears 8 frames), except the two hard cuts on a word onset
// same set, the staging changes -> moving dissolve (8 frames, both shots keep moving)
// same set, same staging -> the camera flies from the old composition to the new one (arrival move)
const actorMap = (p) => new Map((p.actors || []).map(([w, x, z]) => [w, [x, z]]));
const staged = PANELS.map((p, i) => {
  if (i === 0) return 'start';
  const P = PANELS[i - 1];
  if (setOfPanel(P) !== setOfPanel(p)) return 'whip';
  const a = actorMap(P), b = actorMap(p);
  let same = a.size === b.size;
  for (const [w, v] of b) { const u = a.get(w); if (!u || Math.hypot(u[0] - v[0], u[1] - v[1]) > 0.3) same = false; }
  return same ? 'move' : 'dissolve';
});
// hard cuts (≤ 2): chapter 2 opens in the store; the final night street
export const CUTS = new Set([PANELS.findIndex((p) => p.vo.startsWith('PetSmart is the biggest'))].filter((i) => i > 0 && staged[i] === 'whip').map((i) => PANELS[i].t0));
export const WHIPS = PANELS.filter((p, i) => staged[i] === 'whip' && !CUTS.has(p.t0)).map((p) => p.t0);
export const DISSOLVES = PANELS.filter((p, i) => staged[i] === 'dissolve').map((p) => p.t0);
export const DIS_LEN = 8;
export const transitionNear = (f, r = 5) => WHIPS.some((w) => Math.abs(f - w) < r) || DISSOLVES.some((w) => f >= w - 1 && f < w + DIS_LEN + 1) || [...CUTS].some((c) => Math.abs(f - c) < 2);

// ---------- cameras ----------
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const rotY = (pos, look, deg, k = 1) => { const r = deg * Math.PI / 180, dx = (pos[0] - look[0]) * k, dz = (pos[2] - look[2]) * k;
  return [look[0] + dx * Math.cos(r) - dz * Math.sin(r), look[1] + (pos[1] - look[1]) * k, look[2] + dx * Math.sin(r) + dz * Math.cos(r)]; };
const MAXC = 64; // a new composition at least every ~2.1 s
export const COMPS = [];
PANELS.forEach((p, i) => {
  const set = setOfPanel(p), cm = clampCam(p.set, p.cam), len = p.t1 - p.t0, D = dist(cm.pos, cm.look);
  const v = sub(cm.look, cm.pos), right = [-v[2], 0, v[0]].map((x) => x / (Math.hypot(v[0], v[2]) || 1));
  const sgn = i % 2 ? 1 : -1, n = Math.max(1, Math.ceil(len / MAXC));
  // principals = the faces nearest the lens (the biggest on screen), so no extra out-sizes the hero
  const ppl = (p.actors || []).filter(([w]) => w !== 'tylee').map(([w, x, z, , e = {}]) => [w, dist(cm.pos, [x, (e.y ?? 0) + 1.49, z])]).sort((a, b) => a[1] - b[1]);
  const subj = p.wide || p.macro || !ppl.length ? undefined : ppl.filter(([, d]) => d <= ppl[0][1] * 1.3).slice(0, 3).map(([w]) => w);
  for (let k = 0; k < n; k++) {
    const f = p.t0 + Math.round((len * k) / n);
    let pos = cm.pos, look = cm.look, fov = cm.fov;
    if (k > 0) { // a second / third angle on the same staging: orbit around the subject and come a bit closer
      const deg = (k % 2 ? 1 : -1) * sgn * 17; const c2 = clampCam(p.set, { pos: rotY(cm.pos, cm.look, deg, D < 4.5 ? 1 : 0.86), look: cm.look, fov: cm.fov });
      pos = c2.pos; fov = cm.fov - 2;
    }
    // drift: a truck plus a dolly; every other composition pulls back (reveals) instead of pushing in
    const back = (COMPS.length % 2 === 0) ? -1 : 1, drift = 0.08 * D + 0.35;
    const d = right.map((x, j) => x * drift * sgn * (k % 2 ? -1 : 1) + (j === 1 ? 0.1 : 0) + v[j] / (D || 1) * (back > 0 ? 0.06 : -0.12) * D);
    COMPS.push({ f, panel: i, set, pos, look, fov, roll: (cm.roll || 0) + sgn * 1.6 * (k % 2 ? -1 : 1), d, subj: subj && subj.length ? subj : undefined,
      wide: !!p.wide || undefined, macro: !!p.macro || undefined, closeup: D < 4.0 || undefined, kick: p.kick, arrive: k === 0 ? staged[i] : 'move' });
  }
});
// the hook: frame 0 is already moving (whip-tilt down the loan pile to the manager's face)
const INTRO = { pos: [COMPS[0].pos[0], 3.15, COMPS[0].pos[2]], look: [COMPS[0].look[0], 3.0, COMPS[0].look[2]], fov: 50, roll: 6 };
const MOVE = 13;
let FIX = {}, AIM = null;
export const setAim = (fn) => { AIM = fn; };
export const setCamFix = (t) => { FIX = t || {}; };
const fixed = (A_) => { const x = FIX[A_.f]; if (!x) return A_; return { ...A_, pos: A_.pos.map((v, k) => v + x.dpos[k]), look: A_.look.map((v, k) => v + x.dlook[k]), fov: A_.fov + (x.dfov || 0) }; };
export const compIndex = (f) => { let i = COMPS.length - 1; for (let k = 0; k < COMPS.length; k++) if (COMPS[k].f > f) { i = k - 1; break; } return Math.max(0, i); };
export const compAt = (f) => COMPS[compIndex(f)];
const noise = (f, s) => Math.sin(f * 0.21 + s) * 0.6 + Math.sin(f * 0.077 + s * 2.3) * 0.4;
const headOf = (a) => [a.x, a.y + (a.sit ? 287 : 542) * (a.face?.sc ?? 1.22) * (a.s || 1) * 0.00225, a.z];
export const actorHead = (f, id) => { const a = actorsAt(f, null).find((x) => x.id === id); return a ? headOf(a) : null; };
const basePose = (A_, f) => {
  const i = COMPS.indexOf(A_), nxt = COMPS[i + 1], end = nxt ? nxt.f : TOTAL, len = Math.max(1, end - A_.f), u = (f - A_.f) / len, d = A_.d || [0, 0, 0];
  const F = fixed(A_);
  const e = M.smooth(clamp(u, 0, 1.3) / 1.3) * 1.3; // drift eases in and keeps going (no park)
  const pos = F.pos.map((v, k) => v + d[k] * e), look = F.look.map((v, k) => v + d[k] * e * 0.6);
  return { pos, look, fov: F.fov * (1 - 0.035 * u), roll: (A_.roll || 0) * (2 * u - 1) };
};
const headCache = new Map();
const headsAt = (i) => { if (!headCache.has(i)) headCache.set(i, actorsAt(COMPS[i].f, null).map(headOf)); return headCache.get(i); };
const avoidHeads = (i, p0, mid, p1) => {
  const H = headsAt(i), R = 1.1;
  for (let it = 0; it < 4; it++) {
    let push = [0, 0, 0], hit = false;
    for (let k = 1; k < 10; k++) { const s = spline([p0, mid, p1], k / 10);
      for (const h of H) { const dd = sub(s, h), L = Math.hypot(...dd); if (L < R && Math.hypot(h[0] - p1[0], h[2] - p1[2]) > 1.4 && Math.hypot(h[0] - p0[0], h[2] - p0[2]) > 1.4) { hit = true; const w = (R - L) / (L || 0.01); push = [push[0] + dd[0] * w, push[1] + Math.abs(dd[1] * w) + (R - L) * 0.6, push[2] + dd[2] * w]; } } }
    if (!hit) break; for (let k = 0; k < 3; k++) mid[k] += push[k] * 0.9;
  }
};
/** camera at frame f. ci forces a composition (the outgoing shot of a dissolve keeps drifting past its end). */
export const camAt = (f, ci = null) => {
  const i = ci ?? compIndex(f), A_ = COMPS[i];
  let { pos, look, fov, roll } = basePose(A_, f);
  const P = COMPS[i - 1];
  if (i === 0) { // hook intro
    const t = clamp(f / 18), e = M.easeOut(t);
    if (t < 1) { pos = spline([INTRO.pos, lerp3(INTRO.pos, pos, 0.5), pos], e); look = lerp3(INTRO.look, look, e); fov = lerp(INTRO.fov, fov, e); roll = lerp(INTRO.roll, roll, e); }
  } else if (P && A_.arrive === 'move' && ci === null) {
    const t = clamp((f - A_.f) / MOVE);
    if (t < 1) {
      const e = M.easeOut(t), E = basePose(P, A_.f), p0 = E.pos, l0 = E.look;
      const mid = lerp3(p0, pos, 0.5); mid[1] += 0.25 * Math.hypot(pos[0] - p0[0], pos[2] - p0[2]) / 6;
      avoidHeads(i, p0, mid, pos); const pEnd = pos;
      pos = spline([p0, mid, pos], e); look = lerp3(l0, look, e); fov = lerp(E.fov, fov, fov < E.fov ? e * e : e); roll = lerp(E.roll, roll, e);
      for (const h of headsAt(i)) { const m = Math.min(dist(p0, h), dist(pEnd, h)) * 0.97, dd = dist(pos, h); if (dd < m && dd > 1e-3) pos = pos.map((v, k) => clamp(h[k] + (v - h[k]) * (m / dd), Math.min(p0[k], pEnd[k]) - 0.25, Math.max(p0[k], pEnd[k]) + 0.25)); }
    }
  } else if (P && A_.arrive === 'whip' && ci === null) {
    const t = clamp((f - A_.f) / 8); if (t < 1) { roll += (1 - t) * 14; fov += (1 - t) * 10; }
  }
  const h = 0.012; pos = [pos[0] + noise(f, 1) * h, pos[1] + noise(f, 2) * h, pos[2] + noise(f, 3) * h];
  look = [look[0] + noise(f, 4) * h * 0.8, look[1] + noise(f, 5) * h * 0.8, look[2]];
  roll += noise(f, 6) * 0.4;
  for (const k of COMPS) if (k.kick) { const dk = f - k.f - 2; if (dk >= 0 && dk < 8) { const s = (dk % 2 ? -1 : 1) * k.kick * (1 - dk / 8); look = [look[0], look[1] + s * 2, look[2] + s]; roll += s * 18; } }
  return { pos, look, fov, roll, flash: 0, comp: i };
};
export const dofAt = (f, ci = null) => { const c = camAt(f, ci), dd = dist(c.pos, c.look); return { focus: dd, cinf: dd < 3 ? 7 : dd < 7 ? 5 : 3, near: 1 }; };

// ---------- world state: numbers grow from the previous panel of the same set (letters pile up, loans stack, the trap opens) ----------
const NUM = (v) => typeof v === 'number';
export const worldAt = (f, pi = null) => {
  const i = pi ?? panelAt(f), p = PANELS[i], P = i > 0 && setOfPanel(PANELS[i - 1]) === setOfPanel(p) ? PANELS[i - 1] : null;
  const st = { ...(p.st || {}) }, t = M.smooth(ramp(f, p.t0, p.t0 + 20));
  if (P) for (const [k, v] of Object.entries(st)) if (NUM(v) && NUM(P.st?.[k]) && P.st[k] !== v) st[k] = lerp(P.st[k], v, t);
  if (NUM(st.tape)) st.tape += (f - p.t0) * 0.0015; // ticker tape keeps falling
  if (NUM(st.bell)) st.bell = st.bell * (1 - 0.5 * ramp(f, p.t0, p.t1)) + 0.15 * Math.abs(Math.sin(f * 0.2));
  if (NUM(st.counter)) st.counter = Math.round(st.counter + (f - p.t0) * 37);
  return { f, panel: i, set: setOfPanel(p), ...st };
};
export const lightFor = (S) => ({ key: S.light, x: S.lightX });

// ---------- actors: the storyboard staging, brought to life ----------
// face changes on meaning every 0.4–0.8 s, blinks, head sway, eyes dart, quoted lines flap the mouth, arms arrive into their pose,
// walkers travel with the stride locked to the distance covered.
const VAR = { shock: 'nervous', nervous: 'shock', laugh: 'grin', grin: 'laugh', smile: 'beam', beam: 'grin', smirk: 'sly', sly: 'smirk', smugsmile: 'smirk',
  think: 'neutral', neutral: 'think', stern: 'angry', angry: 'stern', bored: 'sleepy', sleepy: 'bored', wink: 'smirk', happy: 'dot', dot: 'happy', sad: 'dot' };
const life = (f, seed) => ({ blink: blinkAt(f, seed) > 0.5, headTilt: q(5 * Math.sin((f + seed * 9) * 0.09) + 2 * Math.sin((f + seed) * 0.23), 2), look: q(0.45 * Math.sin((f + seed * 5) * 0.045), 2) });
const talk = (f) => ((f >> 1) % 3 === 0 ? 0.8 : (f >> 1) % 3 === 1 ? 0.3 : 0);
const exprAt = (f, t0, base, seed) => { const L = 14 + (seed * 7) % 11, k = Math.floor((f - t0) / L); return k % 3 === 1 && VAR[base] ? VAR[base] : base; };
const PUMP = { point: 'hold', wave: 'up', up: 'holdUp', thumb: 'hold', hold: 'holdUp', holdUp: 'hold', hip: 'hang', cross: 'hold', mouth: 'hold', chin: 'hold' };
const armIn = (f, t0, pose, seed) => { if (!pose || pose === 'hang') return pose; const t = M.smooth(ramp(f, t0 + 1 + (seed % 4), t0 + 9 + (seed % 4)));
  if (t <= 0.02) return 'hang'; if (t < 0.98) return { a: 'hang', b: pose, t: q(t, 2) };
  const w = 0.5 + 0.5 * Math.sin((f + seed * 13) * (pose === 'wave' ? 0.45 : 0.16)), amp = pose === 'wave' ? 0.7 : 0.35; // the arm keeps gesturing
  return PUMP[pose] ? { a: pose, b: PUMP[pose], t: q(w * amp, 2) } : pose; };
const seedOf = (w) => [...w].reduce((s, c) => s + c.charCodeAt(0), 0) % 50;
export const actorsAt = (f, T, pi = null) => {
  const i = pi ?? panelAt(f), p = PANELS[i], out = [], len = p.t1 - p.t0;
  for (const [w, x, z, o = {}, e = {}] of p.actors || []) {
    const s = seedOf(w), op = { ...o };
    let X = x, Z = z, Y = e.y ?? 0;
    if (w === 'tylee') {
      op.expr = exprAt(f, p.t0, o.expr || 'happy', s); op.blink = blinkAt(f, s) > 0.5;
      Y += 0.03 * Math.abs(Math.sin((f + s) * 0.25));
      out.push({ ...A(T, w, op, [X, Y, Z], e), noface: true }); continue;
    }
    const L = life(f, s);
    op.blink = L.blink; op.headTilt = q((o.headTilt || 0) + L.headTilt, 2); op.look = q((o.look ?? 0) + L.look, 2);
    op.expr = exprAt(f, p.t0, o.expr || 'smile', s);
    if (o.talk) op.talk = talk(f + s);
    op.L = armIn(f, p.t0, o.L, s); op.R = armIn(f, p.t0, o.R, s + 2);
    if (o.walk != null) { // walk through the panel: the storyboard position is the middle of the stride path
      const sp = 0.032, dd = (f - (p.t0 + len / 2)) * sp * (e.flip ? -1 : 1); X = x + dd; op.walk = q(((Math.abs(dd) / 1.24) % 1), 2);
      Y += 0.02 * Math.abs(Math.sin((f - p.t0) * 0.3));
    } else { Y += 0.018 * Math.abs(Math.sin((f + s * 7) * 0.12)); X += 0.05 * Math.sin((f + s * 11) * 0.05); op.squash = q(0.03 * Math.sin((f + s * 3) * 0.14), 2); } // weight shifts
    out.push(A(T, w, op, [X, Y, Z], { ...e, walking: o.walk != null }));
  }
  return out;
};
export const fxAt = () => [];
