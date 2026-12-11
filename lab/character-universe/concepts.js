// ORIGINAL CHARACTER UNIVERSE — 10 visual DNA concepts. Each one changes head, face, body, limbs, texture and ink,
// and plugs into the shared rig (rig.js). No winner is chosen here.
import { TAU, ellP, rrP, spline, poly, scaleAbout, inked, cel, stroke, tube, mulc, mixc, lerp, rng,
  faceFrame, brows, mouth, eyes, cheeks, tear, nose, hand as rigHand, foot as rigFoot } from './rig.js';

const profileNose = (hb, k = 1, y = 0.08) => [[hb.cx + hb.w * 0.5, hb.cy + hb.h * (y - 0.08)], [hb.cx + hb.w * (0.5 + 0.12 * k), hb.cy + hb.h * (y + 0.04)], [hb.cx + hb.w * 0.5, hb.cy + hb.h * (y + 0.1)]];
// generic ear (front/q/side)
const ear = (ctx, hb, k = 1, col) => { const { g, ink, lw, view } = ctx; const c = col || ctx.skin;
  const sides = view === 'front' ? [-1, 1] : view === 'q' ? [-1] : view === 'side' ? [-1] : [];
  for (const s of sides) { const x = view === 'side' ? hb.cx - hb.w * 0.06 : hb.cx + s * hb.w * 0.5 * (view === 'q' ? 0.96 : 1), y = hb.cy + hb.h * 0.04;
    const p = ellP(x, y, hb.w * 0.08 * k, hb.h * 0.11 * k); g.save(); cel(g, p, c, 0.8, 2, 2); inked(g, p, null, ink, lw * 0.8); stroke(g, [[x - s * 2, y - 8], [x + s * 4, y], [x - s * 2, y + 8]], lw * 0.5, ink); g.restore(); } };

// =====================================================================
// 1. PEG — turned-wood peg dolls: knob head on a carved collar, split-peg legs, dowel arms with ball hands, painted faces
// =====================================================================
const WOOD = ['#f1d6ae', '#e2bd8a', '#d1a06a', '#b98352', '#94623a', '#6e4428'];
const PEG = {
  id: 'peg', name: 'PEG', idn: 'Boneka pasak kayu',
  dna: 'Kepala bulat kayu di atas cincin leher bubut; kaki belah seperti pasak jemuran; tangan bola; wajah dicat; serat kayu.',
  ink: '#3b2414', lw: 5.5, skins: WOOD, headAspect: 1.02, headScale: 0.98, neckH: 0.12, limbScale: 0.62, legScale: 1.06, eyeY: 0.04, mouthY: 0.27,
  head: (ctx, hb) => { const { view } = ctx; const p = ellP(hb.cx, hb.cy, hb.w * 0.5, hb.h * 0.48); return p; },
  headTex: (ctx, hb) => { const { g } = ctx; g.globalAlpha = 0.22; g.strokeStyle = mulc(ctx.skin, 0.62); g.lineWidth = 2;
    for (let k = 0; k < 7; k++) { g.beginPath(); g.ellipse(hb.cx + hb.w * 0.52, hb.cy + hb.h * 0.05, hb.w * (0.12 + k * 0.08), hb.h * (0.1 + k * 0.07), 0.2, Math.PI * 0.55, Math.PI * 1.45); g.stroke(); }
    g.globalAlpha = 0.55; g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(hb.cx - hb.w * 0.2, hb.cy - hb.h * 0.24, hb.w * 0.12, hb.h * 0.06, -0.5, 0, TAU); g.fill(); g.globalAlpha = 1; },
  neck: (ctx) => { const { g, P, skin, ink, lw } = ctx; const y = P.hcy + P.headH * 0.44, w = P.headW * 0.46, h = P.shoulderY + 20 - y;
    const ring = rrP(P.hcx * 0.6 - w / 2, y + h * 0.25, w, h * 0.55, 10); cel(g, ring, mulc(skin, 0.92), 0.78, -5, 0); inked(g, ring, null, ink, lw);
    const nk = rrP(P.hcx * 0.6 - w * 0.3, y, w * 0.6, h * 0.35, 6); cel(g, nk, skin, 0.8, -4, 0); inked(g, nk, null, ink, lw); },
  torso: (ctx) => { const { P, view } = ctx; const tw = ctx.torsoW, sw = P.sw * tw * 0.92, hw = P.hw * tw * 0.92, y0 = P.shoulderY, y1 = P.hipY + 18, b = P.belly;
    return spline([[-sw * 0.36, y0], [sw * 0.36, y0], [sw * 0.5, y0 + 24], [hw * (0.5 + b * 0.14), (y0 + y1) * 0.5], [hw * 0.46, y1], [-hw * 0.46, y1], [-hw * (0.5 + b * 0.1), (y0 + y1) * 0.5], [-sw * 0.5, y0 + 24]]); },
  limb: (ctx, pts, w, cloth, skin, len, kind, s) => { const { g, ink, lw } = ctx;
    if (kind === 'leg') { // split-peg prong, tip painted as a shoe
      const [a, , c] = pts; const W = w * 1.25, top = [a[0], a[1] - 10];
      const p = spline([[top[0] - W * 0.5, top[1]], [top[0] + W * 0.5, top[1]], [c[0] + W * 0.42, c[1] - W * 0.6], [c[0] + W * 0.2, c[1] + 4], [c[0] - W * 0.2, c[1] + 4], [c[0] - W * 0.42, c[1] - W * 0.6]]);
      cel(g, p, skin, 0.84, 4, 0);
      g.save(); g.clip(p); if (cloth) { g.fillStyle = cloth; g.fillRect(c[0] - W * 2, top[1] - 4, W * 4, (c[1] - top[1]) * (len >= 1 ? 0.78 : len * 0.8)); }
      g.fillStyle = ctx.O.shoe || '#3a2a22'; g.fillRect(c[0] - W * 2, c[1] - W * 0.95, W * 4, W * 2); g.globalAlpha = 0.2; g.fillStyle = '#000'; g.fillRect(c[0] + W * 0.12, top[1], W, c[1] - top[1] + 10); g.restore();
      inked(g, p, null, ink, lw); return; }
    const thin = w * 0.62; tube(g, pts, thin, skin, ink, lw);
    if (cloth) { const cut = len >= 1 ? pts : [pts[0], [lerp(pts[0][0], pts[1][0], Math.min(1, len * 2)), lerp(pts[0][1], pts[1][1], Math.min(1, len * 2))]]; tube(g, cut, thin + 10, cloth, ink, lw); }
    inked(g, ellP(pts[1][0], pts[1][1], thin * 0.62, thin * 0.62), cloth && len >= 0.5 ? cloth : skin, ink, lw * 0.7); },
  hand: (ctx, x, y, ang, w, col) => { const { g, ink, lw } = ctx; const p = ellP(x, y, w * 0.6, w * 0.6); cel(g, p, col, 0.8, 3, 3); inked(g, p, null, ink, lw); },
  foot: () => {},
  footLift: 4,
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, PEG.eyeY, 0.19, PEG.mouthY); eyes(ctx, hb, F, { dot: true, size: 0.075 }); brows(ctx, hb, F, 'stroke', 0.12, 0.12, 0.8);
    ctx.e.cheeks = ctx.e.cheeks; { const { g } = ctx; g.save(); g.globalAlpha = ctx.e.cheeks ? 0.6 : 0.35; g.fillStyle = '#e0604f'; for (const E of F.eyes) { g.beginPath(); g.arc(E.x + E.s * hb.w * 0.07, F.ey + hb.h * 0.15, hb.w * 0.06 * E.k, 0, TAU); g.fill(); } g.restore(); }
    mouth(ctx, hb, F, 'line', 0.2, '#8a2a24'); nose(ctx, hb, F, 'dot', 0.9); tear(ctx, hb, F); },
};

// =====================================================================
// 2. DROP — inverted water-drop heads with a curled tip; liquid sheen; low wide eyes
// =====================================================================
const DROP = {
  id: 'drop', name: 'DROP', idn: 'Tetesan',
  dna: 'Kepala tetes air terbalik dengan ujung melengkung (arah ujung = watak); kilau cair; mata lebar rendah; badan buah pir lembut.',
  ink: '#1f2a3a', lw: 6, headAspect: 0.96, headScale: 1.08, eyeY: 0.14, mouthY: 0.33,
  skins: ['#f6e0cc', '#efcaa6', '#ddb08a', '#c28f66', '#a06e4a', '#7a4e34'],
  head: (ctx, hb) => { const t = ctx.view === 'back' ? -0.1 : 0.22; const r = hb.w * 0.5, cy = hb.cy + hb.h * 0.16;
    return spline([[hb.cx + hb.w * t, hb.y0 - hb.h * 0.04], [hb.cx + r * 0.62, hb.cy - hb.h * 0.16], [hb.cx + r * 1.0, cy + hb.h * 0.08], [hb.cx + r * 0.72, cy + hb.h * 0.3], [hb.cx, cy + hb.h * 0.36], [hb.cx - r * 0.72, cy + hb.h * 0.3], [hb.cx - r * 1.0, cy + hb.h * 0.08], [hb.cx - r * 0.56, hb.cy - hb.h * 0.2]]); },
  headTex: (ctx, hb) => { const { g } = ctx; g.globalAlpha = 0.55; g.strokeStyle = '#ffffff'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.arc(hb.cx, hb.cy + hb.h * 0.2, hb.w * 0.4, Math.PI * 1.1, Math.PI * 1.35); g.stroke(); g.lineWidth = 4; g.beginPath(); g.arc(hb.cx, hb.cy + hb.h * 0.2, hb.w * 0.4, Math.PI * 1.42, Math.PI * 1.48); g.stroke(); g.globalAlpha = 1; },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, DROP.eyeY, 0.2, DROP.mouthY); eyes(ctx, hb, F, { size: 0.105, pupil: 0.52, tall: 1.2, iris: '#4a3326', lash: true }); brows(ctx, hb, F, 'stroke', 0.13, 0.14, 0.9); cheeks(ctx, hb, F); mouth(ctx, hb, F, 'line', 0.22); nose(ctx, hb, F, 'hook', 0.8); tear(ctx, hb, F); },
  ear: (ctx, hb) => {},
};

// =====================================================================
// 3. DOMINO — tall bevelled tile heads with a centre groove; pip eyes; slab bodies
// =====================================================================
const DOMINO = {
  id: 'domino', name: 'DOMINO', idn: 'Kartu domino',
  dna: 'Kepala ubin tinggi bersudut tumpul dengan garis tengah; mata berupa "pip"; tubuh lempeng; ekspresi lewat alis tebal dan kemiringan.',
  ink: '#1a1a20', lw: 6, headAspect: 0.74, headScale: 1.08, eyeY: -0.02, mouthY: 0.27, shoulderScale: 1.1,
  skins: ['#fbf3e4', '#f0dcc0', '#e2c39e', '#c9a27a', '#a57d58', '#7c5a3e'],
  head: (ctx, hb) => { const w = ctx.view === 'side' ? hb.w * 0.62 : ctx.view === 'q' ? hb.w * 0.86 : hb.w; return rrP(hb.cx - w / 2, hb.y0, w, hb.h, hb.w * 0.2); },
  headTex: (ctx, hb) => { const { g, ink } = ctx; const w = ctx.view === 'side' ? hb.w * 0.62 : ctx.view === 'q' ? hb.w * 0.86 : hb.w;
    g.fillStyle = mulc(ctx.skin, 0.88); g.fillRect(hb.cx + w / 2 - 10, hb.y0, 20, hb.h); // bevel
    if (ctx.view === 'q') { g.fillStyle = mulc(ctx.skin, 0.8); g.fillRect(hb.cx + w / 2 - 22, hb.y0, 24, hb.h); }
    if (!ctx.back) { g.globalAlpha = 0.35; g.strokeStyle = ink; g.lineWidth = 2.5; g.beginPath(); g.moveTo(hb.cx - w * 0.42, hb.cy - hb.h * 0.16); g.lineTo(hb.cx + w * 0.42, hb.cy - hb.h * 0.16); g.stroke(); g.globalAlpha = 1; }
    g.globalAlpha = 0.5; g.fillStyle = '#fff'; g.fillRect(hb.cx - w * 0.4, hb.y0 + 10, w * 0.25, 8); g.globalAlpha = 1; },
  torso: (ctx) => { const { P } = ctx; const tw = ctx.torsoW, sw = P.sw * tw, hw = P.hw * tw, y0 = P.shoulderY, y1 = P.hipY + 14, b = P.belly; const w = Math.max(sw, hw) * (1 + b * 0.15); return rrP(-w * 0.5, y0, w, y1 - y0, 18 + b * 20); },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, DOMINO.eyeY, 0.2, DOMINO.mouthY); const { g, ink, e } = ctx;
    for (const E of F.eyes) { const r = hb.w * 0.085 * E.k * (e.eye.small ? 1.15 : 1); if (e.eye.happy) { stroke(g, [[E.x - r, F.ey + 4], [E.x, F.ey - r * 0.6], [E.x + r, F.ey + 4]], ctx.lw * 1.2, ink); continue; }
      const ry = r * Math.min(1.2, e.eye.open + 0.15); inked(g, ellP(E.x + e.eye.look[0] * 4, F.ey + e.eye.look[1] * 4, r, ry), ink, ink, 0); g.fillStyle = '#fff'; g.beginPath(); g.arc(E.x - r * 0.3, F.ey - r * 0.35, r * 0.25, 0, TAU); g.fill();
      if (e.eye.lid) { g.fillStyle = ctx.skin; g.fillRect(E.x - r * 1.3, F.ey - ry * 1.3, r * 2.6, ry * 1.1); stroke(g, [[E.x - r * 1.1, F.ey - ry * 0.2], [E.x + r * 1.1, F.ey - ry * 0.25]], ctx.lw, ink, false, false); } }
    brows(ctx, hb, F, 'thick', 0.17, 0.13); mouth(ctx, hb, F, 'line', 0.26); tear(ctx, hb, F);
    if (ctx.spec.age === 'child' || ctx.e.cheeks) { g.fillStyle = mulc(ctx.skin, 0.7); for (const E of F.eyes) for (const k of [0, 1]) { g.beginPath(); g.arc(E.x + E.s * (hb.w * 0.04 + k * 9), F.ey + hb.h * 0.15 + k * 4, 2.8, 0, TAU); g.fill(); } } },
};

// =====================================================================
// 4. LANTERN — paper-lantern heads: ribbed, rimmed top and bottom, warm inner glow, brush-painted faces
// =====================================================================
const LANTERN = {
  id: 'lantern', name: 'LANTERN', idn: 'Lentera kertas',
  dna: 'Kepala lentera kertas berusuk dengan bibir atas-bawah; cahaya hangat dari dalam; wajah dilukis kuas; tubuh ramping.',
  ink: '#3a1f1a', lw: 5.5, headAspect: 0.92, headScale: 1.04, eyeY: 0.04, mouthY: 0.28, headShade: 0.92,
  skins: ['#fbe9d2', '#f4d6b0', '#e6bb8c', '#cf9a68', '#ad7a4e', '#835638'],
  head: (ctx, hb) => { const w = hb.w, h = hb.h; return spline([[hb.cx - w * 0.3, hb.y0 + h * 0.04], [hb.cx + w * 0.3, hb.y0 + h * 0.04], [hb.cx + w * 0.5, hb.cy - h * 0.1], [hb.cx + w * 0.5, hb.cy + h * 0.14], [hb.cx + w * 0.3, hb.y0 + h * 0.96], [hb.cx - w * 0.3, hb.y0 + h * 0.96], [hb.cx - w * 0.5, hb.cy + h * 0.14], [hb.cx - w * 0.5, hb.cy - h * 0.1]]); },
  headTex: (ctx, hb) => { const { g, ink } = ctx; const gr = g.createRadialGradient(hb.cx - hb.w * 0.05, hb.cy, 4, hb.cx, hb.cy, hb.w * 0.6); gr.addColorStop(0, 'rgba(255,240,190,0.55)'); gr.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = gr; g.fillRect(hb.x0, hb.y0, hb.w, hb.h);
    g.globalAlpha = 0.28; g.strokeStyle = mulc(ctx.skin, 0.55); g.lineWidth = 2.2; const shift = ctx.view === 'q' ? 0.15 : ctx.view === 'side' ? 0.3 : 0;
    for (let k = -3; k <= 3; k++) { const u = k / 3.5 + shift; if (Math.abs(u) > 1) continue; g.beginPath(); g.moveTo(hb.cx + u * hb.w * 0.3, hb.y0); g.quadraticCurveTo(hb.cx + u * hb.w * 0.62, hb.cy, hb.cx + u * hb.w * 0.3, hb.y0 + hb.h); g.stroke(); }
    g.globalAlpha = 1; },
  after: (ctx) => { if (!ctx.hb) return; },
  ear: (ctx, hb) => { const { g, ink, lw } = ctx; // lantern rims
    const tr = rrP(hb.cx - hb.w * 0.32, hb.y0 - 6, hb.w * 0.64, 14, 5), br = rrP(hb.cx - hb.w * 0.32, hb.y0 + hb.h * 0.94, hb.w * 0.64, 14, 5); const rc = '#b23a2e';
    if (!ctx.spec.hair || ['bald', 'thin'].includes(ctx.spec.hair.style)) inked(g, tr, rc, ink, lw * 0.8); inked(g, br, rc, ink, lw * 0.8); },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, LANTERN.eyeY, 0.19, LANTERN.mouthY); const { g, ink, e, lw } = ctx;
    for (const E of F.eyes) { const r = hb.w * 0.09 * E.k; if (e.eye.happy) { stroke(g, [[E.x - r, F.ey + 3], [E.x, F.ey - r * 0.6], [E.x + r, F.ey + 3]], lw * 1.3, ink); continue; }
      const op = Math.min(1.3, e.eye.open); const p = spline([[E.x - r * 1.1, F.ey], [E.x - r * 0.2, F.ey - r * 0.7 * op], [E.x + r * 1.1, F.ey - r * 0.1], [E.x, F.ey + r * 0.55 * op]]); inked(g, p, '#fff8ea', ink, lw * 0.9);
      g.save(); g.clip(p); g.fillStyle = ink; g.beginPath(); g.arc(E.x + e.eye.look[0] * r * 0.4, F.ey + e.eye.look[1] * r * 0.2 - 1, r * (e.eye.small ? 0.3 : 0.48), 0, TAU); g.fill(); g.restore();
      if (e.eye.lid) stroke(g, [[E.x - r * 1.1, F.ey - r * 0.15], [E.x + r * 1.1, F.ey - r * 0.3]], lw * 1.2, ink, false, false); }
    brows(ctx, hb, F, 'stroke', 0.15, 0.12, 1.25); cheeks(ctx, hb, F, '#e86a4a', 0.5); mouth(ctx, hb, F, 'line', 0.22, '#9a2a24'); nose(ctx, hb, F, 'hook', 0.8); tear(ctx, hb, F); },
};

// =====================================================================
// 5. PIN-PUPPET — cut-card articulated puppets: separate flat limb pieces, brass pins at joints, layered drop shadows
// =====================================================================
const PIN = {
  id: 'pin', name: 'PIN-PUPPET', idn: 'Wayang kertas berpaku',
  dna: 'Potongan karton bersendi paku kuningan (bahu, siku, pinggul, lutut, leher); tepi guntingan; bayangan antar-lapisan; hidung runcing.',
  ink: '#2b1c14', lw: 4.5, headAspect: 0.86, headScale: 0.96, eyeY: 0.0, mouthY: 0.27, neckH: 0.08, limbScale: 0.95,
  skins: ['#f3dcc0', '#e7c39a', '#d4a678', '#bb8a5c', '#986740', '#73492e'],
  head: (ctx, hb) => { const r = rng(ctx.spec.seed || 3), j = () => (r() - 0.5) * 4; const pts = [];
    for (let k = 0; k < 18; k++) { const a = k / 18 * TAU - Math.PI / 2; let x = hb.cx + Math.cos(a) * hb.w * 0.5 + j(), y = hb.cy + Math.sin(a) * hb.h * 0.5 + j(); if (a > -0.3 && a < 0.55 && ctx.view !== 'back') { const nk = ctx.view === 'front' ? 0.05 : ctx.view === 'q' ? 0.12 : 0.22; x += Math.sin((a + 0.3) / 0.85 * Math.PI) * hb.w * nk; } pts.push([x, y]); }
    return poly(pts); },
  headTex: (ctx, hb) => { const { g } = ctx; const r = rng(11); g.globalAlpha = 0.12; for (let i = 0; i < 120; i++) { g.fillStyle = r() > 0.5 ? '#ffffff' : '#6a4a2a'; g.fillRect(hb.x0 + r() * hb.w, hb.y0 + r() * hb.h, 2, 2); } g.globalAlpha = 1; },
  neck: (ctx) => { const { g, P, skin, ink, lw } = ctx; const y0 = P.hcy + P.headH * 0.36, y1 = P.shoulderY + 18; const p = poly([[P.hcx * 0.6 - 14, y0], [P.hcx * 0.6 + 14, y0], [P.hcx * 0.6 + 16, y1], [P.hcx * 0.6 - 16, y1]]); cel(g, p, skin, 0.82, -5, 0); inked(g, p, null, ink, lw); },
  torso: (ctx) => { const { P } = ctx; const tw = ctx.torsoW, sw = P.sw * tw, hw = P.hw * tw, y0 = P.shoulderY, y1 = P.hipY + 12, b = P.belly;
    return poly([[-sw * 0.5, y0 + 6], [-sw * 0.3, y0], [sw * 0.3, y0], [sw * 0.5, y0 + 6], [hw * (0.52 + b * 0.14), (y0 + y1) * 0.5 + 6], [hw * 0.46, y1], [-hw * 0.46, y1], [-hw * (0.52 + b * 0.1), (y0 + y1) * 0.5 + 6]]); },
  limb: (ctx, pts, w, cloth, skin, len, kind, s) => { const { g, ink, lw } = ctx; const segs = [[pts[0], pts[1]], [pts[1], pts[2]]];
    segs.forEach(([a, b], i) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), ang = Math.atan2(dy, dx); const W = w * (i ? 0.92 : 1.05) * (kind === 'leg' ? 1.05 : 1);
      const col = cloth && (len >= 1 || (i === 0 && len > 0.3)) ? cloth : skin;
      g.save(); g.translate(a[0], a[1]); g.rotate(ang); const p = poly([[-W * 0.45, -W * 0.48], [L + W * 0.3, -W * 0.38], [L + W * 0.42, 0], [L + W * 0.3, W * 0.38], [-W * 0.45, W * 0.48], [-W * 0.6, 0]]);
      g.save(); g.globalAlpha = 0.28; g.translate(5, 6); g.fillStyle = '#2a1608'; g.fill(p); g.restore(); cel(g, p, col, 0.86, 0, 4); inked(g, p, null, ink, lw); g.restore(); });
    for (const q of [pts[0], pts[1]]) { inked(g, ellP(q[0], q[1], 5.5, 5.5), '#e2b84a', ink, 2.5); g.fillStyle = '#fff6c8'; g.beginPath(); g.arc(q[0] - 1.5, q[1] - 1.5, 1.6, 0, TAU); g.fill(); } },
  hand: (ctx, x, y, ang, w, col) => { const { g, ink, lw } = ctx; g.save(); g.translate(x, y); g.rotate(ang - Math.PI / 2); const p = poly([[-w * 0.45, -4], [w * 0.45, -4], [w * 0.55, w * 0.55], [w * 0.15, w * 0.95], [-w * 0.35, w * 0.85], [-w * 0.6, w * 0.3]]); cel(g, p, col, 0.86, 2, 2); inked(g, p, null, ink, lw); g.restore(); },
  after: (ctx) => { const { g, P, ink } = ctx; if (ctx.back) return; const q = [P.hcx * 0.6, P.hcy + P.headH * 0.42]; inked(g, ellP(q[0], q[1], 5, 5), '#e2b84a', ink, 2.5); },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, PIN.eyeY, 0.19, PIN.mouthY); const { g, ink, e, lw } = ctx;
    for (const E of F.eyes) { const r = hb.w * 0.1 * E.k; if (e.eye.happy) { stroke(g, [[E.x - r, F.ey + 3], [E.x, F.ey - r * 0.5], [E.x + r, F.ey + 3]], lw * 1.2, ink, false, false); continue; }
      const op = Math.min(1.3, e.eye.open); const p = poly([[E.x - r * 1.1, F.ey + r * 0.1], [E.x - r * 0.3, F.ey - r * 0.55 * op], [E.x + r * 0.7, F.ey - r * 0.45 * op], [E.x + r * 1.15, F.ey], [E.x + r * 0.2, F.ey + r * 0.45 * op]]); inked(g, p, '#fffaf0', ink, lw);
      g.save(); g.clip(p); g.fillStyle = ink; g.beginPath(); g.arc(E.x + e.eye.look[0] * r * 0.4 + 2, F.ey + e.eye.look[1] * 3, r * (e.eye.small ? 0.26 : 0.4), 0, TAU); g.fill(); g.restore();
      if (e.eye.lid) stroke(g, [[E.x - r * 1.1, F.ey - r * 0.1], [E.x + r * 1.15, F.ey - r * 0.2]], lw * 1.3, ink, false, false); }
    brows(ctx, hb, F, 'thick', 0.16, 0.12); mouth(ctx, hb, F, 'line', 0.2); cheeks(ctx, hb, F, '#d8604a', 0.4); tear(ctx, hb, F); },
};

// =====================================================================
// 6. BINOCULAR — twin barrel eyes joined at the bridge, rims and lenses; small head and slim body
// =====================================================================
const BINO = {
  id: 'binocular', name: 'BINOCULAR', idn: 'Teropong',
  dna: 'Dua mata tabung kembar menyatu di jembatan, dengan bingkai dan lensa; ekspresi lewat kelopak di dalam lensa dan alis di atas tabung.',
  ink: '#1c1c24', lw: 5.5, headAspect: 1.0, headScale: 0.92, eyeY: -0.04, mouthY: 0.3,
  skins: ['#f6dfc8', '#ebc6a0', '#d8a982', '#bd8b62', '#9a6a46', '#714a30'],
  head: (ctx, hb) => { const p = spline([[hb.cx, hb.y0], [hb.cx + hb.w * 0.46, hb.cy - hb.h * 0.22], [hb.cx + hb.w * 0.44, hb.cy + hb.h * 0.25], [hb.cx + hb.w * 0.18, hb.y0 + hb.h * 0.98], [hb.cx - hb.w * 0.18, hb.y0 + hb.h * 0.98], [hb.cx - hb.w * 0.44, hb.cy + hb.h * 0.25], [hb.cx - hb.w * 0.46, hb.cy - hb.h * 0.22]]); return p; },
  ear: (ctx, hb) => ear(ctx, hb, 0.9),
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, BINO.eyeY, 0.23, BINO.mouthY); const { g, ink, e, lw } = ctx; const rim = ctx.spec.rim || '#3c4a5c';
    const R = hb.w * 0.2;
    if (F.eyes.length === 2) { const [a, b] = F.eyes; inked(g, rrP(a.x, F.ey - R * 0.3, b.x - a.x, R * 0.6, 6), mulc(rim, 0.85), ink, lw * 0.8); }
    for (const E of F.eyes) { const r = R * E.k; const side = ctx.view === 'side';
      const barrel = side ? rrP(E.x - r * 0.4, F.ey - r, r * 1.3, r * 2, 8) : ellP(E.x, F.ey, r * 1.08, r * 1.08); inked(g, barrel, rim, ink, lw);
      const lx = side ? E.x + r * 0.9 : E.x + F.f * r * 0.2; const lens = ellP(lx, F.ey, (side ? 0.32 : 0.82) * r, 0.82 * r); inked(g, lens, '#f8fbff', ink, lw * 0.7);
      g.save(); g.clip(lens);
      if (e.eye.happy) { stroke(g, [[lx - r * 0.5, F.ey + r * 0.15], [lx, F.ey - r * 0.3], [lx + r * 0.5, F.ey + r * 0.15]], lw * 1.2, ink); }
      else { const pr = r * (e.eye.small ? 0.2 : 0.36); g.fillStyle = '#3a6a8a'; g.beginPath(); g.arc(lx + e.eye.look[0] * r * 0.3, F.ey + e.eye.look[1] * r * 0.3, pr * 1.3, 0, TAU); g.fill(); g.fillStyle = ink; g.beginPath(); g.arc(lx + e.eye.look[0] * r * 0.3, F.ey + e.eye.look[1] * r * 0.3, pr * 0.7, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(lx - r * 0.25, F.ey - r * 0.3, r * 0.14, 0, TAU); g.fill();
        const lid = e.eye.lid ? 0.5 : e.eye.open < 0.8 ? (0.8 - e.eye.open) * 1.2 : 0; if (lid > 0) { g.fillStyle = ctx.skin; g.fillRect(lx - r, F.ey - r, r * 2, r * 2 * lid); stroke(g, [[lx - r, F.ey - r + r * 2 * lid], [lx + r, F.ey - r + r * 2 * lid]], lw, ink, false, false); } }
      g.restore(); g.globalAlpha = 0.45; g.strokeStyle = '#ffffff'; g.lineWidth = 3; g.beginPath(); g.arc(E.x, F.ey, r * 0.95, Math.PI * 1.1, Math.PI * 1.4); g.stroke(); g.globalAlpha = 1; }
    const F2 = { ...F, ey: F.ey - hb.h * 0.11 }; brows(ctx, hb, F2, 'thick', 0.17, 0.1); mouth(ctx, hb, F, 'line', 0.2); nose(ctx, hb, F, 'ball', 0.8); tear(ctx, hb, F); },
};

// =====================================================================
// 7. SOCK — knitted sock-puppet heads: heel bump at the back, toe muzzle with a seam mouth, ribbed cuff collar, button eyes
// =====================================================================
const KNIT = ['#f2e4d4', '#e8c9a8', '#d6a87e', '#bd8a5e', '#9b6a44', '#764c32'];
const SOCK = {
  id: 'sock', name: 'SOCK', idn: 'Boneka kaus kaki',
  dna: 'Kepala kaus kaki rajut: tumit di belakang kepala, moncong ujung jari dengan jahitan mulut, manset rib di leher, mata kancing jahit.',
  ink: '#2a1f2a', lw: 5.5, skins: KNIT, headAspect: 1.08, headScale: 1.0, eyeY: -0.06, mouthY: 0.22, neckH: 0.1,
  head: (ctx, hb) => { const v = ctx.view; const fwd = v === 'side' ? 0.22 : v === 'q' ? 0.1 : 0;
    return spline([[hb.cx - hb.w * 0.3, hb.y0 + hb.h * 0.05], [hb.cx + hb.w * 0.24, hb.y0 + hb.h * 0.02], [hb.cx + hb.w * (0.5 + fwd), hb.cy + hb.h * 0.0], [hb.cx + hb.w * (0.5 + fwd), hb.cy + hb.h * 0.3], [hb.cx + hb.w * 0.2, hb.y0 + hb.h * 0.96], [hb.cx - hb.w * 0.3, hb.y0 + hb.h * 0.92], [hb.cx - hb.w * (0.5 + fwd * 0.2), hb.cy + hb.h * 0.15], [hb.cx - hb.w * (0.52 + fwd * 0.4), hb.cy - hb.h * 0.22]]); },
  headTex: (ctx, hb) => { const { g } = ctx; g.globalAlpha = 0.18; g.strokeStyle = mulc(ctx.skin, 0.55); g.lineWidth = 1.6;
    for (let y = hb.y0; y < hb.y0 + hb.h; y += 7) for (let x = hb.x0 - 10; x < hb.x0 + hb.w + 10; x += 9) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 4.5, y + 5); g.lineTo(x + 9, y); g.stroke(); }
    g.globalAlpha = 1; if (ctx.spec.stripe) { g.globalAlpha = 0.8; g.fillStyle = ctx.spec.stripe; for (let k = 0; k < 3; k++) g.fillRect(hb.x0 - 20, hb.y0 + hb.h * (0.62 + k * 0.12), hb.w + 40, hb.h * 0.05); g.globalAlpha = 1; }
    if (ctx.view !== 'front') { g.fillStyle = mulc(ctx.skin, 0.85); g.beginPath(); g.ellipse(hb.cx - hb.w * 0.4, hb.cy - hb.h * 0.12, hb.w * 0.22, hb.h * 0.24, 0, 0, TAU); g.fill(); } },
  neck: (ctx) => { const { g, P, skin, ink, lw } = ctx; const y = P.hcy + P.headH * 0.38, w = P.headW * 0.62, h = P.shoulderY + 24 - y; const c = mulc(skin, 0.95);
    const p = rrP(P.hcx * 0.6 - w / 2, y, w, h, 10); cel(g, p, c, 0.8, -5, 0); g.save(); g.clip(p); g.strokeStyle = mulc(c, 0.72); g.lineWidth = 3; for (let x = -w; x < w; x += 9) { g.beginPath(); g.moveTo(P.hcx * 0.6 + x, y); g.lineTo(P.hcx * 0.6 + x, y + h); g.stroke(); } g.restore(); inked(g, p, null, ink, lw); },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, SOCK.eyeY, 0.18, SOCK.mouthY); const { g, ink, e, lw } = ctx;
    for (const E of F.eyes) { const r = hb.w * 0.105 * E.k; if (e.eye.happy) { stroke(g, [[E.x - r, F.ey + 3], [E.x, F.ey - r * 0.6], [E.x + r, F.ey + 3]], lw * 1.2, ink); continue; }
      const ry = r * Math.min(1.25, e.eye.open + 0.1); const p = ellP(E.x, F.ey, r, ry); inked(g, p, '#2a2228', ink, lw * 0.6); g.save(); g.strokeStyle = '#4a3a44'; g.lineWidth = 2; g.stroke(ellP(E.x, F.ey, r * 0.72, ry * 0.72)); g.restore();
      g.fillStyle = '#6a5a62'; for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { g.beginPath(); g.arc(E.x + e.eye.look[0] * r * 0.25 + a * r * 0.22, F.ey + b * ry * 0.22, r * 0.09, 0, TAU); g.fill(); }
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(E.x - r * 0.4, F.ey - ry * 0.45, r * 0.18, 0, TAU); g.fill();
      if (e.eye.lid) { g.fillStyle = ctx.skin; g.fillRect(E.x - r * 1.2, F.ey - ry * 1.3, r * 2.4, ry * 1.2); stroke(g, [[E.x - r * 1.1, F.ey - ry * 0.1], [E.x + r * 1.1, F.ey - ry * 0.15]], lw, ink, false, false); } }
    brows(ctx, hb, F, 'stroke', 0.14, 0.13, 1.2);
    // seam mouth runs across the muzzle and opens like a puppet
    const m = e.mouth, x = F.cx + F.f * hb.w * 0.1, y = F.my, W = hb.w * 0.32 * (1 - F.f * 0.3), open = m.type === 'grin' ? 0.13 : m.type === 'o' ? 0.12 : m.type === 'grit' ? 0.06 : 0, c = m.curve * hb.h;
    if (open) { const p = new Path2D(); p.moveTo(x - W, y - c * 0.4); p.quadraticCurveTo(x, y + c * 0.5, x + W, y - c * 0.4); p.quadraticCurveTo(x, y + open * hb.h * 2.2 + c, x - W, y - c * 0.4); p.closePath(); g.save(); g.fillStyle = '#a3323a'; g.fill(p); g.clip(p); g.fillStyle = '#d8565e'; g.beginPath(); g.ellipse(x, y + open * hb.h * 1.6, W * 0.5, hb.h * 0.06, 0, 0, TAU); g.fill(); g.restore(); inked(g, p, null, ink, lw); }
    else stroke(g, [[x - W, y - c * 0.3 + (m.type === 'smirk' ? 4 : 0)], [x, y + c * 0.8], [x + W, y - c * 0.6 - (m.type === 'smirk' ? 8 : 0)]], lw * 1.1, ink);
    g.save(); g.globalAlpha = 0.5; g.setLineDash([4, 5]); stroke(g, [[x - W * 0.9, y - hb.h * 0.05], [x + W * 0.9, y - hb.h * 0.05]], 2, mulc(ctx.skin, 0.5), false, false); g.restore();
    tear(ctx, hb, F); },
};

// =====================================================================
// 8. THUMBPRINT — thumb-shaped heads carrying a personal fingerprint whorl (identity mark), stamp-ink features
// =====================================================================
const THUMB = {
  id: 'thumbprint', name: 'THUMBPRINT', idn: 'Sidik jempol',
  dna: 'Kepala bentuk jempol dengan pusaran sidik jari unik per karakter (identitas); fitur wajah seperti cap tinta; warna kulit realistis.',
  ink: '#2b1d1a', lw: 5.5, headAspect: 0.78, headScale: 1.1, eyeY: 0.02, mouthY: 0.27,
  head: (ctx, hb) => { const w = hb.w, h = hb.h; return spline([[hb.cx, hb.y0], [hb.cx + w * 0.42, hb.y0 + h * 0.1], [hb.cx + w * 0.5, hb.cy], [hb.cx + w * 0.44, hb.y0 + h * 0.86], [hb.cx, hb.y0 + h], [hb.cx - w * 0.44, hb.y0 + h * 0.86], [hb.cx - w * 0.5, hb.cy], [hb.cx - w * 0.42, hb.y0 + h * 0.1]]); },
  headTex: (ctx, hb) => { const { g } = ctx; const r = rng(ctx.spec.seed || 5); const ox = hb.cx + (r() - 0.5) * hb.w * 0.3 + (ctx.view === 'q' ? hb.w * 0.1 : ctx.view === 'side' ? hb.w * 0.22 : 0), oy = hb.cy - hb.h * (0.05 + r() * 0.15);
    g.globalAlpha = 0.17; g.strokeStyle = mulc(ctx.skin, 0.45); g.lineWidth = 2.2;
    for (let k = 1; k < 16; k++) { g.beginPath(); for (let a = 0; a <= TAU + 0.01; a += 0.15) { const rr = k * 7 + Math.sin(a * 3 + k) * 1.5 + a * 0.9; const x = ox + Math.cos(a) * rr * 0.86, y = oy + Math.sin(a) * rr; a ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
    g.globalAlpha = 1; },
  ear: (ctx, hb) => ear(ctx, hb, 0.85),
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, THUMB.eyeY, 0.2, THUMB.mouthY); eyes(ctx, hb, F, { size: 0.095, pupil: 0.6, tall: 1.25, lash: true }); brows(ctx, hb, F, 'stroke', 0.15, 0.13, 1); cheeks(ctx, hb, F, '#d86a5a', 0.4); mouth(ctx, hb, F, 'line', 0.24); nose(ctx, hb, F, 'hook', 1); tear(ctx, hb, F); },
};

// =====================================================================
// 9. PEBBLE STACK — bodies balanced from smooth river pebbles, slightly off-axis; speckled stone skin; sturdy, comic balance
// =====================================================================
const STONE = ['#efe4d6', '#dccab2', '#c8ac8a', '#a98a6a', '#86684e', '#5f4a3a'];
const PEBBLE = {
  id: 'pebble', name: 'PEBBLE STACK', idn: 'Tumpukan kerikil',
  dna: 'Tubuh dari kerikil sungai yang ditumpuk agak miring (lucu, rapuh-tapi-stabil); kulit batu berbintik; tungkai berupa kerikil lonjong.',
  ink: '#262420', lw: 6, skins: STONE, headAspect: 1.12, headScale: 0.96, eyeY: 0.04, mouthY: 0.26, neckH: 0.14, limbScale: 1.15,
  head: (ctx, hb) => { const r = rng((ctx.spec.seed || 2) + 9); return ellP(hb.cx, hb.cy, hb.w * 0.5, hb.h * 0.45, (r() - 0.5) * 0.18); },
  headTex: (ctx, hb) => { const { g } = ctx; const r = rng(4); g.globalAlpha = 0.3; for (let i = 0; i < 70; i++) { g.fillStyle = r() > 0.4 ? mulc(ctx.skin, 0.7) : '#ffffff'; g.beginPath(); g.arc(hb.x0 + r() * hb.w, hb.y0 + r() * hb.h, 1 + r() * 2.2, 0, TAU); g.fill(); }
    g.globalAlpha = 0.45; g.fillStyle = '#fff'; g.beginPath(); g.ellipse(hb.cx - hb.w * 0.18, hb.cy - hb.h * 0.22, hb.w * 0.16, hb.h * 0.06, -0.3, 0, TAU); g.fill(); g.globalAlpha = 1; },
  neck: (ctx) => { const { g, P, skin, ink, lw } = ctx; const y = P.hcy + P.headH * 0.44, h = P.shoulderY + 18 - y; const p = ellP(P.hcx * 0.6 + 4, y + h / 2, P.headW * 0.2, h * 0.55, 0.1); cel(g, p, mulc(skin, 0.95), 0.82, -3, 0); inked(g, p, null, ink, lw); },
  torso: (ctx) => { const { P } = ctx; const tw = ctx.torsoW, w = Math.max(P.sw, P.hw) * tw * (1.04 + P.belly * 0.12), y0 = P.shoulderY, y1 = P.hipY + 16; return ellP(3, (y0 + y1) / 2, w * 0.54, (y1 - y0) * 0.56, 0.05); },
  torsoTex: (ctx, bb) => { const { g } = ctx; const r = rng(8); g.globalAlpha = 0.15; for (let i = 0; i < 60; i++) { g.fillStyle = '#000'; g.beginPath(); g.arc(bb.x + r() * bb.w, bb.y + r() * bb.h, 1.2 + r() * 1.5, 0, TAU); g.fill(); } g.globalAlpha = 1; },
  limb: (ctx, pts, w, cloth, skin, len, kind, s) => { const { g, ink, lw } = ctx; const segs = [[pts[0], pts[1]], [pts[1], pts[2]]];
    segs.forEach(([a, b], i) => { const cx = (a[0] + b[0]) / 2, cy = (a[1] + b[1]) / 2, L = Math.hypot(b[0] - a[0], b[1] - a[1]); const col = cloth && (len >= 1 || (i === 0 && len > 0.3)) ? cloth : skin;
      const p = ellP(cx, cy, L * 0.58, w * (kind === 'leg' ? 0.62 : 0.55), Math.atan2(b[1] - a[1], b[0] - a[0])); cel(g, p, col, 0.8, 3, 3); inked(g, p, null, ink, lw); }); },
  hand: (ctx, x, y, ang, w, col) => { const { g, ink, lw } = ctx; const p = ellP(x, y, w * 0.55, w * 0.48, ang); cel(g, p, col, 0.8, 2, 2); inked(g, p, null, ink, lw); },
  foot: (ctx, x, y, s, w, far) => { const { g, ink, lw, O, view } = ctx; const dir = view === 'side' || view === 'q' ? 1 : s * 0.5; const p = ellP(x + dir * w * 0.35, y - w * 0.15, w * 0.85, w * 0.42); cel(g, p, far ? mulc(O.shoe || '#5a5048', 0.85) : (O.shoe || '#5a5048'), 0.8, 3, 3); inked(g, p, null, ink, lw); },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, PEBBLE.eyeY, 0.18, PEBBLE.mouthY); eyes(ctx, hb, F, { size: 0.085, pupil: 0.62, tall: 1.05 }); brows(ctx, hb, F, 'thick', 0.15, 0.12); mouth(ctx, hb, F, 'line', 0.22); cheeks(ctx, hb, F, '#c87a6a', 0.35); nose(ctx, hb, F, 'ball', 0.9); tear(ctx, hb, F); },
};

// =====================================================================
// 10. BRUSHSTROKE — calligraphic ink: open ensō heads, variable-width dry-brush outlines, watercolour fills slightly off-register
// =====================================================================
const brushLine = (g, pts, w0, w1, col, seed = 1) => { // variable-width stroke with dry-brush streaks
  const r = rng(seed); const n = 26; const P_ = []; const p = spline(pts, false);
  // sample the spline by drawing many short dabs along a polyline approximation
  const poly_ = []; for (let i = 0; i < pts.length - 1; i++) for (let t = 0; t < 1; t += 1 / n) poly_.push([lerp(pts[i][0], pts[i + 1][0], t), lerp(pts[i][1], pts[i + 1][1], t)]);
  poly_.push(pts[pts.length - 1]);
  g.save(); g.fillStyle = col; for (let i = 0; i < poly_.length; i++) { const t = i / (poly_.length - 1), w = lerp(w0, w1, t) * (0.85 + 0.3 * Math.sin(t * 9 + seed)); g.beginPath(); g.arc(poly_[i][0], poly_[i][1], w / 2, 0, TAU); g.fill(); }
  g.globalCompositeOperation = 'destination-out'; g.globalAlpha = 0.5; for (let k = 0; k < 14; k++) { const i = Math.floor(r() * poly_.length), t = i / poly_.length; g.beginPath(); g.arc(poly_[i][0] + (r() - 0.5) * w0 * 0.6, poly_[i][1] + (r() - 0.5) * w0 * 0.6, 0.8 + r() * 1.4, 0, TAU); g.fill(); }
  g.restore();
};
const BRUSH = {
  id: 'brush', name: 'BRUSHSTROKE', idn: 'Sapuan kuas',
  dna: 'Garis kaligrafi tinta dengan ketebalan berubah; kepala ensō terbuka; isian cat air sedikit meleset dari garis; fitur wajah beberapa sapuan.',
  ink: '#151318', lw: 3, headAspect: 0.98, headScale: 1.0, eyeY: 0.04, mouthY: 0.27,
  skins: ['#f8e6d4', '#f0d0ae', '#e0b48c', '#c7986c', '#a5774e', '#7e5536'],
  head: (ctx, hb) => ellP(hb.cx, hb.cy, hb.w * 0.5, hb.h * 0.48),
  headTex: (ctx, hb) => { const { g } = ctx; g.globalAlpha = 0.25; g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(hb.cx - hb.w * 0.12, hb.cy - hb.h * 0.12, hb.w * 0.3, hb.h * 0.22, 0, 0, TAU); g.fill(); g.globalAlpha = 1; },
  after: (ctx) => { const { g, P, ink } = ctx; const hb = { cx: P.hcx, cy: P.hcy, w: P.headW, h: P.headH }; // ensō overdraw around the head
    const pts = []; for (let a = -0.5; a < TAU - 0.9; a += 0.25) pts.push([hb.cx + Math.cos(a - Math.PI / 2) * hb.w * 0.52, hb.cy + Math.sin(a - Math.PI / 2) * hb.h * 0.5]); brushLine(g, pts, 11, 3, ink, (ctx.spec.seed || 1) + 3); },
  limb: (ctx, pts, w, cloth, skin, len, kind, s) => { const { g, ink } = ctx; const col = cloth && len >= 1 ? cloth : skin;
    g.save(); g.translate(5, -3); stroke(g, pts, w * 0.95, col); g.restore(); if (cloth && len < 1) { g.save(); g.translate(5, -3); stroke(g, [pts[0], [lerp(pts[0][0], pts[1][0], Math.min(1, len * 2)), lerp(pts[0][1], pts[1][1], Math.min(1, len * 2))]], w + 6, cloth); g.restore(); }
    for (const sd of [-1, 1]) brushLine(g, pts.map(([x, y], i) => { const nx = i < 2 ? pts[1][1] - pts[0][1] : pts[2][1] - pts[1][1], ny = i < 2 ? pts[0][0] - pts[1][0] : pts[1][0] - pts[2][0], L = Math.hypot(nx, ny) || 1; return [x + sd * nx / L * w * 0.5, y + sd * ny / L * w * 0.5]; }), sd < 0 ? 6 : 3, 2, ink, s * 7 + (kind === 'leg' ? 3 : 0) + sd); },
  hand: (ctx, x, y, ang, w, col) => { const { g, ink } = ctx; g.fillStyle = col; g.beginPath(); g.arc(x + 3, y - 2, w * 0.55, 0, TAU); g.fill(); brushLine(g, [[x - w * 0.5, y - w * 0.2], [x - w * 0.2, y + w * 0.55], [x + w * 0.5, y + w * 0.3]], 5, 2, ink, 4); },
  foot: (ctx, x, y, s, w) => { const { g, ink, O, view } = ctx; const dir = view === 'side' || view === 'q' ? 1 : s * 0.5; g.fillStyle = O.shoe || '#3a2a22'; g.beginPath(); g.ellipse(x + dir * w * 0.4 + 3, y - w * 0.15, w * 0.8, w * 0.35, 0, 0, TAU); g.fill(); brushLine(g, [[x - w * 0.4, y + w * 0.1], [x + dir * w * 0.6, y + w * 0.2], [x + dir * w * 1.1, y - w * 0.1]], 7, 3, ink, s + 11); },
  face: (ctx, hb) => { const F = faceFrame(ctx, hb, BRUSH.eyeY, 0.19, BRUSH.mouthY); const { g, ink, e } = ctx;
    for (const E of F.eyes) { const r = hb.w * 0.07 * E.k; if (e.eye.happy) { brushLine(g, [[E.x - r * 1.2, F.ey + 3], [E.x, F.ey - r * 0.7], [E.x + r * 1.2, F.ey + 3]], 7, 3, ink, 2); continue; }
      g.fillStyle = ink; g.beginPath(); g.ellipse(E.x + e.eye.look[0] * r * 0.5, F.ey + e.eye.look[1] * r * 0.4, r * (e.eye.small ? 0.5 : 0.7), r * Math.max(0.3, Math.min(1.3, e.eye.open)) * 0.95, 0.15, 0, TAU); g.fill();
      if (e.eye.lid) brushLine(g, [[E.x - r * 1.4, F.ey - r * 0.2], [E.x + r * 1.4, F.ey - r * 0.4]], 6, 3, ink, 5); }
    for (const E of F.eyes) { const b = e.brow, L = hb.w * 0.14 * E.k, y = F.ey - hb.h * 0.12 + b.h * hb.h + (b.asym ? E.s * b.asym * hb.h * 0.5 : 0); brushLine(g, [[E.x - E.s * L * 0.5, y + b.tilt * hb.h * 0.08], [E.x, y - 3], [E.x + E.s * L * 0.5, y - b.tilt * hb.h * 0.04]], E.s < 0 ? 3 : 8, E.s < 0 ? 8 : 3, ink, E.s + 20); }
    const m = e.mouth, x = F.cx, y = F.my, W = hb.w * 0.2 * (1 - F.f * 0.3), c = m.curve * hb.h;
    if (m.type === 'o') { g.fillStyle = '#7a2a2a'; g.beginPath(); g.ellipse(x, y + 4, W * 0.2, hb.h * 0.055, 0, 0, TAU); g.fill(); brushLine(g, [[x - W * 0.2, y], [x, y - hb.h * 0.05], [x + W * 0.2, y + 6]], 4, 6, ink, 9); }
    else if (m.type === 'grin') { g.fillStyle = '#9a3030'; const p = new Path2D(); p.moveTo(x - W * 0.6, y - c * 0.2); p.quadraticCurveTo(x, y + c * 1.4, x + W * 0.6, y - c * 0.2); p.closePath(); g.fill(p); brushLine(g, [[x - W * 0.6, y - c * 0.2], [x, y + c * 0.1], [x + W * 0.6, y - c * 0.2]], 3, 6, ink, 8); }
    else if (m.type === 'grit') { brushLine(g, [[x - W * 0.45, y], [x, y + 2], [x + W * 0.45, y - 1]], 9, 9, ink, 7); }
    else if (m.type === 'smirk') brushLine(g, [[x - W * 0.4, y + 3], [x + W * 0.1, y + 3], [x + W * 0.45, y - hb.h * 0.05]], 3, 7, ink, 6);
    else brushLine(g, [[x - W * 0.45, y - c * 0.2], [x, y + c * 0.7 + (m.type === 'frown' ? -hb.h * 0.03 : 0)], [x + W * 0.45, y - c * 0.2 + (m.type === 'frown' ? hb.h * 0.03 : 0)]], 3, 6, ink, 6);
    if (ctx.view !== 'side') brushLine(g, [[F.cx + F.f * hb.w * 0.12 + 2, (F.ey + F.my) / 2 - 10], [F.cx + F.f * hb.w * 0.12 + 7, (F.ey + F.my) / 2 + 6]], 3, 6, ink, 12);
    if (e.cheeks) { g.save(); g.globalAlpha = 0.3; g.fillStyle = '#e46a5a'; for (const E of F.eyes) { g.beginPath(); g.arc(E.x + E.s * 8, F.ey + hb.h * 0.15, hb.w * 0.08, 0, TAU); g.fill(); } g.restore(); }
    tear(ctx, hb, F); },
};

export const CONCEPTS = [PEG, DROP, DOMINO, LANTERN, PIN, BINO, SOCK, THUMB, PEBBLE, BRUSH];
export const byId = Object.fromEntries(CONCEPTS.map((c) => [c.id, c]));
