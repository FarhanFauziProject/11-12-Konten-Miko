import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, LIGHTS, lightFor, actorsAt, worldAt, fxAt, WHIPS, BEAT, TABLES, WHEEL, STOOL, SEATS, homeChairX, chairWob, swapState, PAY, COMPS, compIndex, setCamFix, setAim } from './story.js';
import { CAMFIX } from './camfix.js';
import * as CS from './camsafe.js';
setCamFix(CAMFIX);
import { M as MO, clamp, lerp, ramp } from './motion.js';

const W = 1080, H = 1920;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.08, 1500);
const rx = (a) => a * Math.PI / 180;

// ---------- materials ----------
const grad = (() => { const d = new Uint8Array([90, 90, 90, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 2, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (opts) => new THREE.MeshToonMaterial({ gradientMap: grad, ...opts });
const texM = (c, rx_ = 1, ry_ = 1, color = '#ffffff') => toon({ map: P.tex(c, rx_, ry_), color });
const M = {
  plank: texM(P.planks(1), 1, 6), beam: texM(P.beam(2), 1, 2), beamDark: texM(P.beam(3, [28, 36, 30]), 1, 2),
  rot: texM(P.rotten(4), 1, 1), rotB: texM(P.rotten(14), 1, 1),
  stone: texM(P.stone(4), 1, 1), stoneMoss: texM(P.mossy(P.stone(4), 5, 1.2), 1, 1),
  grass: texM(P.grass(6), 40, 40), dirt: texM(P.dirt(7), 6, 30), plaster: texM(P.plaster(8), 1, 1), plaster2: texM(P.plaster(18, 28), 1, 1),
  roof: texM(P.roof(9), 2, 2), marble: texM(P.marble(10), 1, 1), marbleTop: toon({ color: '#ece2cf' }),
  trunk: toon({ color: '#6a4a32' }), cypress: toon({ color: '#3f6b36' }), pine: toon({ color: '#5c8a3c' }), bush: toon({ color: '#6c9a42' }),
  hill: toon({ color: '#7aa64c' }), hillFar: toon({ color: '#86ad60' }), mount: toon({ color: '#8fa7b8' }), snow: toon({ color: '#f4f6fa' }),
  iron: toon({ color: '#5c5a57' }), bronze: toon({ color: '#b08a4a' }), wood: toon({ color: '#7a5434' }), door: toon({ color: '#5a3a24' }),
  window: toon({ color: '#2b2430' }), red: toon({ color: '#b8282b' }),
};
M.banner = new THREE.MeshToonMaterial({ gradientMap: grad, map: P.tex(P.banner()), alphaTest: 0.5, side: THREE.DoubleSide });
// helmet
const helmetIn = P.tex(P.helmetInside()); helmetIn.wrapS = helmetIn.wrapT = THREE.ClampToEdgeWrapping;
M.helmIn = new THREE.MeshToonMaterial({ gradientMap: grad, map: helmetIn, side: THREE.BackSide });
M.helmOut = toon({ color: '#8f8a7e' });

// ---------- ink / normal-depth contract ----------
const NOINK = 'noink'; // userData flag: never outlined (cards, fx, water handled specially)
const ndMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vN = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`,
  side: THREE.DoubleSide,
});
const cardNd = (map) => new THREE.ShaderMaterial({
  uniforms: { map: { value: map } },
  vertexShader: `varying vec2 vUv; varying float vD; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vD; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,vD); }`,
  side: THREE.DoubleSide,
});
const waterNd = new THREE.ShaderMaterial({
  vertexShader: `varying float vD; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `varying float vD; void main(){ gl_FragColor=vec4(.5,1.,.5,vD); }`,
});

// ---------- helpers ----------
const add = (geo, mat, x = 0, y = 0, z = 0, parent = scene, opts = {}) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = opts.cast ?? true; m.receiveShadow = true; parent.add(m); return m;
};
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const uvScale = (geo, su, sv) => { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv); return geo; };
/** box with world-scaled UVs per face (texel density 1 tile per `t` metres) */
const tbox = (w, h, d, t = 2) => {
  const g = box(w, h, d), uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, uv.getX(i) * dims[f][0] / t, uv.getY(i) * dims[f][1] / t); }
  return g;
};

// ---------- sky ----------
const skyU = { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, sunSize: { value: 0 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), new THREE.ShaderMaterial({
  uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform vec3 top, hor, sunDir, sunCol; uniform float sunSize; varying vec3 vP;
    void main(){ float h = clamp(vP.y,0.,1.); vec3 c = mix(hor, top, pow(h, .55)); if(vP.y<0.) c = hor;
      float s = dot(normalize(vP), normalize(sunDir)); c += sunCol * (smoothstep(1.-sunSize, 1.-sunSize*.6, s) + .35*pow(max(s,0.), 24.)*step(.001,sunSize));
      gl_FragColor = vec4(c,1.); }`,
}));
sky.userData.sky = true; scene.add(sky);

// ---------- lights ----------
const hemi = new THREE.HemisphereLight('#ffffff', '#ffffff', 1); scene.add(hemi);
const sun = new THREE.DirectionalLight('#ffffff', 2); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2;
scene.add(sun); scene.add(sun.target);
scene.fog = new THREE.Fog('#ffffff', 40, 600);

// ---------- world ----------
// jagger-scratch sets. Floor y = 0. Everything here is real 3D geometry (inked by the post pass); only characters are cards.
const DECK = 0;
const world = new THREE.Group(); scene.add(world);
const waterU = { t: { value: 0 }, deep: { value: new THREE.Color() }, shal: { value: new THREE.Color() }, glint: { value: new THREE.Color() } };
const helmet = new THREE.Group(); helmet.visible = false; scene.add(helmet);
const clouds = [];
const R0 = P.rng(7);
const cv = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn(g, w, h); return c; };
const ctex = (c, rx_ = 1, ry_ = 1) => P.tex(c, rx_, ry_);
const tm = (c, rx_ = 1, ry_ = 1) => toon({ map: ctex(c, rx_, ry_) });
const emis = (col) => new THREE.MeshBasicMaterial({ color: col });
const NC = { add: (g, m, x, y, z, p = world) => add(g, m, x, y, z, p, { cast: false }) };
const cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r0, r1, h, n);
const sph = (r, a = 16, b = 12) => new THREE.SphereGeometry(r, a, b);

// ---- textures ----
const checker = cv(512, 512, (g) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? '#2c2a33' : '#efe6d4'; g.fillRect(i * 64, j * 64, 64, 64); }
  g.strokeStyle = 'rgba(120,100,80,.35)'; g.lineWidth = 2; for (let k = 0; k < 40; k++) { g.beginPath(); const x = R0() * 512, y = R0() * 512; g.moveTo(x, y); g.bezierCurveTo(x + 30, y + 10, x + 50, y - 20, x + 90, y + 5); g.stroke(); } });
const wallpaper = cv(256, 256, (g) => { g.fillStyle = '#b8323a'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#a0262f'; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.beginPath(); g.ellipse(32 + i * 64, 32 + j * 64, 14, 22, 0, 0, 7); g.fill(); }
  g.strokeStyle = '#e2b65a'; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 256); g.stroke(); } });
const feltTex = cv(512, 256, (g) => { g.fillStyle = '#1f7a4a'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#f3ecd8'; g.lineWidth = 3; g.font = 'bold 18px sans-serif'; g.textAlign = 'center';
  for (let c = 0; c < 12; c++) for (let r = 0; r < 3; r++) { const n = c * 3 + (3 - r), x = 40 + c * 34, y = 40 + r * 52; g.strokeRect(x, y, 34, 52); g.fillStyle = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36].includes(n) ? '#d23a3a' : '#1d1b22'; g.beginPath(); g.ellipse(x + 17, y + 26, 13, 13, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillText(n, x + 17, y + 32); }
  g.strokeRect(6, 40, 34, 156); g.fillStyle = '#fff'; g.fillText('0', 23, 124); g.strokeRect(40, 196, 408, 40); g.fillText('1st 12   ·   2nd 12   ·   3rd 12', 244, 222); });
const ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26];
const HOT = [7, 8, 9, 17, 18, 19, 22, 28, 29];
const wheelTex = cv(512, 512, (g) => { const c = 256; g.fillStyle = '#6b3a1e'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 37; i++) { const a0 = i / 37 * Math.PI * 2, a1 = (i + 1) / 37 * Math.PI * 2, n = ORDER[i];
    g.beginPath(); g.moveTo(c, c); g.arc(c, c, 250, a0, a1); g.closePath(); g.fillStyle = n === 0 ? '#1f8a4a' : i % 2 ? '#1d1b22' : '#c8282f'; g.fill(); g.strokeStyle = '#e5c158'; g.lineWidth = 3; g.stroke();
    g.save(); g.translate(c, c); g.rotate((a0 + a1) / 2 + Math.PI / 2); g.fillStyle = '#fff'; g.font = 'bold 24px sans-serif'; g.textAlign = 'center'; g.fillText(n, 0, -212); g.restore(); }
  g.beginPath(); g.arc(c, c, 150, 0, 7); g.fillStyle = '#8a5530'; g.fill(); g.strokeStyle = '#e5c158'; g.lineWidth = 8; g.stroke();
  for (let i = 0; i < 4; i++) { g.save(); g.translate(c, c); g.rotate(i * Math.PI / 2); g.fillStyle = '#e5c158'; g.fillRect(-6, -150, 12, 110); g.restore(); } });
const brick = cv(256, 256, (g) => { g.fillStyle = '#9c4f35'; g.fillRect(0, 0, 256, 256); for (let r = 0; r < 8; r++) for (let c = 0; c < 5; c++) { const x = c * 56 + (r % 2) * 28 - 28, y = r * 32; g.fillStyle = `hsl(${12 + R0() * 10},${45 + R0() * 15}%,${36 + R0() * 10}%)`; g.fillRect(x + 2, y + 2, 52, 28); } });
const boards = cv(256, 256, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = `hsl(28,${40 + R0() * 10}%,${36 + R0() * 10}%)`; g.fillRect(0, i * 32, 256, 31); g.fillStyle = 'rgba(40,20,10,.5)'; g.fillRect(0, i * 32 + 30, 256, 2); } });
const tiles = cv(256, 256, (g) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = `hsl(36,${30 + R0() * 10}%,${70 + R0() * 8}%)`; g.fillRect(i * 64 + 2, j * 64 + 2, 60, 60); } });
const rugTex = cv(256, 256, (g) => { g.fillStyle = '#7a2b3a'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#e5c158'; g.lineWidth = 10; g.strokeRect(14, 14, 228, 228); g.fillStyle = '#2f5d8a'; g.beginPath(); g.ellipse(128, 128, 70, 50, 0, 0, 7); g.fill(); });
const sign = (txt, w = 4, h = 1, opt = {}) => { const c = cv(Math.round(256 * w), Math.round(256 * h), (g, W, H) => { g.fillStyle = opt.bg ?? '#26304d'; g.fillRect(0, 0, W, H); g.strokeStyle = opt.edge ?? '#e5c158'; g.lineWidth = 14; g.strokeRect(10, 10, W - 20, H - 20);
    g.fillStyle = opt.fg ?? '#f6e7b8'; g.textAlign = 'center'; g.textBaseline = 'middle'; let fs = H * 0.5; g.font = `900 ${fs}px Georgia, serif`; while (g.measureText(txt).width > W * 0.86 && fs > 10) { fs -= 4; g.font = `900 ${fs}px Georgia, serif`; } g.fillText(txt, W / 2, H / 2 + 4); });
  const grp = new THREE.Group(); const front = toon({ map: ctex(c) }); add(new THREE.BoxGeometry(w, h, 0.08), [toon({ color: '#3a2a1e' }), toon({ color: '#3a2a1e' }), toon({ color: '#3a2a1e' }), toon({ color: '#3a2a1e' }), front, toon({ color: '#3a2a1e' })], 0, 0, 0, grp); return grp; };
const place = (o, x, y, z, ry = 0, p = world) => { o.position.set(x, y, z); o.rotation.y = ry; p.add(o); return o; };

const Mx = {
  floor: tm(checker, 6, 6), wall: tm(wallpaper, 6, 2), gold: toon({ color: '#d9a944' }), cream: toon({ color: '#f1e4c8' }), wood: toon({ color: '#7a4a2a' }), woodD: toon({ color: '#4e2e1a' }),
  felt: tm(feltTex), red: toon({ color: '#b52a32' }), velvet: toon({ color: '#8a1f2a' }), brass: toon({ color: '#c79a3a' }), white: toon({ color: '#f4f2ec' }), black: toon({ color: '#26242a' }),
  brick: tm(brick, 6, 2), boards: tm(boards, 4, 4), iron: toon({ color: '#5c5a57' }), steel: toon({ color: '#9aa3ad' }), cotton: toon({ color: '#f6f3ea' }), leaf: toon({ color: '#4f8a3a' }), leaf2: toon({ color: '#6aa84a' }),
  tiles: tm(tiles, 10, 10), stoneW: toon({ color: '#e8dcc4' }), roofB: toon({ color: '#3d5f8f' }), green: toon({ color: '#2f7a4a' }), blue: toon({ color: '#2f5d8a' }), plaster: toon({ color: '#e9d8b8' }),
  rug: tm(rugTex), screen: toon({ color: '#1d2230' }), deskM: toon({ color: '#c9ccd2' }), glass: toon({ color: '#d8f0ff' }),
};
const winMat = emis('#bfe3ff'); const winMats = [winMat];

// ================= CASINO HALL x∈[-20,20] z∈[-12,12] =================
NC.add(new THREE.PlaneGeometry(40, 24), Mx.floor, 0, 0, 0).rotation.x = -Math.PI / 2;
for (const z of [-0.5, 9.2]) { const r = NC.add(new THREE.PlaneGeometry(36, 2.2), Mx.velvet, 0, 0.012, z); r.rotation.x = -Math.PI / 2; }
NC.add(new THREE.BoxGeometry(40.6, 0.4, 24.6), Mx.cream, 0, 9.2, 0);
// walls (east wall has the door at z∈[-1.6,1.6])
NC.add(tbox(40, 9, 0.4, 3), Mx.wall, 0, 4.5, -12.2);
NC.add(tbox(0.4, 9, 24, 3), Mx.wall, -20.2, 4.5, 0);
NC.add(tbox(40, 9, 0.4, 3), Mx.wall, 0, 4.5, 12.2);
NC.add(tbox(0.4, 9, 10.4, 3), Mx.wall, 20.2, 4.5, -6.8); NC.add(tbox(0.4, 9, 10.4, 3), Mx.wall, 20.2, 4.5, 6.8); NC.add(tbox(0.4, 4.6, 3.2, 3), Mx.wall, 20.2, 6.7, 0);
// wainscot + gold trim + pilasters
for (const [x, z, w, d] of [[0, -11.95, 40, 0.12], [-19.95, 0, 0.12, 24], [0, 11.95, 40, 0.12]]) { NC.add(new THREE.BoxGeometry(w, 1.3, d), Mx.woodD, x, 0.65, z); NC.add(new THREE.BoxGeometry(w || 0.1, 0.12, d || 0.1), Mx.gold, x, 1.35, z); NC.add(new THREE.BoxGeometry(w, 0.35, d), Mx.gold, x, 8.6, z); }
for (let x = -18; x <= 18; x += 6) { NC.add(new THREE.BoxGeometry(0.7, 9, 0.5), Mx.cream, x, 4.5, -11.8); NC.add(new THREE.BoxGeometry(0.9, 0.5, 0.7), Mx.gold, x, 8.2, -11.7); NC.add(new THREE.BoxGeometry(0.9, 0.4, 0.7), Mx.gold, x, 0.2, -11.7); }
// arched windows + red curtains (back wall)
const curtains = [];
for (let x = -15; x <= 15; x += 6) {
  const pane = NC.add(new THREE.PlaneGeometry(2.6, 4.6), winMat, x, 4.3, -11.95); pane.userData.win = true;
  const arch = NC.add(new THREE.CircleGeometry(1.3, 20, 0, Math.PI), winMat, x, 6.6, -11.95);
  for (let k = -1; k <= 1; k++) NC.add(new THREE.BoxGeometry(0.08, 4.6, 0.06), Mx.cream, x + k * 0.86, 4.3, -11.9);
  NC.add(new THREE.BoxGeometry(2.6, 0.08, 0.06), Mx.cream, x, 4.3, -11.9);
  for (const s of [-1, 1]) { const cu = add(new THREE.PlaneGeometry(0.9, 5.4, 4, 8), Mx.red, x + s * 1.55, 4.4, -11.75, world, { cast: false }); cu.userData.base = cu.geometry.attributes.position.array.slice(); curtains.push(cu); }
}
// paintings on the side walls
for (const [x, z, ry, hue] of [[-19.95, -5, Math.PI / 2, 200], [-19.95, 5, Math.PI / 2, 30], [19.95, -6.5, -Math.PI / 2, 120]]) {
  const c = cv(256, 192, (g) => { g.fillStyle = `hsl(${hue},45%,70%)`; g.fillRect(0, 0, 256, 192); g.fillStyle = `hsl(${hue + 40},50%,40%)`; g.beginPath(); g.moveTo(0, 150); g.quadraticCurveTo(120, 60, 256, 140); g.lineTo(256, 192); g.lineTo(0, 192); g.fill(); g.fillStyle = '#ffe27a'; g.beginPath(); g.arc(190, 50, 22, 0, 7); g.fill(); });
  const fr = new THREE.Group(); add(new THREE.BoxGeometry(2.8, 2.1, 0.12), Mx.gold, 0, 0, 0, fr, { cast: false }); add(new THREE.PlaneGeometry(2.4, 1.7), tm(c), 0, 0, 0.07, fr, { cast: false }); place(fr, x, 4.2, z, ry);
}
// chandeliers
const chands = [];
for (const [x, z] of [[-10, 0.5], [0, 0.5], [10, 0.5]]) {
  const g = new THREE.Group(); g.position.set(x, 9, z); world.add(g);
  add(cyl(0.03, 0.03, 1.6, 6), Mx.brass, 0, -0.8, 0, g, { cast: false });
  add(new THREE.TorusGeometry(0.9, 0.06, 8, 24), Mx.brass, 0, -1.7, 0, g, { cast: false }).rotation.x = Math.PI / 2;
  add(new THREE.ConeGeometry(0.4, 0.7, 12), Mx.brass, 0, -1.95, 0, g, { cast: false }).rotation.x = Math.PI;
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; add(sph(0.11, 10, 8), emis('#fff1b8'), Math.cos(a) * 0.9, -1.55, Math.sin(a) * 0.9, g, { cast: false }); add(new THREE.OctahedronGeometry(0.06), Mx.glass, Math.cos(a) * 0.7, -2.05, Math.sin(a) * 0.7, g, { cast: false }); }
  chands.push(g);
}
// tables, wheels, chairs, chip trays
const wheels = []; // {grp, rotor, ball, frets, hot[]}
const mkWheel = (biased) => {
  const grp = new THREE.Group();
  add(cyl(0.55, 0.5, 0.14, 28), Mx.woodD, 0, 0.0, 0, grp);
  add(new THREE.TorusGeometry(0.53, 0.04, 8, 32), Mx.wood, 0, 0.07, 0, grp, { cast: false }).rotation.x = Math.PI / 2;
  const rotor = new THREE.Group(); rotor.position.y = 0.08; grp.add(rotor);
  add(cyl(0.44, 0.44, 0.04, 37), [Mx.woodD, toon({ map: ctex(wheelTex) }), Mx.woodD], 0, 0, 0, rotor, { cast: false });
  const turret = add(new THREE.ConeGeometry(0.08, 0.16, 12), Mx.gold, 0, 0.1, 0, rotor); add(sph(0.035), Mx.gold, 0, 0.19, 0, rotor);
  for (let i = 0; i < 4; i++) { const arm_ = add(cyl(0.012, 0.012, 0.22, 6), Mx.gold, Math.cos(i * Math.PI / 2) * 0.1, 0.12, Math.sin(i * Math.PI / 2) * 0.1, rotor); arm_.rotation.z = Math.PI / 2; arm_.rotation.y = -i * Math.PI / 2; }
  const frets = new THREE.Group(); frets.position.y = 0.035; rotor.add(frets); const fretM = toon({ color: '#d9a944' });
  for (let i = 0; i < 37; i++) { const a = i / 37 * Math.PI * 2, f = add(new THREE.BoxGeometry(0.008, 0.025, 0.09), fretM, Math.cos(a) * 0.36, 0, Math.sin(a) * 0.36, frets, { cast: false }); f.rotation.y = -a; }
  const hot = [];
  for (let i = 0; i < 37; i++) if (HOT.includes(ORDER[i])) { const a = (i + 0.5) / 37 * Math.PI * 2, h = add(new THREE.BoxGeometry(0.05, 0.02, 0.07), emis('#ffe05a'), Math.cos(a) * 0.4, 0.03, -Math.sin(a) * 0.4, rotor, { cast: false }); h.rotation.y = a; h.visible = false; hot.push(h); }
  const ball = add(sph(0.026, 12, 10), Mx.white, 0.48, 0.1, 0, grp, { cast: false });
  let scratch = null;
  if (biased) { scratch = add(new THREE.BoxGeometry(0.2, 0.014, 0.018), toon({ color: '#f6f1e2' }), 0.36, 0.112, 0.38, grp, { cast: false }); scratch.rotation.y = 0.8; scratch.rotation.z = 0.06;
    add(new THREE.BoxGeometry(0.08, 0.014, 0.014), toon({ color: '#f6f1e2' }), 0.29, 0.112, 0.43, grp, { cast: false }).rotation.y = 0.3; }
  return { grp, rotor, ball, frets, hot, scratch, fretM };
};
const chips = []; // pool of chip meshes on T6 (Jagger's pile)
const chipCols = ['#c0392b', '#2f6fb5', '#f2c14e', '#2f9a5a', '#f4f2ec', '#6b3c8f'].map((c) => toon({ color: c }));
TABLES.forEach(([tx, tz], i) => {
  const t = new THREE.Group(); t.position.set(tx, 0, tz); world.add(t);
  add(new THREE.BoxGeometry(3.4, 0.1, 1.8), Mx.felt, 0, 0.9, 0, t);
  add(new THREE.BoxGeometry(3.6, 0.14, 0.12), Mx.wood, 0, 0.92, 0.95, t); add(new THREE.BoxGeometry(3.6, 0.14, 0.12), Mx.wood, 0, 0.92, -0.95, t);
  add(new THREE.BoxGeometry(0.12, 0.14, 2.0), Mx.wood, -1.75, 0.92, 0, t); add(new THREE.BoxGeometry(0.12, 0.14, 2.0), Mx.wood, 1.75, 0.92, 0, t);
  add(new THREE.BoxGeometry(3.0, 0.8, 1.4), Mx.woodD, 0, 0.45, 0, t);
  for (const sx of [-1.3, 1.3]) add(cyl(0.08, 0.1, 0.12, 10), Mx.gold, sx, 0.06, 0, t);
  // stools on the player side
  for (const sx of [-1.0, 0.0, 0.9]) { add(cyl(0.22, 0.22, 0.08, 14), Mx.velvet, sx, 0.62, 1.35, t); add(cyl(0.04, 0.05, 0.6, 8), Mx.brass, sx, 0.3, 1.35, t); }
  // croupier's chip float + a few stacks
  add(new THREE.BoxGeometry(0.8, 0.05, 0.3), Mx.woodD, 0.2, 0.97, -0.65, t);
  for (let k = 0; k < 5; k++) for (let h = 0; h < 3 + (k % 3); h++) add(cyl(0.05, 0.05, 0.018, 14), chipCols[k], -0.1 + k * 0.12, 1.005 + h * 0.019, -0.65, t, { cast: false });
  // table number plate
  const s = sign('TABLE ' + (i + 1), 0.9, 0.3, { bg: '#1d1b22' }); s.scale.setScalar(0.8); place(s, -1.4, 1.25, -0.9, 0, t);
  const w = mkWheel(i === 5); w.home = i; world.add(w.grp); w.grp.position.set(...WHEEL(i)); wheels.push(w);
});
// Jagger's chip pile (T6, player side)
for (let s = 0; s < 8; s++) for (let h = 0; h < 14; h++) { const m = add(cyl(0.05, 0.05, 0.02, 14), chipCols[(s + h) % 6], 9.6 + (s % 4) * 0.13, 0.96 + h * 0.021, 5.55 + Math.floor(s / 4) * 0.13, world, { cast: false }); m.visible = false; m.userData.ord = s * 14 + h; m.userData.h = h; m.userData.base = [m.position.x, m.position.y, m.position.z]; chips.push(m); }
// proxies the cameras and the readability gate can aim at (invisible boxes): Jagger's pile and the betting spot on the felt
const proxy = (x, y, z, sx, sy, sz) => { const g = new THREE.Group(); world.add(g); g.position.set(x, y, z); const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), new THREE.MeshBasicMaterial()); m.visible = false; g.add(m); return g; };
const jPile = proxy(9.8, 1.1, 5.62, 0.6, 0.3, 0.3), feltMark = proxy(10.4, 1.0, 5.32, 0.3, 0.08, 0.3);
// 350,000 counter plaque (pops on the word)
const plaque = sign('350,000 F', 1.6, 0.5, { bg: '#1f7a4a', fg: '#fff3c0' }); place(plaque, 10.1, 2.4, 5.0); plaque.visible = false;
// champagne tray with condensation (3D drops)
const tray = new THREE.Group(); place(tray, 9.05, 0.97, 5.85); add(cyl(0.28, 0.28, 0.02, 24), Mx.steel, 0, 0, 0, tray, { cast: false });
const drops = [];
for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.4, x = Math.cos(a) * 0.15, z = Math.sin(a) * 0.15;
  add(cyl(0.012, 0.012, 0.12, 6), Mx.glass, x, 0.07, z, tray, { cast: false }); add(new THREE.ConeGeometry(0.06, 0.13, 12, 1, true), Mx.glass, x, 0.19, z, tray, { cast: false }).rotation.x = Math.PI; add(cyl(0.045, 0.02, 0.07, 12), toon({ color: '#f6e08a' }), x, 0.2, z, tray, { cast: false });
  for (let k = 0; k < 2; k++) { const d = add(sph(0.012, 8, 6), toon({ color: '#bfe8ff' }), x + 0.05 * Math.cos(k * 3), 0.24, z + 0.05 * Math.sin(k * 3), tray, { cast: false }); d.userData.y0 = 0.24; d.userData.k = i * 2 + k; drops.push(d); } }
// bar + desk corner (notebooks, lamp, calendar, clock)
add(new THREE.BoxGeometry(6, 1.1, 1), Mx.woodD, -16.8, 0.55, 8.5); add(new THREE.BoxGeometry(6.2, 0.1, 1.2), Mx.gold, -16.8, 1.12, 8.5);
for (let i = 0; i < 9; i++) { const b = add(cyl(0.07, 0.07, 0.38, 10), toon({ color: ['#2f7a4a', '#7a2f2f', '#2f4a7a'][i % 3] }), -19.3 + i * 0.55, 1.36, 8.2); add(cyl(0.03, 0.03, 0.1, 8), Mx.gold, b.position.x, 1.6, 8.2); }
const desk = new THREE.Group(); place(desk, -16, 0, -9.4); add(new THREE.BoxGeometry(2.2, 0.08, 1.0), Mx.wood, 0, 0.82, 0, desk); for (const [x, z] of [[-1, -0.4], [1, -0.4], [-1, 0.4], [1, 0.4]]) add(new THREE.BoxGeometry(0.08, 0.8, 0.08), Mx.woodD, x, 0.4, z, desk);
const notebooks = []; for (let i = 0; i < 18; i++) { const nb = add(new THREE.BoxGeometry(0.32, 0.035, 0.24), toon({ color: ['#7a2b2b', '#2f5d8a', '#3d6a3a', '#c9862f'][i % 4] }), 0.4 + (i % 3) * 0.36, 0.88 + Math.floor(i / 3) * 0.037, -0.1 + (i % 2) * 0.05, desk); nb.rotation.y = (R0() - 0.5) * 0.4; notebooks.push(nb); }
add(cyl(0.12, 0.16, 0.05, 12), Mx.brass, -0.8, 0.88, -0.2, desk); add(cyl(0.015, 0.015, 0.5, 6), Mx.brass, -0.8, 1.13, -0.2, desk); add(new THREE.ConeGeometry(0.2, 0.18, 14, 1, true), toon({ color: '#2f7a4a', side: THREE.DoubleSide }), -0.8, 1.42, -0.2, desk); add(sph(0.06), emis('#fff0b0'), -0.8, 1.36, -0.2, desk);
{ const ch = new THREE.Group(); place(ch, ...SEATS.desk().map((v, k) => (k === 1 ? 0 : v))); add(new THREE.BoxGeometry(0.52, 0.06, 0.5), Mx.woodD, 0, 0.47, 0, ch); add(new THREE.BoxGeometry(0.52, 0.55, 0.05), Mx.woodD, 0, 0.75, -0.25, ch); for (const [x, z] of [[-0.22, -0.2], [0.22, -0.2], [-0.22, 0.2], [0.22, 0.2]]) add(new THREE.BoxGeometry(0.05, 0.45, 0.05), Mx.woodD, x, 0.22, z, ch); } // desk chair
const calendar = new THREE.Group(); place(calendar, -16, 2.8, -11.9);
const calPage = (txt, sub) => cv(256, 320, (g) => { g.fillStyle = '#fbf6e8'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#b52a32'; g.fillRect(0, 0, 256, 80); g.fillStyle = '#fff'; g.font = '900 40px Georgia'; g.textAlign = 'center'; g.fillText(sub, 128, 56); g.fillStyle = '#26242a'; g.font = '900 110px Georgia'; g.fillText(txt, 128, 220); });
add(new THREE.BoxGeometry(1.5, 1.9, 0.06), toon({ map: ctex(calPage('WEEKS', 'LATER')) }), 0, 0, 0, calendar, { cast: false });
const calSign = sign('WEEKS LATER', 2.6, 0.6, { bg: '#b52a32' }); place(calSign, 0, 1.3, 0.02, 0, calendar);
const calPages = []; for (let i = 0; i < 12; i++) { const p = add(new THREE.PlaneGeometry(1.4, 1.75), toon({ map: ctex(calPage(String(i + 1), ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'][i % 7])), side: THREE.DoubleSide }), 0, 0, 0.06 + i * 0.004, calendar, { cast: false }); calPages.push(p); }
const clock = new THREE.Group(); place(clock, -5, 5.6, -11.85);
add(cyl(0.8, 0.8, 0.12, 32), Mx.gold, 0, 0, 0, clock, { cast: false }).rotation.x = Math.PI / 2; add(cyl(0.68, 0.68, 0.14, 32), Mx.white, 0, 0, 0.01, clock, { cast: false }).rotation.x = Math.PI / 2;
for (let i = 0; i < 12; i++) add(new THREE.BoxGeometry(0.04, 0.12, 0.02), Mx.black, Math.sin(i / 12 * 6.28) * 0.58, Math.cos(i / 12 * 6.28) * 0.58, 0.09, clock, { cast: false }).rotation.z = -i / 12 * 6.28;
const hourH = new THREE.Group(), minH = new THREE.Group(); clock.add(hourH); clock.add(minH); hourH.position.z = 0.1; minH.position.z = 0.11;
add(new THREE.BoxGeometry(0.06, 0.36, 0.02), Mx.black, 0, 0.16, 0, hourH, { cast: false }); add(new THREE.BoxGeometry(0.04, 0.55, 0.02), Mx.black, 0, 0.25, 0, minH, { cast: false });
// in-world signs
place(sign('NO BETS AFTER THE BELL', 3.6, 0.6, { bg: '#1d1b22' }), 6, 7.4, -11.9);
place(sign('ROULETTE', 3.0, 0.8, { bg: '#b52a32' }), -19.9, 7.2, 0, Math.PI / 2);
// palms in pots
const palm = (x, z, h = 2.4, p = world) => { const g = new THREE.Group(); g.position.set(x, 0, z); p.add(g); add(cyl(0.35, 0.28, 0.6, 14), Mx.brass, 0, 0.3, 0, g); add(cyl(0.06, 0.09, h, 8), toon({ color: '#7a5a3a' }), 0, 0.6 + h / 2, 0, g);
  const crown = new THREE.Group(); crown.position.y = 0.6 + h; g.add(crown); for (let i = 0; i < 7; i++) { const l = add(new THREE.ConeGeometry(0.16, 1.4, 4), i % 2 ? Mx.leaf : Mx.leaf2, 0, 0, 0, crown); l.geometry.translate(0, 0.7, 0); l.rotation.set(1.1, i / 7 * Math.PI * 2, 0); l.scale.set(1, 1, 0.25); }
  g.userData.crown = crown; return g; };
const palms = [[-18.5, -10.5], [18.5, -10.5], [-18.5, 10.8], [18.5, 10.8], [-5, 10.8], [5, -10.8]].map(([x, z]) => palm(x, z));
// velvet rope stanchions near the door
for (const z of [-2.2, 2.2]) for (const x of [16, 18]) { add(cyl(0.05, 0.05, 1, 8), Mx.brass, x, 0.5, z); add(sph(0.08), Mx.brass, x, 1.02, z); }
for (const z of [-2.2, 2.2]) { const r = add(new THREE.TorusGeometry(1, 0.03, 6, 20, Math.PI), Mx.velvet, 17, 0.95, z, world, { cast: false }); r.rotation.z = Math.PI; r.scale.set(1, 0.25, 1); }
// a fly buzzing around (living environment)
const fly = new THREE.Group(); world.add(fly); add(sph(0.03, 8, 6), Mx.black, 0, 0, 0, fly, { cast: false }); const wingL = add(new THREE.PlaneGeometry(0.05, 0.03), toon({ color: '#dff4ff', side: THREE.DoubleSide }), 0.03, 0.02, 0, fly, { cast: false }), wingR = wingL.clone(); wingR.position.x = -0.03; fly.add(wingR);

// ================= PLAZA (outside the east door) =================
NC.add(new THREE.PlaneGeometry(60, 60), Mx.tiles, 50, -0.01, 0).rotation.x = -Math.PI / 2;
NC.add(tbox(0.6, 12, 30, 3), Mx.stoneW, 20.7, 6, 0); // facade (door hole covered from outside by doors)
for (const z of [-1.6, 1.6]) add(new THREE.BoxGeometry(0.5, 4.6, 0.5), Mx.gold, 21.1, 2.3, z);
const doorL = add(new THREE.BoxGeometry(0.1, 4.3, 1.55), Mx.woodD, 21.05, 2.15, -0.78, world, { cast: false }), doorR = add(new THREE.BoxGeometry(0.1, 4.3, 1.55), Mx.woodD, 21.05, 2.15, 0.78, world, { cast: false });
doorL.geometry.translate(0, 0, -0.75); doorL.position.z = -1.55 + 0.02; doorR.geometry.translate(0, 0, 0.75); doorR.position.z = 1.55 - 0.02;
for (let z = -13; z <= 13; z += 4) if (Math.abs(z) > 3) { add(cyl(0.35, 0.4, 7, 16), Mx.cream, 21.3, 3.5, z); add(new THREE.BoxGeometry(1, 0.4, 1), Mx.gold, 21.3, 7.2, z); const w = NC.add(new THREE.PlaneGeometry(1.6, 3), winMat, 21.02, 3.6, z + 2); w.rotation.y = Math.PI / 2; }
add(new THREE.BoxGeometry(1.2, 0.8, 31), Mx.cream, 21.4, 8.6, 0); const dome = add(sph(3, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), Mx.roofB, 21, 12, 0); dome.scale.set(1, 0.8, 1);
for (const z of [-11, 11]) { const t = add(cyl(1.2, 1.2, 4, 16), Mx.stoneW, 21.4, 11, z); add(new THREE.ConeGeometry(1.5, 2.6, 16), Mx.roofB, 21.4, 14.3, z); }
const casinoSign = sign('CASINO DE MONTE-CARLO', 7, 1.1, { bg: '#26304d' }); place(casinoSign, 21.75, 5.6, 0, Math.PI / 2);
for (let i = 0; i < 3; i++) add(new THREE.BoxGeometry(1.6 - i * 0.0, 0.15, 6 - i * 0.6), Mx.stoneW, 21.9 + i * 0.5, 0.075 + i * 0.0, 0, world, { cast: false });
const fountain = new THREE.Group(); place(fountain, 31, 0, -6); add(cyl(2.2, 2.3, 0.6, 32), Mx.stoneW, 0, 0.3, 0, fountain); add(cyl(2.0, 2.0, 0.05, 32), toon({ color: '#5aaec4' }), 0, 0.56, 0, fountain, { cast: false }); add(cyl(0.25, 0.35, 1.6, 12), Mx.stoneW, 0, 1.2, 0, fountain); add(cyl(0.8, 0.5, 0.3, 20), Mx.stoneW, 0, 2.0, 0, fountain);
const jets = []; for (let i = 0; i < 24; i++) { const d = add(sph(0.06, 8, 6), toon({ color: '#bfe8ff' }), 0, 2, 0, fountain, { cast: false }); d.userData.k = i; jets.push(d); }
const lamps = []; for (const [x, z] of [[25, 4.5], [25, -4.5], [34, 4.5], [34, -10], [28, 10]]) { const g = new THREE.Group(); place(g, x, 0, z); add(cyl(0.08, 0.12, 4, 8), Mx.black, 0, 2, 0, g); add(sph(0.3), emis('#ffe6a0'), 0, 4.2, 0, g, { cast: false }); add(new THREE.ConeGeometry(0.35, 0.3, 8), Mx.black, 0, 4.55, 0, g); lamps.push(g); }
const plazaPalms = [[26, 8], [36, 6], [27, -10], [38, -4], [33, 12]].map(([x, z]) => palm(x, z, 3.2));
// sea + hills far
NC.add(new THREE.PlaneGeometry(400, 300), toon({ color: '#3f8fc4' }), 200, -0.3, 0).rotation.x = -Math.PI / 2;
for (let i = 0; i < 6; i++) { const h = NC.add(sph(30 + i * 6, 20, 10), toon({ color: i % 2 ? '#6f9a5a' : '#86ad60' }), 120 + i * 10, -14, -80 + i * 34); h.scale.y = 0.7; }
// fireworks + money rain pools (3D)
const bills = []; const billM = [toon({ color: '#8fbf6a' }), toon({ color: '#a9d27e' })];
for (let i = 0; i < 90; i++) { const b = add(new THREE.BoxGeometry(0.18, 0.006, 0.08), billM[i % 2], 0, -5, 0, world, { cast: false }); b.userData.r = [R0(), R0(), R0(), R0()]; bills.push(b); }
const coins = []; for (let i = 0; i < 40; i++) { const c = add(cyl(0.05, 0.05, 0.012, 16), Mx.gold, 0, -5, 0, world, { cast: false }); c.userData.r = [R0(), R0(), R0(), R0()]; coins.push(c); }
const sparks = []; for (let i = 0; i < 70; i++) { const s = add(new THREE.OctahedronGeometry(0.06), emis(['#ffe05a', '#ff8a7a', '#9fe0ff', '#c8ff9a'][i % 4]), 0, -5, 0, world, { cast: false }); s.userData.r = [R0(), R0(), R0(), R0()]; sparks.push(s); }
const sweat = []; for (let i = 0; i < 5; i++) { const g = new THREE.Group(); world.add(g); add(sph(0.035, 10, 8), toon({ color: '#8fd0f5' }), 0, 0, 0, g, { cast: false }); add(new THREE.ConeGeometry(0.032, 0.06, 10), toon({ color: '#8fd0f5' }), 0, 0.045, 0, g, { cast: false }); g.visible = false; sweat.push(g); }
const qmark = new THREE.Group(); world.add(qmark); { const t = add(new THREE.TorusGeometry(0.12, 0.035, 8, 20, Math.PI * 1.4), toon({ color: '#f2c14e' }), 0, 0.16, 0, qmark, { cast: false }); t.rotation.z = -Math.PI * 0.45; add(cyl(0.035, 0.035, 0.12, 8), toon({ color: '#f2c14e' }), 0, -0.02, 0, qmark, { cast: false }); add(sph(0.045), toon({ color: '#f2c14e' }), 0, -0.16, 0, qmark, { cast: false }); } qmark.visible = false;
const flyCoin = add(cyl(0.06, 0.06, 0.014, 18), Mx.gold, 0, -5, 0, world, { cast: false });
const puffs = []; for (let i = 0; i < 14; i++) { const p = add(sph(0.14, 10, 8), Mx.white, 0, -5, 0, world, { cast: false }); p.userData.r = [R0(), R0(), R0()]; puffs.push(p); }

// ================= MILL x∈[-82,-58] z∈[-8,8], h 7 =================
NC.add(new THREE.PlaneGeometry(24, 16), Mx.boards, -70, 0.001, 0).rotation.x = -Math.PI / 2;
NC.add(tbox(24, 7, 0.4, 3), Mx.brick, -70, 3.5, -8.2); NC.add(tbox(0.4, 7, 16, 3), Mx.brick, -82.2, 3.5, 0); NC.add(tbox(24, 7, 0.4, 3), Mx.brick, -70, 3.5, 8.2);
NC.add(tbox(0.4, 7, 6.4, 3), Mx.brick, -57.8, 3.5, -4.8); NC.add(tbox(0.4, 7, 6.4, 3), Mx.brick, -57.8, 3.5, 4.8); NC.add(tbox(0.4, 3.2, 3.2, 3), Mx.brick, -57.8, 5.4, 0);
NC.add(new THREE.BoxGeometry(24.4, 0.3, 16.4), Mx.woodD, -70, 7.1, 0);
for (let x = -80; x <= -60; x += 4) { NC.add(new THREE.BoxGeometry(0.3, 0.3, 16), Mx.woodD, x, 6.8, 0); const w = NC.add(new THREE.PlaneGeometry(2.2, 2.8), winMat, x + 2, 4.2, -7.98); for (let k = -1; k <= 1; k++) NC.add(new THREE.BoxGeometry(0.06, 2.8, 0.05), Mx.iron, x + 2 + k * 0.7, 4.2, -7.95); NC.add(new THREE.BoxGeometry(2.2, 0.06, 0.05), Mx.iron, x + 2, 4.2, -7.95); }
const millSign = sign('JAGGER & CO. · YORKSHIRE · 1873', 6, 0.9, { bg: '#3a2a1e' }); place(millSign, -68, 3.6, -7.9);
const exitSign = sign('TO MONTE CARLO  →', 2.8, 0.6, { bg: '#2f5d8a' }); place(exitSign, -58.1, 4.2, 0, -Math.PI / 2);
const spools = []; const shafts = [];
for (const z of [-1.4, 3.4, -5.2]) {
  const frame = new THREE.Group(); place(frame, -70, 0, z); add(new THREE.BoxGeometry(10, 0.9, 0.9), Mx.iron, 0, 0.45, 0, frame); add(new THREE.BoxGeometry(10, 0.12, 1.1), Mx.woodD, 0, 0.96, 0, frame); add(new THREE.BoxGeometry(10, 0.1, 0.12), Mx.iron, 0, 1.9, -0.3, frame);
  for (let x = -4.6; x <= 4.6; x += 1.15) add(new THREE.BoxGeometry(0.12, 1.9, 0.12), Mx.iron, x, 0.95, -0.4, frame);
  for (let i = 0; i < 16; i++) { const sx = -4.5 + i * 0.6, sp = new THREE.Group(); sp.position.set(sx, 1.2, 0.1); frame.add(sp); add(cyl(0.02, 0.02, 0.5, 6), Mx.steel, 0, 0, 0, sp, { cast: false }); add(cyl(0.11, 0.07, 0.3, 12), Mx.cotton, 0, 0.05, 0, sp); add(new THREE.BoxGeometry(0.02, 0.28, 0.24), Mx.wood, 0.0, 0.05, 0, sp, { cast: false });
    sp.userData.wob = z === -1.4 && i === 8; spools.push(sp); add(cyl(0.006, 0.006, 0.8, 4), Mx.cotton, sx, 1.65, -0.15, frame, { cast: false }).rotation.x = 0.3; }
  const sh = add(cyl(0.06, 0.06, 10, 8), Mx.steel, -70, 6.2, z); sh.rotation.z = Math.PI / 2; shafts.push(sh);
  for (const px of [-74, -66]) { const pu = add(cyl(0.35, 0.35, 0.18, 16), Mx.iron, px, 6.2, z); pu.rotation.z = Math.PI / 2; shafts.push(pu); add(new THREE.BoxGeometry(0.1, 5.2, 0.04), toon({ color: '#5a3524' }), px, 3.6, z + 0.2, world, { cast: false }); }
}
const millDust = []; for (let i = 0; i < 40; i++) { const d = add(sph(0.025, 6, 4), Mx.cotton, -70 + (R0() - 0.5) * 18, 1 + R0() * 4, (R0() - 0.5) * 12, world, { cast: false }); d.userData.r = [R0(), R0(), R0()]; millDust.push(d); }
for (const [x, z] of [[-80, 6.5], [-79, 6.5], [-62, -7]]) { add(new THREE.BoxGeometry(0.9, 0.9, 0.9), toon({ color: '#c9a46a' }), x, 0.45, z); add(cyl(0.3, 0.3, 0.6, 12), Mx.cotton, x, 1.2, z); }
add(new THREE.BoxGeometry(1.4, 1.0, 0.8), Mx.wood, -76, 0.5, 6.4); add(new THREE.BoxGeometry(0.5, 0.06, 0.4), toon({ color: '#f6f0dc' }), -76, 1.03, 6.4);

// ================= HOME x∈[-118,-102] z∈[-6,6] =================
NC.add(new THREE.PlaneGeometry(16, 12), Mx.boards, -110, 0.001, 0).rotation.x = -Math.PI / 2;
NC.add(new THREE.PlaneGeometry(4.5, 3.2), Mx.rug, -110, 0.01, -0.6).rotation.x = -Math.PI / 2;
const homeWall = tm(cv(256, 256, (g) => { g.fillStyle = '#e8d6a8'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#d8c08a'; for (let i = 0; i < 8; i++) g.fillRect(i * 32, 0, 12, 256); }), 6, 2);
NC.add(tbox(16, 6, 0.4, 3), homeWall, -110, 3, -6.2); NC.add(tbox(0.4, 6, 12, 3), homeWall, -118.2, 3, 0); NC.add(tbox(0.4, 6, 12, 3), homeWall, -101.8, 3, 0); NC.add(tbox(16, 6, 0.4, 3), homeWall, -110, 3, 6.2); NC.add(new THREE.BoxGeometry(16.4, 0.3, 12.4), Mx.cream, -110, 6.1, 0);
const chair = new THREE.Group(); place(chair, -110, 0, -1.5);
add(new THREE.BoxGeometry(1.3, 0.35, 1.1), Mx.velvet, 0, 0.45, 0, chair); add(new THREE.BoxGeometry(1.3, 1.1, 0.25), Mx.velvet, 0, 1.0, -0.45, chair); for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.22, 0.6, 1.1), Mx.velvet, s * 0.66, 0.7, 0, chair);
const legs = []; for (const [x, z] of [[-0.55, 0.45], [0.55, 0.45], [-0.55, -0.45], [0.55, -0.45]]) legs.push(add(cyl(0.05, 0.04, 0.3 - (x > 0 && z > 0 ? 0.04 : 0), 8), Mx.woodD, x, 0.14, z, chair));
const fire = new THREE.Group(); place(fire, -110, 0, -5.7); add(new THREE.BoxGeometry(2.4, 1.8, 0.6), Mx.stoneW, 0, 0.9, 0, fire); add(new THREE.BoxGeometry(1.4, 1.1, 0.3), Mx.black, 0, 0.6, 0.18, fire); add(new THREE.BoxGeometry(2.8, 0.15, 0.8), Mx.wood, 0, 1.85, 0.05, fire);
const flames = []; for (let i = 0; i < 5; i++) { const fl = add(new THREE.ConeGeometry(0.12, 0.5, 8), emis(i % 2 ? '#ffb43a' : '#ff7a2a'), -0.4 + i * 0.2, 0.4, 0.3, fire, { cast: false }); flames.push(fl); }
const pend = new THREE.Group(); place(pend, -114.5, 0, -5.6); add(new THREE.BoxGeometry(0.7, 2.6, 0.4), Mx.woodD, 0, 1.3, 0, pend); add(cyl(0.26, 0.26, 0.05, 20), Mx.white, 0, 2.2, 0.22, pend).rotation.x = Math.PI / 2;
const bob_ = new THREE.Group(); bob_.position.set(0, 1.8, 0.22); pend.add(bob_); add(cyl(0.012, 0.012, 0.8, 4), Mx.brass, 0, -0.4, 0, bob_, { cast: false }); add(cyl(0.12, 0.12, 0.03, 16), Mx.brass, 0, -0.82, 0.02, bob_, { cast: false }).rotation.x = Math.PI / 2;
place(sign('HOME SWEET HOME', 2.6, 0.6, { bg: '#7a2b3a' }), -106, 3.2, -5.95);
const homeWin = NC.add(new THREE.PlaneGeometry(2, 2.4), winMat, -104, 3, -5.98); add(new THREE.BoxGeometry(1.2, 0.8, 0.8), Mx.wood, -106, 0.4, -4.8); add(cyl(0.12, 0.1, 0.3, 10), toon({ color: '#c06a2a' }), -106, 0.95, -4.8); const plant = palm(-104, -4.8, 0.8);
const birdCage = new THREE.Group(); place(birdCage, -116, 0, 2); add(cyl(0.03, 0.03, 1.6, 6), Mx.brass, 0, 0.8, 0, birdCage); const bird = add(sph(0.1, 10, 8), toon({ color: '#f2c14e' }), 0, 1.85, 0, birdCage); add(new THREE.ConeGeometry(0.03, 0.08, 6), toon({ color: '#e07a2a' }), 0.1, 1.86, 0, birdCage).rotation.z = -Math.PI / 2;
for (let i = 0; i < 10; i++) { const r_ = add(cyl(0.008, 0.008, 0.6, 4), Mx.brass, Math.cos(i / 10 * 6.28) * 0.28, 1.9, Math.sin(i / 10 * 6.28) * 0.28, birdCage, { cast: false }); }
add(new THREE.ConeGeometry(0.32, 0.25, 12), Mx.brass, 0, 2.3, 0, birdCage);

// ================= WATCH ROOM x∈[60,80] z∈[-6,6] =================
NC.add(new THREE.PlaneGeometry(20, 12), toon({ color: '#4a5468' }), 70, 0.001, 0).rotation.x = -Math.PI / 2;
NC.add(tbox(20, 6, 0.4, 3), toon({ color: '#2d3446' }), 70, 3, -6.2); NC.add(tbox(0.4, 6, 12, 3), toon({ color: '#36405a' }), 59.8, 3, 0); NC.add(tbox(0.4, 6, 12, 3), toon({ color: '#36405a' }), 80.2, 3, 0); NC.add(tbox(20, 6, 0.4, 3), toon({ color: '#36405a' }), 70, 3, 6.2); NC.add(new THREE.BoxGeometry(20.4, 0.3, 12.4), toon({ color: '#bcc6d6' }), 70, 6.1, 0);
for (let x = 62; x <= 78; x += 4) NC.add(new THREE.BoxGeometry(3, 0.1, 0.6), emis('#eaf6ff'), x, 5.92, 0);
const monitors = [];
for (let r = 0; r < 3; r++) for (let c = 0; c < 5; c++) {
  const can = document.createElement('canvas'); can.width = 256; can.height = 160; const t = ctex(can);
  const g = new THREE.Group(); place(g, 66 + c * 2.0, 1.6 + r * 1.25, -5.8); add(new THREE.BoxGeometry(1.85, 1.1, 0.2), Mx.screen, 0, 0, 0, g); add(new THREE.PlaneGeometry(1.7, 0.98), new THREE.MeshBasicMaterial({ map: t }), 0, 0, 0.11, g, { cast: false });
  monitors.push({ can, t, seed: r * 5 + c }); }
const watchDesk = new THREE.Group(); place(watchDesk, 70, 0, -3.2); add(new THREE.BoxGeometry(9, 0.1, 1.4), Mx.deskM, 0, 0.82, 0, watchDesk); add(new THREE.BoxGeometry(9, 0.8, 0.1), toon({ color: '#7a8494' }), 0, 0.4, 0.65, watchDesk);
for (const x of [-3, 0, 3]) { add(new THREE.BoxGeometry(0.9, 0.06, 0.35), Mx.black, x, 0.88, 0.25, watchDesk); }
const leds = []; for (let i = 0; i < 12; i++) leds.push(add(sph(0.025, 6, 4), emis(i % 3 ? '#4cff8a' : '#ff5a5a'), -4 + i * 0.7, 0.9, -0.5, watchDesk, { cast: false }));
place(sign('WHEEL SURVEILLANCE', 4.4, 0.7, { bg: '#2f5d8a', edge: '#9fd0ff' }), 70, 5.3, -5.95);
place(sign('STAFF ONLY', 1.8, 0.5, { bg: '#b52a32', edge: '#fff' }), 79.95, 2.6, 2, -Math.PI / 2);
for (const x of [64, 76]) { add(cyl(0.35, 0.3, 0.5, 12), Mx.steel, x, 0.25, 4.5); palm(x, 4.5, 1.2); }
const camDome = []; for (const x of [62, 78]) camDome.push(add(sph(0.25, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), Mx.black, x, 5.95, -4.8, world, { cast: false }));
const drawMonitor = (m, f) => { const g = m.can.getContext('2d'); g.fillStyle = '#10301f'; g.fillRect(0, 0, 256, 160); g.save(); g.translate(128, 80); g.rotate(f * 0.06 + m.seed);
  for (let i = 0; i < 37; i++) { g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 66, i / 37 * 6.283, (i + 1) / 37 * 6.283); g.fillStyle = i === 0 ? '#1f8a4a' : i % 2 ? '#1d1b22' : '#c8282f'; g.fill(); }
  g.fillStyle = '#8a5530'; g.beginPath(); g.arc(0, 0, 36, 0, 7); g.fill(); g.restore(); g.fillStyle = '#fff'; g.beginPath(); g.arc(128 + Math.cos(-f * 0.11 + m.seed) * 58, 80 + Math.sin(-f * 0.11 + m.seed) * 58, 5, 0, 7); g.fill();
  g.fillStyle = '#9fffb8'; g.font = 'bold 16px monospace'; g.fillText('CAM ' + (m.seed + 1) + '  ● REC', 8, 20); g.fillText('TABLE ' + ((m.seed % 6) + 1), 8, 150); m.t.needsUpdate = true; };

// ---------- per-frame world state ----------
const bias = wheels[5], plain1 = wheels[0];
const lerpV = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
// ================= STORY PROPS (real 3D; every important verb has a physical action) =================
// --- open notebooks that fill with numbers as the wheel spins (T2 clerk, Jagger's desk, the modern watcher) ---
const NUMSEQ = (seed, hot) => { const r = P.rng(seed), out = []; for (let i = 0; i < 60; i++) out.push(hot && r() < 0.45 ? HOT[Math.floor(r() * 9)] : Math.floor(r() * 37)); return out; };
const mkNotebook = (x, y, z, ry, seed, hot) => {
  const can = document.createElement('canvas'); can.width = 512; can.height = 360; const t = ctex(can);
  const g = new THREE.Group(); place(g, x, y, z, ry);
  add(new THREE.BoxGeometry(0.46, 0.014, 0.32), Mx.woodD, 0, 0, 0, g, { cast: false });
  const page = add(new THREE.PlaneGeometry(0.44, 0.3), toon({ map: t }), 0, 0.009, 0, g, { cast: false }); page.rotation.x = -Math.PI / 2; page.userData.noOutline = true;
  const flip = add(new THREE.PlaneGeometry(0.21, 0.3), toon({ color: '#fbf6e8', side: THREE.DoubleSide }), 0, 0.012, 0, g, { cast: false }); flip.geometry.translate(0.105, 0, 0); flip.rotation.x = -Math.PI / 2; flip.visible = false;
  const pencil = new THREE.Group(); g.add(pencil); add(cyl(0.007, 0.007, 0.15, 6), toon({ color: '#f2c14e' }), 0, 0.075, 0, pencil, { cast: false }); add(new THREE.ConeGeometry(0.007, 0.02, 6), toon({ color: '#3a2a22' }), 0, -0.01, 0, pencil, { cast: false }).rotation.x = Math.PI;
  const nums = NUMSEQ(seed, hot); let drawn = -1;
  const slot = (k) => { const pg = k < 14 ? 0 : 1, row = k % 14, col = Math.floor(row / 7); return [(pg ? 0.03 : -0.2) + col * 0.085, -0.12 + (row % 7) * 0.037]; };
  return { g, flip, pencil, slot, set(n, writing) {
    n = Math.max(0, Math.min(28, n)); const key = n * 10 + Math.round(writing * 9);
    if (key !== drawn) { drawn = key; const c = can.getContext('2d'); c.fillStyle = '#fbf6e8'; c.fillRect(0, 0, 512, 360); c.fillStyle = '#e8dcc0'; c.fillRect(252, 0, 8, 360);
      c.strokeStyle = '#a8c8e8'; c.lineWidth = 2; for (let l = 0; l < 8; l++) { c.beginPath(); c.moveTo(10, 30 + l * 44); c.lineTo(502, 30 + l * 44); c.stroke(); }
      c.font = '900 34px Georgia, serif'; c.textAlign = 'left';
      for (let k = 0; k < n; k++) { const [sx, sy] = slot(k), px = (sx + 0.22) / 0.44 * 512, py = (sy + 0.15) / 0.3 * 360; const v = nums[k]; c.fillStyle = HOT.includes(v) && hot ? '#b52a32' : '#1d1b22';
        const txt = String(v), frac = k === n - 1 ? writing : 1; c.save(); c.beginPath(); c.rect(px - 4, py - 34, 60 * frac + 4, 44); c.clip(); c.fillText(txt, px, py); c.restore(); }
      t.needsUpdate = true; }
    const [sx, sy] = slot(Math.max(0, n - 1)); pencil.position.set(sx + 0.03 + 0.04 * writing, 0.03 + 0.012 * Math.abs(Math.sin(writing * 12)), sy); pencil.rotation.set(0.35, 0, -0.5); } };
};
const nbT2 = mkNotebook(0.9, 0.958, -3.36, 0, 11, false);
const nbDesk = mkNotebook(-15.55, 0.875, -9.12, 0.15, 23, true);
const nbWatch = mkNotebook(70.85, 0.885, -2.68, 0, 37, true); /* beside the keyboard, not under it */
// --- the six coins the engineer tosses to his clerks ---
const payCoins = PAY.map(() => add(cyl(0.075, 0.075, 0.016, 18), Mx.gold, 0, -5, 0, world, { cast: false }));
// --- a bet stack (hand -> felt), the croupier's payout pile, and a real rake ---
const betStack = new THREE.Group(); world.add(betStack); for (let k = 0; k < 5; k++) add(cyl(0.05, 0.05, 0.02, 14), chipCols[k % 6], 0, k * 0.021, 0, betStack, { cast: false });
const payPile = new THREE.Group(); world.add(payPile); for (let s = 0; s < 3; s++) for (let h = 0; h < 6; h++) add(cyl(0.05, 0.05, 0.02, 14), chipCols[(s + h) % 6], (s - 1) * 0.11, h * 0.021, 0, payPile, { cast: false });
const rake = new THREE.Group(); world.add(rake); add(cyl(0.012, 0.012, 1.2, 6), Mx.woodD, 0, 0, 0.6, rake, { cast: false }).rotation.x = Math.PI / 2; add(new THREE.BoxGeometry(0.34, 0.04, 0.03), Mx.woodD, 0, 0, 0, rake, { cast: false });
// --- nine number tiles that pop over the lopsided wheel ---
const numTiles = new THREE.Group(); world.add(numTiles);
HOT.forEach((n, k) => { const c = cv(128, 128, (g) => { g.fillStyle = '#ffe05a'; g.fillRect(0, 0, 128, 128); g.strokeStyle = '#3a2a1e'; g.lineWidth = 10; g.strokeRect(5, 5, 118, 118); g.fillStyle = '#b52a32'; g.font = '900 78px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(n, 64, 70); });
  const m = add(new THREE.BoxGeometry(0.17, 0.17, 0.03), [Mx.woodD, Mx.woodD, Mx.woodD, Mx.woodD, toon({ map: ctex(c) }), Mx.woodD], 0, 0, 0, numTiles, { cast: false }); m.userData.k = k; });
// --- the scratch: a pulsing ring around the gouge so the eye finds it ---
const scratchRing = add(new THREE.TorusGeometry(0.13, 0.009, 8, 32), emis('#ffe05a'), 0.35, 0.118, 0.39, bias0(), { cast: false }); scratchRing.rotation.x = -Math.PI / 2; scratchRing.visible = false;
function bias0() { return wheels[5].grp; }
// --- money sacks for the walk-out ---
const sackTex = cv(256, 256, (g) => { g.fillStyle = '#d8c08a'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#2f7a4a'; g.font = '900 150px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('F', 128, 140); });
const mkSack = (s) => { const g = new THREE.Group(); world.add(g); const b = add(sph(0.3, 18, 14), toon({ map: ctex(sackTex) }), 0, 0, 0, g); b.scale.set(1, 1.1, 0.85); b.rotation.y = -Math.PI / 2;
  add(cyl(0.08, 0.14, 0.14, 12), toon({ color: '#c9ad74' }), 0, 0.36, 0, g); add(new THREE.TorusGeometry(0.09, 0.02, 6, 14), toon({ color: '#7a4a2a' }), 0, 0.32, 0, g).rotation.x = Math.PI / 2; g.scale.setScalar(s); g.visible = false; return g; };
const sacks = [mkSack(1.15), mkSack(0.85), mkSack(0.85)];
// --- office chairs in the watch room (the watchers sit on real seats) ---
for (const k of ['watch1', 'watch2']) { const [x, y, z] = SEATS[k](), g = new THREE.Group(); place(g, x, 0, z); add(cyl(0.28, 0.28, 0.08, 18), Mx.black, 0, y - 0.04, 0, g); add(new THREE.BoxGeometry(0.5, 0.55, 0.07), Mx.black, 0, y + 0.3, -0.28, g); add(cyl(0.035, 0.035, y - 0.1, 8), Mx.steel, 0, (y - 0.1) / 2 + 0.06, 0, g);
  for (let i = 0; i < 5; i++) { const l = add(new THREE.BoxGeometry(0.04, 0.04, 0.32), Mx.steel, Math.sin(i * 1.257) * 0.16, 0.05, Math.cos(i * 1.257) * 0.16, g); l.rotation.y = i * 1.257; } }

// --- the wrench: a real 3D tool whose jaw sits on the engine bolt while Jagger turns it (contact verified in qaFrame) ---
const BOLT = [-69.75, 1.28, -1.22];
const wrench = new THREE.Group(); world.add(wrench);
add(new THREE.BoxGeometry(0.035, 0.03, 0.52), Mx.steel, 0, 0, 0.26, wrench, { cast: false });
add(new THREE.TorusGeometry(0.045, 0.016, 6, 12, Math.PI * 1.4), Mx.steel, 0, 0, -0.01, wrench, { cast: false }).rotation.x = Math.PI / 2;
add(cyl(0.03, 0.03, 0.05, 8), Mx.gold, 0, 0, 0, wrench, { cast: false }); // bolt head under the jaw
wrench.visible = false;
payCoins.forEach((c) => c.scale.setScalar(1.6));
// named props the camera may not cut (camsafe keep boxes)
const KEEP = { plaque: () => plaque, chair: () => chair, tiles: () => numTiles, scratch: () => scratchRing, nbT2: () => nbT2.g, nbDesk: () => nbDesk.g, nbWatch: () => nbWatch.g, bet: () => betStack,
  champagneTray: () => tray, rake: () => rake, pile: () => jPile, wrench: () => wrench.children[0], bolt: () => wrench, /* readability is judged on the handle; the jaw sits inside the bolt mount by design */ frets: () => bias.frets, biasWheel: () => bias.grp, plainWheel: () => plain1.grp,
  coin: () => { const live = payCoins.filter((c) => c.position.y > -1); if (!live.length) return payCoins[0]; const v = new THREE.Vector3(); return live.reduce((b, c) => { v.copy(c.position).project(camera); const d = v.z < 1 ? Math.hypot(v.x, v.y) : 9; return d < b[1] ? [c, d] : b; }, [live[0], 99])[0]; }, /* the coin the eye follows: the one nearest frame centre */ sacks: () => sacks[0], felt: () => feltMark };
// aim provider for story.js: world position (bounding-box centre) of a named prop at frame f, world matrices updated first
const aimBox = new THREE.Box3(); let aimF = null;
setAim((name, f) => { const o = KEEP[name] && KEEP[name](); if (!o) return null; if (aimF !== f) { worldState(worldAt(f), f); const P = COMPS[compIndex(f)].pos; attachProps(actorsAt(f, T), f, { position: { x: P[0], z: P[2] } }); aimF = f; }
  o.updateWorldMatrix(true, true); aimBox.setFromObject(o); if (aimBox.isEmpty()) { const v = new THREE.Vector3(); o.getWorldPosition(v); return [v.x, v.y, v.z]; }
  const c = aimBox.getCenter(new THREE.Vector3()); return [c.x, c.y, c.z]; });
window.aimAt = (n, f) => { const o = KEEP[n] && KEEP[n](); if (!o) return null; worldState(worldAt(f), f); { const P = COMPS[compIndex(f)].pos; attachProps(actorsAt(f, T), f, { position: { x: P[0], z: P[2] } }); } o.updateWorldMatrix(true, true); aimBox.setFromObject(o); return [aimBox.min.toArray().map(v=>+v.toFixed(2)), aimBox.max.toArray().map(v=>+v.toFixed(2))]; };
window.actsAt = (f) => actorsAt(f, T).map((a) => [a.id, +a.x.toFixed(2), +a.y.toFixed(2), +a.z.toFixed(2), a.sit ? 1 : 0]);
window.occlDbg = (f) => { const { C } = evalFrame(f); const o = wrench.children[0]; tmpBox.setFromObject(o); const c = tmpBox.getCenter(new THREE.Vector3()), e = tmpBox.getSize(new THREE.Vector3()).multiplyScalar(0.3); return [[0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,0,1]].map(([i,j,k]) => { const sp = [c.x+i*e.x, c.y+j*e.y, c.z+k*e.z]; const d = new THREE.Vector3(sp[0]-C.pos[0], sp[1]-C.pos[1], sp[2]-C.pos[2]), L = d.length(); d.normalize(); ray.set(new THREE.Vector3(...C.pos), d); ray.near = 0.05; ray.far = L - 0.02; const h = ray.intersectObjects(occluders.filter((m) => m.visible && m.parent.visible), false).find((h) => !isPart(h.object, o)); return h ? [h.object.geometry.type, h.distance.toFixed(2), L.toFixed(2), h.object.getWorldPosition(new THREE.Vector3()).toArray().map(v=>+v.toFixed(2))] : null; }); };


function updateProps(sh, f) {
  // notebooks: one number per spin (24 f), the pencil writes it
  const spin = (f0) => { const t = Math.max(0, f - f0); return [Math.floor(t / 24) + 1, clamp((t % 24) / 10)]; };
  if (f >= 706) { const [n, w] = spin(706); nbT2.set(n, w); } else nbT2.set(0, 0);
  nbDesk.set(28, 1); nbDesk.flip.visible = sh === 'weeks' && f < 1120; if (nbDesk.flip.visible) nbDesk.flip.rotation.z = Math.PI * MO.smooth(clamp(((f - 1026) % 24) / 14)); nbDesk.pencil.visible = false;
  if (f >= BEAT.write) { const [n, w] = spin(BEAT.write - 48); nbWatch.set(n, w); } else nbWatch.set(6, 1);
  // pay coins arc from the engineer's hand to each clerk
  payCoins.forEach((c, k) => { const p = PAY[k], t = (f - p.f0) / (p.f1 - p.f0); if (sh !== 'hook' || t < 0 || t > 1) { c.position.y = -5; return; }
    const st = STOOL(p.i, 2), a = [-3.1, 1.45, 8.7], b = [st[0] - 0.25, 1.75, st[2]]; c.position.set(lerp(a[0], b[0], t), lerp(a[1], b[1], t) + 1.1 * Math.sin(t * Math.PI), lerp(a[2], b[2], t)); c.rotation.set(f * 0.6, 0, f * 0.3); });
  // bet: hand -> felt, waits, then rides the payout to Jagger's pile
  betStack.visible = false; payPile.visible = false; rake.visible = false;
  const pileAt = [9.85, 0.975, 5.6], felt = [10.4, 0.975, 5.32], crHand = [11.25, 1.12, 4.05];
  if (sh === 'bets' || sh === 'night') BEAT.bets.forEach((b, k) => {
    const w = BEAT.wins[k]; if (f < b || f >= w + 18) return; betStack.visible = true;
    const hand = k === 0 ? [10.25, 1.12, 6.2] : [10.35, 1.25, 6.7], t = clamp((f - b) / 12), tp = clamp((f - w - 2) / 16);
    if (f < w + 2) betStack.position.set(lerp(hand[0], felt[0], t), lerp(hand[1], felt[1], t) + 0.25 * Math.sin(t * Math.PI), lerp(hand[2], felt[2], t));
    else betStack.position.set(...lerpV(felt, pileAt, MO.smooth(tp)));
  });
  const rakeAt = (head) => { rake.visible = true; rake.position.set(...head); rake.lookAt(crHand[0], crHand[1], crHand[2]); };
  if (sh === 'bets' || sh === 'night') for (const w of BEAT.wins.slice(0, 3)) if (f >= w + 2 && f < w + 20) {
    const t = MO.smooth(clamp((f - w - 2) / 16)), p = lerpV([10.95, 0.975, 4.45], pileAt, t); payPile.visible = t < 0.98; payPile.position.set(...p); rakeAt([p[0] + 0.12, 1.0, p[2] - 0.14]); }
  if (sh === 'loses') for (const w of BEAT.lose) if (f >= w - 2 && f < w + 20) { const t = MO.smooth(ramp(f, w, w + 18)); rakeAt([9.75 + 1.1 * t, 1.0, 5.75 - 1.15 * t]); }
  // nine numbers pop over the wheel, one by one
  numTiles.visible = sh === 'weeks' && f >= 1187; if (numTiles.visible) { const c = bias.grp.position; numTiles.children.forEach((m) => { const k = m.userData.k, a = -1.05 + k * 0.2625, p = MO.back(clamp((f - 1187 - k * 4) / 8));
    m.position.set(c.x + Math.sin(a) * 0.62, c.y + 0.42 + Math.cos(a) * 0.22 + 0.02 * Math.sin(f * 0.2 + k), c.z + 0.05); m.scale.setScalar(Math.max(0.01, p)); m.rotation.set(0, 0, 0.1 * Math.sin(f * 0.1 + k)); }); }
  // the wrench turns the bolt: jaw on the bolt, handle swinging toward Jagger's hand
  wrench.visible = sh === 'mill' && f >= 410 && f < 486;
  if (wrench.visible) { wrench.position.set(...BOLT); wrench.rotation.set(0, 0, 0); wrench.lookAt(-69.55, 1.16 + 0.1 * Math.sin(f * 0.4), -0.38); /* handle toward Jagger's hands */ }
  // scratch ring pulses while we look at it
  scratchRing.visible = sh === 'scratch' && f >= 2218 && f < 2300; if (scratchRing.visible) scratchRing.scale.setScalar(1 + 0.25 * Math.sin((f - 2218) * 0.4));
}

// props that hang on an actor (wheels carried in the swap, money sacks): placed in front of the card, toward the camera
function attachProps(list, f, cam) {
  const toCam = (a) => { const dx = cam.position.x - a.x, dz = cam.position.z - a.z, l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; };
  const byId = (id) => list.find((a) => a.id === id);
  const sh = shotAt(f).id;
  if (sh === 'swap') {
    const s = swapState(f);
    const hang = (w, act, from, to) => {
      if (!act || !s.carry) return;
      const [cx, cz] = toCam(act), held = [act.x + cx * 0.42, 1.18, act.z + cz * 0.42];
      const p = f < BEAT.swap[1] ? lerpV(from, held, s.up) : f >= BEAT.swap[2] ? lerpV(held, to, s.down) : held;
      w.grp.position.set(...p); const tilt = 0.55 * (f < BEAT.swap[1] ? s.up : 1 - s.down);
      w.grp.rotation.set(-tilt * cz, 0, tilt * cx);
    };
    hang(bias, byId('croupier'), WHEEL(5), WHEEL(0)); hang(plain1, byId('croupier2'), WHEEL(0), WHEEL(5));
  }
  sacks.forEach((g) => { g.visible = false; });
  if (sh === 'out') [['jagger', 0.75, 0.4], ['clerk2', 1.15, 0], ['clerk4', 1.15, 0]].forEach(([id, h, side], k) => { const a = byId(id); if (!a) return;
    const [cx, cz] = toCam(a); sacks[k].visible = true; sacks[k].position.set(a.x + cx * 0.4 - cz * side, a.y + h + 0.03 * Math.sin(f * 0.5 + k), a.z + cz * 0.4 + cx * side); sacks[k].rotation.y = Math.atan2(cx, cz) + Math.PI / 2; });
}
function worldState(W, f) {
  const sh = W.shot, t30 = f / 30;
  // windows follow the light
  winMat.color.set(lightFor(shotAt(f), f).win || '#bfe3ff');
  // curtains + chandeliers + palms: always alive
  for (const cu of curtains) { const pa = cu.geometry.attributes.position, b0 = cu.userData.base; for (let i = 0; i < pa.count; i++) { const y = b0[i * 3 + 1]; pa.setZ(i, Math.sin(f * 0.07 + b0[i * 3] * 4 + y * 0.8) * 0.06 * (2.7 - y) / 5); } pa.needsUpdate = true; }
  chands.forEach((c, i) => { c.rotation.z = 0.015 * Math.sin(f * 0.04 + i); c.rotation.x = 0.01 * Math.sin(f * 0.033 + i * 2); });
  [...palms, ...plazaPalms].forEach((p, i) => { p.userData.crown.rotation.y = 0.05 * Math.sin(f * 0.05 + i); p.userData.crown.rotation.z = 0.04 * Math.sin(f * 0.07 + i * 1.7); });
  // wheel positions: biased wheel starts on T6; swapped with T1 overnight
  // (while they are carried, attachProps() hangs the two wheels on the croupiers' hands)
  bias.grp.rotation.set(0, 0, 0); plain1.grp.rotation.set(0, 0, 0);
  if (f < BEAT.swap[0]) { bias.grp.position.set(...WHEEL(5)); plain1.grp.position.set(...WHEEL(0)); }
  else { bias.grp.position.set(...WHEEL(0)); plain1.grp.position.set(...WHEEL(5)); }
  wheels.forEach((w, i) => {
    const slow = (sh === 'weeks' && f > 1112) || (sh === 'scratch' && f > 2222) || (sh === 'rebuild' && f > 2452 && f < 2488);
    const spin = slow ? 0.02 : 0.09 + i * 0.006;
    w.rotor.rotation.y = f * spin + i;
    // the lopsided wheel visibly wobbles on its spindle (strongly in the close-ups)
    const wobA = w === bias ? (sh === 'weeks' && f >= 1112 ? 0.15 : 0.025) : 0; // lopsided: an obvious see-saw in the close-up
    w.rotor.rotation.x = wobA * Math.sin(f * 0.35); w.rotor.rotation.z = wobA * Math.cos(f * 0.35);
    // "rebuilds every wheel": croupiers lift the rotor out of the bowl, turn it, drop it back (T1, then T2)
    const rb = w === bias ? 0 : i === 1 ? 12 : -1;
    if (rb >= 0 && sh === 'rebuild') { const [r0, r1] = BEAT.rebuild, up = MO.smooth(ramp(f, r0 + rb, r0 + rb + 10)) * (1 - MO.smooth(ramp(f, r1 + rb - 10, r1 + rb)));
      w.rotor.position.y = 0.08 + 0.42 * up; w.rotor.rotation.x += 0.45 * up; w.rotor.rotation.y += up * (f - r0) * 0.05; } else w.rotor.position.y = 0.08;
    const ba = -f * (slow ? 0.05 : 0.21) + i * 1.3, br = 0.48 - 0.1 * clamp(((f + i * 37) % 160) / 160);
    w.ball.position.set(Math.cos(ba) * br, 0.1 + 0.01 * Math.sin(f * 0.9 + i), Math.sin(ba) * br);
    w.hot.forEach((h) => { h.visible = false; });
    // dividers move every day (stepwise jumps on the beat)
    w.frets.rotation.y = f >= BEAT.frets ? (Math.floor((f - BEAT.frets) / 10) + MO.smooth(clamp(((f - BEAT.frets) % 10) / 6))) * 0.17 : 0; // dividers slide a full pocket each step
    w.fretM.color.set(sh === 'rebuild' && f >= BEAT.frets && (f - BEAT.frets) % 10 < 3 ? '#fffbe6' : '#d9a944');
  });
  if ((sh === 'weeks' && f >= 1187) || (sh === 'scratch' && f >= 2288)) bias.hot.forEach((h, k) => { const p = MO.back(clamp((f - (sh === 'weeks' ? 1187 : 2288) - k * 3) / 8)); h.visible = p > 0.05; h.scale.setScalar(Math.max(0.01, p)); });
  // Jagger's chips grow with each win, disappear when he loses
  let n = 0; for (const wv of BEAT.wins) if (f >= wv + 18) n += 14 + (wv === 1427 ? 10 : 0);
  if (sh === 'night') n = Math.round(lerp(38, 112, MO.smooth(ramp(f, 1454, 1545))));
  if (sh === 'loses') n = 112;
  const RAKE_TO = [1.1, 0, -1.15];
  if (['bets', 'night', 'loses'].includes(sh)) chips.forEach((c) => {
    const b = c.userData.base, half = c.userData.ord < 56 ? 0 : 1, w = BEAT.lose[half], t = sh === 'loses' ? MO.smooth(ramp(f, w, w + 18)) : 0;
    c.visible = c.userData.ord < n && t < 0.98; c.position.set(b[0] + RAKE_TO[0] * t, b[1], b[2] + RAKE_TO[2] * t); });
  else chips.forEach((c) => { c.visible = false; });
  { const t = sh === 'loses' ? MO.smooth(ramp(f, BEAT.lose[f >= BEAT.lose[1] - 4 ? 1 : 0], BEAT.lose[f >= BEAT.lose[1] - 4 ? 1 : 0] + 18)) : 0; jPile.position.set(9.8 + RAKE_TO[0] * t, 1.1, 5.62 + RAKE_TO[2] * t); }
  plaque.visible = sh === 'night' && f >= 1491; if (plaque.visible) { const p = MO.back(clamp((f - 1491) / 12)); plaque.scale.setScalar(Math.max(0.01, p)); plaque.position.y = 2.4 + 0.05 * Math.sin(f * 0.1); }
  // condensation drops slide down the glasses
  drops.forEach((d) => { d.position.y = d.userData.y0 - ((f * 0.004 + d.userData.k * 0.07) % 0.16); });
  // croupier sweat (3D drops)
  sweat.forEach((s, i) => { const on = sh === 'night' && f > 1576; s.visible = on; if (on) { const ph = ((f - 1576) * 0.035 + i * 0.21) % 1; s.position.set(11.3 + 0.28 * (i % 2 ? 1 : -1) + i * 0.02, 1.75 - ph * 0.9, 3.95 + 0.1); s.rotation.z = Math.PI; } });
  // question mark over Jagger
  qmark.visible = sh === 'loses' && f >= 1822; if (qmark.visible) { const p = MO.back(clamp((f - 1822) / 10)); qmark.scale.setScalar(Math.max(0.01, p) * 1.2); qmark.position.set(10.55, 2.35 + 0.04 * Math.sin(f * 0.2), 6.2); qmark.rotation.y = 0.4 * Math.sin(f * 0.1); }
  // the coin the clerk refuses to bet (flips in the air)
  if (sh === 'hook' && f >= 150) { const t = clamp((f - 150) / 40); flyCoin.position.set(0.95 + 0.1 * t, 1.55 + 0.35 * Math.sin(t * Math.PI), 6.2 + 0.1 * t); flyCoin.rotation.x = f * 0.5; } else flyCoin.position.y = -5;
  // money rain: two million francs, Jagger's wins, the walk-out
  const rain = (cx, cz, f0, f1, spread = 2.5, top = 4) => bills.forEach((b, i) => { const r = b.userData.r, life_ = (f - f0) / 30 - r[0] * 0.8; if (f < f0 || f > f1 || life_ < 0) { b.position.y = -5; return; }
    const y = top - ((life_ * (0.9 + r[1] * 0.4)) % 1) * top; b.position.set(cx + (r[2] - 0.5) * spread + 0.3 * Math.sin(life_ * 3 + i), y, cz + (r[3] - 0.5) * spread); b.rotation.set(life_ * 3 + i, life_ * 2, Math.sin(life_ * 4 + i) * 0.8); });
  if (sh === 'million') rain(10.4, 5.4, 249, 305, 3.2, 4.4); else if (sh === 'out') rain(24, 0.4, 2588, 2647, 6, 7); else if (sh === 'night' && f > 1491 && f < 1545) rain(10.3, 5.3, 1491, 1545, 1.8, 3.5); else bills.forEach((b) => { b.position.y = -5; });
  const burst = (cx, cy, cz, f0, dur = 30, pool = coins, sp = 2.4) => pool.forEach((c, i) => { const r = c.userData.r, t = (f - f0) / 30; if (f < f0 || t > dur / 30) { c.position.y = -5; return; }
    const vx = (r[0] - 0.5) * sp, vz = (r[1] - 0.5) * sp, vy = 2.4 + r[2] * 2.4; c.position.set(cx + vx * t, Math.max(cy - 0.2, cy + vy * t - 4.9 * t * t), cz + vz * t); c.rotation.set(t * 9 + i, t * 5, 0); });
  let cf = -1; for (const wv of [...BEAT.wins, 249]) if (f >= wv && f < wv + 30) cf = wv;
  if (sh === 'out') burst(24, 2, 0.4, 2600, 47, coins, 4); else if (cf >= 0) burst(cf === 2330 ? -8.9 : 10.6, 1.0, cf === 2330 ? -3.4 : 5.6, cf); else coins.forEach((c) => { c.position.y = -5; });
  // sparkles: glint on the scratch, chip wins, fireworks outside, nine numbers
  sparks.forEach((s) => { s.position.y = -5; });
  const sparkle = (cx, cy, cz, f0, dur, rad, cnt = 12) => { for (let i = 0; i < cnt; i++) { const s = sparks[i + (f0 % 3) * 20], r = s.userData.r, t = (f - f0) / dur; if (t < 0 || t > 1) continue; const a = r[0] * 6.28, e = r[1] * 1.2 - 0.3; s.position.set(cx + Math.cos(a) * Math.cos(e) * rad * t, cy + Math.sin(e) * rad * t, cz + Math.sin(a) * Math.cos(e) * rad * t); s.scale.setScalar(Math.max(0.01, 1 - t) * (0.6 + r[2])); s.rotation.set(f * 0.2, f * 0.3, 0); } };
  if (sh === 'scratch' && f >= 2225 && f < 2290) { const p = bias.grp.position; sparkle(p[0] ?? p.x, (p.y ?? 0) + 0.09, (p.z ?? 0) + 0.38, 2225 + Math.floor((f - 2225) / 20) * 20, 20, 0.12, 8); }
  for (const wv of BEAT.wins) if (f >= wv && f < wv + 20 && sh !== 'rebuild') sparkle(10.0, 1.3, 5.6, wv, 20, 0.6);
  if (sh === 'rebuild' && f >= 2330 && f < 2352) sparkle(-8.3, 1.3, -3.0, 2330, 22, 0.7);
  if (sh === 'mill' && f >= 410 && f < 486) sparkle(-69.75, 1.28, -1.22, 410 + Math.floor((f - 410) / 16) * 16, 10, 0.16, 8);
  if (sh === 'rebuild' && f >= BEAT.rebuild[0] + 10 && f < BEAT.rebuild[1] - 10) sparkle(-8.9, 1.5, -4.0, BEAT.rebuild[0] + 10 + Math.floor((f - BEAT.rebuild[0] - 10) / 14) * 14, 12, 0.25, 8);
  if (sh === 'rebuild' && f >= BEAT.frets) sparkle(-8.9, 1.05, -4.0, BEAT.frets + Math.floor((f - BEAT.frets) / 10) * 10, 8, 0.4, 10);
  if (sh === 'out' || (sh === 'million' && f >= 257)) { const cx = sh === 'out' ? 30 : 10.4, cy = sh === 'out' ? 9 : 3.6, cz = sh === 'out' ? -2 : 5; for (let k = 0; k < 3; k++) { const f0 = (sh === 'out' ? 2570 : 257) + k * 14; sparkle(cx + (k - 1) * 3, cy + k * 0.8, cz + k, f0, 24, sh === 'out' ? 2.6 : 1.4, 20); } }
  // puffs: chair being dragged, clerks marching dust
  puffs.forEach((p, i) => { const r = p.userData.r; let on = false;
    if (sh === 'chair' && f >= BEAT.move && f < BEAT.move + 33) { const t = (f - BEAT.move) / 33; on = true; p.position.set(-110 - 1.4 * clamp(t * 2) + (r[0] - 0.5) * 0.9, 0.1 + t * 0.4 * r[1], -1.0 + (r[2] - 0.5) * 0.8); p.scale.setScalar(Math.max(0.01, (1 - t) * (0.6 + r[0]))); }
    if (sh === 'send') { const t = ((f * 0.03 + r[0]) % 1); on = true; p.position.set((f < 644 ? -64 : 26) + (r[1] - 0.5) * 4, 0.1 + t * 0.3, 0.6 + (r[2] - 0.5) * 1.6); p.scale.setScalar(Math.max(0.01, (1 - t) * 0.6)); }
    if (!on) p.position.y = -5; });
  // calendar pages fly off ("weeks later", "every single day")
  const flipFrom = sh === 'weeks' ? 1026 : sh === 'rebuild' && f >= 2488 ? 2488 : -1;
  calPages.forEach((p, i) => { if (flipFrom < 0) { p.position.set(0, 0, 0.06 + i * 0.004); p.rotation.set(0, 0, 0); p.visible = true; return; }
    const t = (f - flipFrom - (11 - i) * 3) / 24; if (t <= 0) { p.position.set(0, 0, 0.06 + i * 0.004); p.rotation.set(0, 0, 0); return; }
    p.position.set(Math.sin(i) * t * 1.5, -t * t * 2.5 + t * 0.6, 0.1 + t * 2.2); p.rotation.set(-t * 2, t * (i % 2 ? 2 : -2), t * 1.5); p.visible = t < 1.6; });
  calSign.visible = sh === 'weeks';
  // clock: fast-forward on "all day"
  const cl = sh === 'sits' && f > 845 ? (f - 845) * 0.35 + 845 * 0.002 : sh === 'swap' ? (f - 1860) * 0.5 + 3.72 : f * 0.002;
  minH.rotation.z = -cl * 12; hourH.rotation.z = -cl;
  // fly loops around the active table
  const fc = sh === 'laugh' ? [0.6, 1.6, -3] : sh === 'bets' || sh === 'night' ? [10.4, 1.7, 5.4] : [0, 2, 2];
  fly.position.set(fc[0] + Math.cos(f * 0.13) * 0.6 + Math.sin(f * 0.31) * 0.2, fc[1] + 0.2 * Math.sin(f * 0.23), fc[2] + Math.sin(f * 0.11) * 0.5); wingL.rotation.y = (f % 2) * 1.2; wingR.rotation.y = -(f % 2) * 1.2;
  // mill: spinning spools (one wobbles), shafts turning, cotton dust drifting
  spools.forEach((s) => { s.rotation.y = f * 0.6; if (s.userData.wob) { s.rotation.x = 0.12 * Math.sin(f * 0.6); s.rotation.z = 0.12 * Math.cos(f * 0.6); s.position.x = -4.5 + 8 * 0.6 + 0.03 * Math.sin(f * 0.6); } });
  shafts.forEach((s, i) => { s.rotation.x = f * 0.2; });
  millDust.forEach((d, i) => { const r = d.userData.r; d.position.y = 1 + ((r[0] * 4 + f * 0.004 * (0.5 + r[1])) % 4.5); d.position.x = -70 + (r[2] - 0.5) * 18 + 0.3 * Math.sin(f * 0.02 + i); });
  // home: fire flicker, pendulum, bird hop, chair moves and wobbles
  flames.forEach((fl, i) => { fl.scale.y = 0.8 + 0.4 * Math.abs(Math.sin(f * 0.4 + i * 1.7)); fl.position.y = 0.4 + 0.05 * Math.sin(f * 0.5 + i); });
  bob_.rotation.z = 0.35 * Math.sin(f * 0.16); bird.position.y = 1.85 + 0.06 * Math.abs(Math.sin(f * 0.3));
  const mv = MO.smooth(ramp(f, BEAT.move, BEAT.move + 22)); chair.position.x = homeChairX(f);
  chair.rotation.z = sh === 'chair' ? chairWob(f) : 0;
  chair.rotation.y = sh === 'chair' ? 0.25 * mv : 0;
  // plaza: doors open for the walk-out, fountain jets
  const op = sh === 'out' ? MO.smooth(ramp(f, 2555, 2570)) : sh === 'send' ? 1 : 0; doorL.rotation.y = op * 1.2; doorR.rotation.y = -op * 1.2;
  jets.forEach((j) => { const k = j.userData.k, t = ((f * 0.02 + k / 24) % 1), a = k / 24 * 6.28; j.position.set(Math.cos(a) * 0.9 * t, 2.1 + 1.4 * t - 2.6 * t * t, Math.sin(a) * 0.9 * t); });
  // watch room: live monitors, blinking LEDs, cameras panning
  if (sh === 'today') monitors.forEach((m) => drawMonitor(m, f));
  leds.forEach((l, i) => { l.visible = ((f >> 3) + i) % 4 !== 0; });
  camDome.forEach((c, i) => { c.rotation.y = 0.6 * Math.sin(f * 0.03 + i); });
  waterU.t.value = t30;
  updateProps(sh, f);
}

// ---------- cards ----------
const CW = 1200, CH = 2000, CM = 2.25; // canvas px, card height in metres (design 600x1000 -> 2.25 m)
const cardGeo = new THREE.PlaneGeometry(CM * 0.6, CM); cardGeo.translate(0, CM / 2 - CM * 0.025, 0);
const blobTex = P.tex(P.radial('20,14,30', 0.6));
class Card {
  constructor(scale = 1) {
    [this.c, this.g] = (() => { const c = document.createElement('canvas'); c.width = CW; c.height = CH; return [c, c.getContext('2d')]; })();
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4;
    this.mat = new THREE.MeshBasicMaterial({ map: this.t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, fog: true });
    this.mesh = new THREE.Mesh(cardGeo, this.mat); this.mesh.userData.nd = cardNd(this.t); this.mesh.castShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.t, alphaTest: 0.5 });
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, fog: true }));
    this.blob.rotation.x = -Math.PI / 2; this.blob.userData.ndSkip = true; this.blob.renderOrder = 1;
    scene.add(this.mesh); scene.add(this.blob); this.key = ''; this.mesh.visible = this.blob.visible = false;
  }
  draw(key, fn) {
    if (key === this.key) return; this.key = key;
    const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH); g.setTransform(CW / 600, 0, 0, CH / 1000, 0, 0);
    const p = new T.Pen(g); fn(p); this.t.needsUpdate = true;
  }
}
const cards = []; const getCard = (i) => cards[i] || (cards[i] = new Card());

// ---------- render targets & post ----------
const rtColor = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType });
const rtNd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtInk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsGeo = new THREE.PlaneGeometry(2, 2);
const fs = (mat) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(fsGeo, mat)); return s; };
const inkU = { col: { value: rtColor.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, px: { value: 1.6 }, fogCol: { value: new THREE.Color() },
  sat: { value: 1.08 }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, vig: { value: 0.22 }, flash: { value: 0 } };
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D col, nd; uniform vec2 res; uniform float px, sat, vig, flash; uniform vec3 fogCol, lift, gain; varying vec2 vUv;
  float edgeAt(vec2 uv, float r){
    vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.;
    float e = 0.; float rr = r * clamp(7./d, .62, 1.25);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7 ? .39 : 0.); float k = i>7 ? .5 : 1.;
      vec2 o = vec2(cos(a), sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o);
      float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue;            // character cards: never outlined by the world ink
      if (card) ds = 1e4;                        // sky
      vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006, .02, (ds - d)/d));                           // depth jump, near side only
      if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88, .72, dot(n, ns)) * .9); // crease
    }
    return e * (1. - smoothstep(140., 520., d)*.8);
  }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    float e = edgeAt(vUv, px);
    c = mix(c, vec3(.012,.01,.014), e);
    if (flash < -0.5) c = vec3(e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    c = c*gain + lift;
    vec2 q = vUv-.5; c *= 1. - vig*dot(q*vec2(1.,.75), q*vec2(1.,.75))*2.2;
    c = mix(c, vec3(1.), flash);
    gl_FragColor = vec4(c,1.); }` }));
const dofU = { src: { value: rtInk.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, cinf: { value: 0 }, near: { value: 1 } };
const dofScene = fs(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf, near; varying vec2 vUv;
  float coc(vec2 uv){ float d = texture2D(nd, uv).a; if (d <= 0.) d = 2000.; float k = 1. - focus/d; return k > 0. ? cinf*k : min(-k*cinf*near, cinf*1.4); }
  void main(){
    float c0 = coc(vUv);
    if (cinf < .5 || c0 < .6) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    vec3 acc = vec3(0.); float wsum = 0.;
    for (int i=0;i<48;i++){ float fi = float(i); float r = sqrt((fi+.5)/48.); float a = fi*2.39996;
      vec2 o = vec2(cos(a), sin(a))*r*c0/res; float cs = coc(vUv+o);
      float w = smoothstep(r*c0-1.5, r*c0+.5, cs + .5);
      acc += texture2D(src, vUv+o).rgb*w; wsum += w; }
    gl_FragColor = linearToOutputTexel(vec4(acc/max(wsum,1e-3), 1.)); }` }));
// final copy with sRGB handled by the renderer output (we render to screen with linear->sRGB in the shader chunk)
dofScene.children[0].material.toneMapped = false;

// ---------- per-frame state ----------
const tmpV = new THREE.Vector3();
function applyLight(L, f) {
  hemi.color.set(L.sky); hemi.groundColor.set(L.ground); hemi.intensity = L.hemi;
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
  waterU.deep.value.set(L.waterDeep); waterU.shal.value.set(L.waterShal); waterU.glint.value.set(L.glint);
}
function placeSun(L, focus) {
  // sun direction from azimuth/elevation in world space
  const az = rx(L.az), el = rx(L.el); tmpV.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  skyU.sunDir.value.copy(tmpV);
  sun.position.copy(focus).addScaledVector(tmpV, 80); sun.target.position.copy(focus);
  const ext = L.shadowExt || 30, sc = sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 200; sc.updateProjectionMatrix();
}

function drawActors(list, cam) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  list.forEach((a, i) => {
    const c = getCard(i);
    c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s, s);
    c.mesh.rotation.set(0, Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.color.set(a.tint || '#ffffff'); c.mat.opacity = a.alpha ?? 1;
    c.mesh.castShadow = a.shadow !== false;
    c.mesh.renderOrder = a.order || 2;
    if (a.blob !== false && a.y < DECK + 0.5) { c.blob.visible = true; c.blob.position.set(a.x, (a.ground ?? DECK) + 0.02, a.z); c.blob.scale.set(0.95 * s, 0.6 * s, 1); }
  });
}

const helmetState = (h) => {
  helmet.visible = !!h; if (!h) return;
  helmet.position.set(h.x, h.y, h.z); helmet.rotation.set(h.rx || 0, h.ry || 0, h.rz || 0); helmet.scale.setScalar(h.s || 0.17);
};

const swapForNd = (on) => {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (on) {
      o.userData.mat0 = o.material;
      if (o.userData.ndSkip) { o.userData.vis0 = o.visible; o.visible = false; return; }
      if (o === sky || o.userData.sky) { o.userData.vis0 = o.visible; o.visible = false; return; }
      o.material = o.userData.nd || ndMat;
    } else {
      o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; }
    }
  });
};

const drawFrame = (f, wx = 0) => {
  const S = shotAt(f), L = lightFor(S, f), C = camAt(f);
  if (wx) { // whip-pan: swing the view sideways, roll and widen
    const a = wx * 0.9, dx = C.look[0] - C.pos[0], dz = C.look[2] - C.pos[2];
    C.look = [C.pos[0] + dx * Math.cos(a) - dz * Math.sin(a), C.look[1], C.pos[2] + dx * Math.sin(a) + dz * Math.cos(a)];
    C.roll = (C.roll || 0) + wx * 16; C.fov += Math.abs(wx) * 12;
  }
  applyLight(L, f);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0));
  camera.fov = C.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const W_ = worldAt(f); worldState(W_, f);
  placeSun(L, new THREE.Vector3(...(C.shadowAt || C.look)));
  const ACT = actorsAt(f, T); attachProps(ACT, f, camera);
  drawActors([...ACT, ...fxAt(f, T)], camera);
  helmetState(W_.helmet);
  sky.position.copy(camera.position);
  for (const c of clouds) c.quaternion.copy(camera.quaternion);
  // pass A: colour
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  // pass B: normal + depth
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  if (window.DEBUG_ND) { const dm = new THREE.MeshBasicMaterial({ map: rtNd.texture }); const ds = fs(dm); renderer.setRenderTarget(null); renderer.render(ds, fsCam); return true; }
  // ink + grade
  const D = dofAt(f);
  inkU.px.value = 2.5; inkU.flash.value = window.DEBUG_E ? -1 : (C.flash || 0); inkU.vig.value = L.vig ?? 0.22;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  // lens
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf; dofU.near.value = D.near ?? 1;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};
const whipTex = new THREE.FramebufferTexture(renderer.domElement.width, renderer.domElement.height);
const whipMat = new THREE.ShaderMaterial({ uniforms: { t: { value: whipTex }, a: { value: 0 } }, transparent: true, depthTest: false, depthWrite: false,
  vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: 'uniform sampler2D t; uniform float a; varying vec2 v; void main(){ gl_FragColor = vec4(texture2D(t, v).rgb, a); }' });
const whipScene = fs(whipMat);
window.renderFrame = (f) => {
  const F = WHIPS.find((x) => f >= x - 4 && f < x + 4);
  if (F === undefined) return drawFrame(f);
  const k = f - (F - 4), w = MO.smooth ? MO.smooth((k + 0.5) / 8) : (k + 0.5) / 8;
  drawFrame(Math.min(f, F - 1), (k + 1) / 8);            // old set, whipping out
  renderer.setRenderTarget(null); renderer.copyFramebufferToTexture(new THREE.Vector2(0, 0), whipTex);
  drawFrame(Math.max(f, F), -(1 - w));                    // new set, whipping in
  const ac = renderer.autoClear; renderer.autoClear = false; whipMat.uniforms.a.value = 1 - w;
  renderer.setRenderTarget(null); renderer.render(whipScene, fsCam); renderer.autoClear = ac;
  return true;
};
// ================= QA + CAMERA SAFETY (no rendering: steps the timeline and measures) =================
const SETS = [
  { name: 'home', x: [-118, -101], b: [-117.7, 0.25, -5.7, -102.3, 5.6, 5.7] },
  { name: 'mill', x: [-83, -57], b: [-81.7, 0.25, -7.7, -58.3, 6.5, 7.7] },
  { name: 'casino', x: [-21, 20.5], b: [-19.7, 0.25, -11.7, 19.7, 8.7, 11.7] },
  { name: 'plaza', x: [20.5, 55], b: [21.0, 0.25, -14, 50, 16, 14] },
  { name: 'watch', x: [58, 82], b: [60.3, 0.25, -5.7, 79.7, 5.7, 5.7] },
];
const setOf = (p) => SETS.find((s) => p[0] >= s.x[0] && p[0] < s.x[1]);
const SKIP = new Set([...payCoins, betStack, payPile, rake, numTiles, scratchRing, ...sacks, ...coins, ...bills, ...sparks, ...sweat, qmark, flyCoin, ...puffs, ...jets, ...drops, ...millDust, fly]);
const skipped = (o) => { for (let p = o; p; p = p.parent) if (SKIP.has(p)) return true; return false; };
const solidMeshes = [], occluders = [];
world.updateMatrixWorld(true);
world.traverse((o) => { if (!o.isMesh || skipped(o)) return; const t = o.geometry.type; if (o.position.y < -2) return;
  o.geometry.computeBoundingSphere(); if (o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) > 0.06) occluders.push(o);
  if (t === 'BoxGeometry' || t === 'CylinderGeometry') solidMeshes.push(o); });
const boxCache = new Map(), tmpBox = new THREE.Box3();
const isDynamic = (o) => { for (let p = o; p; p = p.parent) if (p === chair || p === doorL || p === doorR || wheels.some((w) => w.grp === p)) return true; return false; };
const collide = (pos) => {
  for (const o of solidMeshes) { if (!o.visible) continue;
    let b = boxCache.get(o); if (!b || isDynamic(o)) { o.updateWorldMatrix(true, false); b = new THREE.Box3().setFromObject(o); boxCache.set(o, b); }
    if (pos[0] > b.min.x - 0.08 && pos[0] < b.max.x + 0.08 && pos[1] > b.min.y - 0.08 && pos[1] < b.max.y + 0.08 && pos[2] > b.min.z - 0.08 && pos[2] < b.max.z + 0.08) return (o.geometry.type[0]) + '@' + [b.min.x, b.min.y, b.min.z].map((v) => v.toFixed(1)).join(','); }
  return null;
};
const ray = new THREE.Raycaster();
const objectBetween = (from, to) => {
  const d = new THREE.Vector3(to[0] - from[0], to[1] - from[1], to[2] - from[2]), L = d.length(); d.normalize();
  ray.set(new THREE.Vector3(...from), d); ray.far = Math.max(0.01, L - 0.32); ray.near = 0.1;
  const hit = ray.intersectObjects(occluders.filter((o) => o.visible && o.parent.visible), false)[0];
  return hit ? hit.object.geometry.type + '@' + [hit.point.x, hit.point.y, hit.point.z].map((v) => v.toFixed(1)).join(',') : null;
};
// keep/need props: 8 bbox corners + how much of the prop is hidden (raycast against solid meshes + actor cards in front)
const isPart = (hit, o) => { for (let q = hit; q; q = q.parent) if (q === o) return true; return false; };
const keepBoxes = (comp, C, acts) => [...new Set([...(comp.keep || []), ...Object.keys(comp.need || {})])].map((name) => { const o = KEEP[name] && KEEP[name](); if (!o || !o.visible) return null; o.updateWorldMatrix(true, true); tmpBox.setFromObject(o); if (tmpBox.isEmpty()) return null;
  const a = tmpBox.min, b = tmpBox.max, pts = []; for (const x of [a.x, b.x]) for (const y of [a.y, b.y]) for (const z of [a.z, b.z]) pts.push([x, y, z]);
  let occl = 0;
  if (C) { const c = tmpBox.getCenter(new THREE.Vector3()), e = tmpBox.getSize(new THREE.Vector3()).multiplyScalar(0.3), samples = o.isMesh && o.geometry ? (() => { o.geometry.computeBoundingBox(); const lb = o.geometry.boundingBox, lc = lb.getCenter(new THREE.Vector3()), le = lb.getSize(new THREE.Vector3()).multiplyScalar(0.3); // sample inside the mesh's own oriented box, not the empty corners of its world box
      return [[0, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]].map(([i, j, k]) => new THREE.Vector3(lc.x + i * le.x, lc.y + j * le.y, lc.z + k * le.z).applyMatrix4(o.matrixWorld).toArray()); })()
      : [[0, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, 0, 1]].map(([i, j, k]) => [c.x + i * e.x, c.y + j * e.y, c.z + k * e.z]);
    const faces = acts ? CS.faceMetrics(C, acts) : [], B = CS.basis(C);
    let blocked = 0;
    for (const sp of samples) {
      const d = new THREE.Vector3(sp[0] - C.pos[0], sp[1] - C.pos[1], sp[2] - C.pos[2]), L = d.length(); d.normalize(); ray.set(new THREE.Vector3(...C.pos), d); ray.near = 0.05; ray.far = L - 0.02;
      const hit = ray.intersectObjects(occluders.filter((m) => m.visible && m.parent.visible), false).find((h) => !isPart(h.object, o));
      const q = CS.project(C, sp, B), card = faces.some((m) => !m.behind && m.z < q.z - 0.1 && (((q.x - m.x) / m.rx) ** 2 + ((q.y - m.y) / m.ry) ** 2 < 1 || (Math.abs(q.x - m.x) < 0.55 * m.rx && q.y < m.y - m.ry && q.y > m.y - 3.2 * m.ry))); // the drawn head and torso, not the card's empty rectangle
      if (hit || card) blocked++;
    }
    occl = blocked / samples.length; }
  return { name, pts, occl }; }).filter(Boolean);
const seatList = (f) => [...TABLES.flatMap((_, i) => [0, 1, 2].map((k) => STOOL(i, k))), ...Object.values(SEATS).map((s) => s(f))];
const headOf = (a) => [a.x, a.y + (a.sit ? 287 : 542) * a.face.sc * 0.00225, a.z];
const groundY = (x, z) => (x > 21.1 && x < 23.7 && Math.abs(z) < 3 ? 0.15 : 0);
const prevHeads = new Map();
const evalFrame = (f, camOverride) => {
  const W_ = worldAt(f); const C = camOverride || camAt(f);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0)); camera.updateMatrixWorld();
  worldState(W_, f); const acts = actorsAt(f, T); attachProps(acts, f, camera); world.updateMatrixWorld(true);
  const ci = compIndex(f), set = setOf(COMPS[ci].pos);
  // during the arrival move (and whip/cut settle) the outgoing and incoming subjects share the frame
  let comp = COMPS[ci]; if (ci > 0 && f - comp.f < 13) { const P = COMPS[ci - 1]; comp = { ...comp, arriving: true, arrivalT: (f - comp.f) / 13, inSubj: comp.macro || comp.wide ? [] : (comp.subj || null), subj: [...new Set([...(P.subj || []), ...(comp.subj || [])])], macro: comp.macro && P.macro, wide: comp.wide && P.wide, closeup: comp.closeup || P.closeup }; if (!comp.subj.length) delete comp.subj; }
  const res = CS.checkFrame({ comp, cam: C, actors: acts, bounds: set && set.b, collide, keep: keepBoxes(comp, C, acts) });
  // objects between the lens and a principal face
  for (const id of res.principals) { const a = acts.find((x) => x.id === id); if (!a) continue; const hit = objectBetween(C.pos, headOf(a)); if (hit) res.issues.push({ type: 'face_occluded_by_object', who: id, detail: hit }); }
  return { C, acts, comp, ci, res };
};
window.qaFrame = (f) => {
  const { C, acts, comp, ci, res } = evalFrame(f);
  const sh = shotAt(f).id, cut = WHIPS.some((w) => Math.abs(f - w) < 5) || [306, 1965].includes(f);
  // actor physics: floor contact, seats, intersections, teleports
  const seats = seatList(f);
  for (const a of acts) {
    const gy = groundY(a.x, a.z);
    if (a.sit) { const s = seats.reduce((m, p) => Math.min(m, Math.hypot(p[0] - a.x, p[2] - a.z) + 3 * Math.abs(p[1] - (a.y - (a.roll ? Math.abs(a.roll) * 0.25 : 0)))), 9); if (s > 0.3) res.issues.push({ type: 'unsupported_sit', who: a.id, detail: +s.toFixed(2) }); }
    else { if (a.y < gy - 0.01) res.issues.push({ type: 'feet_below_floor', who: a.id, detail: +(a.y - gy).toFixed(3) }); if (a.y > gy + 0.1) res.issues.push({ type: 'floating', who: a.id, detail: +(a.y - gy).toFixed(3) }); }
    const h = headOf(a), p = prevHeads.get(a.id);
    const onScreen = res.faces.some((m) => m.who === a.who && !m.behind && m.vis > 0);
    if (p && p.f === f - 1 && !cut && (onScreen || p.on)) { const d = Math.hypot(h[0] - p.h[0], h[1] - p.h[1], h[2] - p.h[2]); if (d > (sh === 'swap' ? 1.0 : 0.3)) res.issues.push({ type: 'actor_teleport', who: a.id, detail: +d.toFixed(2) }); }
    prevHeads.set(a.id, { f, h, on: onScreen });
  }
  for (let i = 0; i < acts.length; i++) for (let j = i + 1; j < acts.length; j++) { const a = acts[i], b = acts[j]; if (a.sit || b.sit) continue; if (Math.hypot(a.x - b.x, a.z - b.z) < 0.42) res.issues.push({ type: 'actors_intersect', who: a.id, detail: b.id }); }
  // hand-prop contact: the wrench jaw sits on the bolt and its handle ends in Jagger's hand zone
  if (wrench.visible) { const j = acts.find((x) => x.id === 'jagger'), end = new THREE.Vector3(0, 0, 0.52).applyMatrix4(wrench.matrixWorld);
    const jaw = Math.hypot(wrench.position.x - BOLT[0], wrench.position.y - BOLT[1], wrench.position.z - BOLT[2]), hand = j ? Math.hypot(end.x - j.x, end.z - j.z) : 9;
    if (jaw > 0.03 || hand > 0.45 || Math.abs(end.y - (j ? j.y + 1.1 : 0)) > 0.35) res.issues.push({ type: 'prop_contact', who: 'wrench', detail: [+jaw.toFixed(2), +hand.toFixed(2), +end.y.toFixed(2)] }); }
  // carried props must stay on the hands
  if (sh === 'swap') { const s = swapState(f); if (s.carry && f >= BEAT.swap[1] && f < BEAT.swap[2]) for (const [w, id] of [[bias, 'croupier'], [plain1, 'croupier2']]) { const a = acts.find((x) => x.id === id), d = Math.hypot(w.grp.position.x - a.x, w.grp.position.z - a.z); if (d > 0.7 || Math.abs(w.grp.position.y - 1.18) > 0.1) res.issues.push({ type: 'prop_detached', who: id, detail: +d.toFixed(2) }); } }
  const faces = res.faces.filter((m) => !m.behind && m.vis > 0).map((m) => ({ id: m.who, x: +m.x.toFixed(3), y: +m.y.toFixed(3), rx: +m.rx.toFixed(3), ry: +m.ry.toFixed(3), vis: +m.vis.toFixed(2), size: +m.size.toFixed(3) }));
  const props = (res.props || []).map((p) => ({ ...p, box: p.box && p.box.map((v) => +v.toFixed(3)) }));
  return { f, shot: sh, comp: comp.f, flags: ['macro', 'wide', 'closeup'].filter((k) => comp[k]), principals: res.principals, faces, props, need: comp.need || null, issues: res.issues, cam: { pos: C.pos.map((v) => +v.toFixed(2)), look: C.look.map((v) => +v.toFixed(2)), fov: +C.fov.toFixed(1) } };
};
// solve every composition: test all of its frames (arrival, drift, tracking, shake, handheld) and nudge it until clean
window.solveCams = (only, base = {}) => {
  const live = { ...base }; setCamFix(live);
  const ends = COMPS.map((c, i) => (COMPS[i + 1] ? COMPS[i + 1].f : TOTAL));
  const evalComp = (i, fix) => { live[COMPS[i].f] = fix; setCamFix(live); const out = []; for (let f = COMPS[i].f; f < ends[i]; f += 1) { const r = evalFrame(f); out.push({ issues: r.res.issues, cam: r.C }); } return out; };
  const out = {};
  COMPS.forEach((c, i) => {
    if (only && !only.includes(c.f)) { if (live[c.f]) out[c.f] = live[c.f]; return; }
    const r = CS.solveCompSearch(c, (fix) => evalComp(i, fix));
    live[c.f] = r.fix; setCamFix(live); out[c.f] = { ...r.fix, left: r.left, v: r.v };
  });
  setCamFix(out); return out;
};
window.setCamFix = setCamFix;
window.CAMFIX_LIVE = CAMFIX; // partial solves start from the stored corrections
window.TOTAL = TOTAL;
window.ready = true;
// ================= CHARACTER LAB (experimental, additive only) =================
// window.renderLabStill(spec) renders ONE still of the existing world, light, ink, DOF and grade with external character cards.
// It never touches drawFrame()/renderFrame(): it is a separate copy of the same pass order, called only by the lab page.
// spec = { frame, cam?: {pos, look, fov, roll}, dof?: {focus, cinf, near}, actors: [{x, y, z, s, flip, yaw, key, draw(pen)}] }
window.renderLabStill = (spec) => {
  const f = spec.frame ?? 0, S = shotAt(f), L = lightFor(S, f), C = { ...camAt(f), flash: 0, ...(spec.cam || {}) };
  applyLight(L, f);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0));
  camera.fov = C.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const W_ = worldAt(f); worldState(W_, f);
  placeSun(L, new THREE.Vector3(...(C.shadowAt || C.look)));
  attachProps(actorsAt(f, T), f, camera);              // world props stay where the story keeps them
  drawActors(spec.actors || [], camera);               // only the lab cast is drawn
  helmetState(null);
  sky.position.copy(camera.position);
  for (const c of clouds) c.quaternion.copy(camera.quaternion);
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  const D = { ...dofAt(f), ...(spec.dof || {}) };
  inkU.px.value = 2.5; inkU.flash.value = 0; inkU.vig.value = L.vig ?? 0.22;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf; dofU.near.value = D.near ?? 1;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};
window.labCamAt = (f) => camAt(f);
