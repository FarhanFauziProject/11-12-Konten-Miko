import { FAMILY } from '../cast.js';
const row = (c, xs, z) => FAMILY.slice(0, xs.length).map((s, i) => ({ concept: c, x: xs[i], z, spec: s }));
export const jobs = [
  { name: 'sA', actors: row('thumbprint', [-0.9, 0, 0.9], -1.3), cam: { pos: [0.6, 1.55, 3.4], look: [0, 0.85, -1.3], fov: 36 } },
  { name: 'sB', actors: row('thumbprint', [3.6, 4.5, 5.4], -1.0), cam: { pos: [4.9, 1.6, 3.4], look: [4.5, 0.85, -1.0], fov: 38 } },
  { name: 'sC', actors: row('thumbprint', [-1.2, -0.4, 0.4, 1.2, 2.0, 2.8], -1.2), cam: { pos: [1.1, 1.7, 4.2], look: [0.8, 0.8, -1.2], fov: 44 } },
];
