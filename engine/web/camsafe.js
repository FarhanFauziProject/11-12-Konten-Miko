// camsafe.js — reusable camera safety system for the Ricks-style card engine (pure math, runs in the browser and in Node).
//
// What it does
//   1. Projects every actor's face (head circle) and body box to normalised screen coordinates (NDC, x,y in [-1,1], y up).
//   2. Checks one camera against the actors and the set: cropped / oversized / missing principal faces, foreground hogs,
//      actors covering a principal face, cameras outside the set box, and (with a collider callback) cameras inside geometry.
//   3. solveComps(): for every composition, tests EVERY frame it covers (keys, drift, arrival spline, shake, handheld)
//      and computes a per-composition correction (pan the look target, dolly back, small FOV nudge, push out of colliders)
//      until the composition is clean. The result is a plain table that story.js applies at load time ("camfix.js").
//
// Card geometry contract (characters/rick.js): units = head radius 100, origin = feet (pose "stand") or seat (pose "sit"),
// head centre at y = -542 (stand) / -287 (sit), card design 600x1000 px drawn at translate(300, 975) scale(sc),
// card height CM = 2.25 m  ->  1 design px = CM / 1000 m.
//
// Usage (story side):
//   actor records may carry { who, x, y, z, s, face: { h, r }, body: { w, h }, principal, sit }
//   comps may carry { subj: ['jagger', ...], macro: true, closeup: true, wipe: true, keep: ['plaque'] }

export const DEFAULTS = {
  aspect: 1080 / 1920,
  safe: { x0: -0.9, x1: 0.9, y0: -0.86, y1: 0.84 },   // NDC safe area for mandatory faces / props
  maxFace: 0.22,          // face diameter / screen height (≈ 39 % of the frame width)
  maxFaceCloseup: 0.32,   // approved reaction close-up
  maxExtraFace: 0.16,     // a non-principal (extra) face may not be bigger than this
  minFace: 0.03,          // a principal smaller than this is "lost"
  extraCrop: 0.085,       // non-principal faces at least this big must not be cut by the frame edge
  hogArea: 0.34,          // a nearer actor covering more than this share of the screen is a foreground hog
  near: 0.35,             // a face closer than this to the lens is always a violation
};

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a) => Math.hypot(a[0], a[1], a[2]);
const norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

/** camera basis matching three.js: lookAt(look) with world up, then rotateZ(roll°). */
export const basis = (cam) => {
  const f = norm(sub(cam.look, cam.pos));
  let r = cross(f, [0, 1, 0]); if (len(r) < 1e-6) r = [1, 0, 0]; r = norm(r);
  const u = cross(r, f), t = (cam.roll || 0) * Math.PI / 180, c = Math.cos(t), s = Math.sin(t);
  return { f, r: add(mul(r, c), mul(u, s)), u: add(mul(r, -s), mul(u, c)) };
};

/** world point -> { x, y (NDC), z (depth, m) }; z <= 0 means behind the lens. */
export const project = (cam, p, B = basis(cam), o = DEFAULTS) => {
  const d = sub(p, cam.pos), z = dot(d, B.f), th = Math.tan(cam.fov * Math.PI / 360);
  return { x: dot(d, B.r) / (z * th * o.aspect), y: dot(d, B.u) / (z * th), z };
};

const DPX = 2.25 / 1000;
/** face sphere + body box of one actor card in world space. */
export const actorGeom = (a) => {
  const s = a.s || 1, sc = (a.face?.sc ?? 1.22) * s, hl = a.sit ? 287 : 542;
  const hy = a.y + hl * sc * DPX, r = 100 * sc * DPX;
  return { head: [a.x, hy, a.z], r, top: hy + r * 1.1, bot: a.sit ? a.y - 0.45 * s : a.y, halfW: 0.34 * s };
};

/** fraction of an NDC ellipse (cx, cy, rx, ry) inside the box. */
const insideFrac = (cx, cy, rx, ry, b) => {
  let n = 0, k = 0;
  for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) {
    if (i * i + j * j > 10) continue; n++;
    const x = cx + rx * i / 3, y = cy + ry * j / 3; if (x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1) k++;
  }
  return k / n;
};
const FULL = { x0: -1, x1: 1, y0: -1, y1: 1 };

/** per-actor screen metrics for one camera. */
export const faceMetrics = (cam, actors, o = DEFAULTS) => {
  const B = basis(cam), th = Math.tan(cam.fov * Math.PI / 360);
  return actors.map((a) => {
    const g = actorGeom(a), p = project(cam, g.head, B, o);
    if (p.z <= 0.05) return { who: a.who, behind: true, z: p.z, vis: 0, size: 0 };
    const ry = g.r / (p.z * th), rx = ry / o.aspect;
    // body box (card plane faces the camera, so width is along the camera right vector)
    const c0 = project(cam, [a.x, g.bot, a.z], B, o), c1 = project(cam, [a.x, g.top, a.z], B, o);
    const hw = g.halfW / (p.z * th * o.aspect);
    const bx0 = Math.max(-1, p.x - hw), bx1 = Math.min(1, p.x + hw), by0 = Math.max(-1, Math.min(c0.y, c1.y)), by1 = Math.min(1, Math.max(c0.y, c1.y));
    const area = bx1 > bx0 && by1 > by0 ? (bx1 - bx0) * (by1 - by0) / 4 : 0;
    return { who: a.who, walking: !!a.walking, x: p.x, y: p.y, z: p.z, rx, ry, size: ry, vis: insideFrac(p.x, p.y, rx, ry, FULL), safe: insideFrac(p.x, p.y, rx, ry, o.safe),
      box: [p.x - hw, Math.min(c0.y, c1.y), p.x + hw, Math.max(c0.y, c1.y)], area };
  });
};

/** principal actors of a composition: explicit comp.subj, else the actor whose face is nearest the look ray. */
export const principals = (comp, cam, actors) => {
  if (comp.macro || comp.wide) return [];
  if (comp.subj) return actors.filter((a) => comp.subj.includes(a.who));
  const B = basis(cam); let best = null, bd = 1e9;
  for (const a of actors) {
    const g = actorGeom(a), d = sub(g.head, cam.pos), z = dot(d, B.f); if (z <= 0.3) continue;
    const off = len(sub(d, mul(B.f, z))) / z; if (off < bd) { bd = off; best = a; }
  }
  return best && bd < 0.45 ? [best] : [];
};

/**
 * check one frame. ctx = { comp, cam, actors, bounds:[x0,y0,z0,x1,y1,z1]?, collide:(pos)=>name|null, keep:[{name, pts:[[x,y,z]...]}] }
 * returns { issues:[{type, who, detail}], faces }
 */
export const checkFrame = (ctx, o = DEFAULTS) => {
  const { comp, cam, actors } = ctx, issues = [];
  const faces = faceMetrics(cam, actors, o), P = new Set(principals(comp, cam, actors).map((a) => a.who));
  const maxF = comp.closeup ? o.maxFaceCloseup : o.maxFace;
  let anyFace = false;
  for (const m of faces) {
    if (m.behind) continue;
    const isP = P.has(m.who);
    if (m.vis > 0.5 && m.size > 0.012) anyFace = true;
    if (m.z < o.near && m.vis > 0) issues.push({ type: 'face_too_close', who: m.who, detail: +m.z.toFixed(2) });
    if (isP && comp.arriving) { /* during the arrival move only presence and size are judged (see below) */ }
    else if (isP) {
      if (m.safe < 0.999) issues.push({ type: m.vis < 0.05 ? 'principal_missing' : 'principal_cropped', who: m.who, detail: +m.safe.toFixed(2), dx: m.x, dy: m.y, rx: m.rx, ry: m.ry });
      if (m.size > maxF) issues.push({ type: 'face_too_big', who: m.who, detail: +m.size.toFixed(3), lim: maxF });
      if (m.size < o.minFace && m.vis > 0.5) issues.push({ type: 'principal_too_small', who: m.who, detail: +m.size.toFixed(3) });
    } else if (!comp.arriving && !m.walking /* an extra walking in/out across the frame edge is an entrance, not a crop */ && m.size >= o.extraCrop && m.vis > 0.04 && m.vis < 0.96) issues.push({ type: 'face_cropped', who: m.who, detail: +m.vis.toFixed(2), dx: m.x, dy: m.y, size: m.size });
    if (!comp.wipe && m.area > o.hogArea && !(isP && m.size <= maxF)) issues.push({ type: 'foreground_hog', who: m.who, detail: +m.area.toFixed(2) });
  }
  // an extra must not dominate the frame (big foreground face of a non-principal)
  if (!comp.macro && !comp.arriving) for (const m of faces) if (!m.behind && !P.has(m.who) && m.vis > 0.3 && m.size > o.maxExtraFace) issues.push({ type: 'extra_too_big', who: m.who, detail: +m.size.toFixed(3) });
  // two heads stacking: a nearer head disc overlapping a farther visible face (reads as a two-headed glitch)
  for (const p of faces) { if (p.behind || p.vis < 0.3 || p.size < 0.06 || (p.walking && !P.has(p.who)) /* an extra walking past behind is a pass-by */) continue;
    for (const q of faces) { if (q === p || q.behind || q.vis < 0.3 || q.z >= p.z - 0.15) continue;
      const dx = (p.x - q.x) / q.rx, dy = (p.y - q.y) / q.ry, d = Math.hypot(dx, dy);
      if (d < 1 + 0.6 * p.size / q.size && d > 0) issues.push({ type: 'heads_overlap', who: p.who, detail: q.who }); } }
  // actor covering a principal's face (nearer card body box contains the face centre)
  for (const p of faces) {
    if (!P.has(p.who) || p.behind || p.vis < 0.3) continue;
    for (const q of faces) {
      if (q === p || q.behind || q.z >= p.z - 0.15) continue;
      if (p.x > q.box[0] && p.x < q.box[2] && p.y > q.box[1] && p.y < q.box[3]) issues.push({ type: 'face_occluded_by_actor', who: p.who, detail: q.who });
    }
  }
  if (comp.arriving) {
    for (const m of faces) if (P.has(m.who) && !m.behind && m.vis > 0.05) { if (m.size > maxF) issues.push({ type: 'face_too_big', who: m.who, detail: +m.size.toFixed(3), lim: maxF }); }
    const IN = comp.inSubj ? new Set(comp.inSubj) : P; // presence late in the move is judged on the incoming subjects only
    if (comp.arrivalT > 0.45 && IN.size && !faces.some((m) => IN.has(m.who) && !m.behind && m.vis > 0.3)) issues.push({ type: 'principal_missing', who: [...IN].join('+'), detail: 0 });
  }
  if (!comp.macro && P.size && !anyFace && !(comp.arriving && (comp.arrivalT <= 0.45 || (comp.inSubj && !comp.inSubj.length)))) issues.push({ type: 'no_face', who: null });
  if (ctx.bounds) {
    const [x0, y0, z0, x1, y1, z1] = ctx.bounds, c = cam.pos;
    if (c[0] < x0 || c[0] > x1 || c[1] < y0 || c[1] > y1 || c[2] < z0 || c[2] > z1) issues.push({ type: 'camera_out_of_set', detail: c.map((v) => +v.toFixed(2)) });
  }
  if (ctx.collide) { const hit = ctx.collide(cam.pos); if (hit) issues.push({ type: 'camera_in_object', detail: hit }); }
  // hero priority: no background extra may read bigger than the principal(s)
  if (!comp.macro && !comp.wide && !comp.arriving && P.size) {
    const pm = Math.max(0, ...faces.filter((m) => P.has(m.who) && !m.behind && m.vis > 0.5).map((m) => m.size));
    for (const m of faces) if (!P.has(m.who) && !m.behind && m.vis > 0.5 && m.size > 0.05 && m.size > pm * 1.1) issues.push({ type: 'hero_priority', who: m.who, detail: +(m.size / Math.max(pm, 1e-3)).toFixed(2) });
  }
  // keep props may not be cut; ACTION READABILITY: story-critical props (comp.need = { name: minSize }) must be fully inside the
  // safe area, big enough (projected size / frame height) and not hidden (ctx.keep[i].occl = blocked fraction from the caller's raycasts)
  const props = [];
  for (const k of ctx.keep || []) {
    if (k.idle) continue; // the object's action is not running on this frame (e.g. between coin tosses)
    const B = basis(cam); let n = 0, inn = 0, x0 = 9, x1 = -9, y0 = 9, y1 = -9, front = 0;
    for (const p of k.pts) { const q = project(cam, p, B, o); n++; if (q.z > 0) { front++; x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); }
      if (q.z > 0 && q.x >= o.safe.x0 && q.x <= o.safe.x1 && q.y >= o.safe.y0 && q.y <= o.safe.y1) inn++; }
    const size = front ? Math.max((y1 - y0) / 2, (x1 - x0) / 2 * o.aspect) : 0, need = comp.need && comp.need[k.name];
    props.push({ name: k.name, box: front ? [x0, y0, x1, y1] : null, size: +size.toFixed(3), inside: +(inn / n).toFixed(2), occl: k.occl ?? 0, need: need ?? null });
    if (comp.arriving) continue;
    // a macro may fill the frame with its action object on purpose: once it is big enough, readability is judged by size and occlusion
    if (inn > 0 && inn < n && !(comp.macro && need != null && size >= need)) issues.push({ type: 'prop_cropped', who: k.name, detail: +(inn / n).toFixed(2) });
    if (need != null) {
      const over = front && x1 > o.safe.x0 && x0 < o.safe.x1 && y1 > o.safe.y0 && y0 < o.safe.y1; // a big object can enclose the frame with every corner outside
      if (inn === 0 && !over) issues.push({ type: 'action_object_missing', who: k.name, detail: 0 });
      else if (size < need) issues.push({ type: 'action_object_small', who: k.name, detail: +size.toFixed(3), lim: need });
      if ((inn > 0 || over) && (k.occl ?? 0) > 0.4) issues.push({ type: 'action_object_occluded', who: k.name, detail: +(k.occl).toFixed(2) });
    }
  }
  if (comp.need && !comp.arriving) for (const name of Object.keys(comp.need)) if (!(ctx.keep || []).some((k) => k.name === name)) issues.push({ type: 'action_object_missing', who: name, detail: 'not visible' });
  return { issues, faces, principals: [...P], props };
};

/**
 * Solve per-composition corrections. evalComp(i, fix) must return the list of { issues, cam } for every frame the
 * composition covers with `fix` applied (the caller owns rendering-free evaluation, colliders and bounds).
 * Returns fixes[i] = { dpos:[x,y,z], dlook:[x,y,z], dfov, iters, left: remaining issue count }.
 */
export const solveComps = (n, evalComp, opts = {}) => {
  const fixes = [], maxIter = opts.maxIter ?? 14, critical = new Set(opts.critical ?? ['principal_cropped', 'principal_missing', 'face_too_big', 'face_too_close', 'face_cropped', 'foreground_hog', 'face_occluded_by_actor', 'camera_in_object', 'camera_out_of_set', 'prop_cropped', 'principal_too_small']);
  for (let i = 0; i < n; i++) {
    let fix = { dpos: [0, 0, 0], dlook: [0, 0, 0], dfov: 0 }, res = evalComp(i, fix), it = 0;
    const count = (r) => r.reduce((s, x) => s + x.issues.filter((q) => critical.has(q.type)).length, 0);
    let bestFix = fix, best = count(res);
    while (best > 0 && it++ < maxIter) {
      const all = res.flatMap((r) => r.issues.map((q) => ({ ...q, cam: r.cam }))).filter((q) => critical.has(q.type));
      const nf = { dpos: [...fix.dpos], dlook: [...fix.dlook], dfov: fix.dfov };
      const pick = (t) => all.filter((q) => q.type === t);
      const cam = res[Math.floor(res.length / 2)].cam, B = basis(cam), dist = len(sub(cam.look, cam.pos)), th = Math.tan(cam.fov * Math.PI / 360);
      const crop = [...pick('principal_cropped'), ...pick('principal_missing'), ...pick('prop_cropped')];
      const big = [...pick('face_too_big'), ...pick('face_too_close'), ...pick('foreground_hog'), ...pick('face_cropped'), ...pick('face_occluded_by_actor')];
      if (crop.length) {
        // pan toward the mean offending face, by the amount the worst one is outside the safe area
        let sx = 0, sy = 0, k = 0;
        for (const q of crop) if (q.dx != null) { const ox = q.dx > 0 ? Math.max(0, q.dx + q.rx - 0.86) : Math.min(0, q.dx - q.rx + 0.86), oy = q.dy > 0 ? Math.max(0, q.dy + q.ry - 0.8) : Math.min(0, q.dy - q.ry + 0.82); sx += ox; sy += oy; k++; }
        if (k) { sx /= k; sy /= k; nf.dlook = add(nf.dlook, add(mul(B.r, sx * 1.15 * dist * th * DEFAULTS.aspect), mul(B.u, sy * 1.15 * dist * th))); }
        if (!k || crop.length > res.length * 0.6) nf.dpos = add(nf.dpos, mul(B.f, -0.18 * dist));   // can't fit by panning: back off
      }
      if (big.length) nf.dpos = add(nf.dpos, mul(B.f, -Math.min(0.9, 0.16 * dist + 0.15)));
      if (pick('camera_in_object').length || pick('camera_out_of_set').length) {
        nf.dpos = add(nf.dpos, mul(B.f, Math.min(0.6, 0.12 * dist + 0.1)));   // push forward, out of the wall/object
        nf.dfov = Math.min(10, nf.dfov + 2.5);                                  // and keep the framing with a little FOV
      }
      const r2 = evalComp(i, nf), c2 = count(r2);
      if (c2 <= best) { best = c2; bestFix = nf; }
      fix = nf; res = r2;
    }
    opts.onDone?.(i, bestFix);
    fixes.push({ ...bestFix, iters: it, left: best });
  }
  return fixes;
};

// ---------- search solver (preferred) ----------
// Parameters per composition: px/py = pan of the look target (fraction of the half-frame), k = dolly factor (distance scale),
// tr/pe = truck/pedestal (metres, moves camera and target together), fov = FOV delta. Cost = weighted issues over EVERY frame
// of the composition + a small penalty for moving away from the authored shot (keeps the cinematic intent).
export const WEIGHTS = { principal_missing: 6, principal_cropped: 3, face_too_big: 3, face_too_close: 6, camera_in_object: 8, camera_out_of_set: 8,
  face_occluded_by_object: 3, face_occluded_by_actor: 2.5, foreground_hog: 3, face_cropped: 1.2, prop_cropped: 2.5, principal_too_small: 1, no_face: 2, extra_too_big: 2.5, heads_overlap: 2,
  hero_priority: 3, action_object_missing: 7, action_object_small: 3, action_object_occluded: 3 };
export const paramsToFix = (comp, v) => {
  const B = basis(comp), d = sub(comp.look, comp.pos), dist = len(d), th = Math.tan(comp.fov * Math.PI / 360), A = DEFAULTS.aspect;
  const pos = add(add(add(comp.look, mul(d, -v.k)), mul(B.r, v.tr)), [0, v.pe, 0]);
  const look = add(add(add(comp.look, mul(B.r, v.tr + v.px * dist * v.k * th * A)), [0, v.pe, 0]), mul(B.u, v.py * dist * v.k * th));
  return { dpos: sub(pos, comp.pos), dlook: sub(look, comp.look), dfov: v.fov };
};
export const solveCompSearch = (comp, evalFix, opts = {}) => {
  const W = { ...WEIGHTS, ...(opts.weights || {}) };
  const cost = (v) => { const res = evalFix(paramsToFix(comp, v)); let c = 0, n = 0;
    for (const r of res) for (const q of r.issues) if (W[q.type]) { c += W[q.type]; n++; }
    const reg = 2.0 * (Math.abs(v.px) + Math.abs(v.py)) + 3.0 * Math.abs(v.k - 1) + 0.8 * (Math.abs(v.tr) + Math.abs(v.pe)) + 0.08 * Math.abs(v.fov);
    return { c: c / Math.max(1, res.length) * 10 + reg, n };
  };
  let v = { px: 0, py: 0, k: 1, tr: 0, pe: 0, fov: 0 }, best = cost(v);
  if (best.n === 0) return { fix: paramsToFix(comp, v), v, left: 0 };
  const steps = { px: 0.2, py: 0.2, k: 0.18, tr: 0.5, pe: 0.3, fov: 4 }, lim = { px: [-0.7, 0.7], py: [-0.6, 0.6], k: [0.7, 2.2], tr: [-1.6, 1.6], pe: [-0.6, 0.9], fov: [-6, 12] };
  // an aimed composition keeps its look point on the object's live world position: only distance, height and lens may change
  if (comp.aim) Object.assign(lim, { px: [0, 0], py: [-0.15, 0.15], tr: [0, 0], pe: [-0.12, 0.12], k: [0.8, 1.6], fov: [-4, 6] });
  for (let round = 0; round < 5; round++) {
    let improved = true, guard = 0;
    while (improved && guard++ < 12) {
      improved = false;
      for (const key of Object.keys(steps)) for (const sgn of [-1, 1]) {
        const t = { ...v, [key]: Math.max(lim[key][0], Math.min(lim[key][1], v[key] + sgn * steps[key])) };
        if (t[key] === v[key]) continue;
        const c = cost(t); if (c.c < best.c - 1e-6) { best = c; v = t; improved = true; }
      }
      if (best.n === 0) break;
    }
    if (best.n === 0) break;
    for (const key of Object.keys(steps)) steps[key] /= 2;
  }
  return { fix: paramsToFix(comp, v), v, left: best.n };
};
