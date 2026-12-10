// ---------- jagger-scratch cast: NEW outfits/hats/props, same locked Ricks look (thick FC ink, soft shade) ----------
// Bundled into web/toon.js after rick.js + rick_ext.js by tools/build_toon.py (everything above `export const CAST`).

// Victorian waistcoat in shirt sleeves + watch chain (Jagger)
OUTFIT.waistcoat = (g, b, o) => {
  g.fillStyle = o.shirt ?? "#f4efe2"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  const c = o.top ?? "#7a5a3a";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 6, b.y0 + 20], [b.cx + s * 70, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 4, b.y1 - 20]]); fillLine(g, c, 3); }
  clip(g, [[b.x0 - 20, b.y0 - 20], [b.x1 + 20, b.y0 - 20], [b.x1 + 20, b.y1 + 20], [b.x0 - 20, b.y1 + 20]], () => { for (let i = -8; i <= 8; i++) line(g, [[b.cx + i * 14, b.y0], [b.cx + i * 14 + 6, b.y1]], 1.4, mulc(c, 0.82)); });
  for (const k of [60, 92, 124]) ell(g, b.cx - 2, b.y0 + k, 5, 5, "#e5c158", 2.5);
  line(g, qc([b.cx, b.y0 + 108], [b.cx + 26, b.y0 + 130], [b.cx + 48, b.y0 + 108]), 3, "#e5c158");
  P(g, [[b.cx - 8, b.y0 + 4], [b.cx + 8, b.y0 + 4], [b.cx, b.y0 + 22]]); fillLine(g, o.tie ?? "#2f5d8a", 3);
  g.fillStyle = o.pants ?? "#4a4038"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// clerk: white shirt, black vest, red sleeve garters painted at the waist line
OUTFIT.clerk = (g, b, o) => {
  g.fillStyle = "#f7f4ec"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  const v = o.top ?? "#2e2b30";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 8, b.y0 + 30], [b.cx + s * 58, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 6, b.y1 - 30]]); fillLine(g, v, 3); }
  for (const s of [-1, 1]) { g.fillStyle = o.garter ?? "#c0392b"; g.fillRect(b.cx + s * 52 - 10, b.y0 + 54, 20, 9); }
  P(g, [[b.cx - 10, b.y0 + 2], [b.cx + 10, b.y0 + 2], [b.cx + 6, b.y0 + 16], [b.cx - 6, b.y0 + 16]]); fillLine(g, o.tie ?? "#1d1b22", 2.5);
  line(g, [[b.cx + 36, b.y0 + 34], [b.cx + 40, b.y0 + 64]], 5, "#e9b23c");
  g.fillStyle = o.pants ?? "#3b3f52"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// croupier: black tailcoat, white shirt front, bow tie
OUTFIT.tails = (g, b, o) => {
  const c = o.top ?? "#1f1d24"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 34, b.y0 - 10], [b.cx + 34, b.y0 - 10], [b.cx + 26, b.y0 + 130], [b.cx - 26, b.y0 + 130]]); fillLine(g, "#f8f6f0", 3);
  for (const k of [50, 80, 110]) ell(g, b.cx, b.y0 + k, 4, 4, FC, 0);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 12], [b.cx + s * 26, b.y0], [b.cx + s * 26, b.y0 + 26]]); fillLine(g, o.bow ?? "#b52a32", 3); }
  ell(g, b.cx, b.y0 + 13, 6, 6, o.bow ?? "#b52a32", 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 34, b.y0 - 10], [b.cx + s * 30, b.y0 + 136]], 3, mulc(c, 1.9));
};
// modern casino surveillance polo (ending)
OUTFIT.polo = (g, b, o) => {
  OUTFIT.tee(g, b, { ...o, top: o.top ?? "#2f3a4e", pants: "#22252f" });
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 8], [b.cx + s * 34, b.y0 - 8], [b.cx + s * 26, b.y0 + 24]]); fillLine(g, "#3e4c66", 2.5); }
  P(g, [[b.cx + 14, b.y0 + 48], [b.cx + 56, b.y0 + 48], [b.cx + 56, b.y0 + 66], [b.cx + 14, b.y0 + 66]]); fillLine(g, "#e5c158", 2.5);
};

// hats & hair
HATS.chops = (g, cx, cy, o) => { const c = o.hair ?? "#8a4b2a"; HATS.hair(g, cx, cy, { ...o, hair: c });
  for (const s of [-1, 1]) { const p = [[cx + s * 98, cy - 34], ...qc([cx + s * 104, cy + 10], [cx + s * 96, cy + 56], [cx + s * 64, cy + 64]), [cx + s * 70, cy + 20], [cx + s * 80, cy - 30]]; softShade(g, p, cx + s * 86, cy + 10, 50, c, mulc(c, 0.75)); inkRing(g, p, 7, 0.3, Math.PI * 0.5, FC); } };
HATS.eyeshade = (g, cx, cy, o) => { HATS.hair(g, cx, cy, o); const c = o.hatCol ?? "#3fa36a"; line(g, [[cx - 100, cy - 66], [cx + 100, cy - 66]], 10, FC);
  const vis = [...qc([cx - 86, cy - 70], [cx, cy - 84], [cx + 86, cy - 70]), ...qc([cx + 86, cy - 70], [cx + 20, cy - 26], [cx - 86, cy - 70])];
  P(g, vis); fillLine(g, "rgba(90,200,130,0.78)", 0); g.save(); g.globalAlpha = 0.5; P(g, vis); fillLine(g, c, 0); g.restore(); inkRing(g, vis, 7, 0.3, Math.PI * 0.5, FC); };
HATS.slick = (g, cx, cy, o) => { const c = o.hair ?? "#1e1a1c";
  const p = [[cx - 100, cy - 20], ...qc([cx - 100, cy - 20], [cx - 108, cy - 118], [cx - 10, cy - 124]), ...qc([cx - 10, cy - 124], [cx + 104, cy - 124], [cx + 100, cy - 20]), ...qc([cx + 100, cy - 20], [cx + 60, cy - 78], [cx - 26, cy - 74]), ...qc([cx - 26, cy - 74], [cx - 80, cy - 64], [cx - 100, cy - 20])];
  softShade(g, p, cx, cy - 80, 100, c, mulc(c, 0.7)); inkRing(g, p, 9, 0.3, Math.PI * 0.5, FC); line(g, qc([cx - 30, cy - 120], [cx - 10, cy - 96], [cx - 24, cy - 76]), 3, mulc(c, 2.2)); };
HATS.feather = (g, cx, cy, o) => { HATS.hair(g, cx, cy, o); const c = o.hatCol ?? "#5a2d6e";
  const br = sup(cx + 6, cy - 78, 112, 18, 2, 2); softShade(g, br, cx, cy - 78, 110, c, mulc(c, 0.7)); inkRing(g, br, 7, 0.3, Math.PI * 0.5, FC);
  const cr = [[cx - 60, cy - 80], ...qc([cx - 60, cy - 80], [cx - 64, cy - 150], [cx + 4, cy - 150]), ...qc([cx + 4, cy - 150], [cx + 74, cy - 150], [cx + 66, cy - 80])]; softShade(g, cr, cx, cy - 110, 70, c, mulc(c, 0.7)); inkRing(g, cr, 8, 0.3, Math.PI * 0.5, FC);
  const f = [...qc([cx + 40, cy - 120], [cx + 120, cy - 230], [cx + 170, cy - 210]), ...qc([cx + 170, cy - 210], [cx + 110, cy - 160], [cx + 50, cy - 110])]; softShade(g, f, cx + 110, cy - 170, 60, o.plume ?? "#f2d36b", "#c9a43e"); inkRing(g, f, 6, 0.3, Math.PI * 0.5, FC); };
HATS.headset = (g, cx, cy, o) => { HATS.hair(g, cx, cy, o); line(g, qc([cx - 104, cy - 10], [cx, cy - 170], [cx + 104, cy - 10]), 9, FC); ell(g, cx + 104, cy - 4, 14, 22, "#2a2f3a", 4); line(g, qc([cx + 104, cy + 14], [cx + 90, cy + 60], [cx + 40, cy + 66]), 5, FC); ell(g, cx + 38, cy + 66, 7, 6, FC, 0); };

// props
PROPS.notebook = (g, x, y) => { P(g, [[x - 30, y - 38], [x + 30, y - 38], [x + 30, y + 34], [x - 30, y + 34]]); fillLine(g, "#f7f0dc", 3.5); for (let i = 0; i < 5; i++) { g.fillStyle = "#2b1f1c"; g.font = "bold 11px sans-serif"; g.fillText(String((i * 7 + 9) % 37), x - 22, y - 22 + i * 12); } line(g, [[x - 30, y - 38], [x - 30, y + 34]], 6, "#7a2b2b"); line(g, [[x + 10, y + 30], [x + 44, y - 40]], 6, "#e9b23c"); };
PROPS.rake = (g, x, y) => { line(g, [[x, y], [x + 120, y - 90]], 9); line(g, [[x, y], [x + 120, y - 90]], 5, "#a8743f"); line(g, [[x + 100, y - 118], [x + 142, y - 62]], 10); line(g, [[x + 100, y - 118], [x + 142, y - 62]], 6, "#d6b27a"); };
PROPS.chips = (g, x, y) => { const cs = ["#c0392b", "#2f6fb5", "#f2c14e", "#2f9a5a"]; for (let i = 0; i < 4; i++) { ell(g, x, y - i * 9, 24, 8, cs[i], 3.5); } };
PROPS.champagne = (g, x, y) => { P(g, [[x - 14, y - 44], [x + 14, y - 44], [x + 6, y - 6], [x - 6, y - 6]]); fillLine(g, "#f6e7a8", 3); line(g, [[x, y - 6], [x, y + 18]], 4); ell(g, x, y + 20, 14, 4, "#e9f6ff", 3); };
PROPS.monitor = (g, x, y) => { P(g, [[x - 44, y - 40], [x + 44, y - 40], [x + 44, y + 22], [x - 44, y + 22]]); fillLine(g, "#2a2f3a", 3.5); P(g, [[x - 36, y - 32], [x + 36, y - 32], [x + 36, y + 14], [x - 36, y + 14]]); fillLine(g, "#3b8f6a", 0); ell(g, x, y - 9, 16, 16, "#2f6f4f", 2.5); };

export const CAST = {
  jagger:   { o: { outfit: "waistcoat", top: "#7a5a3a", tie: "#2f5d8a", hat: "chops", hair: "#8a4b2a", moustache: "#8a4b2a" }, opts: { expr: "smirk", L: "hip", R: "point" }, label: "Joseph Jagger" },
  clerk1:   { o: { outfit: "clerk", hat: "eyeshade", hair: "#3a2a22", glasses: "round" }, opts: { expr: "think", R: "hold", propR: "notebook" }, label: "clerk (glasses)" },
  clerk2:   { o: { outfit: "clerk", top: "#4a3a5e", garter: "#2f6fb5", hat: "eyeshade", hair: "#c9862f" }, opts: { expr: "bored", R: "hold", propR: "notebook" }, label: "clerk (sleepy)" },
  clerk3:   { o: { outfit: "clerk", top: "#3d4a3a", hat: "eyeshade", hairStyle: "bald", hair: "#b8b2a6", moustache: "#9a958c" }, opts: { expr: "nervous", R: "hold", propR: "notebook" }, label: "clerk (old)" },
  croupier: { o: { outfit: "tails", hat: "slick", moustache: "#1e1a1c" }, opts: { expr: "stern", R: "point", propL: "rake", L: "hold" }, label: "croupier" },
  baron:    { o: { outfit: "suit", top: "#5b2f5e", tie: "#e5c158", hat: "tophat", moustache: "#f2f0ea", glasses: "round" }, opts: { expr: "laugh", L: "hold", propL: "champagne", R: "point" }, label: "mocking gambler" },
  lady:     { o: { outfit: "dress", top: "#2f8a8a", hat: "feather", hair: "#6b3a22", hatCol: "#b5413a" }, opts: { expr: "laugh", R: "mouth" }, label: "mocking gambler" },
  director: { o: { outfit: "suit", top: "#5c6470", tie: "#b52a32", hairStyle: "bald", hair: "#8d8780", moustache: "#5a4a40" }, opts: { expr: "angry", L: "cross", R: "cross" }, label: "casino director" },
  watcher:  { o: { outfit: "polo", hat: "headset", hair: "#2b211c" }, opts: { expr: "smugsmile", R: "hold", propR: "monitor" }, label: "today's wheel watcher" },
};
