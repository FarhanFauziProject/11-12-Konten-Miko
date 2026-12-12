// Storyboard harness: window.panel(i) renders storyboard panel i through main.js renderSpec and returns a JPEG data URL.
import { A } from './actors.js';
import { PANELS, specFor } from './storyboard.js';
window.PANELS = PANELS.map((p, i) => ({ i, id: p.id, t0: p.t0, t1: p.t1, set: p.set, vo: p.vo, act: p.act, cam: p.move, wide: !!p.wide, macro: !!p.macro }));
window.panel = (i, q = 0.9) => { const s = specFor(i, A, window.T); window.renderSpec(s); return document.getElementById('c').toDataURL('image/jpeg', q); };
window.spec = (s, q = 0.9) => { const sp = typeof s === 'function' ? s(A, window.T) : s; window.renderSpec(sp); return document.getElementById('c').toDataURL('image/jpeg', q); };
window.boardReady = true;
window.check = (i) => { const { specFor: sf } = window._sb; return window.checkSpec(sf(i, A, window.T)); };
import * as SB from './storyboard.js'; window._sb = SB;
