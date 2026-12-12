// petsmart-chewy sets. Floor y = 0. Everything is real 3D geometry (inked by the post pass); only characters are 2D cards.
// Layout (x ranges, z in about [-14, 14]):
//   APT    [-156,-132]  Cohen's small apartment office, 2011 (desk, laptop, poodle bed, rejection-letter wall)
//   WH     [-130, -86]  the pet-website warehouse (racks, conveyor, packing + flowers/portrait station, forklift, roll-up door)
//   STORE  [ -72, -30]  the giant pet superstore (aisles, kibble wall, fish-tank wall, birdseed, checkouts)
//   LOT    [ -30,  14]  its quiet parking lot (cars, carts, light poles, tumbleweed)
//   BOARD  [  28,  54]  glass boardroom high in a tower (long table, chart screen, LOAN pile + ladder, trapdoor, skyline)
//   EXCH   [  66, 114]  stock-exchange floor (bell balcony, giant screens, booths, falling ticker tape)
//   STREET [ 128, 172]  night street for the car analogy (two houses, cousin's garage, car, tow truck, lamps)
import * as THREE from './lib/three.module.js';
import * as P from './paint.js';

export const SETS = [
  { id: 'APT', x: [-156, -132], z: [-6, 6], h: 3.0, c: [-144, 0, 0] },
  { id: 'WH', x: [-130, -86], z: [-14, 14], h: 10, c: [-108, 0, 0] },
  { id: 'STORE', x: [-72, -30], z: [-14, 14], h: 7, c: [-51, 0, 0] },
  { id: 'LOT', x: [-30, 14], z: [-18, 18], h: 40, c: [-8, 0, 0] },
  { id: 'BOARD', x: [28, 54], z: [-8, 8], h: 3.6, c: [41, 0, 0] },
  { id: 'EXCH', x: [66, 114], z: [-14, 14], h: 12, c: [90, 0, 0] },
  { id: 'STREET', x: [128, 172], z: [-16, 16], h: 40, c: [150, 0, 0] },
];

export function buildWorld({ scene, toon, add, box, tbox, M0 }) {
  const world = new THREE.Group(); scene.add(world);
  const cv = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn(g, w, h); return c; };
  const tm = (c, rx = 1, ry = 1) => toon({ map: P.tex(c, rx, ry) });
  const basic = (col) => new THREE.MeshBasicMaterial({ color: col });
  const cyl = (r0, r1, h, n = 18) => new THREE.CylinderGeometry(r0, r1, h, n);
  const sph = (r, a = 16, b = 12) => new THREE.SphereGeometry(r, a, b);
  const grp = (x = 0, y = 0, z = 0, ry = 0, p = world) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; p.add(g); return g; };
  const R = P.rng(2017);
  const glassMat = new THREE.MeshBasicMaterial({ color: '#bfe3f2', transparent: true, opacity: 0.18, depthWrite: false });
  const glass = (w, h, x, y, z, ry = 0, p = world) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), glassMat); m.position.set(x, y, z); m.rotation.y = ry; m.userData.ndSkip = true; m.renderOrder = 3; p.add(m); return m; };

  // ---------- painted textures ----------
  const T = {};
  T.concrete = tm(cv(512, 512, (g) => { g.fillStyle = '#b9b4aa'; g.fillRect(0, 0, 512, 512); const r = P.rng(3); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${90 + r() * 60},${86 + r() * 60},${80 + r() * 50},${0.12 + r() * 0.2})`; g.beginPath(); g.ellipse(r() * 512, r() * 512, 1 + r() * 5, 1 + r() * 4, 0, 0, 7); g.fill(); }
    g.strokeStyle = 'rgba(70,64,58,.55)'; g.lineWidth = 3; g.strokeRect(0, 0, 512, 512); for (let i = 0; i < 5; i++) { g.strokeStyle = 'rgba(60,56,50,.35)'; g.lineWidth = 1.5; g.beginPath(); let x = r() * 512, y = r() * 512; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; g.lineTo(x, y); } g.stroke(); } }), 22, 14);
  T.lino = tm(cv(256, 256, (g) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + j) % 2 ? '#e9e3d4' : '#d4cdb8'; g.fillRect(i * 64, j * 64, 64, 64); } g.strokeStyle = 'rgba(80,70,60,.4)'; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 256); g.moveTo(0, i * 64); g.lineTo(256, i * 64); g.stroke(); }
    const r = P.rng(9); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(90,80,70,${r() * 0.15})`; g.fillRect(r() * 256, r() * 256, 2, 2); } }), 10, 7);
  T.asphalt = tm(cv(512, 512, (g) => { g.fillStyle = '#5d6168'; g.fillRect(0, 0, 512, 512); const r = P.rng(5); for (let i = 0; i < 2600; i++) { const v = 70 + r() * 70; g.fillStyle = `rgba(${v},${v + 3},${v + 8},.5)`; g.fillRect(r() * 512, r() * 512, 2 + r() * 2, 2 + r() * 2); }
    for (let i = 0; i < 4; i++) { g.strokeStyle = 'rgba(30,32,36,.6)'; g.lineWidth = 2; g.beginPath(); let x = r() * 512, y = r() * 512; g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 70; y += (r() - 0.5) * 70; g.lineTo(x, y); } g.stroke(); } }), 12, 12);
  T.carpet = tm(cv(256, 256, (g) => { g.fillStyle = '#4a5a7a'; g.fillRect(0, 0, 256, 256); const r = P.rng(11); for (let i = 0; i < 2000; i++) { g.fillStyle = `rgba(${40 + r() * 50},${60 + r() * 40},${100 + r() * 50},.5)`; g.fillRect(r() * 256, r() * 256, 2, 2); } g.strokeStyle = 'rgba(229,193,88,.35)'; g.lineWidth = 3; for (let i = 0; i < 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 32, 256); g.stroke(); } }), 8, 6);
  T.brick = tm(cv(512, 256, (g) => { g.fillStyle = '#d8cfc0'; g.fillRect(0, 0, 512, 256); const r = P.rng(13); for (let y = 0; y < 8; y++) for (let x = -1; x < 9; x++) { const L = 46 + r() * 10; g.fillStyle = `hsl(${12 + r() * 10},${48 + r() * 10}%,${L}%)`; g.fillRect(x * 64 + (y % 2) * 32 + 2, y * 32 + 2, 60, 28); } }), 1, 1);
  T.siding = (col) => tm(cv(256, 256, (g) => { g.fillStyle = col; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 21) { g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(0, y + 17, 256, 4); g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(0, y, 256, 3); } }), 1, 1);
  T.wallpaper = tm(cv(256, 256, (g) => { g.fillStyle = '#e8dcc2'; g.fillRect(0, 0, 256, 256); g.fillStyle = 'rgba(160,120,80,.25)'; for (let i = 0; i < 256; i += 32) g.fillRect(i, 0, 10, 256); for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.beginPath(); g.arc(i * 32 + 21, j * 32 + 16, 3, 0, 7); g.fill(); } }), 1, 1);
  T.wood = toon({ map: P.tex(P.planks(21)) });
  T.plaster = toon({ map: P.tex(P.plaster(8, 40)) });
  T.grass = toon({ map: P.tex(P.grass(6), 20, 20) });

  const C = (col) => toon({ color: col });
  const Mx = {
    steel: C('#8c96a3'), steelDk: C('#4b5563'), orange: C('#e8772e'), yellow: C('#f2c330'), blue: C('#2f6fb5'), blueDk: C('#23436e'),
    red: C('#c8312f'), redDk: C('#8e2324'), white: C('#f2efe6'), cream: C('#efe3c4'), black: C('#26232a'), brass: C('#c9a24a'),
    green: C('#3f8f5a'), teal: C('#2f8f8a'), wood: C('#8a5a34'), woodLt: C('#c08a54'), cardboard: C('#c99a5c'), cardboardDk: C('#a87e46'),
    leaf: C('#4f8f3a'), leafDk: C('#3a6f2e'), pot: C('#b5653a'), purple: C('#6a3f8a'), pink: C('#e86a8a'), glassBlue: C('#9fd0e8'),
    tire: C('#2a2a2e'), chrome: C('#d6dbe0'), paper: C('#fbf6e8'), skin: C('#f2efe6'), navy: C('#2b3f63'),
  };
  const emis = { warm: basic('#fff1c4'), cold: basic('#e9f6ff'), green: basic('#56e08a'), red: basic('#ff5a4e'), screen: basic('#1b2b44') };

  // sign: canvas text on a plane (3D, inked)
  const sign = (txt, w, h, o = {}) => {
    const c = cv(Math.round(200 * w), Math.round(200 * h), (g, W, H) => {
      g.fillStyle = o.bg ?? '#c8312f'; g.fillRect(0, 0, W, H); if (o.border !== false) { g.strokeStyle = o.bd ?? '#f2efe6'; g.lineWidth = Math.min(W, H) * 0.06; g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, W - g.lineWidth, H - g.lineWidth); }
      g.fillStyle = o.fg ?? '#fbf6e8'; g.textAlign = 'center'; g.textBaseline = 'middle';
      const lines = String(txt).split('\n'); const fs = o.fs ?? Math.min(H / (lines.length * 1.25), W / (Math.max(...lines.map((l) => l.length)) * 0.62));
      g.font = `bold ${fs}px ${o.font ?? 'sans-serif'}`; lines.forEach((l, i) => g.fillText(l, W / 2, H / 2 + (i - (lines.length - 1) / 2) * fs * 1.15));
    });
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.06), [Mx.black, Mx.black, Mx.black, Mx.black, toon({ map: P.tex(c) }), Mx.black]);
    m.castShadow = true; m.receiveShadow = true; return m;
  };
  const place = (o, x, y, z, ry = 0, p = world) => { o.position.set(x, y, z); o.rotation.y = ry; p.add(o); return o; };

  // ---------- reusable props ----------
  const kibbleTex = (col, txt) => tm(cv(128, 192, (g) => { g.fillStyle = col; g.fillRect(0, 0, 128, 192); g.fillStyle = '#fbf6e8'; g.beginPath(); g.arc(64, 80, 34, 0, 7); g.fill(); g.fillStyle = '#6b3a22';
    g.beginPath(); g.ellipse(64, 88, 13, 11, 0, 0, 7); g.fill(); for (const [dx, dy] of [[-15, -12], [-5, -19], [5, -19], [15, -12]]) { g.beginPath(); g.ellipse(64 + dx, 80 + dy, 5, 6, 0, 0, 7); g.fill(); }
    g.fillStyle = '#26232a'; g.font = 'bold 26px sans-serif'; g.textAlign = 'center'; g.fillText(txt, 64, 160); }));
  const BAGS = [kibbleTex('#e9a23b', '40 LB'), kibbleTex('#2f8f8a', 'CAT'), kibbleTex('#c8312f', 'DOG'), kibbleTex('#6a3f8a', 'PUPPY'), kibbleTex('#3f8f5a', 'SEED')];
  const bagGeo = (() => { const g = new THREE.CylinderGeometry(0.22, 0.26, 0.62, 10, 1); g.scale(1, 1, 0.45); return g; })();
  const bag = (x, y, z, ry, k, p = world, s = 1) => { const m = add(bagGeo, [BAGS[k % BAGS.length], BAGS[k % BAGS.length], Mx.cream], x, y + 0.31 * s, z, p); m.rotation.y = ry; m.scale.setScalar(s); return m; };
  const tapeTex = tm(cv(128, 128, (g) => { g.fillStyle = '#c99a5c'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#2f6fb5'; g.fillRect(52, 0, 24, 128); g.fillStyle = 'rgba(80,50,20,.25)'; for (let i = 0; i < 40; i++) g.fillRect(Math.random() * 128, Math.random() * 128, 6, 1); }));
  const cbox = (w, h, d, x, y, z, ry = 0, p = world) => { const m = add(box(w, h, d), [Mx.cardboard, Mx.cardboard, tapeTex, Mx.cardboardDk, Mx.cardboard, Mx.cardboardDk], x, y + h / 2, z, p); m.rotation.y = ry; return m; };
  const plant = (x, z, h = 1.2, p = world, y = 0) => { const g = grp(x, y, z, 0, p); add(cyl(0.22, 0.17, 0.4), Mx.pot, 0, 0.2, 0, g); for (let i = 0; i < 7; i++) { const l = add(sph(0.2, 8, 6), i % 2 ? Mx.leaf : Mx.leafDk, Math.cos(i) * 0.18, 0.5 + (i / 7) * h * 0.7, Math.sin(i * 1.7) * 0.18, g); l.scale.set(0.8, 1.5, 0.5); l.rotation.z = Math.cos(i) * 0.6; } return g; };
  const chair = (x, z, ry, p = world, col = Mx.black) => { const g = grp(x, 0, z, ry, p); add(box(0.5, 0.08, 0.5), col, 0, 0.48, 0, g); add(box(0.5, 0.6, 0.07), col, 0, 0.82, -0.22, g); add(cyl(0.03, 0.03, 0.44, 6), Mx.chrome, 0, 0.23, 0, g); add(cyl(0.28, 0.28, 0.04, 10), Mx.chrome, 0, 0.03, 0, g); return g; };
  const lampHang = (x, y, z, p = world, len = 1.2) => { add(cyl(0.015, 0.015, len, 4), Mx.black, x, y - len / 2, z, p, { cast: false }); const s = add(new THREE.ConeGeometry(0.4, 0.35, 14, 1, true), Mx.steelDk, x, y - len - 0.1, z, p, { cast: false }); add(sph(0.12, 8, 6), emis.warm, x, y - len - 0.22, z, p, { cast: false }); return s; };
  const car = (x, z, ry, col, p = world) => { const g = grp(x, 0, z, ry, p); const body = C(col);
    add(tbox(4.2, 0.8, 1.8, 2), body, 0, 0.62, 0, g); add(tbox(2.3, 0.65, 1.6, 2), body, -0.2, 1.33, 0, g);
    for (const s of [-1, 1]) { glass(2.0, 0.5, -0.2, 1.33, s * 0.81, 0, g); } glass(1.5, 0.5, 0.96, 1.33, 0, Math.PI / 2, g).rotation.x = 0;
    add(box(0.05, 0.5, 1.4), Mx.glassBlue, 0.96, 1.33, 0, g); add(box(0.05, 0.5, 1.4), Mx.glassBlue, -1.36, 1.33, 0, g);
    for (const sx of [-1.35, 1.35]) for (const sz of [-0.9, 0.9]) { const w = add(cyl(0.36, 0.36, 0.26, 16), Mx.tire, sx, 0.36, sz, g); w.rotation.x = Math.PI / 2; const hb = add(cyl(0.18, 0.18, 0.28, 10), Mx.chrome, sx, 0.36, sz, g); hb.rotation.x = Math.PI / 2; }
    for (const s of [-1, 1]) { add(box(0.06, 0.18, 0.34), emis.warm, 2.1, 0.75, s * 0.62, g); add(box(0.06, 0.16, 0.3), emis.red, -2.1, 0.75, s * 0.62, g); }
    add(box(0.1, 0.16, 1.7), Mx.chrome, 2.12, 0.4, 0, g); add(box(0.1, 0.16, 1.7), Mx.chrome, -2.12, 0.4, 0, g); return g; };
  const tree = (x, z, h = 5, p = world) => { const g = grp(x, 0, z, 0, p); add(cyl(0.2, 0.28, h * 0.5, 8), Mx.wood, 0, h * 0.25, 0, g); for (let i = 0; i < 5; i++) { const b = add(sph(h * 0.22, 10, 8), i % 2 ? Mx.leaf : Mx.leafDk, Math.cos(i * 1.3) * h * 0.14, h * 0.55 + (i % 3) * h * 0.1, Math.sin(i * 1.3) * h * 0.14, g); b.scale.y = 0.85; } return g; };
  const paperStack = (x, y, z, n, p = world, ry = 0) => { const g = grp(x, y, z, ry, p); for (let i = 0; i < n; i++) { const s = add(box(0.3, 0.012, 0.4), Mx.paper, (R() - 0.5) * 0.03, i * 0.014 + 0.006, (R() - 0.5) * 0.03, g, { cast: i === n - 1 }); s.rotation.y = (R() - 0.5) * 0.2; } return g; };

  const H = {}; // handles for per-frame state

  // ================= APT x∈[-156,-132] (room is x∈[-150,-138], z∈[-6,6]) =================
  {
    const ox = -144, g = grp(ox, 0, 0);
    add(tbox(12, 0.1, 12, 2), T.wood, 0, -0.05, 0, g, { cast: false });
    for (const [w, x, z, ry] of [[12, 0, -6, 0], [12, -6, 0, Math.PI / 2]]) { const wall = add(tbox(w, 3, 0.2, 2), T.wallpaper, x, 1.5, z, g); wall.rotation.y = ry; }
    add(tbox(12, 0.18, 0.24, 2), Mx.wood, 0, 0.09, -5.86, g); add(tbox(0.24, 0.18, 12, 2), Mx.wood, -5.86, 0.09, 0, g);
    // window with city view (back wall)
    add(box(2.6, 1.7, 0.1), Mx.white, 2.4, 1.75, -5.86, g); add(box(2.4, 1.5, 0.05), C('#9fd3f0'), 2.4, 1.75, -5.82, g);
    for (let i = 0; i < 6; i++) add(box(0.3 + R() * 0.3, 0.3 + R() * 0.8, 0.02), C(['#7a8aa6', '#8fa0bb', '#6b7a96'][i % 3]), 1.4 + i * 0.38, 1.1 + R() * 0.3, -5.79, g, { cast: false });
    add(box(0.06, 1.5, 0.08), Mx.white, 2.4, 1.75, -5.78, g); add(box(2.4, 0.06, 0.08), Mx.white, 2.4, 1.75, -5.78, g);
    for (const s of [-1, 1]) add(box(0.5, 2.0, 0.06), Mx.teal, 2.4 + s * 1.5, 1.8, -5.76, g);
    // desk + laptop + lamp + mug + notebook
    add(box(2.2, 0.08, 0.9), Mx.woodLt, -1.2, 0.76, -5.2, g); for (const sx of [-1, 1]) add(box(0.08, 0.76, 0.8), Mx.woodLt, -1.2 + sx * 1.0, 0.38, -5.2, g);
    const lap = grp(-1.4, 0.8, -5.2, 0, g); add(box(0.5, 0.02, 0.34), Mx.steel, 0, 0.01, 0, lap); const scr = add(box(0.5, 0.34, 0.02), Mx.steelDk, 0, 0.18, -0.17, lap); scr.rotation.x = -0.2;
    H.aptScreen = add(new THREE.PlaneGeometry(0.44, 0.28), basic('#7cc4ff'), 0, 0.18, -0.155, lap, { cast: false }); H.aptScreen.rotation.x = -0.2;
    add(cyl(0.05, 0.04, 0.1), Mx.red, -0.6, 0.85, -5.0, g); paperStack(-0.4, 0.8, -5.3, 6, g);
    const dl = grp(-2.0, 0.8, -5.4, 0, g); add(cyl(0.08, 0.1, 0.03), Mx.black, 0, 0.015, 0, dl); add(cyl(0.012, 0.012, 0.45, 5), Mx.black, 0, 0.24, 0, dl); add(new THREE.ConeGeometry(0.12, 0.14, 10, 1, true), Mx.yellow, 0.05, 0.46, 0, dl); add(sph(0.04, 6, 6), emis.warm, 0.05, 0.42, 0, dl);
    chair(-1.2, -4.4, Math.PI, g, Mx.blueDk);
    // poodle bed + bowl
    const bed = add(new THREE.TorusGeometry(0.4, 0.14, 8, 18), Mx.pink, 2.6, 0.14, -3.6, g); bed.rotation.x = Math.PI / 2; add(cyl(0.38, 0.38, 0.06, 16), Mx.cream, 2.6, 0.06, -3.6, g);
    add(cyl(0.16, 0.12, 0.08, 14), Mx.blue, 1.8, 0.04, -3.2, g); add(cyl(0.13, 0.13, 0.02, 12), C('#b9741e'), 1.8, 0.08, -3.2, g);
    // the rejection-letter wall (side wall x=-6): letters appear one by one (H.letters, state 0..1)
    H.letters = []; const letTex = tm(cv(96, 128, (g2) => { g2.fillStyle = '#fbf6e8'; g2.fillRect(0, 0, 96, 128); g2.fillStyle = '#8a8a9a'; for (let i = 0; i < 7; i++) g2.fillRect(12, 30 + i * 12, 60 + (i % 2) * 12, 4); g2.fillStyle = '#c8312f'; g2.font = 'bold 22px sans-serif'; g2.save(); g2.translate(48, 72); g2.rotate(-0.4); g2.textAlign = 'center'; g2.fillText('NO', 0, 8); g2.restore(); }));
    for (let i = 0; i < 104; i++) { const col = i % 13, row = (i / 13) | 0; const m = add(box(0.02, 0.27, 0.21), [Mx.paper, Mx.paper, Mx.paper, Mx.paper, Mx.paper, Mx.paper], -5.86, 0.75 + row * 0.27 + (R() - 0.5) * 0.04, -4.7 + col * 0.3 + (R() - 0.5) * 0.05, g, { cast: false });
      m.material = [letTex, letTex, Mx.paper, Mx.paper, Mx.paper, Mx.paper]; m.rotation.x = (R() - 0.5) * 0.2; H.letters.push(m); }
    H.aptSign = place(sign('INVESTORS\nWHO SAID NO', 1.6, 0.42, { bg: '#26304d' }), -5.8, 2.85, -2.75, Math.PI / 2, g);
    // boxes being packed on the floor + a stack by the door
    for (let i = 0; i < 6; i++) cbox(0.6, 0.45, 0.45, -4.9 + (i % 2) * 0.65, 0.45 * ((i / 2) | 0), 3.0, 0, g);
    cbox(0.7, 0.5, 0.5, 1.2, 0, -1.4, 0.4, g); bag(1.9, 0, -1.2, 0.6, 0, g, 1);
    plant(5.0, -5.2, 1.3, g); add(box(0.9, 2.0, 0.08), Mx.wood, -5.84, 1.0, 4.4, g).rotation.y = Math.PI / 2; add(sph(0.05, 6, 6), Mx.brass, -5.76, 1.0, 4.0, g);
    // bookshelf
    add(box(1.4, 1.8, 0.35), Mx.woodLt, -4.0, 0.9, -5.6, g); for (let s = 0; s < 4; s++) for (let b = 0; b < 8; b++) add(box(0.12, 0.3, 0.24), C(['#c8312f', '#2f6fb5', '#f2c330', '#3f8f5a', '#6a3f8a'][(b + s) % 5]), -4.55 + b * 0.15, 0.25 + s * 0.44, -5.55, g, { cast: false });
    add(tbox(12, 0.12, 12, 2), C('#f4efe2'), 0, 3.06, 0, g, { cast: false });
    lampHang(0, 3, -1, g, 0.6);
    H.aptRoom = g;
  }

  // ================= WAREHOUSE x∈[-130,-86] =================
  {
    const ox = -108, g = grp(ox, 0, 0);
    add(tbox(44, 0.1, 28, 2), T.concrete, 0, -0.05, 0, g, { cast: false });
    for (const z of [-3, 3]) add(box(44, 0.01, 0.12), Mx.yellow, 0, 0.005, z, g, { cast: false });
    const wallM = T.siding('#d9dde2');
    add(tbox(44, 10, 0.3, 4), wallM, 0, 5, -14, g); add(tbox(0.3, 10, 28, 4), wallM, -22, 5, 0, g);
    // roll-up door with daylight on the back wall
    add(box(6, 5, 0.1), basic('#fff4d6'), 10, 2.5, -13.8, g, { cast: false }); add(box(6.4, 0.4, 0.4), Mx.steelDk, 10, 5.1, -13.8, g);
    for (let i = 0; i < 6; i++) add(box(6, 0.12, 0.12), Mx.steel, 10, 5.4 + i * 0.16, -13.75, g);
    // roof trusses + skylights + hanging lights
    for (let x = -20; x <= 20; x += 5) { add(box(0.3, 0.5, 28), Mx.steelDk, x, 9.6, 0, g, { cast: false }); for (const z of [-7, 7]) lampHang(x + 2.5, 9.4, z, g, 1.6); }
    // pallet racks: 3 rows, 4 levels, boxes and kibble bags
    H.boxes = [];
    for (const z of [-11, -6.5]) for (let x = -19; x <= 19; x += 4.2) {
      if (Math.abs(x - 10) < 2.5) continue;
      const r = grp(x, 0, z, 0, g);
      for (const sx of [-1.95, 1.95]) for (const sz of [-0.55, 0.55]) add(box(0.1, 6.2, 0.1), Mx.blue, sx, 3.1, sz, r);
      for (let lv = 0; lv < 4; lv++) { const y = 0.25 + lv * 1.5; for (const sz of [-0.55, 0.55]) add(box(4.0, 0.12, 0.08), Mx.orange, 0, y, sz, r);
        add(box(3.9, 0.05, 1.1), Mx.woodLt, 0, y + 0.08, 0, r, { cast: false });
        for (let k = 0; k < 5; k++) { if (R() < 0.18) continue; if ((k + lv) % 3 === 0) bag(-1.6 + k * 0.8, y + 0.1, 0, 0, (k + lv) % 5, r, 1.1); else H.boxes.push(cbox(0.65, 0.5 + R() * 0.4, 0.8, -1.6 + k * 0.8, y + 0.1, 0, (R() - 0.5) * 0.15, r)); } }
    }
    // conveyor belt along z=2 with moving boxes
    const belt = grp(0, 0, 1.8, 0, g); add(box(30, 0.12, 1.0), Mx.black, 0, 0.9, 0, belt); for (let x = -15; x <= 15; x += 1) add(cyl(0.06, 0.06, 1.0, 8), Mx.steel, x, 0.84, 0, belt).rotation.x = Math.PI / 2;
    for (const s of [-1, 1]) add(box(30, 0.15, 0.06), Mx.yellow, 0, 1.0, s * 0.52, belt); for (let x = -14; x <= 14; x += 3.5) for (const s of [-1, 1]) add(box(0.1, 0.84, 0.1), Mx.steelDk, x, 0.42, s * 0.45, belt);
    H.beltBoxes = []; for (let i = 0; i < 12; i++) H.beltBoxes.push(cbox(0.6, 0.42, 0.5, -15 + i * 2.6, 0.96, 0, 0, belt)); H.belt = belt;
    // packing stations (flowers + portrait station at x=-6)
    for (const x of [-12, -6, 0, 6]) { const t = grp(x, 0, 5.2, 0, g); add(box(2.4, 0.08, 1.0), Mx.woodLt, 0, 0.9, 0, t); for (const sx of [-1.1, 1.1]) add(box(0.08, 0.9, 0.9), Mx.steelDk, sx, 0.45, 0, t);
      add(cyl(0.12, 0.12, 0.5, 10), Mx.brass, 0.8, 1.2, -0.3, t).rotation.z = Math.PI / 2; cbox(0.6, 0.4, 0.5, -0.5, 0.94, 0, 0.2, t); paperStack(0.4, 0.94, 0.2, 4, t); }
    const fl = grp(-6, 0.94, 5.4, 0, g); add(cyl(0.12, 0.09, 0.24, 10), Mx.glassBlue, 0.3, 0.12, 0, fl); for (let i = 0; i < 7; i++) { add(cyl(0.008, 0.008, 0.4, 4), Mx.leafDk, 0.3, 0.38, 0, fl); add(sph(0.06, 8, 6), [Mx.pink, Mx.yellow, Mx.red, Mx.white][i % 4], 0.3 + Math.cos(i) * 0.09, 0.56 + (i % 3) * 0.03, Math.sin(i) * 0.09, fl); }
    const fr = grp(-6.7, 0.94, 5.3, 0.3, g); add(box(0.5, 0.62, 0.05), Mx.brass, 0, 0.36, 0, fr); add(box(0.4, 0.5, 0.06), tm(cv(80, 100, (c2) => { c2.fillStyle = '#f3e6c8'; c2.fillRect(0, 0, 80, 100); c2.fillStyle = '#8a8a8a'; c2.beginPath(); c2.ellipse(40, 56, 20, 17, 0, 0, 7); c2.fill(); c2.beginPath(); c2.moveTo(24, 48); c2.lineTo(28, 28); c2.lineTo(36, 42); c2.moveTo(56, 48); c2.lineTo(52, 28); c2.lineTo(44, 42); c2.fill(); c2.fillStyle = '#2b1f1c'; c2.fillRect(31, 52, 4, 4); c2.fillRect(45, 52, 4, 4); })), 0, 0.36, 0.01, fr);
    H.cardSign = place(sign('HANDWRITTEN\nCARD WITH\nEVERY BOX', 1.5, 0.7, { bg: '#2f6fb5' }), -6, 2.5, 3.9, 0, g);
    // shipped-today counter board
    H.counterCan = cv(512, 192, () => {}); H.counterTex = P.tex(H.counterCan);
    const cb = add(box(5.2, 1.9, 0.1), [Mx.black, Mx.black, Mx.black, Mx.black, toon({ map: H.counterTex, emissive: '#ffffff', emissiveMap: H.counterTex, emissiveIntensity: 0.4 }), Mx.black], -4, 8.0, -13.7, g);
    // forklift
    const fk = grp(-15, 0, 8, -0.6, g); H.forklift = fk; add(tbox(1.4, 1.0, 2.2, 2), Mx.yellow, 0, 0.75, 0, fk); add(box(1.3, 0.1, 1.4), Mx.black, 0, 2.3, 0.2, fk); for (const s of [-1, 1]) add(box(0.08, 1.6, 0.08), Mx.black, s * 0.6, 1.5, -0.4 + 0.6, fk);
    for (const s of [-1, 1]) for (const zz of [-0.8, 0.8]) { const w = add(cyl(0.3, 0.3, 0.22, 14), Mx.tire, s * 0.75, 0.3, zz, fk); w.rotation.z = Math.PI / 2; }
    for (const s of [-1, 1]) add(box(0.12, 2.4, 0.12), Mx.steelDk, s * 0.4, 1.2, 1.25, fk); for (const s of [-1, 1]) add(box(0.12, 0.06, 1.1), Mx.steelDk, s * 0.35, 0.15, 1.8, fk);
    cbox(1.0, 0.8, 1.0, 0, 0.18, 1.8, 0, fk);
    // pallets of boxes on the floor (grow with the business): H.floorStacks
    H.floorStacks = []; for (let i = 0; i < 10; i++) { const st = grp(-18 + (i % 5) * 4, 0, 10.5 - ((i / 5) | 0) * 2.6, 0, g); add(box(1.2, 0.14, 1.0), Mx.woodLt, 0, 0.07, 0, st); for (let k = 0; k < 6; k++) cbox(0.55, 0.42, 0.45, ((k % 2) - 0.5) * 0.58, 0.14 + 0.42 * ((k / 2) | 0), 0, 0, st); H.floorStacks.push(st); }
    H.whSign = place(sign('PET WEBSITE\nFULFILLMENT', 4.0, 1.4, { bg: '#2f6fb5' }), 0, 7.6, -13.8, 0, g);
    place(sign('SAFETY FIRST\nDAYS WITHOUT\nA LOOSE HAMSTER: 212', 2.4, 1.2, { bg: '#3f8f5a' }), -21.8, 3.2, 4, Math.PI / 2, g);
    H.whRoom = g;
  }

  // ================= STORE x∈[-72,-30], facade at x=-30 facing +x =================
  {
    const ox = -51, g = grp(ox, 0, 0);
    add(tbox(42, 0.1, 28, 2), T.lino, 0, -0.05, 0, g, { cast: false });
    const wallM = T.siding('#efe6d2');
    add(tbox(42, 7, 0.3, 4), wallM, 0, 3.5, -14, g); add(tbox(42, 7, 0.3, 4), wallM, 0, 3.5, 14, g); add(tbox(0.3, 7, 28, 4), wallM, -21, 3.5, 0, g);
    // front wall with glass doors (x=+21), facade outside
    for (const z of [-9, 9]) add(tbox(0.4, 7, 10, 4), T.brick, 21, 3.5, z, g);
    add(tbox(0.4, 2.6, 8, 4), T.brick, 21, 5.7, 0, g); for (const z of [-3.9, -1.3, 1.3, 3.9]) add(box(0.25, 4.4, 0.12), Mx.steelDk, 21, 2.2, z, g); glass(8, 4.4, 21.05, 2.2, 0, Math.PI / 2, g);
    add(box(0.8, 0.5, 30), Mx.red, 21.4, 7.3, 0, g); H.storeSign = place(sign('PET SUPERSTORE', 12, 1.8, { bg: '#c8312f' }), 21.65, 8.7, 0, Math.PI / 2, g);
    H.storeEst = place(sign('EST. 1986 · PHOENIX\nformerly "PetFood Warehouse"', 6, 1.0, { bg: '#f2efe6', fg: '#26232a', bd: '#c8312f' }), 21.65, 6.0, -8.5, Math.PI / 2, g);
    add(box(2.2, 0.4, 32), Mx.redDk, 21.4, 7.9, 0, g);
    // ceiling grid + lights
    for (let x = -18; x <= 18; x += 6) for (let z = -10; z <= 10; z += 5) add(box(2.4, 0.08, 0.5), emis.cold, x, 6.9, z, g, { cast: false });
    // aisles of shelves (kibble/bird seed), hanging aisle signs
    const AIS = ['DOG', 'CAT', 'BIRD', 'SMALL PETS', 'AQUA'];
    for (let a = 0; a < 4; a++) { const z = -10 + a * 4.6; const sh = grp(-4, 0, z, 0, g);
      add(box(22, 2.4, 0.2), Mx.white, 0, 1.2, 0, sh); for (let lv = 0; lv < 4; lv++) for (const s of [-1, 1]) { add(box(22, 0.06, 0.55), Mx.steel, 0, 0.3 + lv * 0.62, s * 0.37, sh, { cast: false });
        for (let k = 0; k < 18; k++) { if (R() < 0.08) continue; bag(-10.5 + k * 1.22 + (R() - 0.5) * 0.2, 0.33 + lv * 0.62, s * 0.4, s > 0 ? 0 : Math.PI, (a * 2 + lv + k) % 5, sh, 0.8); } }
      add(box(0.22, 2.6, 1.2), Mx.red, 11.1, 1.3, 0, sh); add(box(0.22, 2.6, 1.2), Mx.red, -11.1, 1.3, 0, sh);
      place(sign(AIS[a], 2.2, 0.55, { bg: ['#c8312f', '#2f8f8a', '#3f8f5a', '#6a3f8a'][a] }), 6, 5.2, z, Math.PI / 2, g); add(cyl(0.01, 0.01, 1.4, 4), Mx.black, 6, 6.2, z, g, { cast: false }); }
    // fish-tank wall (back wall x=-21): a grid of glowing tanks with real 3D fish
    H.fish = [];
    for (let i = 0; i < 5; i++) for (let j = 0; j < 3; j++) { const z = -11 + i * 5.5, y = 0.9 + j * 1.6;
      add(box(0.9, 1.4, 4.6), Mx.black, -20.4, y + 0.65, z, g); const w = add(box(0.7, 1.2, 4.4), toon({ color: '#5fb3d6', emissive: '#1d5a7a', emissiveIntensity: 0.4 }), -20.3, y + 0.65, z, g, { cast: false });
      for (let k = 0; k < 4; k++) { const f = grp(-19.98, y + 0.3 + R() * 0.8, z + (R() - 0.5) * 3.6, 0, g); add(sph(0.11, 8, 6), [Mx.orange, Mx.yellow, Mx.pink, Mx.blue][k % 4], 0, 0, 0, f).scale.set(1.6, 1, 0.5); const tl = add(new THREE.ConeGeometry(0.08, 0.14, 4), [Mx.orange, Mx.yellow, Mx.pink, Mx.blue][k % 4], -0.2, 0, 0, f); tl.rotation.z = Math.PI / 2; f.rotation.y = -Math.PI / 2; f.userData.z0 = f.position.z; f.userData.ph = R() * 6; H.fish.push(f); } }
    place(sign('FISH TANKS\nTALLER THAN YOUR CAR', 3.6, 0.9, { bg: '#2f6fb5' }), -20.2, 5.9, 0, Math.PI / 2, g);
    // birdseed pyramid + checkout lanes near the door
    for (let i = 0; i < 4; i++) for (let k = 0; k <= 3 - i; k++) bag(9 + k * 0.5 + i * 0.25, i * 0.5, -12.4, 0.3, 4, g, 0.8);
    for (const z of [6, 9.5]) { const ck = grp(15, 0, z, 0, g); add(box(3, 0.95, 0.9), Mx.red, 0, 0.47, 0, ck); add(box(3, 0.05, 0.9), Mx.steel, 0, 0.97, 0, ck); add(box(0.5, 0.4, 0.4), Mx.black, 0.9, 1.2, 0, ck); add(box(0.4, 0.3, 0.05), basic('#56e08a'), 0.9, 1.35, 0.2, ck, { cast: false }); add(cyl(0.04, 0.04, 2.2, 6), Mx.steel, -1.4, 1.1, 0, ck); place(sign(z > 7 ? '1' : '2', 0.5, 0.5, { bg: '#f2c330', fg: '#26232a' }), -1.4, 2.4, 0, Math.PI / 2, ck); }
    // shopping carts
    const cart = (x, z, ry, p = g) => { const c = grp(x, 0, z, ry, p); add(box(0.9, 0.5, 0.55), Mx.chrome, 0, 0.85, 0, c); add(box(0.06, 0.06, 0.6), Mx.red, -0.55, 1.1, 0, c); for (const sx of [-0.35, 0.35]) for (const sz of [-0.22, 0.22]) add(sph(0.06, 6, 6), Mx.black, sx, 0.08, sz, c); add(box(0.06, 0.6, 0.06), Mx.chrome, -0.4, 0.4, 0, c); return c; };
    for (let i = 0; i < 4; i++) cart(17.5 - i * 0.35, -11.5, Math.PI);
    H.storeCart = cart; plant(19.6, 12.6, 1.6, g); plant(19.6, -12.6, 1.6, g);
    H.storeRoom = g;
  }

  // ================= LOT x∈[-30,14] (outside the store front) =================
  {
    const g = grp(-8, 0, 0);
    add(tbox(44, 0.1, 40, 2), T.asphalt, 0, -0.05, 0, g, { cast: false });
    add(box(3, 0.16, 40), C('#c9c3b5'), -20.5, 0.08, 0, g);
    for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) add(box(4.8, 0.01, 0.1), Mx.white, -11 + r * 11, 0.006, -16 + i * 3.8, g, { cast: false });
    // a handful of cars (quiet), light poles, cart corral, curb islands with trees
    H.lotCars = [car(-11, -8.4, Math.PI / 2, '#c0392b', g), car(0, 3, -Math.PI / 2, '#2f6fb5', g), car(11, -12.2, Math.PI / 2, '#f2c330', g)];
    H.lotCarsBusy = []; for (let i = 0; i < 12; i++) { const c = car(-11 + (i % 3) * 11, -16 + ((i / 3) | 0) * 7.6 + 1.9, (i % 2 ? 1 : -1) * Math.PI / 2, ['#3f8f5a', '#6a3f8a', '#e8772e', '#f2efe6', '#26232a', '#9fd0e8'][i % 6], g); H.lotCarsBusy.push(c); }
    for (const z of [-12, 0, 12]) for (const x of [-5.5, 5.5]) { add(cyl(0.1, 0.12, 8, 8), Mx.steelDk, x, 4, z, g); add(box(1.4, 0.2, 0.5), Mx.steelDk, x, 8, z, g); add(box(1.2, 0.06, 0.4), emis.warm, x, 7.88, z, g, { cast: false }); }
    const corr = grp(4, 0, 14, 0, g); for (const s of [-1, 1]) add(box(4, 0.06, 0.06), Mx.chrome, 0, 1.0, s * 0.6, corr); for (let i = 0; i < 4; i++) { const c = grp(-1.5 + i * 0.4, 0, 0, Math.PI, corr); add(box(0.9, 0.5, 0.55), Mx.chrome, 0, 0.85, 0, c); add(box(0.06, 0.06, 0.6), Mx.red, -0.55, 1.1, 0, c); }
    for (const z of [-17, 17]) { add(box(30, 0.2, 1.4), C('#c9c3b5'), 2, 0.1, z, g); for (let x = -10; x <= 14; x += 6) tree(x, z, 4.5 + R(), g); }
    // tumbleweed (3D, rolls across the empty lot)
    const tw = grp(0, 0.5, 0, 0, g); for (let i = 0; i < 9; i++) { const t = add(new THREE.TorusGeometry(0.42, 0.03, 4, 14), C('#b08a4a'), 0, 0, 0, tw); t.rotation.set(R() * 3, R() * 3, R() * 3); } H.tumble = tw;
    // far: road, desert hills, sun
    add(box(400, 0.02, 10), C('#4b4f56'), 0, 0.01, 26, g, { cast: false }); for (let x = -190; x < 200; x += 8) add(box(3, 0.02, 0.2), Mx.yellow, x, 0.02, 26, g, { cast: false });
    for (let i = 0; i < 9; i++) { const h = add(sph(30 + R() * 30, 16, 8), C(i % 2 ? '#d9b07a' : '#caa06a'), (R() - 0.5) * 300, -14, 90 + R() * 60, g, { cast: false }); h.scale.y = 0.5; }
    for (let i = 0; i < 6; i++) { const cc = grp(-20 + i * 9, 0, 33 + R() * 6, 0, g); add(cyl(0.3, 0.35, 3.2, 8), Mx.green, 0, 1.6, 0, cc); for (const s of [-1, 1]) { add(cyl(0.2, 0.2, 1.2, 8), Mx.green, s * 0.6, 2, 0, cc); add(box(0.6, 0.3, 0.3), Mx.green, s * 0.35, 1.5, 0, cc); } }
    H.lotSign = place(sign('PARKING\nPLENTY OF IT', 1.8, 0.9, { bg: '#2f6fb5' }), 8, 2.2, 15.5, Math.PI, g); add(cyl(0.05, 0.05, 1.8, 6), Mx.steelDk, 8, 0.9, 15.6, g);
    H.lot = g;
  }

  // ================= BOARDROOM x∈[28,54], floor y=0, glass walls, skyline far =================
  {
    const ox = 41, g = grp(ox, 0, 0);
    add(tbox(26, 0.1, 16, 2), T.carpet, 0, -0.05, 0, g, { cast: false });
    add(tbox(26, 0.2, 16, 4), basic('#e9e6df'), 0, 3.7, 0, g, { cast: false });
    add(tbox(26, 3.6, 0.3, 4), T.plaster, 0, 1.8, -8, g); add(tbox(0.3, 3.6, 16, 4), T.plaster, -13, 1.8, 0, g);
    add(tbox(0.3, 3.6, 16, 4), T.plaster, 13, 1.8, 0, g); add(box(0.1, 1.9, 1.0), Mx.wood, 12.84, 0.95, -5, g);
    for (let x = -13; x <= 13; x += 2.6) add(box(0.14, 3.6, 0.14), Mx.black, x, 1.8, 8, g); glass(26, 3.6, 0, 1.8, 8.02, 0, g);
    for (let x = -10; x <= 10; x += 5) add(box(1.8, 0.05, 0.6), emis.cold, x, 3.58, 0, g, { cast: false });
    // long table + chairs
    add(tbox(9, 0.12, 2.4, 2), T.wood, 0, 0.78, 0, g); for (const sx of [-3.6, 3.6]) add(box(0.3, 0.76, 1.6), Mx.black, sx, 0.38, 0, g);
    H.boardChairs = []; for (let i = 0; i < 6; i++) H.boardChairs.push(chair(-3.6 + i * 1.45, -1.7, 0, g, Mx.black));
    for (let i = 0; i < 5; i++) { paperStack(-3 + i * 1.5, 0.84, (i % 2 ? 0.6 : -0.6), 3, g); add(cyl(0.04, 0.03, 0.12, 8), Mx.white, -2.6 + i * 1.5, 0.9, (i % 2 ? -0.5 : 0.5), g); }
    // screen with the chart (canvas, updated per state)
    H.chartCan = cv(640, 360, () => {}); H.chartTex = P.tex(H.chartCan);
    add(box(4.4, 2.5, 0.12), [Mx.black, Mx.black, Mx.black, Mx.black, toon({ map: H.chartTex, emissive: '#ffffff', emissiveMap: H.chartTex, emissiveIntensity: 0.35 }), Mx.black], -2, 2.0, -7.8, g);
    // the LOAN pile: stacked loan binders that grow (H.loans) + a ladder
    H.loans = []; const loanTex = tm(cv(128, 64, (c2) => { c2.fillStyle = '#fbf6e8'; c2.fillRect(0, 0, 128, 64); c2.fillStyle = '#c8312f'; c2.fillRect(0, 0, 128, 14); c2.fillStyle = '#26232a'; c2.font = 'bold 22px sans-serif'; c2.textAlign = 'center'; c2.fillText('LOAN', 64, 46); }));
    for (let i = 0; i < 40; i++) { const m = add(box(1.1, 0.078, 0.8), [loanTex, loanTex, Mx.paper, Mx.paper, loanTex, loanTex], 8.4 + (R() - 0.5) * 0.12, 0.04 + i * 0.082, -4.6 + (R() - 0.5) * 0.12, g); m.rotation.y = (R() - 0.5) * 0.3; H.loans.push(m); }
    const lad = grp(7.4, 0, -4.6, 0, g); H.ladder = lad; for (const s of [-1, 1]) { const rl = add(box(0.07, 3.5, 0.07), Mx.woodLt, 0, 1.75, s * 0.3, lad); } for (let i = 0; i < 8; i++) add(box(0.06, 0.06, 0.6), Mx.woodLt, 0, 0.35 + i * 0.4, 0, lad); lad.rotation.z = -0.12;
    H.loanSign = place(sign('DEBT', 1.2, 0.5, { bg: '#26232a', fg: '#ff5a4e' }), 8.4, 0.9, -4.15, 0, g);
    // the trapdoor in the floor (opens): frame + hinged door
    add(box(2.4, 0.02, 2.4), Mx.black, 5, 0.006, 3.6, g, { cast: false }); H.trapHole = add(box(2.1, 0.02, 2.1), basic('#120e14'), 5, 0.01, 3.6, g, { cast: false });
    H.trap = grp(3.95, 0.02, 3.6, 0, g); add(box(2.1, 0.08, 2.1), T.wood, 1.05, 0.04, 0, H.trap); add(box(0.3, 0.1, 0.1), Mx.brass, 1.9, 0.1, 0, H.trap);
    H.trapSign = place(sign('UNRESTRICTED\nSUBSIDIARY', 1.4, 0.55, { bg: '#f2c330', fg: '#26232a' }), 6.5, 0.3, 4.95, 0, g); H.trapSign.rotation.x = -0.3;
    // the Chewy crate split into slices: 100 % box, 20 % and 16.5 % slices (H.slices)
    H.crate = grp(-6, 0, 3.6, 0, g); H.crate.scale.setScalar(0.75);
    const crateTex = (txt, col) => tm(cv(128, 128, (c2) => { c2.fillStyle = col; c2.fillRect(0, 0, 128, 128); c2.fillStyle = '#fbf6e8'; c2.font = 'bold 30px sans-serif'; c2.textAlign = 'center'; c2.fillText(txt, 64, 76); c2.strokeStyle = '#fbf6e8'; c2.lineWidth = 6; c2.strokeRect(6, 6, 116, 116); }));
    H.sliceMain = add(box(1.2, 1.2, 1.2), crateTex('63.5%', '#2f6fb5'), 0, 0.6, 0, H.crate); H.slice20 = add(box(0.38, 1.2, 1.2), crateTex('20%', '#3f8f5a'), 0.85, 0.6, 0, H.crate); H.slice16 = add(box(0.32, 1.2, 1.2), crateTex('16.5%', '#e8772e'), 1.3, 0.6, 0, H.crate);
    H.crateSign = place(sign('PET WEBSITE', 1.4, 0.4, { bg: '#2f6fb5' }), 0, 1.45, 0.62, 0, H.crate);
    // bookcase, plants, water cooler, globe
    add(box(3, 2.4, 0.4), Mx.wood, -10, 1.2, -7.7, g); for (let s = 0; s < 4; s++) for (let b = 0; b < 14; b++) add(box(0.16, 0.42, 0.3), C(['#7c2630', '#26304d', '#c9a24a', '#3a5a3a'][(b + s) % 4]), -11.3 + b * 0.19, 0.3 + s * 0.58, -7.6, g, { cast: false });
    plant(-12.2, 7, 1.6, g); plant(12.2, -7.2, 1.6, g); plant(12.2, 7.2, 1.4, g);
    const wc = grp(-12.3, 0, 3, 0, g); add(box(0.5, 1.0, 0.5), Mx.white, 0, 0.5, 0, wc); add(cyl(0.2, 0.2, 0.5, 14), Mx.glassBlue, 0, 1.25, 0, wc);
    add(sph(0.3, 16, 12), Mx.blue, -11.4, 1.3, -6.6, g); add(cyl(0.05, 0.12, 0.9, 8), Mx.brass, -11.4, 0.45, -6.6, g);
    // skyline outside (far, inked buildings with lit windows)
    const winTex = tm(cv(64, 128, (c2) => { c2.fillStyle = '#5a6b8a'; c2.fillRect(0, 0, 64, 128); for (let y = 6; y < 128; y += 14) for (let x = 6; x < 64; x += 14) { c2.fillStyle = Math.random() < 0.5 ? '#ffe9a8' : '#3e4c66'; c2.fillRect(x, y, 8, 9); } }), 1, 1);
        for (let i = 0; i < 22; i++) { const h = 24 + R() * 46, w = 5 + R() * 7; add(box(w, h, w), winTex, -22 + i * 2.1 + (R() - 0.5), h / 2 - 34, 30 + R() * 30, g, { cast: false }); }
    place(sign('MEETING IN PROGRESS\nPLEASE DO NOT\nMENTION THE DEBT', 1.6, 0.8, { bg: '#26304d' }), -12.82, 1.9, -3, Math.PI / 2, g);
    H.board = g;
  }

  // ================= EXCHANGE x∈[66,114] =================
  {
    const ox = 90, g = grp(ox, 0, 0);
    add(tbox(48, 0.1, 28, 2), toon({ map: P.tex(P.marble(10), 8, 5) }), 0, -0.05, 0, g, { cast: false });
    const wallM = toon({ map: P.tex(P.plaster(18, 30)) });
    add(tbox(48, 12, 0.3, 4), wallM, 0, 6, -14, g); add(tbox(0.3, 12, 28, 4), wallM, -24, 6, 0, g); add(tbox(0.3, 12, 28, 4), wallM, 24, 6, 0, g);
    // columns + balcony with the bell podium (back wall)
    for (let x = -21; x <= 21; x += 6) { add(cyl(0.6, 0.7, 12, 16), toon({ color: '#ece2cf' }), x, 6, -12.6, g); add(box(1.6, 0.5, 1.6), toon({ color: '#ece2cf' }), x, 11.8, -12.6, g); }
    add(tbox(14, 0.4, 3, 2), Mx.wood, 0, 5, -12.2, g); add(box(14, 1.1, 0.12), Mx.brass, 0, 5.75, -10.75, g); for (let x = -6.5; x <= 6.5; x += 0.5) add(cyl(0.03, 0.03, 1.0, 6), Mx.brass, x, 5.7, -10.8, g, { cast: false });
    for (const s of [-1, 1]) add(box(0.3, 5, 0.3), Mx.wood, s * 6.8, 2.5, -10.9, g);
    H.bell = grp(-4.5, 5.2, -11.6, 0, g); add(cyl(0.06, 0.06, 1.4, 6), Mx.black, 0, 0.7, 0, H.bell); add(new THREE.SphereGeometry(0.45, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), Mx.brass, 0, 1.6, 0, H.bell); add(box(0.6, 0.3, 0.3), Mx.wood, 0, 1.3, 0, H.bell);
    H.bellBtn = add(cyl(0.12, 0.12, 0.08, 12), Mx.red, 0.5, 0.95, 0.2, H.bell);
    add(box(4, 1.6, 0.12), [Mx.black, Mx.black, Mx.black, Mx.black, toon({ map: P.tex(cv(400, 160, (c2) => { c2.fillStyle = '#1b2b44'; c2.fillRect(0, 0, 400, 160); c2.fillStyle = '#e5c158'; c2.font = 'bold 56px serif'; c2.textAlign = 'center'; c2.fillText('STOCK', 200, 70); c2.fillText('EXCHANGE', 200, 132); })) }), Mx.black], 0, 9.6, -13.7, g);
    // giant screens (ticker + price), canvases updated per state
    H.bigCan = cv(1024, 384, () => {}); H.bigTex = P.tex(H.bigCan);
    add(box(10, 3.75, 0.2), [Mx.black, Mx.black, Mx.black, Mx.black, toon({ map: H.bigTex, emissive: '#ffffff', emissiveMap: H.bigTex, emissiveIntensity: 0.55 }), Mx.black], 14, 7.6, -13.6, g);
    add(box(10, 3.75, 0.2), [Mx.black, Mx.black, Mx.black, Mx.black, toon({ map: H.bigTex, emissive: '#ffffff', emissiveMap: H.bigTex, emissiveIntensity: 0.55 }), Mx.black], -14, 7.6, -13.6, g);
    H.tickCan = cv(2048, 64, () => {}); H.tickTex = P.tex(H.tickCan); H.tickTex.wrapS = THREE.RepeatWrapping;
    add(box(46, 0.7, 0.1), [Mx.black, Mx.black, Mx.black, Mx.black, new THREE.MeshBasicMaterial({ map: H.tickTex }), Mx.black], 0, 3.6, -13.8, g, { cast: false });
    // trading booths: hex kiosks with monitors
    H.monitors = []; const monMat = toon({ color: '#1b2b44', emissive: '#56e08a', emissiveIntensity: 0.25 });
    for (const [bx, bz] of [[-12, -3], [0, -1], [12, -3], [-14, 7], [14, 7]]) { const k = grp(bx, 0, bz, 0, g); add(cyl(2.2, 2.2, 1.1, 6), Mx.blueDk, 0, 0.55, 0, k); add(cyl(2.3, 2.3, 0.08, 6), Mx.wood, 0, 1.12, 0, k); add(cyl(0.25, 0.25, 3.2, 8), Mx.steelDk, 0, 1.6, 0, k);
      for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + Math.PI / 6; const m = add(box(0.9, 0.6, 0.08), monMat, Math.cos(a) * 0.55, 2.8, Math.sin(a) * 0.55, k); m.rotation.y = -a + Math.PI / 2; H.monitors.push(m); }
      add(cyl(0.9, 0.9, 0.5, 6), Mx.navy, 0, 3.5, 0, k); for (let i = 0; i < 4; i++) { const ph = grp(Math.cos(i) * 1.6, 1.16, Math.sin(i) * 1.6, -i, k); add(box(0.24, 0.04, 0.12), Mx.black, 0, 0.02, 0, ph); } paperStack(1.2, 1.16, 0.8, 5, k); }
    // ticker tape + confetti: 3D strips that fall (state-driven), parked above until released
    H.tape = []; for (let i = 0; i < 160; i++) { const t = add(box(0.04, 0.5 + R() * 0.6, 0.01), [Mx.white, Mx.paper, C('#f7f0a8'), C('#9fe0b0')][i % 4], (R() - 0.5) * 40, 12 + R() * 8, (R() - 0.5) * 22, g, { cast: false }); t.userData.p = t.position.clone(); t.userData.v = 0.8 + R() * 1.2; t.userData.s = R() * 6; H.tape.push(t); }
    place(sign('ALL TRADES FINAL\nNO REFUNDS ON REGRET', 2.6, 0.9, { bg: '#7c2630' }), -23.8, 2.6, 5, Math.PI / 2, g);
    H.ipoSign = place(sign('TODAY: PET WEBSITE IPO', 6, 0.9, { bg: '#2f6fb5' }), 0, 7.2, -11.0, 0, g);
    H.exch = g;
  }

  // ================= STREET (night) x∈[128,172] =================
  {
    const ox = 150, g = grp(ox, 0, 0);
    add(tbox(60, 0.1, 50, 2), T.grass, 0, -0.06, 0, g, { cast: false });
    add(tbox(60, 0.1, 9, 2), T.asphalt, 0, -0.02, 8, g, { cast: false }); for (let x = -28; x < 30; x += 5) add(box(2.4, 0.01, 0.16), Mx.yellow, x, 0.04, 8, g, { cast: false });
    add(box(60, 0.18, 2.2), C('#c9c3b5'), 0, 0.09, 2.6, g);
    const house = (x, col, garage) => { const h = grp(x, 0, -6, 0, g); add(tbox(8, 4.2, 6, 2), T.siding(col), 0, 2.1, 0, h);
      const rf = add(new THREE.ConeGeometry(6.6, 2.4, 4), C('#7c3a30'), 0, 5.4, 0, h); rf.rotation.y = Math.PI / 4; rf.scale.set(1, 1, 0.75);
      add(box(1.1, 2.1, 0.1), Mx.wood, -2, 1.05, 3.02, h); add(sph(0.05, 6, 6), Mx.brass, -1.6, 1.0, 3.1, h);
      for (const sx of [0.6, 2.6]) { add(box(1.2, 1.1, 0.1), basic('#ffe08a'), sx, 2.4, 3.02, h, { cast: false }); add(box(1.4, 0.1, 0.16), Mx.white, sx, 1.82, 3.08, h); add(box(0.06, 1.1, 0.12), Mx.white, sx, 2.4, 3.07, h); }
      add(box(2.6, 0.2, 1.4), Mx.white, -2, 0.1, 3.7, h); for (const sx of [-3.2, -0.8]) add(cyl(0.07, 0.07, 2.6, 8), Mx.white, sx, 1.3, 4.3, h); add(box(3, 0.16, 1.6), Mx.white, -2, 2.6, 3.8, h);
      if (garage) { const gg = grp(6.2, 0, 0.6, 0, h); add(tbox(4.4, 3.2, 5.2, 2), T.siding(col), 0, 1.6, 0, gg); add(box(4.8, 0.3, 5.6), C('#7c3a30'), 0, 3.35, 0, gg); H.garageDoor = add(box(3.4, 2.4, 0.08), Mx.white, 0, 1.2, 2.62, gg); for (let i = 0; i < 4; i++) add(box(3.4, 0.04, 0.1), C('#c9c3b5'), 0, 0.4 + i * 0.6, 2.67, gg);
        H.garageIn = add(box(3.3, 2.3, 0.05), basic('#2a2230'), 0, 1.15, 2.5, gg, { cast: false }); H.garage = gg; place(sign('COUSIN\'S\nGARAGE', 1.6, 0.6, { bg: '#3f8f5a' }), 0, 2.85, 2.66, 0, gg); }
      return h; };
    H.houseA = house(-12, '#9fc4e8', false); H.houseB = house(8, '#f2d48a', true);
    // driveways
    add(box(4.2, 0.03, 6), C('#a9a49a'), -6.5, 0.02, -0.6, g, { cast: false }); add(box(4.2, 0.03, 7.4), C('#a9a49a'), 14.2, 0.02, -0.4, g, { cast: false });
    // the debtor's car (moves into the cousin's garage) + the tow truck (arrives)
    H.debtCar = car(-6.5, 0, Math.PI / 2, '#c0392b', g);
    const tt = grp(30, 0, 9.6, Math.PI, g); H.tow = tt; add(tbox(2.4, 1.6, 2.2, 2), Mx.yellow, 2.2, 1.2, 0, tt); add(box(0.06, 0.8, 1.9), Mx.glassBlue, 3.42, 1.6, 0, tt); add(tbox(4.2, 0.5, 2.2, 2), Mx.steelDk, -1.0, 0.7, 0, tt);
    const boom = add(box(3.0, 0.2, 0.2), Mx.orange, -1.4, 2.0, 0, tt); boom.rotation.z = 0.5; add(cyl(0.02, 0.02, 1.6, 4), Mx.black, -2.8, 1.8, 0, tt);
    for (const sx of [-2, 2.2]) for (const sz of [-1, 1]) { const w = add(cyl(0.42, 0.42, 0.3, 14), Mx.tire, sx, 0.42, sz, tt); w.rotation.x = Math.PI / 2; }
    H.towLight = add(box(0.8, 0.18, 0.4), emis.warm, 2.2, 2.1, 0, tt, { cast: false }); place(sign('TOW', 1.2, 0.4, { bg: '#26232a', fg: '#f2c330' }), 2.2, 1.3, 1.13, 0, tt);
    // street lamps, mailbox, fence, trees, moon
    for (const x of [-20, 0, 20]) { add(cyl(0.08, 0.1, 5, 8), Mx.black, x, 2.5, 3.6, g); add(box(0.9, 0.12, 0.3), Mx.black, x + 0.4, 5, 3.6, g); add(sph(0.22, 10, 8), emis.warm, x + 0.75, 4.85, 3.6, g, { cast: false }); }
    const mb = grp(-9.5, 0, 2.2, 0, g); add(cyl(0.05, 0.05, 1.1, 6), Mx.wood, 0, 0.55, 0, mb); add(box(0.5, 0.32, 0.3), Mx.blue, 0, 1.25, 0, mb); add(box(0.04, 0.2, 0.04), Mx.red, 0.27, 1.38, 0, mb);
    for (let x = -28; x <= 28; x += 1.2) { if (x > -9 && x < -4) continue; if (x > 11 && x < 17) continue; add(box(0.12, 0.9, 0.06), Mx.white, x, 0.45, 2.0, g); }
    add(box(56, 0.08, 0.06), Mx.white, 0, 0.75, 2.0, g);
    for (const [x, z] of [[-24, -10], [-2, -12], [20, -11], [26, -4], [-27, -2]]) tree(x, z, 6 + R() * 2, g);
    H.moon = add(sph(4, 20, 14), basic('#f6f0d8'), -60, 52, -120, g, { cast: false });
    H.street = g;
  }

  return { world, H, Mx, glassMat };
}

// ---------- per-frame painted screens ----------
export function paintCounter(H, n) { const g = H.counterCan.getContext('2d'); g.fillStyle = '#1b2b44'; g.fillRect(0, 0, 512, 192); g.fillStyle = '#e5c158'; g.font = 'bold 34px sans-serif'; g.textAlign = 'center'; g.fillText('BOXES SHIPPED TODAY', 256, 52);
  g.fillStyle = '#56e08a'; g.font = 'bold 92px monospace'; g.fillText(String(Math.round(n)).padStart(6, '0'), 256, 156); H.counterTex.needsUpdate = true; }
export function paintChart(H, mode, k = 1) { const g = H.chartCan.getContext('2d'); g.fillStyle = '#f7f4ec'; g.fillRect(0, 0, 640, 360); g.strokeStyle = '#26232a'; g.lineWidth = 4; g.beginPath(); g.moveTo(60, 30); g.lineTo(60, 320); g.lineTo(620, 320); g.stroke();
  g.font = 'bold 30px sans-serif'; g.fillStyle = '#26232a';
  if (mode === 'store') { g.fillText('STORE SALES', 80, 50); g.strokeStyle = '#c8312f'; g.lineWidth = 10; g.beginPath(); g.moveTo(70, 120); for (let i = 1; i <= 10; i++) g.lineTo(70 + i * 52, 120 + i * 18 * k + Math.sin(i) * 8); g.stroke(); }
  else if (mode === 'web') { g.fillText('PET WEBSITE SALES', 80, 50); g.strokeStyle = '#2f6fb5'; g.lineWidth = 10; g.beginPath(); g.moveTo(70, 300); for (let i = 1; i <= 10; i++) g.lineTo(70 + i * 52, 300 - Math.pow(i / 10, 1.8) * 250 * k); g.stroke(); }
  else if (mode === 'both') { g.fillText('STORE  vs  WEBSITE', 80, 50); g.strokeStyle = '#c8312f'; g.lineWidth = 9; g.beginPath(); g.moveTo(70, 120); for (let i = 1; i <= 10; i++) g.lineTo(70 + i * 52, 120 + i * 14); g.stroke(); g.strokeStyle = '#2f6fb5'; g.beginPath(); g.moveTo(70, 300); for (let i = 1; i <= 10; i++) g.lineTo(70 + i * 52, 300 - Math.pow(i / 10, 1.8) * 250); g.stroke(); }
  else { g.fillText(mode, 80, 50); }
  H.chartTex.needsUpdate = true; }
export function paintBig(H, pct, f) { const g = H.bigCan.getContext('2d'); g.fillStyle = '#10182a'; g.fillRect(0, 0, 1024, 384); g.fillStyle = '#e5c158'; g.font = 'bold 64px sans-serif'; g.fillText('PET WEBSITE', 40, 90);
  g.fillStyle = pct >= 0 ? '#56e08a' : '#ff5a4e'; g.font = 'bold 150px monospace'; g.fillText((pct >= 0 ? '▲ +' : '▼ ') + pct.toFixed(0) + '%', 40, 300);
  g.strokeStyle = '#56e08a'; g.lineWidth = 8; g.beginPath(); g.moveTo(700, 330); for (let i = 1; i <= 12; i++) g.lineTo(700 + i * 25, 330 - Math.min(1, pct / 59) * (i * 18 + Math.sin(i * 1.7 + f * 0.1) * 10)); g.stroke(); H.bigTex.needsUpdate = true; }
export function paintTicker(H, f) { const g = H.tickCan.getContext('2d'); g.fillStyle = '#10182a'; g.fillRect(0, 0, 2048, 64); g.font = 'bold 40px monospace'; const items = ['PETW ▲ 59%', 'KIBL ▲ 3.2', 'FISH ▼ 0.4', 'BIRD ▲ 1.1', 'LOAN ▼ 2.0', 'MEOW ▲ 0.9', 'BARK ▲ 4.4'];
  let x = 20; for (const it of items) { g.fillStyle = it.includes('▲') ? '#56e08a' : '#ff5a4e'; g.fillText(it, x, 46); x += 290; } H.tickTex.needsUpdate = true; H.tickTex.offset.x = (f * 0.004) % 1; }
