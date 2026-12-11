// ORIGINAL CHARACTER UNIVERSE — shared 2D rig for character cards (experimental lab, not used by any production video).
// Design space = the engine's card space: 600 x 1000, feet at (300, 975). Everything is drawn with Canvas 2D.
// A concept (concepts.js) supplies the visual DNA: head shape, head texture, face style, body shape, limb style, ink, skins.
// The rig supplies everything a concept shares: proportions per age/build, poses per expression, 4 views, costumes, hair, hats.

export const TAU = Math.PI * 2;
export const rng = (seed) => { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return (s % 1000003) / 1000003; }; };
const hx = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const toHex = (a) => '#' + a.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
export const mixc = (a, b, t) => { const A = hx(a), B = hx(b); return toHex(A.map((v, i) => v + (B[i] - v) * t)); };
export const mulc = (a, k) => toHex(hx(a).map((v) => v * k));
export const lerp = (a, b, t) => a + (b - a) * t;

// ---------- path helpers ----------
export const ellP = (cx, cy, rx, ry, rot = 0) => { const p = new Path2D(); p.ellipse(cx, cy, Math.max(rx, 0.1), Math.max(ry, 0.1), rot, 0, TAU); return p; };
export const rrP = (x, y, w, h, r) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
// closed or open Catmull-Rom spline through points
export const spline = (pts, closed = true, tension = 1) => {
  const p = new Path2D(), n = pts.length, at = (i) => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
  p.moveTo(pts[0][0], pts[0][1]);
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2), k = tension / 6;
    p.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k, p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1]);
  }
  if (closed) p.closePath();
  return p;
};
export const poly = (pts) => { const p = new Path2D(); pts.forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y))); p.closePath(); return p; };
export const xform = (path, m) => { const q = new Path2D(); q.addPath(path, m); return q; };
export const scaleAbout = (path, cx, cy, sx, sy = sx) => xform(path, new DOMMatrix().translate(cx, cy).scale(sx, sy).translate(-cx, -cy));

// ---------- drawing primitives ----------
export function inked(g, path, fill, ink, lw) {
  if (fill) { g.fillStyle = fill; g.fill(path); }
  if (lw > 0) { g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw; g.strokeStyle = ink; g.stroke(path); }
}
// cel crescent: shade on the lower-right (key light from upper-left), base colour on the lit part
export function cel(g, path, base, shadeK = 0.86, dx = 9, dy = 7) {
  g.save(); g.clip(path); g.fillStyle = mulc(base, shadeK); g.fill(path); g.translate(-dx, -dy); g.fillStyle = base; g.fill(path); g.restore();
}
export function stroke(g, pts, lw, col, closed = false, smooth = true) {
  g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw; g.strokeStyle = col;
  if (smooth && pts.length > 2) { g.stroke(spline(pts, closed)); return; }
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); if (closed) g.closePath(); g.stroke();
}
// tapered tube through points (ink rim + colour core)
export function tube(g, pts, w, col, ink, lw, shadeK = 0.86) {
  stroke(g, pts, w + lw * 2, ink); stroke(g, pts, w, col);
  g.save(); g.globalAlpha = 0.5; stroke(g, pts.map(([x, y]) => [x + w * 0.18, y + w * 0.12]), w * 0.42, mulc(col, shadeK)); g.restore();
}

// ---------- patterns (clip first) ----------
export const PAT = {
  parang(g, x, y, w, h, c1, c2) { g.fillStyle = c1; g.fillRect(x, y, w, h); g.strokeStyle = c2; g.lineWidth = 4;
    for (let k = -h; k < w + h; k += 22) { g.beginPath(); for (let t = 0; t <= 1.001; t += 0.1) { const yy = y + t * h, xx = x + k - t * h + Math.sin(t * 22) * 5; t ? g.lineTo(xx, yy) : g.moveTo(xx, yy); } g.stroke(); }
    g.fillStyle = c2; for (let k = -h; k < w + h; k += 22) for (let t = 0.05; t < 1; t += 0.16) { g.beginPath(); g.arc(x + k - t * h + 11, y + t * h, 2.2, 0, TAU); g.fill(); } },
  kawung(g, x, y, w, h, c1, c2) { g.fillStyle = c1; g.fillRect(x, y, w, h); g.fillStyle = c2;
    for (let i = x - 20; i < x + w + 20; i += 20) for (let j = y - 20; j < y + h + 20; j += 20) for (const [a, b] of [[0, -5], [0, 5], [-5, 0], [5, 0]]) { g.beginPath(); g.ellipse(i + a, j + b, a ? 4 : 2.4, a ? 2.4 : 4, 0, 0, TAU); g.fill(); } },
  plaid(g, x, y, w, h, c1, c2, c3) { g.fillStyle = c1; g.fillRect(x, y, w, h); g.globalAlpha = 0.55; g.fillStyle = c2;
    for (let i = x; i < x + w; i += 26) g.fillRect(i, y, 9, h); for (let j = y; j < y + h; j += 26) g.fillRect(x, j, w, 9); g.globalAlpha = 1; g.strokeStyle = c3; g.lineWidth = 1.5;
    for (let i = x + 18; i < x + w; i += 26) { g.beginPath(); g.moveTo(i, y); g.lineTo(i, y + h); g.stroke(); } },
  floral(g, x, y, w, h, c1, c2, c3) { g.fillStyle = c1; g.fillRect(x, y, w, h); const r = rng(7);
    for (let i = 0; i < w * h / 500; i++) { const px = x + r() * w, py = y + r() * h; g.fillStyle = r() > 0.5 ? c2 : c3; for (let k = 0; k < 5; k++) { g.beginPath(); g.ellipse(px + Math.cos(k * 1.26) * 4, py + Math.sin(k * 1.26) * 4, 3, 3, 0, 0, TAU); g.fill(); } g.fillStyle = '#f4e3a0'; g.beginPath(); g.arc(px, py, 2, 0, TAU); g.fill(); } },
  stripesV(g, x, y, w, h, c1, c2, s = 26) { g.fillStyle = c1; g.fillRect(x, y, w, h); g.fillStyle = c2; for (let i = x; i < x + w; i += s) g.fillRect(i, y, s / 2.2, h); },
  stripesH(g, x, y, w, h, c1, c2, s = 18) { g.fillStyle = c1; g.fillRect(x, y, w, h); g.fillStyle = c2; for (let j = y; j < y + h; j += s) g.fillRect(x, j, w, s / 2.4); },
  denim(g, x, y, w, h, c1) { g.fillStyle = c1; g.fillRect(x, y, w, h); g.strokeStyle = mulc(c1, 0.85); g.lineWidth = 1; for (let i = x - h; i < x + w; i += 5) { g.beginPath(); g.moveTo(i, y); g.lineTo(i + h, y + h); g.stroke(); } },
};

// ---------- proportions ----------
const BASE = { // total height, head ratio, leg ratio, shoulder (x head width), limb width
  adult: { H: 640, hr: 0.34, lr: 0.31, sh: 0.86, lw: 26 },
  elder: { H: 590, hr: 0.35, lr: 0.29, sh: 0.84, lw: 24 },
  teen: { H: 560, hr: 0.37, lr: 0.31, sh: 0.8, lw: 22 },
  child: { H: 420, hr: 0.44, lr: 0.27, sh: 0.78, lw: 20 },
};
const BUILD = { avg: { h: 1, w: 1, l: 1, belly: 0 }, tall: { h: 1.22, w: 0.74, l: 1.18, belly: 0 }, heavy: { h: 0.98, w: 1.5, l: 0.9, belly: 1 }, petite: { h: 0.92, w: 0.9, l: 0.98, belly: 0 }, stout: { h: 0.9, w: 1.22, l: 0.85, belly: 0.5 } };

export function proportions(spec, C) {
  const B = BASE[spec.age] || BASE.adult, K = BUILD[spec.build] || BUILD.avg;
  const H = B.H * K.h * (spec.sex === 'f' ? 0.96 : 1) * (spec.hmul || 1);
  const headH = B.H * B.hr * (C.headScale || 1) * (spec.age === 'child' ? 1 : (K.h > 1.1 ? 0.95 : 1));
  const headW = headH * (C.headAspect || 0.95) * (spec.build === 'heavy' ? 1.1 : spec.build === 'tall' ? 0.92 : 1);
  const legH = H * B.lr * K.l * (C.legScale || 1);
  const neckH = C.neckH ? C.neckH * headH : headH * 0.02;
  const shoulderY = -(H - headH * 0.9 - neckH);
  const hipY = -legH;
  const sw = headW * B.sh * K.w * (C.shoulderScale || 1) * (spec.sex === 'f' ? 0.9 : 1);
  const hw = sw * (spec.sex === 'f' ? 1.12 : 0.96) * (K.belly ? 1.05 : 1);
  const stoop = spec.age === 'elder' ? 1 : 0;
  return { H, headH, headW, legH, neckH, shoulderY, hipY, sw, hw, belly: K.belly, lw: B.lw * (K.w > 1.2 ? 1.35 : K.w < 0.8 ? 0.82 : 1) * (C.limbScale || 1), stoop,
    hcx: stoop * 14, hcy: -(H - headH / 2) + stoop * 16 };
}

// ---------- expressions ----------
// brow: h = raise (neg = up), tilt (+ = inner end down = angry), asym; eye: open, look, lid; mouth: type, curve, w; pose for arms; tilt of head
export const EXPR = {
  neutral: { brow: { h: 0, tilt: 0.05 }, eye: { open: 1, look: [0.1, 0] }, mouth: { type: 'flat', curve: 0.02 }, pose: 'rest', tilt: 0 },
  happy: { brow: { h: -0.05, tilt: -0.12 }, eye: { open: 0.3, happy: true, look: [0, 0] }, mouth: { type: 'grin', curve: 0.16 }, cheeks: true, pose: 'wave', tilt: -0.06 },
  angry: { brow: { h: 0.04, tilt: 0.5 }, eye: { open: 0.72, look: [0, 0.1] }, mouth: { type: 'grit', curve: -0.07 }, pose: 'hips', tilt: 0.04 },
  sad: { brow: { h: -0.02, tilt: -0.45 }, eye: { open: 0.78, look: [-0.1, 0.45] }, mouth: { type: 'frown', curve: -0.09 }, pose: 'droop', tilt: 0.1, tear: true },
  surprised: { brow: { h: -0.11, tilt: -0.05 }, eye: { open: 1.3, small: true, look: [0, 0] }, mouth: { type: 'o', curve: 0 }, pose: 'hands_up', tilt: -0.03 },
  sly: { brow: { h: 0, tilt: 0.25, asym: 0.12 }, eye: { open: 0.5, look: [0.55, 0], lid: 0.5 }, mouth: { type: 'smirk', curve: 0.1 }, pose: 'chin', tilt: 0.05 },
};
export const EXPR_ID = { neutral: 'Netral', happy: 'Senang', angry: 'Marah', sad: 'Sedih', surprised: 'Kaget', sly: 'Licik' };

// arm angles in radians measured from straight down, positive = outward from the body; elbow relative
const POSES = {
  rest: { R: [0.16, 0.12], L: [0.16, 0.12] },
  wave: { R: [2.5, 0.5], L: [0.2, 0.15] },
  hips: { R: [0.85, -2.1], L: [0.85, -2.1] },
  droop: { R: [0.02, 0.02], L: [0.02, 0.02] },
  hands_up: { R: [1.85, 0.75], L: [1.85, 0.75] },
  chin: { R: [-0.2, -2.55], L: [0.12, 0.1] },
  point: { R: [1.45, 0.05], L: [0.16, 0.12] },
  hold: { R: [0.3, -1.2], L: [0.3, -1.2] },
  kick: { R: [0.9, 0.4], L: [0.7, 0.3] },
};

// ---------- the figure ----------
// spec: { concept, sex, age, build, skin (0..5), hair: {style, color}, outfit: {kind, c1, c2, c3, num, pattern}, hat, acc: [],
//         expr, view: 'front'|'q'|'side'|'back', pose (overrides expr pose), seed }
export function drawFigure(g, C, spec) {
  const e = EXPR[spec.expr || 'neutral'];
  const view = spec.view || 'front';
  const P = proportions(spec, C);
  const skin = (C.skins || DEFAULT_SKINS)[spec.skin ?? 1];
  const ink = C.ink || '#2a1d17', lw = (C.lw || 6) * (spec.age === 'child' ? 0.9 : 1);
  const ctx = { g, C, spec, e, view, P, skin, ink, lw, fx: { front: 0, q: 0.32, side: 0.7, back: 0 }[view], back: view === 'back', side: view === 'side', q: view === 'q' };
  const O = outfitOf(spec, ctx);
  ctx.O = O;
  g.save();
  g.translate(300, 975);
  const pose = POSES[spec.pose || (view === 'side' || view === 'back' ? (e.pose === 'wave' || e.pose === 'hands_up' || e.pose === 'chin' ? 'rest' : e.pose) : e.pose)] || POSES.rest;
  const torsoW = view === 'side' ? 0.6 : view === 'q' ? 0.86 : 1;
  ctx.torsoW = torsoW;
  ctx.shoulder = (s) => [s * P.sw * 0.44 * torsoW + (view === 'side' ? -6 : view === 'q' ? s * 4 - 4 : 0) + P.stoop * 10, P.shoulderY + 14 + P.stoop * 10];
  ctx.hip = (s) => [s * P.hw * 0.24 * (view === 'side' ? 0.35 : view === 'q' ? 0.85 : 1) + (view === 'side' ? 4 : 0), P.hipY + 6];
  ctx.armPts = (s, ang) => {
    const [sx, sy] = ctx.shoulder(s), up = (P.hipY - P.shoulderY) * 0.56 * (C.armScale || 1), lo = up * 0.95;
    const a1 = ang[0], a2 = a1 + ang[1], dir = s;
    const ex = sx + dir * Math.sin(a1) * up, ey = sy + Math.cos(a1) * up;
    const hxp = ex + dir * Math.sin(a2) * lo, hyp = ey + Math.cos(a2) * lo;
    return [[sx, sy], [ex, ey], [hxp, hyp]];
  };
  ctx.legPts = (s) => {
    const [hx_, hy] = ctx.hip(s), spread = view === 'side' ? s * 6 : s * (P.hw * 0.08 + 6) * (view === 'q' ? 0.8 : 1);
    return [[hx_, hy], [hx_ + spread * 0.6, hy * 0.5], [hx_ + spread, -C.footLift || -8]];
  };

  // draw order: far limbs, legs, lower garment, torso, neck, near arms, head
  const sides = view === 'side' ? [-1, 1] : view === 'q' ? [-1, 1] : [-1, 1];
  const farSide = view === 'side' || view === 'q' ? -1 : 0;
  if (O.backDrape) O.backDrape(ctx);
  if (farSide) drawArm(ctx, -1, pose.L, true);
  // back hair that hangs behind the body
  hairBack(ctx);
  for (const s of sides) drawLeg(ctx, s);
  if (O.lower) O.lower(ctx);
  drawNeck(ctx);
  drawTorso(ctx);
  if (!farSide) drawArm(ctx, -1, pose.L, false);
  drawArm(ctx, 1, pose.R, false);
  if (O.overTorso) O.overTorso(ctx);
  drawHead(ctx);
  if (C.after) C.after(ctx);
  g.restore();
}

export const DEFAULT_SKINS = ['#f7dcc4', '#ecc59f', '#dcaa80', '#c18d63', '#9d6b47', '#744a30'];

// ---------- limbs ----------
function drawArm(ctx, s, ang, far) {
  const { g, C, P, O, ink, lw, skin, view } = ctx;
  if (view === 'side' && s === -1 && !far) return;
  let pts = ctx.armPts(s, ang);
  if (far) pts = pts.map(([x, y]) => [x - 10, y + 2]);
  const sleeve = O.sleeve ?? null, w = P.lw * (far ? 0.92 : 1);
  g.save(); if (far) g.globalAlpha = 1;
  const shirtCol = far ? mulc(sleeve || skin, 0.88) : sleeve;
  const skinCol = far ? mulc(skin, 0.9) : skin;
  if (C.limb) C.limb(ctx, pts, w, shirtCol, skinCol, O.sleeveLen ?? 1, 'arm', s);
  else {
    tube(g, pts, w, skinCol, ink, lw);
    if (shirtCol) { const L = O.sleeveLen ?? 1; const cut = L >= 1 ? pts : L > 0.4 ? [pts[0], pts[1], [lerp(pts[1][0], pts[2][0], (L - 0.5) * 1.4), lerp(pts[1][1], pts[2][1], (L - 0.5) * 1.4)]] : [pts[0], [lerp(pts[0][0], pts[1][0], L * 2), lerp(pts[0][1], pts[1][1], L * 2)]];
      tube(g, cut, w + 6, shirtCol, ink, lw); }
  }
  const [hx_, hy] = pts[2], [ex, ey] = pts[1];
  (C.hand || hand)(ctx, hx_, hy, Math.atan2(hy - ey, hx_ - ex), w, skinCol, s, far);
  g.restore();
}
export function hand(ctx, x, y, ang, w, col, s, far) {
  const { g, ink, lw } = ctx; const r = w * 0.62;
  g.save(); g.translate(x, y); g.rotate(ang - Math.PI / 2);
  const p = spline([[-r, -r * 0.4], [-r * 1.05, r * 0.6], [-r * 0.2, r * 1.25], [r * 0.85, r * 0.9], [r, -r * 0.2], [r * 0.4, -r * 0.8]]);
  cel(g, p, col, 0.86, 3, 3); inked(g, p, null, ink, lw * 0.85);
  const t = spline([[s * r * 0.7, -r * 0.2], [s * r * 1.45, r * 0.05], [s * r * 1.15, r * 0.55]], false); stroke(g, [[s * r * 0.75, -r * 0.1], [s * r * 1.35, r * 0.15], [s * r * 0.9, r * 0.55]], lw * 0.8, ink);
  g.restore();
}
function drawLeg(ctx, s) {
  const { g, C, P, O, ink, lw, skin, view } = ctx;
  const pts = ctx.legPts(s);
  const far = (view === 'side' || view === 'q') && s === -1;
  const pcol = O.legs ? (far ? mulc(O.legs, 0.86) : O.legs) : null;
  const w = P.lw * 1.18 * (P.belly ? 1.25 : 1);
  if (C.limb) C.limb(ctx, pts, w, pcol, far ? mulc(skin, 0.9) : skin, O.legLen ?? 1, 'leg', s);
  else {
    tube(g, pts, w, far ? mulc(skin, 0.9) : skin, ink, lw);
    if (pcol) { const L = O.legLen ?? 1; const cut = L >= 1 ? pts : [pts[0], [lerp(pts[0][0], pts[2][0], L), lerp(pts[0][1], pts[2][1], L)]]; tube(g, cut, w + 8, pcol, ink, lw); }
    if (O.socks) { const k = 0.72; tube(g, [[lerp(pts[1][0], pts[2][0], k - 0.5), lerp(pts[1][1], pts[2][1], k - 0.5)], pts[2]], w + 4, far ? mulc(O.socks, 0.88) : O.socks, ink, lw); if (O.sockStripe) { g.save(); g.strokeStyle = O.sockStripe; g.lineWidth = 4; g.beginPath(); const yy = lerp(pts[1][1], pts[2][1], 0.35); g.moveTo(pts[2][0] - w * 0.6, yy); g.lineTo(pts[2][0] + w * 0.6, yy); g.stroke(); g.restore(); } }
  }
  (C.foot || foot)(ctx, pts[2][0], pts[2][1], s, w, far);
}
export function foot(ctx, x, y, s, w, far) {
  const { g, O, ink, lw, view, skin } = ctx; const col = O.shoe || '#3a2a22';
  const dir = view === 'side' || view === 'q' ? 1 : s * 0.55, len = w * (O.shoeLen || 1.5);
  const p = spline([[x - len * 0.35 * (dir >= 0 ? 1 : -1) - dir * 4, y - w * 0.55], [x + dir * len * 0.55, y - w * 0.45], [x + dir * len * 0.95, y - w * 0.05], [x + dir * len * 0.7, y + w * 0.35], [x - dir * len * 0.35, y + w * 0.35], [x - dir * len * 0.5, y - w * 0.05]]);
  const c = far ? mulc(col, 0.85) : col;
  if (O.sandal) { const sp = spline([[x - dir * len * 0.45, y + w * 0.1], [x + dir * len * 0.9, y + w * 0.05], [x + dir * len * 0.85, y + w * 0.38], [x - dir * len * 0.45, y + w * 0.38]]); inked(g, sp, c, ink, lw * 0.8); const fp = ellP(x + dir * len * 0.2, y - w * 0.05, len * 0.55, w * 0.35); cel(g, fp, far ? mulc(skin, 0.9) : skin, 0.85, 2, 2); inked(g, fp, null, ink, lw * 0.8); return; }
  cel(g, p, c, 0.8, 3, 3); inked(g, p, null, ink, lw);
  if (O.shoeSole) { g.save(); g.clip(p); g.fillStyle = O.shoeSole; g.fillRect(x - len * 2, y + w * 0.14, len * 4, w); g.restore(); inked(g, p, null, ink, lw); }
  g.save(); g.globalAlpha = 0.35; g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(x + dir * len * 0.4, y - w * 0.28, len * 0.18, w * 0.09, -0.2 * dir, 0, TAU); g.fill(); g.restore();
}
function drawNeck(ctx) {
  const { g, C, P, skin, ink, lw } = ctx;
  if (C.neck) return C.neck(ctx);
  const y0 = P.hcy + P.headH * 0.4, y1 = P.shoulderY + 22, w = P.headW * 0.26;
  const p = rrP(P.hcx * 0.6 - w / 2, y0, w, y1 - y0, 8); cel(g, p, skin, 0.8, -6, 0); inked(g, p, null, ink, lw);
}
// ---------- torso ----------
export function torsoPath(ctx) {
  const { C, P, view } = ctx;
  if (C.torso) return C.torso(ctx);
  const tw = ctx.torsoW, sw = P.sw * tw, hw = P.hw * tw, y0 = P.shoulderY, y1 = P.hipY + 12, h = y1 - y0, b = P.belly, st = P.stoop * 10;
  const off = view === 'side' ? 6 : 0;
  return spline([[st - sw * 0.34, y0 + 2], [st + sw * 0.34, y0 + 2], [st * 0.5 + sw * 0.5 + off, y0 + h * 0.2], [hw * 0.52 + b * hw * 0.16 + off * 2 + (view === 'side' ? b * 26 : 0), y0 + h * 0.62], [hw * 0.5, y1], [0, y1 + 6], [-hw * 0.5, y1], [-hw * 0.52 - b * hw * 0.12 + off, y0 + h * 0.62], [st * 0.5 - sw * 0.5 + off * 0.5, y0 + h * 0.2]]);
}
function drawTorso(ctx) {
  const { g, O, ink, lw, C } = ctx;
  const p = torsoPath(ctx); ctx.torsoP = p;
  const bb = { x: -ctx.P.sw, y: ctx.P.shoulderY - 10, w: ctx.P.sw * 2, h: ctx.P.hipY - ctx.P.shoulderY + 40 };
  ctx.tbb = bb;
  cel(g, p, O.top || ctx.skin, 0.84, 10, 6);
  if (O.pattern) { g.save(); g.clip(p); O.pattern(g, bb.x, bb.y, bb.w, bb.h); g.globalCompositeOperation = 'multiply'; g.translate(10, 6); g.globalAlpha = 0.16; g.fillStyle = '#000'; g.fillRect(bb.x, bb.y, bb.w, bb.h); g.restore(); g.save(); g.clip(p); g.translate(-10, -6); g.restore(); }
  if (O.detail) { g.save(); g.clip(p); O.detail(ctx, bb); g.restore(); }
  if (C.torsoTex) { g.save(); g.clip(p); C.torsoTex(ctx, bb); g.restore(); }
  inked(g, p, null, ink, lw);
  if (O.outside) O.outside(ctx, bb);
}

// ---------- head ----------
export function headBox(ctx) { const { P } = ctx; return { cx: P.hcx, cy: P.hcy, w: P.headW, h: P.headH, x0: P.hcx - P.headW / 2, y0: P.hcy - P.headH / 2 }; }
function drawHead(ctx) {
  const { g, C, e, ink, lw, skin, spec } = ctx;
  const hb = headBox(ctx); ctx.hb = hb;
  g.save();
  g.translate(hb.cx, hb.cy + hb.h * 0.3); g.rotate(e.tilt * (ctx.view === 'back' ? -0.5 : 1)); g.translate(-hb.cx, -(hb.cy + hb.h * 0.3));
  const hp = C.head(ctx, hb); ctx.headP = hp;
  const hijab = spec.hair && spec.hair.style === 'hijab';
  if (hijab) hijabBack(ctx, hb);
  cel(g, hp, skin, C.headShade ?? 0.87, hb.w * 0.07, hb.h * 0.05);
  if (C.headTex) { g.save(); g.clip(hp); C.headTex(ctx, hb, hp); g.restore(); }
  inked(g, hp, null, ink, lw);
  if (!ctx.back) { if (C.ear) C.ear(ctx, hb); }
  if (!ctx.back && !hijab) (C.face)(ctx, hb);
  if (hijab) hijabFront(ctx, hb, hp); else hairFront(ctx, hb, hp);
  if (spec.hat) HATS[spec.hat] && HATS[spec.hat](ctx, hb);
  for (const a of spec.acc || []) ACC[a] && ACC[a](ctx, hb);
  g.restore();
}

// ---------- hair ----------
export const HAIRC = { black: '#211a1d', dark: '#3a271d', brown: '#6b4428', auburn: '#8a3b22', grey: '#a29f9b', white: '#e8e4dc', salt: '#6f6c6a' };
const hairCol = (ctx) => HAIRC[ctx.spec.hair?.color] || ctx.spec.hair?.color || HAIRC.black;
// hairline: v (fraction of head height from the top) at u = 0..1 across the head (front view)
const HAIRLINE = {
  short: (u) => 0.3 + 0.12 * Math.pow(Math.abs(u - 0.5) * 2, 3) + 0.03 * Math.sin(u * 30),
  part: (u) => 0.22 + 0.24 * u + 0.05 * Math.sin(u * 9),
  fringe: (u) => 0.36 + 0.06 * Math.pow(Math.abs(u - 0.5) * 2, 2),
  center: (u) => 0.2 + 0.3 * Math.pow(Math.abs(u - 0.5) * 2, 0.8),
  slick: (u) => 0.24 + 0.1 * Math.pow(Math.abs(u - 0.5) * 2, 2),
  spiky: (u) => 0.3 + 0.05 * Math.abs(Math.sin(u * 18)),
  curly: (u) => 0.28 + 0.05 * Math.abs(Math.sin(u * 14)) + 0.1 * Math.pow(Math.abs(u - 0.5) * 2, 3),
  thin: (u) => 0.26 + 0.25 * Math.pow(Math.abs(u - 0.5) * 2, 0.5) * (Math.abs(u - 0.5) > 0.18 ? 1 : 0) - (Math.abs(u - 0.5) < 0.18 ? 0.1 : 0),
};
const STYLE = {
  short: { line: 'short', vol: 1.06 }, part: { line: 'part', vol: 1.07 }, slick: { line: 'slick', vol: 1.04 }, spiky: { line: 'spiky', vol: 1.08, spikes: true },
  curly: { line: 'curly', vol: 1.12, bumps: true }, bob: { line: 'fringe', vol: 1.08, back: 'bob' }, long: { line: 'center', vol: 1.07, back: 'long' },
  bun: { line: 'slick', vol: 1.05, bun: true }, ponytail: { line: 'part', vol: 1.06, back: 'pony' }, pigtails: { line: 'center', vol: 1.06, back: 'pigtails' },
  bald: { none: true, tufts: true }, thin: { line: 'thin', vol: 1.03, tufts: true }, buzz: { line: 'short', vol: 1.015 },
  bunlow: { line: 'center', vol: 1.05, back: 'bunlow' },
};
function hairBack(ctx) {
  const st = STYLE[ctx.spec.hair?.style]; if (!st || !st.back) return;
  const { g, ink, lw, P } = ctx; const hb = headBox(ctx); const col = hairCol(ctx);
  const cx = hb.cx, cy = hb.cy;
  let p = null;
  if (st.back === 'long') p = spline([[cx - hb.w * 0.55, cy - hb.h * 0.1], [cx - hb.w * 0.58, cy + hb.h * 0.6], [cx - hb.w * 0.5, cy + hb.h * 1.1], [cx, cy + hb.h * 1.18], [cx + hb.w * 0.5, cy + hb.h * 1.1], [cx + hb.w * 0.58, cy + hb.h * 0.6], [cx + hb.w * 0.55, cy - hb.h * 0.1], [cx, cy - hb.h * 0.55]]);
  if (st.back === 'bob') p = spline([[cx - hb.w * 0.58, cy - hb.h * 0.1], [cx - hb.w * 0.62, cy + hb.h * 0.42], [cx - hb.w * 0.4, cy + hb.h * 0.62], [cx + hb.w * 0.4, cy + hb.h * 0.62], [cx + hb.w * 0.62, cy + hb.h * 0.42], [cx + hb.w * 0.58, cy - hb.h * 0.1], [cx, cy - hb.h * 0.56]]);
  if (st.back === 'pony') { const sx = ctx.view === 'side' || ctx.view === 'q' ? -1 : 1; p = spline([[cx + sx * hb.w * 0.3, cy - hb.h * 0.3], [cx + sx * hb.w * 0.7, cy - hb.h * 0.1], [cx + sx * hb.w * 0.72, cy + hb.h * 0.5], [cx + sx * hb.w * 0.55, cy + hb.h * 0.85], [cx + sx * hb.w * 0.5, cy + hb.h * 0.4], [cx + sx * hb.w * 0.35, cy - hb.h * 0.05]]); }
  if (st.back === 'pigtails') { for (const s of [-1, 1]) { const q = spline([[cx + s * hb.w * 0.42, cy - hb.h * 0.15], [cx + s * hb.w * 0.78, cy + hb.h * 0.05], [cx + s * hb.w * 0.8, cy + hb.h * 0.42], [cx + s * hb.w * 0.6, cy + hb.h * 0.55], [cx + s * hb.w * 0.55, cy + hb.h * 0.15]]); cel(g, q, col, 0.8, 4, 4); inked(g, q, null, ink, lw); inked(g, ellP(cx + s * hb.w * 0.5, cy - hb.h * 0.06, 9, 9), '#d8434f', ink, lw * 0.7); } return; }
  if (st.back === 'bunlow') p = ellP(cx - (ctx.view === 'side' ? hb.w * 0.45 : 0), cy + hb.h * (ctx.view === 'back' ? 0.3 : 0.05), hb.w * 0.24, hb.h * 0.18);
  if (!p) return;
  if (ctx.back && st.back === 'bunlow') return; // drawn in front in back view
  cel(g, p, col, 0.78, 6, 6); inked(g, p, null, ink, lw);
}
function hairFront(ctx, hb, hp) {
  const { g, ink, lw, spec, view } = ctx; const st = STYLE[spec.hair?.style]; if (!st) return;
  const col = hairCol(ctx);
  if (st.none || st.tufts) { // side tufts (elder)
    for (const s of view === 'side' ? [-1] : view === 'q' ? [-1, 1] : [-1, 1]) { const tx = hb.cx + s * hb.w * 0.47 * (view === 'q' && s > 0 ? 0.8 : 1), ty = hb.cy - hb.h * 0.02;
      const p = spline([[tx - s * 3, ty - hb.h * 0.13], [tx + s * hb.w * 0.05, ty - hb.h * 0.08], [tx + s * hb.w * 0.045, ty + hb.h * 0.04], [tx - s * 4, ty + hb.h * 0.07]]); inked(g, p, col, ink, lw * 0.7); }
    if (st.none) { g.save(); g.clip(hp); g.globalAlpha = 0.5; g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(hb.cx - hb.w * 0.14, hb.y0 + hb.h * 0.13, hb.w * 0.13, hb.h * 0.05, -0.3, 0, TAU); g.fill(); g.restore(); return; }
  }
  const fn = HAIRLINE[st.line];
  const outer = scaleAbout(hp, hb.cx, hb.cy + hb.h * 0.08, st.vol, st.vol * 1.0);
  // region above the hairline (in back view the hair covers almost everything)
  const N = 24, pts = [];
  const shift = view === 'q' ? -0.12 : view === 'side' ? -0.32 : 0;
  for (let i = 0; i <= N; i++) { const u = i / N; let v = ctx.back ? 0.86 : fn(Math.min(1, Math.max(0, u - shift)));
    if (view === 'side' && u < 0.45 && !ctx.back) v = Math.max(v, 0.62 - u * 0.5);
    if (view === 'q' && u < 0.15 && !ctx.back) v = Math.max(v, 0.55);
    pts.push([hb.x0 - hb.w * 0.2 + u * hb.w * 1.4, hb.y0 + v * hb.h]); }
  const region = poly([[hb.x0 - hb.w * 0.4, hb.y0 - hb.h], ...pts.map(([x, y], i) => [x, y]), [hb.x0 + hb.w * 1.4, hb.y0 - hb.h]]);
  g.save(); g.clip(region);
  cel(g, outer, col, 0.78, hb.w * 0.06, hb.h * 0.04);
  // strands
  g.save(); g.clip(outer); g.globalAlpha = 0.45; g.strokeStyle = mulc(col, 0.6); g.lineWidth = 2.2;
  for (let k = 0; k < 9; k++) { const x = hb.x0 + hb.w * (0.12 + k * 0.1); g.beginPath(); g.moveTo(x, hb.y0 + hb.h * 0.04); g.quadraticCurveTo(x + hb.w * 0.08, hb.y0 + hb.h * 0.16, x + hb.w * 0.04, hb.y0 + hb.h * 0.3); g.stroke(); }
  g.globalAlpha = 0.35; g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(hb.cx - hb.w * 0.16, hb.y0 + hb.h * 0.1, hb.w * 0.14, hb.h * 0.035, -0.25, 0, TAU); g.fill();
  g.restore();
  inked(g, outer, null, ink, lw);
  g.restore();
  // hairline edge (inside the hair outer shape only)
  g.save(); g.clip(outer); g.clip(scaleAbout(region, 0, 0, 1)); stroke(g, pts, lw, ink, false); g.restore();
  g.save(); g.clip(outer); stroke(g, pts, lw, ink, false); g.restore();
  if (st.bumps) { g.save(); for (let k = 0; k < 8; k++) { const a = Math.PI * (1.05 + k * 0.13); const x = hb.cx + Math.cos(a) * hb.w * 0.52 * st.vol, y = hb.cy + hb.h * 0.08 + Math.sin(a) * hb.h * 0.55 * st.vol; inked(g, ellP(x, y, hb.w * 0.11, hb.w * 0.1), col, ink, lw * 0.8); } g.restore(); }
  if (st.spikes) { for (let k = 0; k < 5; k++) { const x = hb.cx - hb.w * 0.3 + k * hb.w * 0.15, y = hb.y0 + hb.h * 0.02 + Math.abs(k - 2) * 4; const p = poly([[x - 12, y + 14], [x + 4, y - 22], [x + 14, y + 12]]); inked(g, p, col, ink, lw * 0.8); } }
  if (st.bun) { const bx = view === 'side' ? hb.cx - hb.w * 0.38 : view === 'q' ? hb.cx - hb.w * 0.15 : hb.cx, by = view === 'side' ? hb.y0 + hb.h * 0.15 : hb.y0 - hb.h * 0.05; const p = ellP(bx, by, hb.w * 0.22, hb.h * 0.15); cel(g, p, col, 0.78, 4, 3); inked(g, p, null, ink, lw); stroke(g, [[bx - hb.w * 0.12, by - 2], [bx, by + 6], [bx + hb.w * 0.12, by - 2]], lw * 0.7, ink, false); }
  if (st.back === 'bunlow' && ctx.back) { const p = ellP(hb.cx, hb.cy + hb.h * 0.3, hb.w * 0.24, hb.h * 0.18); cel(g, p, col, 0.78, 5, 5); inked(g, p, null, ink, lw); }
}
// hijab: drape behind + front frame around the face (modern muslim women: a common, everyday look in Indonesian stories)
function hijabBack(ctx, hb) {
  const { g, ink, lw, P } = ctx; const col = ctx.spec.hair.color && !HAIRC[ctx.spec.hair.color] ? ctx.spec.hair.color : '#5b7fa6';
  const p = spline([[hb.cx, hb.y0 - hb.h * 0.1], [hb.cx + hb.w * 0.62, hb.cy - hb.h * 0.15], [hb.cx + hb.w * 0.66, hb.cy + hb.h * 0.5], [hb.cx + P.sw * 0.55, P.shoulderY + 40], [hb.cx, P.shoulderY + 70], [hb.cx - P.sw * 0.55, P.shoulderY + 40], [hb.cx - hb.w * 0.66, hb.cy + hb.h * 0.5], [hb.cx - hb.w * 0.62, hb.cy - hb.h * 0.15]]);
  cel(g, p, col, 0.8, 10, 6); inked(g, p, null, ink, lw); ctx.hijabCol = col;
}
function hijabFront(ctx, hb, hp) {
  const { g, ink, lw, C } = ctx; const col = ctx.hijabCol;
  if (ctx.back) { const p = scaleAbout(hp, hb.cx, hb.cy, 1.14); cel(g, p, col, 0.8, 8, 6); inked(g, p, null, ink, lw); return; }
  const shift = ctx.view === 'q' ? hb.w * 0.12 : ctx.view === 'side' ? hb.w * 0.26 : 0;
  const face = ellP(hb.cx + shift, hb.cy + hb.h * 0.1, hb.w * (ctx.view === 'side' ? 0.3 : 0.38), hb.h * 0.4);
  // hijab cap covers the head except the face opening
  const cap = scaleAbout(hp, hb.cx, hb.cy, 1.12);
  g.save(); const outside = new Path2D(); outside.rect(-600, -1200, 1200, 1400); outside.addPath(face); g.clip(outside, 'evenodd');
  cel(g, cap, col, 0.8, 8, 6); inked(g, cap, null, ink, lw);
  g.restore();
  g.save(); g.clip(face); C.face(ctx, hb); g.restore();
  inked(g, face, null, ink, lw * 0.9);
  g.save(); g.globalAlpha = 0.35; stroke(g, [[hb.cx + shift - hb.w * 0.3, hb.cy + hb.h * 0.62], [hb.cx + shift, hb.cy + hb.h * 0.72], [hb.cx + shift + hb.w * 0.34, hb.cy + hb.h * 0.6]], 3, mulc(col, 0.6), false); g.restore();
}

// ---------- hats ----------
export const HATS = {
  peci(ctx, hb) { const { g, ink, lw } = ctx; const w = hb.w * 0.8, h = hb.h * 0.24, x = hb.cx - w / 2 + (ctx.view === 'side' ? -hb.w * 0.06 : 0), y = hb.y0 - h * 0.2;
    const p = spline([[x, y + h], [x + w * 0.04, y + h * 0.1], [x + w * 0.5, y - h * 0.04], [x + w * 0.96, y + h * 0.1], [x + w, y + h], [x + w * 0.5, y + h * 1.08]]); cel(g, p, '#1c1a20', 0.7, 5, 3); inked(g, p, null, ink, lw);
    g.save(); g.globalAlpha = 0.25; g.fillStyle = '#fff'; g.fillRect(x + w * 0.12, y + h * 0.15, w * 0.3, h * 0.12); g.restore(); },
  blangkon(ctx, hb) { const { g, ink, lw } = ctx; const w = hb.w * 0.98, h = hb.h * 0.36, x = hb.cx - w / 2, y = hb.y0 - h * 0.18;
    const p = spline([[x, y + h], [x + w * 0.05, y + h * 0.2], [x + w * 0.5, y - h * 0.1], [x + w * 0.95, y + h * 0.2], [x + w, y + h], [x + w * 0.5, y + h * 0.85]]);
    g.save(); g.clip(p); PAT.parang(g, x - 10, y - 20, w + 20, h + 40, '#5a3a22', '#e7cf9a'); g.restore(); inked(g, p, null, ink, lw);
    if (ctx.view !== 'front') { const kx = ctx.view === 'back' ? hb.cx : hb.cx - w * 0.52; inked(g, ellP(kx, y + h * 0.95, w * 0.14, h * 0.3), '#4a2e1a', ink, lw); }
    stroke(g, [[x + w * 0.1, y + h * 0.55], [x + w * 0.5, y + h * 0.4], [x + w * 0.9, y + h * 0.55]], lw * 0.6, ink, false); },
  tophat(ctx, hb) { const { g, ink, lw } = ctx; const w = hb.w * 0.62, h = hb.h * 0.6, x = hb.cx - w / 2, y = hb.y0 - h * 0.62;
    inked(g, ellP(hb.cx, y + h, w * 0.85, h * 0.09), '#1d1b22', ink, lw); const p = rrP(x, y, w, h, 6); cel(g, p, '#24222a', 0.75, 6, 0); inked(g, p, null, ink, lw); g.fillStyle = '#8a2a2e'; g.fillRect(x, y + h * 0.7, w, h * 0.14); inked(g, p, null, ink, lw); },
  bowler(ctx, hb) { const { g, ink, lw } = ctx; const w = hb.w * 0.72, y = hb.y0 + hb.h * 0.05;
    inked(g, ellP(hb.cx, y + 6, w * 0.78, hb.h * 0.06), '#2c2622', ink, lw); const p = new Path2D(); p.ellipse(hb.cx, y + 4, w * 0.5, hb.h * 0.3, 0, Math.PI, TAU); p.closePath(); cel(g, p, '#332c27', 0.75, 6, 2); inked(g, p, null, ink, lw); },
  cap(ctx, hb) { const { g, ink, lw, spec } = ctx; const col = spec.capCol || '#c23a3a'; const w = hb.w * 0.94, y = hb.y0 + hb.h * 0.12, d = ctx.view === 'back' ? 0 : ctx.view === 'front' ? 0 : 1;
    const p = new Path2D(); p.ellipse(hb.cx, y + hb.h * 0.1, w * 0.52, hb.h * 0.38, 0, Math.PI, TAU); p.closePath(); cel(g, p, col, 0.78, 6, 3); inked(g, p, null, ink, lw);
    if (!ctx.back) { const bp = d ? spline([[hb.cx + w * 0.2, y + hb.h * 0.08], [hb.cx + w * 0.78, y + hb.h * 0.1], [hb.cx + w * 0.72, y + hb.h * 0.18], [hb.cx + w * 0.2, y + hb.h * 0.16]]) : ellP(hb.cx, y + hb.h * 0.12, w * 0.5, hb.h * 0.06); inked(g, bp, mulc(col, 0.8), ink, lw); } },
  hardhat(ctx, hb) { HATS.cap({ ...ctx, spec: { ...ctx.spec, capCol: '#f2c230' } }, hb); },
  songkok(ctx, hb) { HATS.peci(ctx, hb); },
};
// ---------- accessories ----------
export const ACC = {
  glasses(ctx, hb) { if (ctx.back) return; const { g, ink, lw } = ctx; const f = ctx.fx, ex = hb.w * 0.2 * (1 - f * 0.5), cx = hb.cx + f * hb.w * 0.32, y = hb.cy + hb.h * (ctx.C.eyeY ?? 0.02);
    for (const s of ctx.view === 'side' ? [1] : [-1, 1]) inked(g, ellP(cx + s * ex, y, hb.w * 0.13 * (ctx.view === 'q' && s < 0 ? 0.8 : 1), hb.w * 0.11), 'rgba(255,255,255,0.18)', ink, lw * 0.7);
    if (ctx.view !== 'side') stroke(g, [[cx - ex + hb.w * 0.13, y], [cx + ex - hb.w * 0.13, y]], lw * 0.7, ink, false, false); },
  mustache(ctx, hb) { if (ctx.back) return; const { g, ink, lw } = ctx; const cx = hb.cx + ctx.fx * hb.w * 0.36, y = hb.cy + hb.h * ((ctx.C.mouthY ?? 0.26) - 0.07), w = hb.w * 0.2 * (1 - ctx.fx * 0.4);
    const p = spline([[cx, y - 3], [cx + w, y - 4], [cx + w * 1.2, y + 6], [cx + w * 0.4, y + 8], [cx, y + 4], [cx - w * 0.4, y + 8], [cx - w * 1.2, y + 6], [cx - w, y - 4]]); inked(g, p, HAIRC[ctx.spec.hair?.color] || '#3a271d', ink, lw * 0.7); },
  beard(ctx, hb) { if (ctx.back) return; const { g, ink, lw, headP } = ctx; const col = HAIRC[ctx.spec.hair?.color] || '#3a271d'; g.save(); g.clip(headP); const p = new Path2D(); p.rect(hb.x0 - 20, hb.cy + hb.h * 0.2, hb.w + 40, hb.h); g.clip(p); inked(g, scaleAbout(headP, hb.cx, hb.cy, 1.04), col, ink, 0); g.restore();
    g.save(); g.clip(headP); stroke(g, [[hb.x0, hb.cy + hb.h * 0.2], [hb.cx, hb.cy + hb.h * 0.16], [hb.x0 + hb.w, hb.cy + hb.h * 0.2]], lw * 0.7, ink); g.restore(); },
  whistle(ctx, hb) { const { g, ink, lw, P } = ctx; stroke(g, [[-P.sw * 0.18, P.shoulderY + 6], [0, P.shoulderY + 60], [P.sw * 0.18, P.shoulderY + 6]], 2.5, '#2a2a2a', false); inked(g, rrP(-10, P.shoulderY + 56, 20, 12, 4), '#d8d8d8', ink, lw * 0.6); },
  bag(ctx) { const { g, ink, lw, P } = ctx; if (ctx.back) return; stroke(g, [[P.sw * 0.3, P.shoulderY + 4], [-P.sw * 0.3, P.hipY]], 5, '#5a3a22', false, false); inked(g, rrP(-P.sw * 0.48, P.hipY - 30, P.sw * 0.42, P.sw * 0.32, 6), '#8a5a32', ink, lw * 0.8); },
  badge(ctx) { const { g, ink, lw, P } = ctx; if (ctx.back) return; inked(g, poly([[P.sw * 0.12, P.shoulderY + 44], [P.sw * 0.26, P.shoulderY + 44], [P.sw * 0.26, P.shoulderY + 62], [P.sw * 0.19, P.shoulderY + 70], [P.sw * 0.12, P.shoulderY + 62]]), '#e2b84a', ink, lw * 0.6); },
  cane(ctx) { const { g, ink, lw, P } = ctx; const x = P.sw * 0.62 + 18; stroke(g, [[x, P.hipY + 40], [x + 4, -4]], 8, ink, false, false); stroke(g, [[x, P.hipY + 40], [x + 4, -4]], 4, '#8a5a32', false, false); stroke(g, [[x - 18, P.hipY + 36], [x - 10, P.hipY + 22], [x, P.hipY + 40]], 6, '#8a5a32'); },
  ball(ctx) { const { g, ink, lw } = ctx; const x = 70, y = -30; const p = ellP(x, y, 28, 28); inked(g, p, '#ffffff', ink, lw); g.save(); g.clip(p); g.fillStyle = '#26232a'; inked(g, poly([[x - 8, y - 10], [x + 8, y - 10], [x + 12, y + 4], [x, y + 13], [x - 12, y + 4]]), '#26232a', ink, 0); for (let k = 0; k < 5; k++) { const a = k * 1.256 - 1.57; g.beginPath(); g.arc(x + Math.cos(a) * 30, y + Math.sin(a) * 30, 9, 0, TAU); g.fill(); } g.restore(); inked(g, p, null, ink, lw); },
  briefcase(ctx) { const { g, ink, lw, P } = ctx; if (ctx.view === 'back') return; const x = -P.sw * 0.62 - 40, y = P.hipY + 20; inked(g, rrP(x - 30, y, 60, 44, 6), '#5a3a26', ink, lw); stroke(g, [[x - 10, y], [x - 10, y - 10], [x + 10, y - 10], [x + 10, y]], 4, ink, false, false); },
  book(ctx) { const { g, ink, lw, P } = ctx; if (ctx.view === 'back') return; inked(g, rrP(P.sw * 0.2, P.shoulderY + 70, 40, 52, 4), '#2f6d8a', ink, lw * 0.8); },
};

// ---------- outfits ----------
// every outfit returns colours for limbs plus optional detail/lower/outside painters; colours vary via spec.outfit.c1..c3
export function outfitOf(spec, ctx) {
  const o = spec.outfit || { kind: 'casual' }, k = OUTFITS[o.kind] || OUTFITS.casual;
  return k(o, spec, ctx);
}
const lapels = (ctx, bb, col, shirt = '#f6f2ea', tie = null) => {
  const { g, P, ink, lw } = ctx; if (ctx.back) return; const cx = ctx.view === 'side' ? ctx.P.sw * 0.12 : ctx.view === 'q' ? 10 : 0, y0 = P.shoulderY, d = (P.hipY - y0);
  g.fillStyle = shirt; g.beginPath(); g.moveTo(cx - P.sw * 0.16, y0); g.lineTo(cx + P.sw * 0.16, y0); g.lineTo(cx, y0 + d * 0.52); g.closePath(); g.fill();
  if (tie) { inked(g, poly([[cx - 7, y0 + 6], [cx + 7, y0 + 6], [cx + 10, y0 + d * 0.42], [cx, y0 + d * 0.52], [cx - 10, y0 + d * 0.42]]), tie, ink, lw * 0.6); inked(g, poly([[cx - 8, y0], [cx + 8, y0], [cx + 6, y0 + 10], [cx - 6, y0 + 10]]), mulc(tie, 0.85), ink, lw * 0.6); }
  for (const s of [-1, 1]) inked(g, poly([[cx + s * P.sw * 0.17, y0 - 2], [cx + s * 4, y0 + d * 0.55], [cx + s * P.sw * 0.12, y0 + d * 0.3], [cx + s * P.sw * 0.28, y0 + d * 0.16]]), mulc(col, 0.9), ink, lw * 0.6);
  for (const k of [0.62, 0.78]) inked(g, ellP(cx + 3, y0 + d * k, 4, 4), '#1d1b20', ink, 0);
};
const belt = (ctx, col = '#2a221e', buckle = '#d6b05a') => { const { g, P, ink, lw } = ctx; const y = P.hipY + 2; g.fillStyle = col; g.fillRect(-P.hw * 0.7, y - 8, P.hw * 1.4, 14); if (!ctx.back) inked(g, rrP(-8, y - 8, 16, 14, 2), buckle, ink, lw * 0.5); };
const kain = (ctx, c1, c2, patt = 'parang', len = 1, wrap = true) => { // wrap skirt from hip to ankle with batik
  const { g, P, ink, lw, view } = ctx; const w = P.hw * (view === 'side' ? 0.55 : view === 'q' ? 0.85 : 1), y0 = P.hipY - 4, y1 = -16 + (1 - len) * (P.legH * 0.8);
  const off = view === 'side' ? 6 : 0;
  const p = spline([[-w * 0.52 + off, y0], [w * 0.52 + off, y0], [w * 0.5 + off + (view === 'side' ? 10 : 0), (y0 + y1) / 2], [w * 0.46 + off, y1], [off, y1 + 4], [-w * 0.46 + off, y1], [-w * 0.5 + off, (y0 + y1) / 2]]);
  g.save(); g.clip(p); PAT[patt](g, -w, y0 - 10, w * 2, y1 - y0 + 30, c1, c2, '#2a1d17'); g.globalAlpha = 0.18; g.fillStyle = '#000'; g.fillRect(w * 0.15 + off, y0, w, y1 - y0 + 10); g.restore();
  inked(g, p, null, ink, lw);
  if (wrap && !ctx.back) stroke(g, [[w * 0.2 + off, y0 + 4], [w * 0.05 + off, (y0 + y1) / 2], [w * 0.12 + off, y1]], lw * 0.7, ink);
};
const shortsOrSkirt = (ctx, col, kind = 'shorts') => { const { g, P, ink, lw, view } = ctx; const w = P.hw * (view === 'side' ? 0.6 : view === 'q' ? 0.88 : 1), y0 = P.hipY - 4, y1 = P.hipY + P.legH * (kind === 'skirt' ? 0.48 : 0.36);
  const p = kind === 'skirt' ? spline([[-w * 0.5, y0], [w * 0.5, y0], [w * 0.66, y1], [0, y1 + 4], [-w * 0.66, y1]]) : poly([[-w * 0.52, y0], [w * 0.52, y0], [w * 0.6, y1], [w * 0.06, y1], [0, y0 + 30], [-w * 0.06, y1], [-w * 0.6, y1]]);
  cel(g, p, col, 0.82, 6, 4); inked(g, p, null, ink, lw); };
export const OUTFITS = {
  casual: (o, s) => ({ top: o.c1 || '#d8574a', sleeve: o.c1 || '#d8574a', sleeveLen: 0.35, legs: o.c2 || '#3d5c8c', shoe: '#f2f0ec', shoeSole: '#c9443c',
    pattern: o.pattern === 'stripe' ? (g, x, y, w, h) => PAT.stripesH(g, x, y, w, h, o.c1 || '#d8574a', o.c3 || '#f3ead8') : null,
    detail: (ctx, bb) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; g.strokeStyle = ink; g.lineWidth = lw * 0.6; g.beginPath(); g.ellipse(ctx.view === 'q' ? 8 : 0, P.shoulderY + 2, P.sw * 0.16, 14, 0, 0, Math.PI); g.stroke(); if (o.print) { g.fillStyle = o.c3 || '#f3ead8'; g.font = 'bold 22px sans-serif'; g.textAlign = 'center'; g.fillText(o.print, ctx.view === 'q' ? 10 : 0, P.shoulderY + (P.hipY - P.shoulderY) * 0.5); } },
    lower: s.sex === 'f' && o.skirt ? (ctx) => shortsOrSkirt(ctx, o.c2 || '#3d5c8c', 'skirt') : null }),
  hoodie: (o) => ({ top: o.c1 || '#4f8a6a', sleeve: o.c1 || '#4f8a6a', sleeveLen: 1, legs: o.c2 || '#2f3a4e', shoe: '#f2f0ec', shoeSole: '#3a3a3a',
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) { stroke(g, [[-P.sw * 0.3, P.shoulderY + 4], [0, P.shoulderY + 40], [P.sw * 0.3, P.shoulderY + 4]], lw * 0.7, ink); return; } const y = P.shoulderY + (P.hipY - P.shoulderY) * 0.66; inked(g, rrP(-P.sw * 0.24, y, P.sw * 0.48, 30, 8), mulc(o.c1 || '#4f8a6a', 0.9), ink, lw * 0.6); for (const s_ of [-1, 1]) stroke(g, [[s_ * 8, P.shoulderY + 10], [s_ * 10, P.shoulderY + 44]], 3, '#f3ead8', false, false); } }),
  suit: (o, s) => ({ top: o.c1 || '#2d3b55', sleeve: o.c1 || '#2d3b55', legs: s.sex === 'f' && o.skirt !== false ? null : (o.c1 || '#2d3b55'), shoe: '#1e1a1a',
    detail: (ctx, bb) => lapels(ctx, bb, o.c1 || '#2d3b55', '#f6f2ea', s.sex === 'f' ? null : (o.c2 || '#b8323a')),
    lower: s.sex === 'f' && o.skirt !== false ? (ctx) => shortsOrSkirt(ctx, o.c1 || '#2d3b55', 'skirt') : null }),
  batik: (o) => ({ top: o.c1 || '#7a4a2a', sleeve: o.c1 || '#7a4a2a', sleeveLen: o.long ? 1 : 0.4, legs: o.c3 || '#2b2a30', shoe: '#1e1a1a', pattern: (g, x, y, w, h) => PAT[o.motif || 'kawung'](g, x, y, w, h, o.c1 || '#7a4a2a', o.c2 || '#e9d3a2'),
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; for (const s_ of [-1, 1]) inked(g, poly([[s_ * P.sw * 0.16, P.shoulderY - 2], [s_ * 3, P.shoulderY + 18], [s_ * P.sw * 0.2, P.shoulderY + 22]]), o.c1 || '#7a4a2a', ink, lw * 0.6); stroke(g, [[0, P.shoulderY + 18], [0, P.hipY + 10]], lw * 0.5, ink, false, false); } }),
  beskap: (o) => ({ top: o.c1 || '#26313f', sleeve: o.c1 || '#26313f', legs: null, sandal: true, shoe: '#3a2a1e',
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; const d = P.hipY - P.shoulderY; g.fillStyle = '#e8d29a'; inked(g, rrP(-P.sw * 0.17, P.shoulderY - 6, P.sw * 0.34, 14, 4), o.c1 || '#26313f', ink, lw * 0.5);
      stroke(g, [[-P.sw * 0.1, P.shoulderY + 8], [P.sw * 0.22, P.shoulderY + d * 0.7], [P.sw * 0.1, P.hipY + 10]], lw * 0.6, ink); for (let k = 0; k < 4; k++) inked(g, ellP(P.sw * (0.0 + k * 0.06), P.shoulderY + 20 + k * d * 0.16, 4, 4), '#e2b84a', ink, lw * 0.4);
      if (o.keris) { inked(g, rrP(P.sw * 0.3, P.hipY - 40, 12, 46, 4), '#8a5a32', ink, lw * 0.6); } },
    lower: (ctx) => kain(ctx, o.c2 || '#5a3a22', o.c3 || '#e7cf9a', 'parang') }),
  kebaya: (o) => ({ top: o.c1 || '#f2e6d2', sleeve: o.c1 || '#f2e6d2', legs: null, sandal: true, shoe: '#8a3a2a',
    detail: (ctx) => { const { g, P, ink, lw } = ctx; const d = P.hipY - P.shoulderY; g.globalAlpha = 0.5; g.strokeStyle = mulc(o.c1 || '#f2e6d2', 0.75); g.lineWidth = 1.5; for (let i = -P.sw; i < P.sw; i += 12) for (let j = P.shoulderY; j < P.hipY + 20; j += 12) { g.beginPath(); g.arc(i + (j % 24 ? 6 : 0), j, 3, 0, TAU); g.stroke(); } g.globalAlpha = 1;
      if (ctx.back) return; g.fillStyle = o.c3 || '#c2455a'; g.beginPath(); g.moveTo(-P.sw * 0.15, P.shoulderY); g.lineTo(P.sw * 0.15, P.shoulderY); g.lineTo(0, P.shoulderY + d * 0.7); g.closePath(); g.fill();
      for (let k = 0; k < 3; k++) inked(g, ellP(0, P.shoulderY + d * (0.22 + k * 0.17), 5, 5), '#e8c35a', ink, lw * 0.4);
      for (const s_ of [-1, 1]) stroke(g, [[s_ * P.sw * 0.15, P.shoulderY], [s_ * 2, P.shoulderY + d * 0.72]], lw * 0.6, ink, false, false); },
    lower: (ctx) => kain(ctx, o.c2 || '#6b3e22', '#ecd49a', o.motif || 'parang') }),
  colonial: (o, s) => ({ top: o.c1 || '#3b2f2a', sleeve: o.c1 || '#3b2f2a', legs: o.c2 || '#5b5048', shoe: '#1e1a1a',
    detail: (ctx, bb) => { lapels(ctx, bb, o.c1 || '#3b2f2a', o.c3 || '#d9c9a6', '#f3efe6'); const { g, P, ink, lw } = ctx; if (!ctx.back) stroke(g, qcurve(P), 3, '#e2b84a'); },
    outside: (ctx) => { const { g, P, ink, lw, view } = ctx; const w = P.hw * (view === 'side' ? 0.6 : view === 'q' ? 0.88 : 1); for (const s_ of view === 'side' ? [-1] : [-1, 1]) { const p = spline([[s_ * w * 0.48, P.hipY - 4], [s_ * w * 0.56, P.hipY + P.legH * 0.25], [s_ * w * 0.5, P.hipY + P.legH * 0.48], [s_ * w * 0.12, P.hipY + P.legH * 0.45], [s_ * w * 0.06, P.hipY]]); cel(g, p, o.c1 || '#3b2f2a', 0.8, 4, 4); inked(g, p, null, ink, lw); } } }),
  dress1900: (o) => ({ top: o.c1 || '#7a3b4a', sleeve: o.c1 || '#7a3b4a', legs: null, shoe: '#2a2020',
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; inked(g, rrP(-P.sw * 0.14, P.shoulderY - 8, P.sw * 0.28, 22, 6), '#f4ede0', ink, lw * 0.5); for (let k = 0; k < 5; k++) inked(g, ellP(0, P.shoulderY + 24 + k * 16, 3.5, 3.5), '#f4ede0', ink, 0); },
    lower: (ctx) => { const { g, P, ink, lw, view } = ctx; const w = P.hw * (view === 'side' ? 0.8 : 1.15); const p = spline([[-w * 0.4, P.hipY - 6], [w * 0.4, P.hipY - 6], [w * 0.75, -40], [w * 0.7, -10], [0, -4], [-w * 0.7, -10], [-w * 0.75, -40]]); cel(g, p, o.c2 || o.c1 || '#7a3b4a', 0.8, 10, 4); inked(g, p, null, ink, lw); for (const s_ of [-0.3, 0, 0.3]) stroke(g, [[s_ * w, P.hipY + 10], [s_ * w * 1.6, -14]], lw * 0.5, mulc(o.c2 || o.c1 || '#7a3b4a', 0.7), false, false); } }),
  football: (o) => ({ top: o.c1 || '#2a62b8', sleeve: o.c1 || '#2a62b8', sleeveLen: 0.4, legs: o.c2 || '#f4f2ee', legLen: 0.4, socks: o.c1 || '#2a62b8', sockStripe: o.c2 || '#f4f2ee', shoe: o.boot || '#1d1b20', shoeSole: '#d8d8d8', shoeLen: 1.6,
    pattern: o.stripe ? (g, x, y, w, h) => PAT.stripesV(g, x, y, w, h, o.c1, o.c3 || '#ffffff', 30) : null,
    detail: (ctx) => { const { g, P, ink, lw } = ctx; const cx = ctx.view === 'q' ? 8 : ctx.view === 'side' ? P.sw * 0.1 : 0; g.fillStyle = o.c3 || '#ffffff'; g.font = `bold ${ctx.back ? 54 : 22}px sans-serif`; g.textAlign = 'center';
      if (ctx.back) g.fillText(String(o.num ?? 10), 0, P.shoulderY + (P.hipY - P.shoulderY) * 0.62); else if (ctx.view !== 'side') { g.fillText(String(o.num ?? 10), cx + P.sw * 0.17, P.shoulderY + 44); inked(g, poly([[cx - P.sw * 0.25, P.shoulderY + 30], [cx - P.sw * 0.13, P.shoulderY + 30], [cx - P.sw * 0.13, P.shoulderY + 46], [cx - P.sw * 0.19, P.shoulderY + 52], [cx - P.sw * 0.25, P.shoulderY + 46]]), o.c3 || '#ffffff', ink, lw * 0.4); }
      g.strokeStyle = o.c3 || '#ffffff'; g.lineWidth = 6; g.beginPath(); g.ellipse(cx, P.shoulderY + 2, P.sw * 0.15, 12, 0, 0, Math.PI); g.stroke(); },
    lower: (ctx) => shortsOrSkirt(ctx, o.c2 || '#f4f2ee', 'shorts') }),
  school: (o, s) => ({ top: '#f6f4ee', sleeve: '#f6f4ee', sleeveLen: 0.35, legs: s.sex === 'f' ? null : (o.c1 || '#b8302f'), legLen: 0.42, socks: '#f6f4ee', shoe: '#1d1b20',
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; for (const s_ of [-1, 1]) inked(g, poly([[s_ * P.sw * 0.16, P.shoulderY - 2], [s_ * 3, P.shoulderY + 14], [s_ * P.sw * 0.22, P.shoulderY + 18]]), '#f6f4ee', ink, lw * 0.5); inked(g, poly([[-P.sw * 0.12, P.shoulderY + 34], [-P.sw * 0.02, P.shoulderY + 34], [-P.sw * 0.04, P.shoulderY + 46], [-P.sw * 0.1, P.shoulderY + 46]]), '#f2f2f2', ink, lw * 0.4); g.fillStyle = '#b8302f'; g.fillRect(-P.sw * 0.1, P.shoulderY + 36, P.sw * 0.06, 6); },
    lower: (ctx) => shortsOrSkirt(ctx, o.c1 || '#b8302f', s.sex === 'f' ? 'skirt' : 'shorts') }),
  koko: (o) => ({ top: o.c1 || '#f2efe6', sleeve: o.c1 || '#f2efe6', legs: null, sandal: true, shoe: '#3a2a1e',
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; inked(g, rrP(-P.sw * 0.14, P.shoulderY - 6, P.sw * 0.28, 12, 4), o.c1 || '#f2efe6', ink, lw * 0.5); g.strokeStyle = mulc(o.c1 || '#f2efe6', 0.7); g.lineWidth = 2; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(-P.sw * 0.12, P.shoulderY + 14 + k * 10); g.lineTo(P.sw * 0.12, P.shoulderY + 14 + k * 10); g.stroke(); } },
    lower: (ctx) => kain(ctx, o.c2 || '#3a5a7a', '#c9b98a', 'plaid') }),
  daster: (o) => ({ top: o.c1 || '#d86a7a', sleeve: o.c1 || '#d86a7a', sleeveLen: 0.4, legs: null, sandal: true, shoe: '#4a6a8a', pattern: (g, x, y, w, h) => PAT.floral(g, x, y, w, h, o.c1 || '#d86a7a', '#f4e8d0', '#7fb07a'),
    lower: (ctx) => { const { g, P, ink, lw, view } = ctx; const w = P.hw * (view === 'side' ? 0.62 : 1.05); const p = spline([[-w * 0.5, P.hipY - 8], [w * 0.5, P.hipY - 8], [w * 0.6, -50], [0, -46], [-w * 0.6, -50]]); g.save(); g.clip(p); PAT.floral(g, -w, P.hipY - 20, w * 2, -P.hipY + 20, o.c1 || '#d86a7a', '#f4e8d0', '#7fb07a'); g.restore(); inked(g, p, null, ink, lw); } }),
  apron: (o) => ({ top: o.c1 || '#e8b24a', sleeve: o.c1 || '#e8b24a', sleeveLen: 0.35, legs: o.c2 || '#4a4a52', shoe: '#3a2a1e', sandal: true,
    detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) { stroke(g, [[-P.sw * 0.2, P.hipY - 20], [P.sw * 0.2, P.hipY - 20]], 4, '#f2f0ea'); return; } inked(g, rrP(-P.sw * 0.3, P.shoulderY + 30, P.sw * 0.6, P.hipY - P.shoulderY + 10, 8), o.c3 || '#f2f0ea', ink, lw * 0.6); inked(g, rrP(-P.sw * 0.15, P.shoulderY + 70, P.sw * 0.3, 24, 4), mulc(o.c3 || '#f2f0ea', 0.92), ink, lw * 0.5); } }),
  referee: (o) => OUTFITS.football({ c1: '#1d1d22', c2: '#1d1d22', c3: '#f2d13a', num: '' }),
  uniform: (o) => ({ top: o.c1 || '#5a6a4a', sleeve: o.c1 || '#5a6a4a', legs: o.c1 || '#5a6a4a', shoe: '#1d1b20', detail: (ctx) => { const { g, P, ink, lw } = ctx; if (ctx.back) return; for (const s_ of [-1, 1]) inked(g, rrP(s_ * P.sw * 0.2 - 14, P.shoulderY + 30, 28, 22, 3), mulc(o.c1 || '#5a6a4a', 0.88), ink, lw * 0.5); for (let k = 0; k < 4; k++) inked(g, ellP(0, P.shoulderY + 18 + k * 20, 3.5, 3.5), '#e2b84a', ink, 0); belt(ctx); } }),
};
const qcurve = (P) => [[-P.sw * 0.05, P.shoulderY + (P.hipY - P.shoulderY) * 0.62], [P.sw * 0.08, P.shoulderY + (P.hipY - P.shoulderY) * 0.72], [P.sw * 0.2, P.shoulderY + (P.hipY - P.shoulderY) * 0.6]];

// ---------- generic face feature painters (concepts pick a style) ----------
// returns feature anchor positions for the current view
export function faceFrame(ctx, hb, eyeY = 0.02, spacing = 0.2, mouthY = 0.26) {
  const f = ctx.fx, dir = 1;
  const cx = hb.cx + f * hb.w * 0.36 * dir;
  const sp = hb.w * spacing * (1 - f * 0.55);
  const eyes = ctx.view === 'side' ? [{ x: cx + hb.w * 0.04, s: 1, k: 1 }] : [{ x: cx - sp, s: -1, k: ctx.view === 'q' ? 0.82 : 1 }, { x: cx + sp, s: 1, k: 1 }];
  return { cx, ey: hb.cy + hb.h * eyeY, my: hb.cy + hb.h * mouthY, eyes, f };
}
export function brows(ctx, hb, F, style = 'stroke', len = 0.13, gap = 0.12, wmul = 1) {
  const { g, e, ink, lw } = ctx; const b = e.brow;
  for (const E of F.eyes) {
    const L = hb.w * len * E.k, y = F.ey - hb.h * gap + b.h * hb.h + (b.asym ? E.s * b.asym * hb.h * 0.5 : 0) - (e.eye.open > 1.1 ? hb.h * 0.04 : 0);
    const inner = [E.x - E.s * L * 0.5, y + b.tilt * hb.h * 0.08], outer = [E.x + E.s * L * 0.5, y - b.tilt * hb.h * 0.04];
    const mid = [E.x, y - hb.h * 0.012 - Math.abs(b.tilt) * 2];
    if (style === 'thick') { const p = spline([[inner[0], inner[1] + 4], mid, outer, [outer[0], outer[1] + 3], [E.x, mid[1] + 8]]); inked(g, p, ink, ink, lw * 0.5); }
    else stroke(g, [inner, mid, outer], lw * 1.05 * wmul, ink);
  }
}
export function mouth(ctx, hb, F, style = 'line', w = 0.2, col = '#7a2a2a') {
  const { g, e, ink, lw } = ctx; const m = e.mouth; const W = hb.w * w * (1 - F.f * 0.35), x = F.cx + F.f * hb.w * 0.04, y = F.my;
  const c = m.curve * hb.h;
  if (m.type === 'flat') { stroke(g, [[x - W * 0.45, y - c * 0.2], [x, y + c * 0.6], [x + W * 0.45, y - c * 0.2]], lw, ink); return; }
  if (m.type === 'grin') { const p = new Path2D(); p.moveTo(x - W * 0.6, y - c * 0.25); p.quadraticCurveTo(x, y - c * 0.05, x + W * 0.6, y - c * 0.25); p.quadraticCurveTo(x + W * 0.35, y + c * 1.25, x, y + c * 1.2); p.quadraticCurveTo(x - W * 0.35, y + c * 1.25, x - W * 0.6, y - c * 0.25); p.closePath();
    g.save(); g.fillStyle = col; g.fill(p); g.clip(p); g.fillStyle = '#ffffff'; g.fillRect(x - W, y - c, W * 2, c * 0.55); g.fillStyle = '#e46a6a'; g.beginPath(); g.ellipse(x + W * 0.1, y + c * 1.1, W * 0.3, c * 0.35, 0, 0, TAU); g.fill(); g.restore(); inked(g, p, null, ink, lw); return; }
  if (m.type === 'grit') { const p = rrP(x - W * 0.42, y - hb.h * 0.035, W * 0.84, hb.h * 0.07, 6); inked(g, p, '#ffffff', ink, lw * 0.9); stroke(g, [[x - W * 0.42, y], [x + W * 0.42, y]], lw * 0.5, ink, false, false); for (const k of [-0.18, 0, 0.18]) stroke(g, [[x + W * k, y - hb.h * 0.035], [x + W * k, y + hb.h * 0.035]], lw * 0.4, ink, false, false); return; }
  if (m.type === 'frown') { stroke(g, [[x - W * 0.4, y + hb.h * 0.03], [x, y - hb.h * 0.01], [x + W * 0.4, y + hb.h * 0.03]], lw, ink); return; }
  if (m.type === 'o') { const p = ellP(x, y + hb.h * 0.02, W * 0.18, hb.h * 0.06); inked(g, p, col, ink, lw * 0.9); return; }
  if (m.type === 'smirk') { stroke(g, [[x - W * 0.4, y + hb.h * 0.01], [x + W * 0.05, y + hb.h * 0.015], [x + W * 0.45, y - hb.h * 0.04]], lw, ink); stroke(g, [[x + W * 0.42, y - hb.h * 0.055], [x + W * 0.5, y - hb.h * 0.03]], lw * 0.7, ink, false, false); return; }
}
// eye painter: shape fn returns the eye-white path for (x, y, size, openness)
export function eyes(ctx, hb, F, o = {}) {
  const { g, e, ink, lw } = ctx; const E_ = e.eye;
  const size = hb.w * (o.size || 0.1), pup = o.pupil ?? 0.55, white = o.white ?? '#ffffff';
  for (const E of F.eyes) {
    const r = size * E.k, x = E.x, y = F.ey;
    if (E_.happy) { stroke(g, [[x - r, y + r * 0.2], [x, y - r * 0.55], [x + r, y + r * 0.2]], lw * 1.1, ink); continue; }
    const ry = r * (o.tall || 1.15) * Math.min(E_.open, 1.25);
    if (o.dot) { inked(g, ellP(x + E_.look[0] * r * 0.4, y + E_.look[1] * r * 0.3, r * 0.48 * (E_.small ? 0.8 : 1), Math.max(2.5, r * 0.62 * Math.min(E_.open, 1.2))), ink, ink, 0);
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x + E_.look[0] * r * 0.4 - r * 0.16, y - r * 0.2, r * 0.14, 0, TAU); g.fill();
      if (E_.lid) stroke(g, [[x - r * 0.65, y - r * 0.25], [x + r * 0.65, y - r * 0.3]], lw, ink, false, false);
      continue; }
    const wp = ellP(x, y, r, ry); inked(g, wp, white, ink, 0);
    g.save(); g.clip(wp);
    const px = x + E_.look[0] * r * 0.45, py = y + E_.look[1] * r * 0.4, pr = r * pup * (E_.small ? 0.55 : 1);
    g.fillStyle = o.iris || ink; g.beginPath(); g.ellipse(px, py, pr, pr * 1.1, 0, 0, TAU); g.fill();
    if (o.iris) { g.fillStyle = ink; g.beginPath(); g.arc(px, py, pr * 0.5, 0, TAU); g.fill(); }
    g.fillStyle = '#ffffff'; g.beginPath(); g.arc(px - pr * 0.35, py - pr * 0.4, pr * 0.3, 0, TAU); g.fill();
    if (E_.lid) { g.fillStyle = ctx.skin; g.fillRect(x - r * 2, y - ry * 2, r * 4, ry * 2 * E_.lid * 1.1 + ry * 0.2); }
    g.restore();
    inked(g, wp, null, ink, lw * (o.rim ?? 0.8));
    if (E_.lid) stroke(g, [[x - r, y - ry + ry * 2 * E_.lid * 0.55], [x + r, y - ry + ry * 2 * E_.lid * 0.55]], lw, ink, false, false);
    if (o.lash && ctx.spec.sex === 'f') stroke(g, [[x + E.s * r * 0.75, y - ry * 0.65], [x + E.s * r * 1.15, y - ry * 0.95]], lw * 0.7, ink, false, false);
  }
}
export function cheeks(ctx, hb, F, col = '#e8867a', a = 0.45, ry = 0.04) {
  const { g, e } = ctx; if (!e.cheeks && !ctx.C.alwaysCheeks) return; g.save(); g.globalAlpha = e.cheeks ? a : a * 0.5; g.fillStyle = col;
  for (const E of F.eyes) { g.beginPath(); g.ellipse(E.x + E.s * hb.w * 0.06, F.ey + hb.h * 0.13, hb.w * 0.08 * E.k, hb.h * ry, 0, 0, TAU); g.fill(); } g.restore();
}
export function tear(ctx, hb, F) { const { g, e, ink, lw } = ctx; if (!e.tear) return; const E = F.eyes[F.eyes.length - 1]; const x = E.x + hb.w * 0.04, y = F.ey + hb.h * 0.1; inked(g, spline([[x, y - 10], [x + 6, y + 4], [x, y + 10], [x - 6, y + 4]]), '#9fd4f0', ink, lw * 0.5); }
export function nose(ctx, hb, F, style = 'hook', k = 1) {
  const { g, ink, lw, skin } = ctx; const x = F.cx + F.f * hb.w * 0.12, y = (F.ey + F.my) / 2 + hb.h * 0.02;
  if (ctx.view === 'side') return; // profile nose is part of the head silhouette
  if (style === 'hook') stroke(g, [[x - 2 + F.f * 6, y - hb.h * 0.05 * k], [x + 6 + F.f * 8, y + hb.h * 0.02 * k], [x - 4, y + hb.h * 0.03 * k]], lw * 0.8, ink);
  else if (style === 'dot') { inked(g, ellP(x, y, hb.w * 0.04 * k, hb.h * 0.03 * k), mulc(skin, 0.75), ink, 0); }
  else if (style === 'ball') { inked(g, ellP(x + F.f * 8, y, hb.w * 0.07 * k, hb.h * 0.055 * k), mulc(skin, 0.93), ink, lw * 0.7); }
}
