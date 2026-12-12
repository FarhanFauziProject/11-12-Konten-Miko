// Actor cards for petsmart-chewy (locked rick() renderer, frozen cast + background extras built from the same approved outfits).
import { CAST } from './cast_data.js';
const EXTRA = {
  shopper1: { outfit: 'tee', top: '#3f8f5a', pants: '#3b3f52', hair: '#5a3b2a' },
  shopper2: { outfit: 'cardigan', top: '#6a3f8a', shirt: '#f4ece2', hat: 'bob', hair: '#c9862f' },
  shopper3: { outfit: 'hoodie', top: '#e8772e', hat: 'cap', hatCol: '#2f6fb5', hair: '#2b211c' },
  packer2: { outfit: 'hivis', top: '#3f8f5a', hat: 'messy', hair: '#c9862f' },
  packer3: { outfit: 'hivis', top: '#6a3f8a', hat: 'bob', hair: '#1e1714' },
  packer4: { outfit: 'hivis', top: '#c0392b', hairStyle: 'bald', hair: '#6b5a48', moustache: '#5a4a40' },
  clerk2: { outfit: 'storeapron', apron: '#c8312f', hat: 'bob', hair: '#6b3a22' },
  trader2: { outfit: 'tradejacket', top: '#3f8f5a', badge: '12', hairStyle: 'bald', hair: '#8d8780', glasses: 'round' },
  trader3: { outfit: 'tradejacket', top: '#e8772e', badge: '40', hat: 'bob', hair: '#2b211c' },
  trader4: { outfit: 'tradejacket', top: '#6a3f8a', badge: '08', hat: 'slickback', hair: '#6b3a22', moustache: '#6b3a22' },
  banker3: { outfit: 'suit', top: '#2f3a4e', tie: '#c0392b', hat: 'slickback', hair: '#3a2a22', glasses: 'round' },
  vc4: { outfit: 'fleece', top: '#7c2630', shirt: '#f2f0ea', hat: 'messy', hair: '#c9862f' },
};
export const LOOK = { ...Object.fromEntries(Object.entries(CAST).map(([k, v]) => [k, v.o])), ...EXTRA };
const HATX = { tophat: 250, feather: 160, bowler: 120, slick: 40 };
// A(T, who, opts, [x, y, z], extra): one card. opts = rick() opts (expr, L, R, propL, propR, look, headTilt, pose, walk, talk, flip)
export const A = (T, who, opts, pos, extra = {}) => {
  if (who === 'tylee') { const op = { ...opts }; const flip = op.flip; delete op.flip;
    return { id: 'tylee', who, key: 'tylee' + JSON.stringify(op), draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(0.95, 0.95); T.poodle(g, op); g.restore(); }, x: pos[0], y: pos[1] ?? 0, z: pos[2], flip, s: extra.s ?? 0.55, ...extra }; }
  const o = LOOK[who]; if (!o) throw new Error('no look ' + who);
  const sc = Math.min(1.22, 930 / (660 + (HATX[o.hat] ?? 30)));
  const op = { ...opts }; const flip = op.flip; delete op.flip;
  return { id: extra.id ?? who, who, key: who + JSON.stringify(op), draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(sc, sc); T.rick(g, o, op); g.restore(); },
    x: pos[0], y: pos[1] ?? 0, z: pos[2], flip, face: { sc }, ...extra };
};
