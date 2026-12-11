import { FAMILY, TURN } from '../cast.js';
import { CONCEPTS } from '../concepts.js';
export const jobs = CONCEPTS.map((C) => ({ name: 'sil__' + C.id, cell: 300, sil: true, bg: '#ffffff', items: [...FAMILY.map((s, i) => ({ concept: C.id, spec: { ...s, seed: i + 1 } })), { concept: C.id, spec: { ...TURN, view: 'side' } }, { concept: C.id, spec: { ...TURN, view: 'back' } }] }));
