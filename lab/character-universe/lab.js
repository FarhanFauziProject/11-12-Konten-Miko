// Character Lab page logic: turns a job (stage + cast) into one engine still via window.renderLabStill().
import { actor } from './cast.js';
const wait = () => new Promise((r) => { const t = () => (window.ready && window.renderLabStill ? r() : setTimeout(t, 30)); t(); });
await wait();
// one stage for every concept: the casino aisle of the production world, casino daylight (frame 1100), same lens family
export const STAGE = { frame: 1100 };
window.labJob = (j) => {
  const acts = (j.actors || []).map((a) => actor(a.concept, a.spec, a));
  window.renderLabStill({ frame: j.frame ?? STAGE.frame, cam: j.cam, dof: j.dof, actors: acts });
  if (j.thenFrame !== undefined) window.renderFrame(j.thenFrame); // regression probe: production frame rendered after lab use
  return document.getElementById('c').toDataURL('image/jpeg', 0.95);
};
window.labReady = true;
