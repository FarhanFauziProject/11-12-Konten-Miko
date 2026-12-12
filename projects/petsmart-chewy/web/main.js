import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { SETS, buildWorld, paintCounter, paintChart, paintBig, paintTicker } from './world.js';
import * as S from './story.js';
import { CAMFIX } from './camfix.js';
import * as CS from './camsafe.js';
import { M as MO } from './motion.js';
CS.DEFAULTS.aspect = 1920 / 1080; // 16:9 long-form

const PX = /proxy/.test(location.hash) ? 0.25 : 1; // #proxy = quarter-res moving proxy for the QA gate
const W = Math.round(1920 * PX), H = Math.round(1080 * PX); // long-form 16:9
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


// clouds: painted billboards far away (no fog, no ink)
const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 14; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 650 + r() * 250; m.position.set(Math.cos(a) * d, 120 + r() * 160, Math.sin(a) * d); m.scale.setScalar(160 + r() * 140);
    m.userData.ndSkip = true; m.renderOrder = -1; scene.add(m); clouds.push(m);
  } }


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


// ---------- world ----------
const { world, H: WH, Mx } = buildWorld({ scene, toon, add, box, tbox, M });
window.SETS = SETS; window.T = T;
const DECK = 0;

// ---------- lights per set (characters are unlit cards; these only touch the world) ----------
export const LIGHTS = {
  APT:    { sky: '#fff3dc', ground: '#b89a7a', hemi: 1.15, sun: '#ffe2b0', sunI: 1.6, az: -60, el: 40, fog: '#efe2c8', fogNear: 30, fogFar: 160, skyTop: '#7fb6e8', skyHor: '#f3e3c4', sat: 1.1, vig: 0.2, shadowExt: 12 },
  WH:     { sky: '#f4f6fa', ground: '#9a9488', hemi: 1.25, sun: '#fff1d0', sunI: 1.5, az: -70, el: 62, fog: '#dfe3e8', fogNear: 35, fogFar: 160, skyTop: '#8fc0ec', skyHor: '#eef3f6', sat: 1.08, vig: 0.18, shadowExt: 30 },
  STORE:  { sky: '#f8f8f2', ground: '#c9c0aa', hemi: 1.35, sun: '#ffffff', sunI: 1.1, az: 30, el: 70, fog: '#efe9da', fogNear: 30, fogFar: 140, skyTop: '#8fc0ec', skyHor: '#f3ead8', sat: 1.12, vig: 0.16, shadowExt: 30 },
  LOT:    { sky: '#cfe6ff', ground: '#c9a978', hemi: 1.0, sun: '#fff0cc', sunI: 2.2, az: 40, el: 38, fog: '#f2dcb8', fogNear: 60, fogFar: 420, skyTop: '#4f9be0', skyHor: '#f6dcae', sunDisc: '#fff6d0', sunSize: 0.012, sat: 1.12, vig: 0.18, shadowExt: 34 },
  BOARD:  { sky: '#eef4ff', ground: '#8a90a6', hemi: 1.2, sun: '#ffe6c0', sunI: 1.5, az: 20, el: 25, fog: '#c9d8ee', fogNear: 40, fogFar: 260, skyTop: '#5b8fd6', skyHor: '#f3d6b0', sat: 1.1, vig: 0.2, shadowExt: 18 },
  EXCH:   { sky: '#fff6e4', ground: '#b8a888', hemi: 1.25, sun: '#ffe8c0', sunI: 1.4, az: -30, el: 60, fog: '#efe2c8', fogNear: 40, fogFar: 180, skyTop: '#7fb6e8', skyHor: '#f3e3c4', sat: 1.14, vig: 0.18, shadowExt: 32 },
  STREETDAY: { sky: '#dff0ff', ground: '#7a9a5a', hemi: 1.1, sun: '#fff0cc', sunI: 2.0, az: 50, el: 42, fog: '#d8e8f4', fogNear: 50, fogFar: 320, skyTop: '#4f9be0', skyHor: '#e8f2f8', sunDisc: '#fff6d0', sunSize: 0.012, sat: 1.12, vig: 0.18, shadowExt: 30 },
  STREET: { sky: '#6f8fd6', ground: '#2f3f6a', hemi: 1.15, sun: '#bcd0ff', sunI: 1.1, az: -120, el: 35, fog: '#3d5a9a', fogNear: 30, fogFar: 260, skyTop: '#1d3a8a', skyHor: '#4f72c0', sunDisc: '#000000', sunSize: 0, sat: 1.15, vig: 0.24, shadowExt: 30, gain: '#e8f0ff' },
};
const water0 = { waterDeep: '#2f6f8f', waterShal: '#5fa8bf', glint: '#e9f6ff' };
function applyLight(L) {
  hemi.color.set(L.sky); hemi.groundColor.set(L.ground); hemi.intensity = L.hemi;
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
}
const tmpV = new THREE.Vector3();
function placeSun(L, focus) {
  const az = rx(L.az), el = rx(L.el); tmpV.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  skyU.sunDir.value.copy(tmpV); sun.position.copy(focus).addScaledVector(tmpV, 80); sun.target.position.copy(focus);
  const ext = L.shadowExt || 30, sc = sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 200; sc.updateProjectionMatrix();
}

// ---------- story state of the world (all optional; defaults = calm) ----------
// st: { letters 0..104, apScreen, belt (metres moved), counter, stacks 0..10, cards, busyLot, tumble 0..1, chart, loans 0..40, ladder,
//       trap 0..1, slices 0..1 (20% lifted) , slices2 0..1 (16.5% dropped), crate, bell 0..1, tape 0..1, pct, tow 0..1, carIn 0..1, garage 0..1 }
const clamp01 = (v) => Math.max(0, Math.min(1, v));
function worldState(st, f) {
  WH.letters.forEach((m, i) => { m.visible = i < (st.letters ?? 104); });
  WH.beltBoxes.forEach((b, i) => { b.position.x = ((-15 + i * 2.6 + (st.belt ?? f * 0.03)) % 31 + 31) % 31 - 15.5; });
  paintCounter(WH, st.counter ?? 1287);
  WH.floorStacks.forEach((s, i) => { s.visible = i < (st.stacks ?? 4); });
  WH.lotCarsBusy.forEach((c) => { c.visible = !!st.busyLot; });
  const tw = st.tumble ?? 0.5; WH.tumble.position.set(-16 + tw * 30, 0.45, 6 - tw * 6); WH.tumble.rotation.set(0, 0, -tw * 30);
  paintChart(WH, st.chart ?? 'both', st.chartK ?? 1);
  WH.loans.forEach((m, i) => { m.visible = i < (st.loans ?? 12); });
  WH.ladder.visible = (st.loans ?? 12) > 30 || !!st.ladder;
  WH.loanSign.position.y = 0.9;
  const tr = clamp01(st.trap ?? 0); WH.trap.rotation.z = tr * Math.PI * 0.985;
  const s1 = clamp01(st.slice20 ?? 0), s2 = clamp01(st.slice16 ?? 0);
  WH.slice20.position.set(0.85 + s1 * 2.6, 0.6 + s1 * 2.5, -s1 * 1.6); WH.slice20.rotation.z = -s1 * 0.2;
  // 16.5 % slides toward the trapdoor (crate at x=-6 local, trap at x=+5) and drops
  const sx = 1.3 + Math.min(1, s2 * 1.4) * 13.4, drop = Math.max(0, s2 * 1.4 - 1) / 0.4; WH.slice16.position.set(sx, 0.6 - drop * 1.9, 0); WH.slice16.visible = drop < 1;
  WH.crate.visible = st.crate !== false;
  WH.bell.rotation.z = Math.sin((st.bell ?? 0) * Math.PI * 6) * 0.25 * (st.bell ?? 0);
  const tp = st.tape ?? 0; WH.tape.forEach((t) => { const y = t.userData.p.y - tp * (14 + t.userData.v * 8); t.position.set(t.userData.p.x + Math.sin(f * 0.05 + t.userData.s) * 0.3, Math.max(0.03, y), t.userData.p.z); t.rotation.set(f * 0.07 + t.userData.s, f * 0.05, y < 0.05 ? Math.PI / 2 : 0); t.visible = tp > 0; });
  paintBig(WH, st.pct ?? 0, f); paintTicker(WH, f);
  const tw2 = clamp01(st.tow ?? 0); WH.tow.position.x = 30 - tw2 * 28;
  const ci = clamp01(st.carIn ?? 0); WH.debtCar.position.set(-6.5 + Math.min(1, ci * 2) * 20.7, 0, -Math.max(0, ci * 2 - 1) * 5.6); WH.debtCar.rotation.y = Math.PI / 2 + ci * Math.PI / 2 * 0; 
  WH.garageDoor.position.y = 1.2 + clamp01(st.garage ?? 0) * 2.2;
  WH.fish.forEach((fi) => { fi.position.z = fi.userData.z0 + Math.sin(f * 0.03 + fi.userData.ph) * 1.4; fi.rotation.y = Math.cos(f * 0.03 + fi.userData.ph) > 0 ? -Math.PI / 2 : Math.PI / 2; });
  WH.aptSign.visible = true; WH.moon.visible = st.moon !== false;
}

function drawActors(list, cam) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  list.forEach((a, i) => {
    const c = getCard(i); c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s, s);
    c.mesh.rotation.set(0, Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.color.set('#ffffff'); c.mat.opacity = a.alpha ?? 1; c.mesh.castShadow = a.shadow !== false; c.mesh.renderOrder = a.order || 2;
    if (a.blob !== false) { c.blob.visible = true; c.blob.position.set(a.x, (a.ground ?? a.y) + 0.02, a.z); c.blob.scale.set(0.95 * s, 0.6 * s, 1); }
  });
}
const swapForNd = (on) => {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (on) { o.userData.mat0 = o.material; if (o.userData.ndSkip || o === sky || o.userData.sky) { o.userData.vis0 = o.visible; o.visible = false; return; } o.material = o.userData.nd || ndMat; }
    else { o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; } }
  });
};

// spec = { set, f, cam: { pos, look, fov, roll }, dof: { focus, cinf, near }, actors: [...cards], st: {...world state} }
window.renderSpec = (spec) => {
  const f = spec.f ?? 0, L = { ...LIGHTS[spec.lightKey || spec.set], ...(spec.light || {}) }, C = spec.cam;
  applyLight(L);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0));
  camera.fov = C.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  worldState(spec.st || {}, f);
  placeSun(L, new THREE.Vector3(...C.look));
  drawActors(spec.actors || [], camera);
  sky.position.copy(camera.position);
  for (const c of clouds) c.quaternion.copy(camera.quaternion);
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  const D = { focus: 6, cinf: 6, near: 1, ...(spec.dof || {}) };
  inkU.px.value = Math.max(1, 2.5 * PX); inkU.flash.value = 0; inkU.vig.value = L.vig ?? 0.2;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf; dofU.near.value = D.near ?? 1;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};

// ---------- storyboard framing check: faces in frame, big enough, not occluded, camera inside its set ----------
const ray = new THREE.Raycaster(), occl = [];
window.checkSpec = (spec) => {
  window.renderSpec(spec); const out = [], C = spec.cam, cp = camera.position;
  if (!occl.length) world.traverse((o) => { if (o.isMesh && !o.userData.ndSkip && o.material !== undefined) occl.push(o); });
  const set = SETS.find((s) => s.id === spec.set), cin = set ? (cp.x > set.x[0] - 0.01 && cp.x < set.x[1] && cp.z > set.z[0] - 6 && cp.z < set.z[1] + 6 && cp.y < set.h - 0.15) : true;
  for (const a of spec.actors || []) {
    if (a.who === 'tylee') continue;
    const s = a.s || 1, hy = a.y + 1.49 * s, head = new THREE.Vector3(a.x, hy, a.z), top = new THREE.Vector3(a.x, hy + 0.3 * s, a.z), bot = new THREE.Vector3(a.x, hy - 0.3 * s, a.z);
    const p = head.clone().project(camera), pt = top.clone().project(camera), pb = bot.clone().project(camera);
    const inFront = p.z < 1 && p.z > -1, faceH = Math.abs(pt.y - pb.y) / 2;
    let hits = 0; for (const q of [head, top, new THREE.Vector3(a.x - 0.2 * s, hy, a.z), new THREE.Vector3(a.x + 0.2 * s, hy, a.z)]) { const d = q.distanceTo(cp); ray.set(cp, q.clone().sub(cp).normalize()); ray.far = d - 0.35; if (ray.intersectObjects(occl, false).length) hits++; }
    out.push({ who: a.who, x: +p.x.toFixed(2), y: +p.y.toFixed(2), faceH: +faceH.toFixed(3), inFrame: inFront && Math.abs(p.x) < 0.92 && p.y < 0.86 && p.y > -0.8, occluded: hits / 4, dist: +head.distanceTo(cp).toFixed(2) });
  }
  return { camInSet: cin, faces: out };
};
// ================= PRODUCTION (story.js timeline): renderFrame + camera safety QA =================
S.setCamFix(CAMFIX);
const lightOf = (sh) => ({ ...LIGHTS[sh.light], ...(sh.lightX || {}) });
const pose = (C, wx) => { camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0)); camera.fov = C.fov + Math.abs(wx) * 12; camera.updateProjectionMatrix(); camera.updateMatrixWorld(); };
// draw frame f; pi/ci force the panel/composition (outgoing half of a dissolve), wx swings the view for a whip
const drawFrame = (f, pi = null, ci = null, wx = 0) => {
  const i = pi ?? S.panelAt(f), sh = S.SHOTS[i], L = lightOf(sh), C = S.camAt(f, ci);
  if (wx) { const a = wx * 0.9, dx = C.look[0] - C.pos[0], dz = C.look[2] - C.pos[2]; C.look = [C.pos[0] + dx * Math.cos(a) - dz * Math.sin(a), C.look[1], C.pos[2] + dx * Math.sin(a) + dz * Math.cos(a)]; C.roll = (C.roll || 0) + wx * 16; }
  applyLight(L); pose(C, wx);
  worldState(S.worldAt(f, pi), f);
  placeSun(L, new THREE.Vector3(...C.look));
  drawActors(S.actorsAt(f, T, pi), camera);
  sky.position.copy(camera.position); for (const c of clouds) c.quaternion.copy(camera.quaternion);
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  const D = S.dofAt(f, ci);
  inkU.px.value = Math.max(1, 2.5 * PX); inkU.flash.value = 0; inkU.vig.value = L.vig ?? 0.2;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf; dofU.near.value = 1;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
};
const blendTex = new THREE.FramebufferTexture(W, H);
const blendMat = new THREE.ShaderMaterial({ uniforms: { t: { value: blendTex }, a: { value: 0 } }, transparent: true, depthTest: false, depthWrite: false,
  vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: 'uniform sampler2D t; uniform float a; varying vec2 v; void main(){ gl_FragColor = vec4(texture2D(t, v).rgb, a); }' });
const blendScene = fs(blendMat);
const overlay = (alpha) => { const ac = renderer.autoClear; renderer.autoClear = false; blendMat.uniforms.a.value = alpha; renderer.setRenderTarget(null); renderer.render(blendScene, fsCam); renderer.autoClear = ac; };
window.renderFrame = (f) => {
  const W0 = S.WHIPS.find((x) => f >= x - 4 && f < x + 4);
  if (W0 !== undefined) { const k = f - (W0 - 4), w = MO.smooth((k + 0.5) / 8);
    drawFrame(Math.min(f, W0 - 1), null, null, (k + 1) / 8); renderer.copyFramebufferToTexture(new THREE.Vector2(0, 0), blendTex);
    drawFrame(Math.max(f, W0), null, null, -(1 - w)); overlay(1 - w); return true; }
  const D0 = S.DISSOLVES.find((x) => f >= x && f < x + S.DIS_LEN);
  if (D0 !== undefined) { const pi = S.panelAt(D0) - 1, ci = S.compIndex(D0 - 1), w = MO.smooth((f - D0 + 0.5) / S.DIS_LEN);
    drawFrame(f, pi, ci); renderer.copyFramebufferToTexture(new THREE.Vector2(0, 0), blendTex);
    drawFrame(f); overlay(1 - w); return true; }
  drawFrame(f); return true;
};
// ---------- QA + camera safety ----------
const BOUNDS = { APT: [-149.6, 0.2, -5.6, -138.4, 2.85, 5.8], WH: [-129.4, 0.2, -13.4, -86.5, 9.0, 18], STORE: [-71.4, 0.2, -13.4, -30.6, 6.6, 13.4],
  LOT: [-30, 0.2, -18, 14, 30, 18], BOARD: [28.5, 0.2, -7.5, 53.5, 3.4, 7.5], EXCH: [66.5, 0.2, -13.4, 113.5, 11.5, 24], STREET: [128, 0.2, -16, 172, 30, 16] };
const solidMeshes = [], occluders = [];
world.updateMatrixWorld(true);
world.traverse((o) => { if (!o.isMesh || o.userData.ndSkip) return; o.geometry.computeBoundingSphere();
  if (o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) > 0.06) occluders.push(o);
  const t = o.geometry.type; if (t === 'BoxGeometry' || t === 'CylinderGeometry') solidMeshes.push(o); });
const boxCache = new Map();
const collide = (p) => { for (const o of solidMeshes) { if (!o.visible || !o.parent.visible) continue; let b = boxCache.get(o); if (!b) { o.updateWorldMatrix(true, false); b = new THREE.Box3().setFromObject(o); boxCache.set(o, b); }
  if (p[0] > b.min.x - 0.08 && p[0] < b.max.x + 0.08 && p[1] > b.min.y - 0.08 && p[1] < b.max.y + 0.08 && p[2] > b.min.z - 0.08 && p[2] < b.max.z + 0.08) return o.geometry.type[0] + '@' + [b.min.x, b.min.y, b.min.z].map((v) => v.toFixed(1)).join(','); } return null; };
const ray2 = new THREE.Raycaster();
const objectBetween = (from, to) => { const d = new THREE.Vector3(to[0] - from[0], to[1] - from[1], to[2] - from[2]), Lr = d.length(); d.normalize();
  ray2.set(new THREE.Vector3(...from), d); ray2.far = Math.max(0.01, Lr - 0.32); ray2.near = 0.1;
  const hit = ray2.intersectObjects(occluders.filter((o) => o.visible && o.parent.visible), false)[0]; return hit ? hit.object.geometry.type + '@' + [hit.point.x, hit.point.y, hit.point.z].map((v) => v.toFixed(1)).join(',') : null; };
const headOf = (a) => [a.x, a.y + (a.sit ? 287 : 542) * (a.face?.sc ?? 1.22) * (a.s || 1) * 0.00225, a.z];
const prevHeads = new Map();
const evalFrame = (f, camOverride) => {
  const C = camOverride || S.camAt(f); pose(C, 0);
  worldState(S.worldAt(f), f); const acts = S.actorsAt(f, T).filter((a) => !a.noface); world.updateMatrixWorld(true);
  const ci = S.compIndex(f); let comp = S.COMPS[ci];
  if (ci > 0 && f - comp.f < 13 && comp.arrive === 'move') { const P = S.COMPS[ci - 1]; comp = { ...comp, arriving: true, subj: [...new Set([...(P.subj || []), ...(comp.subj || [])])], macro: comp.macro && P.macro, wide: comp.wide && P.wide, closeup: comp.closeup || P.closeup }; if (!comp.subj.length) delete comp.subj; }
  const res = CS.checkFrame({ comp, cam: C, actors: acts, bounds: BOUNDS[comp.set], collide, keep: [] });
  for (const id of res.principals) { const a = acts.find((x) => x.id === id); if (!a) continue; const hit = objectBetween(C.pos, headOf(a)); if (hit) res.issues.push({ type: 'face_occluded_by_object', who: id, detail: hit }); }
  return { C, acts, comp, ci, res };
};
window.qaFrame = (f) => {
  const { C, acts, comp, res } = evalFrame(f), sh = S.shotAt(f), cut = S.transitionNear(f);
  for (const a of acts) {
    if (!a.sit && a.y < -0.01) res.issues.push({ type: 'feet_below_floor', who: a.id, detail: +a.y.toFixed(3) });
    const h = headOf(a), p = prevHeads.get(a.id), onScreen = res.faces.some((m) => m.who === a.who && !m.behind && m.vis > 0);
    if (p && p.f === f - 1 && !cut && (onScreen || p.on)) { const d = Math.hypot(h[0] - p.h[0], h[1] - p.h[1], h[2] - p.h[2]); if (d > 0.3) res.issues.push({ type: 'actor_teleport', who: a.id, detail: +d.toFixed(2) }); }
    prevHeads.set(a.id, { f, h, on: onScreen });
  }
  for (let i = 0; i < acts.length; i++) for (let j = i + 1; j < acts.length; j++) { const a = acts[i], b = acts[j]; if (Math.abs(a.y - b.y) > 0.5) continue; if (Math.hypot(a.x - b.x, a.z - b.z) < 0.42) res.issues.push({ type: 'actors_intersect', who: a.id, detail: b.id }); }
  const faces = res.faces.filter((m) => !m.behind && m.vis > 0).map((m) => ({ id: m.who, x: +m.x.toFixed(3), y: +m.y.toFixed(3), rx: +m.rx.toFixed(3), ry: +m.ry.toFixed(3), vis: +m.vis.toFixed(2), size: +m.size.toFixed(3) }));
  return { f, shot: sh.id, comp: comp.f, flags: ['macro', 'wide', 'closeup'].filter((k) => comp[k]), principals: res.principals, faces, props: [], need: null, issues: res.issues, cam: { pos: C.pos.map((v) => +v.toFixed(2)), look: C.look.map((v) => +v.toFixed(2)), fov: +C.fov.toFixed(1) } };
};
window.solveCams = (only, base = {}) => {
  const live = { ...base }; S.setCamFix(live);
  const ends = S.COMPS.map((c, i) => (S.COMPS[i + 1] ? S.COMPS[i + 1].f : S.TOTAL));
  const evalComp = (i, fix) => { live[S.COMPS[i].f] = fix; S.setCamFix(live); const out = []; for (let f = S.COMPS[i].f; f < ends[i]; f += 1) { const r = evalFrame(f); out.push({ issues: r.res.issues, cam: r.C }); } return out; };
  const out = {};
  S.COMPS.forEach((c, i) => { if (only && !only.includes(c.f)) { if (live[c.f]) out[c.f] = live[c.f]; return; }
    const r = CS.solveCompSearch(c, (fix) => evalComp(i, fix)); live[c.f] = r.fix; S.setCamFix(live); out[c.f] = { ...r.fix, left: r.left, v: r.v }; });
  S.setCamFix(out); return out;
};
window.setCamFix = S.setCamFix; window.CAMFIX_LIVE = CAMFIX; window.TOTAL = S.TOTAL;
window.STORY = { COMPS: S.COMPS.map((c) => ({ f: c.f, panel: c.panel, set: c.set, arrive: c.arrive, subj: c.subj, wide: c.wide, macro: c.macro })), WHIPS: S.WHIPS, DISSOLVES: S.DISSOLVES, CUTS: [...S.CUTS] };
window.ready = true;
