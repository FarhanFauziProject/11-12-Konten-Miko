import { FAMILY, COSTUMES, TURN, EXPRS } from '../cast.js';
import { CONCEPTS } from '../concepts.js';
export const jobs = CONCEPTS.map((C) => ({ name: 'flat_' + C.id, cell: 260, items: [
  ...FAMILY.map((s) => ({ concept: C.id, spec: { ...s, seed: 3 } })),
  ...['q', 'side', 'back'].map((v) => ({ concept: C.id, spec: { ...TURN, view: v } })),
  ...['happy', 'angry', 'surprised'].map((e) => ({ concept: C.id, spec: { ...TURN, expr: e } })),
  ...COSTUMES.slice(0, 5).map((s) => ({ concept: C.id, spec: s })) ] }));
