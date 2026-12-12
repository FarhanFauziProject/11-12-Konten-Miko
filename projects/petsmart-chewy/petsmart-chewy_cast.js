// ---------- petsmart-chewy cast: NEW outfits/hats/props, same locked Ricks look (thick FC ink, soft shade) ----------
// Bundled into web/toon.js after rick.js + rick_ext.js by tools/build_toon.py (everything above the CAST table).
// No real logos: the stores are drawn as a generic red "pet superstore" and a blue "pet website".

// fleece vest over an oxford shirt (2011 venture investor)
OUTFIT.fleece = (g, b, o) => {
  g.fillStyle = o.shirt ?? "#a9c6e8"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let i = -6; i <= 6; i++) line(g, [[b.cx + i * 16, b.y0 - 20], [b.cx + i * 16, b.y1]], 1.6, mulc(o.shirt ?? "#a9c6e8", 0.88));
  const c = o.top ?? "#3d4f63";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 4, b.y0 - 20], [b.cx + s * 58, b.y0 - 20], [b.cx + s * 92, b.y1 + 20], [b.cx + s * 4, b.y1 + 20]]); fillLine(g, c, 3); }
  line(g, [[b.cx, b.y0 + 4], [b.cx, b.y1 - 40]], 3, "#c9ccd2");
  P(g, [[b.cx - 46, b.y0 + 40], [b.cx - 22, b.y0 + 40], [b.cx - 22, b.y0 + 52], [b.cx - 46, b.y0 + 52]]); fillLine(g, "#e8e2d4", 2);
  g.fillStyle = o.pants ?? "#c8b48c"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// pinstripe banker suit with pocket square
OUTFIT.pinstripe = (g, b, o) => {
  const c = o.top ?? "#262a38"; OUTFIT.suit(g, b, { ...o, top: c });
  clip(g, [[b.x0 - 20, b.y0 - 20], [b.cx - 30, b.y0 - 20], [b.cx, b.y0 + 96], [b.cx + 30, b.y0 - 20], [b.x1 + 20, b.y0 - 20], [b.x1 + 20, b.y1 + 20], [b.x0 - 20, b.y1 + 20]],
    () => { for (let i = -9; i <= 9; i++) line(g, [[b.cx + i * 13, b.y0 - 20], [b.cx + i * 13, b.y1 + 20]], 1.3, mulc(c, 2.1)); });
  P(g, [[b.cx + 30, b.y0 + 44], [b.cx + 52, b.y0 + 44], [b.cx + 46, b.y0 + 30], [b.cx + 38, b.y0 + 36]]); fillLine(g, o.square ?? "#e5c158", 2.5);
};
// stock-exchange trading jacket with badge
OUTFIT.tradejacket = (g, b, o) => {
  const c = o.top ?? "#2f6fb5"; OUTFIT.suit(g, b, { ...o, top: c, shirt: "#f6f3ee", tie: o.tie ?? "#c0392b" });
  P(g, [[b.cx - 56, b.y0 + 34], [b.cx - 22, b.y0 + 34], [b.cx - 22, b.y0 + 66], [b.cx - 56, b.y0 + 66]]); fillLine(g, "#fbf6e8", 2.5);
  g.fillStyle = FC; g.font = "bold 15px sans-serif"; g.fillText(o.badge ?? "77", b.cx - 52, b.y0 + 56);
  for (const s of [-1, 1]) P(g, [[b.cx + s * 40, b.y0 + 150], [b.cx + s * 72, b.y0 + 150], [b.cx + s * 72, b.y0 + 168], [b.cx + s * 40, b.y0 + 168]]), fillLine(g, mulc(c, 0.8), 2.5);
};
// pet-superstore red apron with a paw patch (generic, no logo)
OUTFIT.storeapron = (g, b, o) => {
  OUTFIT.tee(g, b, { ...o, top: o.top ?? "#f2efe6", pants: o.pants ?? "#3b3f52" });
  const c = o.apron ?? "#c8312f";
  P(g, [[b.cx - 50, b.y0 + 30], [b.cx + 50, b.y0 + 30], [b.cx + 60, b.y1 + 20], [b.cx - 60, b.y1 + 20]]); fillLine(g, c, 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 46, b.y0 + 30], [b.cx + s * 40, b.y0 - 14]], 4, mulc(c, 0.8));
  ell(g, b.cx, b.y0 + 84, 13, 11, "#fbf6e8", 0); for (const [dx, dy] of [[-15, -14], [-5, -20], [5, -20], [15, -14]]) ell(g, b.cx + dx, b.y0 + 84 + dy, 5, 6, "#fbf6e8", 0);
  P(g, [[b.cx - 26, b.y0 + 126], [b.cx + 26, b.y0 + 126], [b.cx + 26, b.y0 + 156], [b.cx - 26, b.y0 + 156]]); fillLine(g, mulc(c, 0.85), 2.5);
  P(g, [[b.cx + 22, b.y0 + 40], [b.cx + 48, b.y0 + 40], [b.cx + 48, b.y0 + 54], [b.cx + 22, b.y0 + 54]]); fillLine(g, "#fbf6e8", 2);
};
// warehouse packer: navy tee + hi-vis vest stripes
OUTFIT.hivis = (g, b, o) => {
  OUTFIT.tee(g, b, { ...o, top: o.top ?? "#2b3f63", pants: o.pants ?? "#4a5568" });
  const v = "#f5d03a";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 18, b.y0 - 20], [b.cx + s * 70, b.y0 - 20], [b.cx + s * 92, b.y1 - 40], [b.cx + s * 16, b.y1 - 40]]); fillLine(g, v, 3); }
  for (const y of [b.y0 + 90, b.y0 + 118]) { g.fillStyle = "#e8eef2"; g.fillRect(b.x0 - 20, y, b.w + 40, 9); }
};
// crew-neck sweater + collar (young founder, 2011)
OUTFIT.crew = (g, b, o) => {
  const c = o.top ?? "#2f8f8a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 8], [b.cx + s * 30, b.y0 - 6], [b.cx + s * 22, b.y0 + 20]]); fillLine(g, "#f4f1ea", 2.5); }
  line(g, qc([b.cx - 34, b.y0 - 2], [b.cx, b.y0 + 26], [b.cx + 34, b.y0 - 2]), 3, mulc(c, 0.7));
  for (let i = 0; i < 4; i++) line(g, [[b.x0 - 20, b.y1 - 58 + i * 5], [b.x1 + 20, b.y1 - 58 + i * 5]], 1.6, mulc(c, 0.75));
  g.fillStyle = o.pants ?? "#3a4a6b"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// cardigan over a blouse (customer)
OUTFIT.cardigan = (g, b, o) => {
  g.fillStyle = o.shirt ?? "#f3d9d0"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  const c = o.top ?? "#d98a4e";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 14, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 20, b.y1 + 20]]); fillLine(g, c, 3); }
  for (const k of [40, 70, 100, 130]) ell(g, b.cx + 26, b.y0 + k, 4, 4, "#f4f1ea", 2);
  g.fillStyle = o.pants ?? "#4b5a7a"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};

// hats & hair
HATS.messy = (g, cx, cy0, o) => { const cy = cy0 - 10, c = o.hair ?? "#3a2a22"; HATS.hair(g, cx, cy, o);
  for (const [x, y, r] of [[-60, -104, 1], [-20, -122, -1], [24, -120, 1], [62, -100, -1]]) { const p = [[cx + x - 18, cy + y + 14], [cx + x + r * 8, cy + y - 22], [cx + x + 18, cy + y + 12]]; P(g, p); fillLine(g, c, 0); line(g, [[cx + x - 14, cy + y + 6], [cx + x + r * 8, cy + y - 22], [cx + x + 16, cy + y + 6]], 6, FC); } };
HATS.bob = (g, cx, cy0, o) => { const cy = cy0 - 10, c = o.hair ?? "#2b211c";
  for (const s of [-1, 1]) { const p = [[cx + s * 96, cy - 50], ...qc([cx + s * 116, cy + 10], [cx + s * 112, cy + 70], [cx + s * 74, cy + 76]), [cx + s * 80, cy + 10]]; softShade(g, p, cx + s * 96, cy + 20, 60, c, mulc(c, 0.72)); inkRing(g, p, 7, 0.3, Math.PI * 0.5, FC); }
  HATS.hair(g, cx, cy, { ...o, hair: c }); };
HATS.silver = (g, cx, cy, o) => HATS.slickback(g, cx, cy, { ...o, hair: o.hair ?? "#c9c6c0" });
HATS.slickback = (g, cx, cy0, o) => { const cy = cy0 - 10, c = o.hair ?? "#1e1a1c";
  const p = [[cx - 100, cy - 18], ...qc([cx - 100, cy - 18], [cx - 110, cy - 122], [cx, cy - 126]), ...qc([cx, cy - 126], [cx + 110, cy - 122], [cx + 100, cy - 18]), ...qc([cx + 100, cy - 18], [cx + 70, cy - 86], [cx, cy - 86]), ...qc([cx, cy - 86], [cx - 70, cy - 86], [cx - 100, cy - 18])];
  softShade(g, p, cx, cy - 90, 100, c, mulc(c, 0.7)); inkRing(g, p, 9, 0.3, Math.PI * 0.5, FC);
  for (const dx of [-40, 0, 40]) line(g, qc([cx + dx, cy - 90], [cx + dx * 1.1, cy - 110], [cx + dx * 0.6, cy - 122]), 2.6, mulc(c, 1.6)); };

// props
PROPS.box = (g, x, y) => { P(g, [[x - 46, y - 40], [x + 46, y - 40], [x + 46, y + 40], [x - 46, y + 40]]); fillLine(g, "#c99a5c", 4, FC);
  P(g, [[x - 46, y - 40], [x - 30, y - 56], [x + 60, y - 56], [x + 46, y - 40]]); fillLine(g, "#ddb478", 4, FC); P(g, [[x + 46, y - 40], [x + 60, y - 56], [x + 60, y + 24], [x + 46, y + 40]]); fillLine(g, "#a87e46", 4, FC);
  g.fillStyle = "#e8d6a8"; g.fillRect(x - 8, y - 40, 16, 80); line(g, [[x - 30, y + 14], [x + 4, y + 14]], 3, "#2f6fb5"); };
PROPS.kibble = (g, x, y) => { const p = [[x - 40, y - 70], ...qc([x - 40, y - 70], [x, y - 82], [x + 40, y - 70]), [x + 46, y + 56], ...qc([x + 46, y + 56], [x, y + 64], [x - 46, y + 56])];
  softShade(g, p, x, y, 70, "#e9a23b", "#b9741e"); inkRing(g, p, 7, 0.3, Math.PI * 0.5, FC); ell(g, x, y - 6, 26, 26, "#fbf6e8", 3);
  ell(g, x, y - 2, 9, 8, "#7a4a2a", 0); for (const [dx, dy] of [[-10, -12], [-3, -16], [4, -16], [11, -12]]) ell(g, x + dx, y + dy, 3.5, 4, "#7a4a2a", 0);
  g.fillStyle = FC; g.font = "bold 22px sans-serif"; g.textAlign = "center"; g.fillText("40 LB", x, y + 46); g.textAlign = "left"; };
PROPS.flowers = (g, x, y) => { for (const dx of [-12, 0, 12]) line(g, [[x, y + 30], [x + dx, y - 26]], 4, "#3f7d3a");
  for (const [dx, dy, c] of [[-16, -30, "#e86a8a"], [0, -40, "#f2c14e"], [16, -30, "#e86a8a"], [-6, -22, "#f4f1ea"], [8, -24, "#d94a5a"]]) ell(g, x + dx, y + dy, 11, 11, c, 3);
  P(g, [[x - 18, y + 4], [x + 18, y + 4], [x + 8, y + 36], [x - 8, y + 36]]); fillLine(g, "#9fc4e8", 3); };
PROPS.portrait = (g, x, y) => { P(g, [[x - 34, y - 44], [x + 34, y - 44], [x + 34, y + 40], [x - 34, y + 40]]); fillLine(g, "#c9a24a", 4, FC);
  P(g, [[x - 26, y - 36], [x + 26, y - 36], [x + 26, y + 32], [x - 26, y + 32]]); fillLine(g, "#f3e6c8", 2);
  ell(g, x, y + 2, 16, 14, "#8a8a8a", 2.5); for (const s of [-1, 1]) P(g, [[x + s * 6, y - 10], [x + s * 15, y - 22], [x + s * 16, y - 6]]), fillLine(g, "#8a8a8a", 2.5); ell(g, x - 6, y, 2, 2, FC, 0); ell(g, x + 6, y, 2, 2, FC, 0); };
PROPS.keys = (g, x, y) => { ell(g, x, y - 18, 10, 10, null, 3.5); for (const dx of [-6, 8]) { line(g, [[x + dx * 0.4, y - 10], [x + dx, y + 22]], 6, FC); line(g, [[x + dx * 0.4, y - 10], [x + dx, y + 22]], 3, "#d9c06a"); } };
PROPS.contract = (g, x, y) => { P(g, [[x - 30, y - 40], [x + 30, y - 40], [x + 30, y + 40], [x - 30, y + 40]]); fillLine(g, "#fbf6e8", 3.5, FC);
  for (let i = 0; i < 6; i++) line(g, [[x - 20, y - 26 + i * 10], [x + 18 - (i % 2) * 10, y - 26 + i * 10]], 2.5, "#8a8a9a"); line(g, qc([x - 4, y + 32], [x + 8, y + 22], [x + 22, y + 32]), 2.5, "#2f6fb5"); };
PROPS.ticket = (g, x, y) => { P(g, [[x - 26, y - 18], [x + 26, y - 18], [x + 26, y + 18], [x - 26, y + 18]]); fillLine(g, "#f7f0a8", 3, FC); line(g, [[x - 16, y - 4], [x + 16, y - 4]], 2.5, FC); line(g, [[x - 16, y + 6], [x + 6, y + 6]], 2.5, FC); };

// the toy poodle (apricot), standalone: poodle(g, { expr, look, sit }) with origin between the feet, height ~ 330 units
const POODLE_C = "#e9b98a", POODLE_S = "#c48d5c";
const puff = (g, x, y, r, n = 9) => { const p = []; for (let i = 0; i < n * 6; i++) { const t = i / (n * 6) * Math.PI * 2; p.push([x + Math.cos(t) * r * (1 + 0.1 * Math.cos(t * n)), y + Math.sin(t) * r * 0.92 * (1 + 0.1 * Math.cos(t * n))]); }
  softShade(g, p, x, y, r, POODLE_C, POODLE_S); inkRing(g, p, 8, 0.35, Math.PI * 0.5, FC); };
export const poodle = (g, opts = {}) => {
  const { expr = "happy", look = 0, tail = 0 } = opts;
  const leg = (x, y0) => { const p = sup(x, (y0 - 30) / 2, 13, (-y0 - 30) / 2 + 4, 2, 2); softShade(g, p, x, (y0 - 30) / 2, 20, POODLE_C, POODLE_S); inkRing(g, p, 7, 0.35, Math.PI * 0.5, FC); puff(g, x, -22, 20, 6); };
  for (const x of [-70, 40]) leg(x - 12, -120);           // far legs
  const tw = Math.sin(tail) * 10; line(g, qc([-96, -150], [-118 + tw, -186], [-116 + tw, -214]), 10, FC); puff(g, -116 + tw, -222, 22, 7);
  const body = sup(-14, -150, 92, 52, 2.2, 2.2, 64); softShade(g, body, -14, -150, 92, POODLE_C, POODLE_S); inkRing(g, body, 9, 0.35, Math.PI * 0.5, FC);
  for (const x of [-70, 40]) leg(x + 10, -110);           // near legs
  puff(g, 66, -186, 44, 8);                               // chest ruff
  const hx = 84 + look * 6, hy = -262;
  for (const s of [-1, 1]) { const ex = hx + s * 50, p = sup(ex, hy + 36, 24, 44, 2, 2); softShade(g, p, ex, hy + 36, 44, mulc(POODLE_C, 0.94), POODLE_S); inkRing(g, p, 8, 0.35, Math.PI * 0.5, FC); }
  puff(g, hx - 4, hy - 50, 32, 7);                        // top-knot
  const hp = sup(hx, hy, 50, 46, 2.1, 2.3, 60); softShade(g, hp, hx, hy, 50, POODLE_C, POODLE_S); inkRing(g, hp, 10, 0.35, Math.PI * 0.5, FC);
  const snout = sup(hx + 30, hy + 20, 30, 20, 2, 2.2); softShade(g, snout, hx + 30, hy + 20, 30, "#f4d3ad", POODLE_C); inkRing(g, snout, 7, 0.35, Math.PI * 0.5, FC);
  ell(g, hx + 54, hy + 12, 9, 7, FC, 0);
  const E = { happy: () => { for (const dx of [-10, 22]) line(g, qc([hx + dx - 9, hy - 2], [hx + dx, hy - 13], [hx + dx + 9, hy - 2]), 6, FC); },
    dot: () => { for (const dx of [-10, 22]) ell(g, hx + dx, hy - 6, 6, 9, FC, 0); },
    sad: () => { for (const dx of [-10, 22]) { ell(g, hx + dx, hy - 4, 6, 8, FC, 0); line(g, [[hx + dx - 9, hy - 22 + (dx < 0 ? -4 : 4)], [hx + dx + 9, hy - 22 + (dx < 0 ? 4 : -4)]], 5, FC); } },
    shock: () => { for (const dx of [-10, 22]) { ell(g, hx + dx, hy - 6, 11, 11, "#fff", 4.5); ell(g, hx + dx, hy - 6, 3.5, 3.5, FC, 0); } } };
  (E[expr] ?? E.dot)();
  if (expr === "happy") { P(g, [...qc([hx + 18, hy + 30], [hx + 34, hy + 52], [hx + 50, hy + 30])]); fillLine(g, "#d8566a", 4, FC); }
  else line(g, qc([hx + 20, hy + 34], [hx + 34, hy + 40], [hx + 48, hy + 32]), 4.5, FC);
  ell(g, hx - 32, hy - 38, 10, 8, "#e2453c", 3);          // bow
};
// held version for rick(): PROPS.poodle draws a small poodle in the hands
PROPS.poodle = (g, x, y) => { g.save(); g.translate(x - 10, y + 60); g.scale(0.4, 0.4); poodle(g, { expr: "happy" }); g.restore(); };

export const CAST = {
  cohen:    { o: { outfit: "crew", top: "#2f8f8a", hat: "messy", hair: "#2b211c" }, opts: { expr: "grin", R: "hold", propR: "poodle", L: "hang" }, label: "Ryan Cohen, 25 (2011)" },
  cohen20:  { o: { outfit: "suit", top: "#3a3f4e", shirt: "#e9eef4", hat: "messy", hair: "#2b211c", goatee: "#2b211c" }, opts: { expr: "smirk", L: "hip", R: "thumb" }, label: "Ryan Cohen (2019)" },
  vc1:      { o: { outfit: "fleece", top: "#3d4f63", hairStyle: "bald", hair: "#b8a48c", glasses: "round" }, opts: { expr: "laugh", L: "hip", R: "point" }, label: "investor: \"Kid, nobody's…\"" },
  vc2:      { o: { outfit: "suit", top: "#6a2f4a", shirt: "#f4ece2", hat: "bob", hair: "#1e1714" }, opts: { expr: "smirk", R: "hold", propR: "phone", L: "hang" }, label: "investor: \"Pets.com…\"" },
  vc3:      { o: { outfit: "fleece", top: "#5a6b3a", shirt: "#f2f0ea", hat: "silver", beard: "#c9c6c0" }, opts: { expr: "smugsmile", L: "cross", R: "cross" }, label: "investor: \"beat Amazon?\"" },
  packer:   { o: { outfit: "hivis", hat: "cap", hatCol: "#2f6fb5", hair: "#5a3b2a" }, opts: { expr: "beam", R: "holdUp", propR: "box" }, label: "warehouse packer" },
  customer: { o: { outfit: "cardigan", top: "#d98a4e", hat: "bob", hair: "#8a5a3a" }, opts: { expr: "beam", R: "hold", propR: "flowers", L: "mouth" }, label: "customer (flowers)" },
  manager:  { o: { outfit: "storeapron", hairStyle: "bald", hair: "#6b5a48", moustache: "#5a4a40", glasses: "round" }, opts: { expr: "think", R: "hold", propR: "clipboard", L: "chin" }, label: "pet-superstore manager" },
  pe:       { o: { outfit: "pinstripe", top: "#262a38", tie: "#7c2630", hat: "slickback", hair: "#1e1a1c" }, opts: { expr: "sly", R: "point", L: "hold", propL: "cigar" }, label: "private-equity owner" },
  lender1:  { o: { outfit: "suit", top: "#5c6470", tie: "#2f5d8a", hairStyle: "bald", hair: "#8d8780", glasses: "round" }, opts: { expr: "angry", R: "point", L: "hold", propL: "contract" }, label: "lender: \"our collateral!\"" },
  lender2:  { o: { outfit: "suit", top: "#3a4a5e", shirt: "#f4ece2", hairStyle: "bun", hair: "#6b3a22" }, opts: { expr: "stern", L: "hip", R: "up" }, label: "lender: \"the furniture!\"" },
  lawyer:   { o: { outfit: "pinstripe", top: "#4a3a5e", tie: "#e5c158", square: "#f4f1ea", hat: "silver", glasses: "round" }, opts: { expr: "smirk", R: "hold", propR: "briefcase", L: "point" }, label: "lawyer" },
  trader:   { o: { outfit: "tradejacket", top: "#2f6fb5", hat: "messy", hair: "#c9862f" }, opts: { expr: "laugh", L: "up", R: "holdUp", propR: "ticket" }, label: "Wall Street trader" },
  debtor:   { o: { outfit: "tee", top: "#c0392b", pants: "#3b3f52", hat: "flatcap", hatCol: "#6b5a48", hair: "#3a2a22", moustache: "#3a2a22" }, opts: { expr: "nervous", R: "hold", propR: "keys" }, label: "analogy: man who owes" },
  cousin:   { o: { outfit: "overalls", top: "#f2b733", pants: "#5d86b8", hat: "beanie", hatCol: "#3f8f6f", hair: "#2b211c" }, opts: { expr: "wink", R: "thumb", L: "hang" }, label: "analogy: the cousin" },
};
