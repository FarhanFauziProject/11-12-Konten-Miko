// The SAME roster is drawn in every concept, so concepts are compared like for like.
import { drawFigure, rng } from './rig.js';
import { CONCEPTS, byId } from './concepts.js';

export const FAMILY = [
  { role: 'Pria dewasa', sex: 'm', age: 'adult', build: 'avg', skin: 2, hair: { style: 'short', color: 'black' }, outfit: { kind: 'batik', c1: '#8a4a2a', c2: '#ecd3a0', motif: 'kawung' } },
  { role: 'Wanita dewasa', sex: 'f', age: 'adult', build: 'avg', skin: 1, hair: { style: 'bob', color: 'dark' }, outfit: { kind: 'casual', c1: '#e3a33b', c2: '#3a5f8f', skirt: true } },
  { role: 'Lansia', sex: 'm', age: 'elder', build: 'avg', skin: 3, hair: { style: 'thin', color: 'grey' }, hat: 'peci', acc: ['mustache', 'cane'], outfit: { kind: 'koko', c1: '#f1ede2', c2: '#3c5a78' } },
  { role: 'Anak', sex: 'f', age: 'child', build: 'avg', skin: 2, hair: { style: 'pigtails', color: 'black' }, outfit: { kind: 'school', c1: '#b8302f' } },
  { role: 'Warga tinggi kurus', sex: 'm', age: 'adult', build: 'tall', skin: 1, hair: { style: 'part', color: 'dark' }, acc: ['glasses'], outfit: { kind: 'suit', c1: '#6a6f78', c2: '#2f5d8a' } },
  { role: 'Warga gemuk', sex: 'm', age: 'adult', build: 'heavy', skin: 4, hair: { style: 'bald', color: 'black' }, acc: ['mustache'], outfit: { kind: 'apron', c1: '#3f8a6a', c2: '#4a4a52', c3: '#f2efe8' } },
];
export const TURN = { role: 'Pemeran utama', sex: 'm', age: 'adult', build: 'avg', skin: 2, hair: { style: 'short', color: 'black' }, outfit: { kind: 'hoodie', c1: '#2f7a8a', c2: '#2f3446' } };
export const EXPRS = ['neutral', 'happy', 'angry', 'sad', 'surprised', 'sly'];
export const COSTUMES = [
  { role: 'Sejarah: beskap + blangkon', sex: 'm', age: 'adult', build: 'avg', skin: 3, hair: { style: 'short', color: 'black' }, hat: 'blangkon', outfit: { kind: 'beskap', c1: '#23303f', c2: '#5a3a22', c3: '#e7cf9a', keris: true } },
  { role: 'Sejarah: kebaya + sanggul', sex: 'f', age: 'adult', build: 'avg', skin: 2, hair: { style: 'bunlow', color: 'black' }, outfit: { kind: 'kebaya', c1: '#f1e4cc', c2: '#6b3e22', c3: '#c2455a' } },
  { role: 'Sejarah: jas 1900-an', sex: 'm', age: 'adult', build: 'avg', skin: 0, hair: { style: 'slick', color: 'brown' }, hat: 'tophat', acc: ['mustache'], outfit: { kind: 'colonial', c1: '#3b2f2a', c2: '#5b5048', c3: '#d9c9a6' } },
  { role: 'Bisnis: blazer + hijab', sex: 'f', age: 'adult', build: 'avg', skin: 1, hair: { style: 'hijab', color: '#3f7f8a' }, acc: ['briefcase'], outfit: { kind: 'suit', c1: '#2d3b55' } },
  { role: 'Sepak bola: kostum #10', sex: 'm', age: 'adult', build: 'avg', skin: 4, hair: { style: 'spiky', color: 'black' }, outfit: { kind: 'football', c1: '#2a62b8', c2: '#f4f2ee', c3: '#ffffff', num: 10 } },
  { role: 'Modern: kaos + jins', sex: 'f', age: 'teen', build: 'avg', skin: 2, hair: { style: 'ponytail', color: 'brown' }, outfit: { kind: 'casual', c1: '#e05a6a', c2: '#3a5f8f', print: 'OK!', c3: '#ffffff' } },
];
export const GENRES = [
  { id: 'Sejarah', cast: [
    { sex: 'm', age: 'adult', build: 'stout', skin: 3, hair: { style: 'short', color: 'black' }, hat: 'blangkon', outfit: { kind: 'beskap', c1: '#f0ead8', c2: '#4a2e1a', c3: '#e2c48a' }, expr: 'sly' },
    { sex: 'f', age: 'elder', build: 'avg', skin: 3, hair: { style: 'bunlow', color: 'grey' }, outfit: { kind: 'kebaya', c1: '#5a3a5a', c2: '#3a2a1a', c3: '#e0b860' }, expr: 'sad' },
    { sex: 'm', age: 'adult', build: 'tall', skin: 0, hair: { style: 'slick', color: 'auburn' }, hat: 'bowler', acc: ['mustache'], outfit: { kind: 'uniform', c1: '#e8e2d0' }, expr: 'angry' },
  ] },
  { id: 'Bisnis', cast: [
    { sex: 'm', age: 'adult', build: 'heavy', skin: 2, hair: { style: 'slick', color: 'black' }, acc: ['glasses'], outfit: { kind: 'batik', c1: '#1f3a5a', c2: '#d9c38a', motif: 'parang', long: true }, expr: 'sly' },
    { sex: 'f', age: 'adult', build: 'avg', skin: 1, hair: { style: 'hijab', color: '#b04a5a' }, acc: ['briefcase'], outfit: { kind: 'suit', c1: '#3a3a44' }, expr: 'happy' },
    { sex: 'm', age: 'adult', build: 'tall', skin: 3, hair: { style: 'part', color: 'dark' }, outfit: { kind: 'suit', c1: '#2d3b55', c2: '#d4a52a' }, expr: 'surprised' },
  ] },
  { id: 'Komedi', cast: [
    { sex: 'm', age: 'adult', build: 'heavy', skin: 4, hair: { style: 'bald' }, acc: ['mustache'], outfit: { kind: 'apron', c1: '#d8574a', c2: '#3a3a44' }, expr: 'surprised' },
    { sex: 'm', age: 'adult', build: 'tall', skin: 1, hair: { style: 'curly', color: 'dark' }, outfit: { kind: 'casual', c1: '#f0c43a', c2: '#5a4a3a', pattern: 'stripe', c3: '#2a7a6a' }, expr: 'angry' },
    { sex: 'm', age: 'child', build: 'avg', skin: 2, hair: { style: 'spiky', color: 'black' }, outfit: { kind: 'school', c1: '#b8302f' }, expr: 'sly' },
  ] },
  { id: 'Sepak bola', cast: [
    { sex: 'm', age: 'adult', build: 'avg', skin: 4, hair: { style: 'spiky', color: 'black' }, outfit: { kind: 'football', c1: '#2a62b8', c2: '#f4f2ee', num: 10 }, expr: 'happy', pose: 'wave' },
    { sex: 'f', age: 'adult', build: 'petite', skin: 2, hair: { style: 'ponytail', color: 'black' }, outfit: { kind: 'football', c1: '#d23a3a', c2: '#1d1d22', c3: '#ffffff', num: 7, stripe: false }, expr: 'angry', acc: ['ball'] },
    { sex: 'm', age: 'adult', build: 'stout', skin: 1, hair: { style: 'thin', color: 'salt' }, acc: ['whistle'], outfit: { kind: 'referee' }, expr: 'neutral', pose: 'point' },
  ] },
  { id: 'Modern', cast: [
    { sex: 'm', age: 'teen', build: 'avg', skin: 2, hair: { style: 'part', color: 'black' }, outfit: { kind: 'hoodie', c1: '#6a4ab0', c2: '#2a2a34' }, expr: 'sly' },
    { sex: 'f', age: 'adult', build: 'avg', skin: 3, hair: { style: 'long', color: 'dark' }, acc: ['bag'], outfit: { kind: 'casual', c1: '#2f9a8a', c2: '#e8dcc0', skirt: true }, expr: 'happy' },
    { sex: 'f', age: 'elder', build: 'stout', skin: 3, hair: { style: 'bunlow', color: 'white' }, outfit: { kind: 'daster', c1: '#5a8ad0' }, expr: 'surprised', acc: ['glasses'] },
  ] },
];
// background crowd: seeded variety from the same building blocks
const CROWD_OUTFITS = [['batik', '#7a4a2a'], ['casual', '#3a8a5a'], ['koko', '#f1ede2'], ['daster', '#c86a8a'], ['apron', '#e8b24a'], ['hoodie', '#5a5ab0'], ['suit', '#4a4a52'], ['casual', '#c94a3a'], ['kebaya', '#e8dcc8'], ['batik', '#2f4a6a'], ['football', '#d23a3a'], ['uniform', '#5a6a4a']];
const HAIRS_M = ['short', 'part', 'slick', 'buzz', 'curly', 'thin', 'bald', 'spiky'], HAIRS_F = ['bob', 'long', 'bun', 'ponytail', 'hijab', 'bunlow'];
export function crowdMember(i, seed = 1) {
  const r = rng(i * 31 + seed * 7 + 3); const f = r() > 0.5; const ages = ['adult', 'adult', 'adult', 'elder', 'child', 'teen']; const age = ages[Math.floor(r() * ages.length)];
  const builds = ['avg', 'avg', 'tall', 'heavy', 'petite', 'stout']; const [kind, c1] = CROWD_OUTFITS[Math.floor(r() * CROWD_OUTFITS.length)];
  const hs = f ? HAIRS_F : HAIRS_M; const style = hs[Math.floor(r() * hs.length)];
  const cols = ['black', 'black', 'dark', 'brown']; const hc = age === 'elder' ? 'grey' : cols[Math.floor(r() * cols.length)];
  const exprs = ['neutral', 'happy', 'surprised', 'neutral', 'sly', 'angry'];
  return { sex: f ? 'f' : 'm', age, build: age === 'child' ? 'avg' : builds[Math.floor(r() * builds.length)], skin: Math.floor(r() * 6), hair: { style, color: style === 'hijab' ? ['#3f7f8a', '#b04a5a', '#6a5a9a', '#c99a3a'][Math.floor(r() * 4)] : hc },
    hat: !f && r() > 0.8 ? ['peci', 'cap', 'blangkon'][Math.floor(r() * 3)] : null, acc: r() > 0.8 ? ['glasses'] : [],
    outfit: { kind: f && kind === 'koko' ? 'daster' : kind, c1, c2: ['#3a5f8f', '#4a4a52', '#5a3a22', '#2f3446'][Math.floor(r() * 4)], num: 1 + Math.floor(r() * 22), skirt: r() > 0.5 }, expr: exprs[Math.floor(r() * exprs.length)], seed: i + seed * 13 };
}
// card actor for the engine (the draw signature main.js expects: draw(pen) with pen.g in 600x1000 space)
export function actor(conceptId, spec, place) {
  const C = byId[conceptId];
  const key = 'lab:' + conceptId + JSON.stringify(spec);
  return { id: key, who: key, key, x: place.x, y: place.y ?? 0, z: place.z, s: place.s ?? 1, flip: place.flip, yaw: place.yaw, blob: true,
    draw: (pen) => drawFigure(pen.g, C, spec) };
}
export { CONCEPTS, byId };
