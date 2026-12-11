const A = (concept, x, z, s = 1) => ({ concept, x, z, s, spec: { sex: 'm', age: 'adult', build: 'avg', skin: 2, hair: { style: 'short', color: 'black' }, outfit: { kind: 'hoodie', c1: '#2f7a8a' } } });
export const jobs = [
  { name: 'st1', actors: [A('peg', 4.2, 0.6), A('drop', 5, 0.6), A('domino', 5.8, 0.6)], cam: { pos: [5, 1.5, 6], look: [5, 0.9, 0.5], fov: 34 } },
  { name: 'st2', actors: [A('peg', 4.2, 0.6), A('drop', 5, 0.6), A('domino', 5.8, 0.6)], cam: { pos: [5, 1.3, 4.2], look: [5, 0.8, 0.5], fov: 40 } },
  { name: 'st3', actors: [A('peg', -5.8, 0.6), A('drop', -5, 0.6), A('domino', -4.2, 0.6)], cam: { pos: [-5, 1.4, 4.5], look: [-5, 0.8, 0.5], fov: 38 } },
  { name: 'st4', actors: [], cam: { pos: [5, 1.4, 4.5], look: [5, 0.8, 0.5], fov: 38 }, thenFrame: 1400 },
];
