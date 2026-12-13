"""G04 — Roster 41 peminjam asli PORTFOLIO H-9 (S07) + figuran S11, dibuat bersamaan (catatan kontinuitas G03).
Satu sumber data: roster_h9.json (ID, nama, tier, saldo lama, parameter wajah). Figuran S11 = subset ID dari roster ini.
python roster.py -> out/roster_h9.json (data) + out/roster_busts.json (op GP per wajah, foto lisensi)
Wajah parametrik (bukan tokoh nyata, bukan karakter waralaba). Gaya L00: garis tinta, 3 tone, cahaya kiri atas."""
import json, math, random, sys, zlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oliver_geo  # noqa: E402,F401  (memasang palet + jalur mesin L01)
import char_geo as cg  # noqa: E402
from char_geo import Surf, View, leaf, polys_of, lerp, INK, R_PART, R_DET, R_HAIR  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

NAMES = ["Mara Ellison", "Tobias Renn", "Priya Halvorsen", "Desmond Achebe", "Lucia Ferrante", "Kenji Albright", "Rosa Delmont",
         "Felix Okafor", "Hana Lindqvist", "Marcus Bellweather", "Ines Moreau", "Samuel Thorne", "Aiko Brennan", "Gideon Marsh",
         "Talia Novak", "Omar Castellan", "Wren Whitlock", "Bastian Kole", "Nadia Petrakis", "Elliot Fairbanks", "Zora Abernathy",
         "Raymond Ostrowski", "Leila Haddad", "Cormac Doyle", "Sunita Varga", "Victor Lamb", "Odette Quill", "Hugo Brandt",
         "Mei Castillo", "Jonah Pryce", "Freya Holm", "Anton Mercer", "Celeste Obi", "Dario Lunde", "Greta Sowande",
         "Ivan Pell", "Noor Kaplan", "Rufus Tran", "Ada Merriweather", "Silas Okoro", "Yara Dunmore"]
assert len(NAMES) == 41 and len(set(NAMES)) == 41
# Ambang WORLD_RULES (tier tertinggi yang dicapai saldo). Total 41 saldo = pokok Oliver di S05 ($999,999,999,999.00),
# karena 41 pinjaman ini yang dikonsolidasi & dipindah ke STAFF 0417 (S07).
THRESH = [(1_000_000_000, 'GRAVITY'), (1_000_000, 'MAJOR STRENGTH'), (100_000, 'FLIGHT'), (10_000, 'SPEED'), (100, 'STRENGTH')]
TOTAL = 999_999_999_999


def tier_of(b):
    return next(n for t, n in THRESH if b >= t)
SKIN = [("#F5DCC8", "#D3AA92", "#FFF0E4"), ("#EBC6A6", "#C4917A", "#F8E2CE"), ("#D9A982", "#B0795C", "#EEC9A8"),
        ("#B98462", "#8E5A44", "#D6A281"), ("#8E5E43", "#673F2F", "#AE7B5C"), ("#6B4433", "#4A2C22", "#8A5E48")]
HAIRC = [("#1E1A1F", "#0E0C10", "#4A4252"), ("#4A3328", "#2C1E22", "#7A5A48"), ("#C9A15A", "#957038", "#F0D28E"),
         ("#A8452C", "#73291D", "#D8714F"), ("#9C9AA6", "#6E6B7C", "#D2D0DA"), ("#E9E7F2", "#A9A3C4", "#FFFFFF"), ("#3B5CA8", "#243C78", "#6E8FD8")]
SUIT = [("#C8222E", "#8C1520", "#F0555F"), ("#2E6FB7", "#1D4A80", "#5E9BE0"), ("#E0A21E", "#A8740E", "#F6CC6A"),
        ("#2F8F5B", "#1D6140", "#5CBF86"), ("#7A3FA0", "#532A70", "#A672C8"), ("#D9692A", "#A14A1A", "#F2955E"), ("#20A6A6", "#147575", "#5CD3D3")]
STYLES = ['crop', 'long', 'bun', 'curly', 'spiky', 'bald', 'bob', 'side']
EMBLEMS = ['ring', 'chevron', 'bar', 'triangle', 'dots', 'diamond', 'wave']
S11 = ['H9-07', 'H9-15', 'H9-26', 'H9-38']   # mantan hero yang membuka surat yang sama di S11 = yang dikenali Oliver dari poster lama di S07


def roster():
    rnd = random.Random(4109)
    wts = [rnd.paretovariate(0.55) for _ in NAMES]          # sangat timpang: beberapa hero besar, banyak hero kecil
    sw = sum(wts)
    bals = [max(150, int(TOTAL * w / sw)) for w in wts]
    bals[bals.index(max(bals))] += TOTAL - sum(bals)          # sisa pembulatan ke pinjaman terbesar -> total persis
    assert sum(bals) == TOTAL
    out = []
    for i, nm in enumerate(NAMES, 1):
        bal = bals[i - 1]
        out.append({'id': f'H9-{i:02d}', 'name': nm, 'licensed_tier': tier_of(bal), 'last_balance_usd': bal,
                    'status': 'MARKED SETTLED — BALANCE $0 — POWERS LAPSED — BORROWER NOT INFORMED',
                    's07_poster_recognized': f'H9-{i:02d}' in S11, 's11_opens_letter': f'H9-{i:02d}' in S11,
                    'face': {'skin': rnd.randrange(len(SKIN)), 'hair': rnd.randrange(len(HAIRC)), 'style': STYLES[(i * 3 + rnd.randrange(3)) % len(STYLES)],
                             'suit': rnd.randrange(len(SUIT)), 'emblem': EMBLEMS[rnd.randrange(len(EMBLEMS))],
                             'w': round(rnd.uniform(0.92, 1.10), 3), 'jaw': round(rnd.uniform(0.85, 1.15), 3),
                             'th': rnd.choice([0, 0, 15, -15, 25]), 'brow': round(rnd.uniform(-0.006, 0.008), 4),
                             'smile': round(rnd.uniform(-0.004, 0.008), 4), 'mask': rnd.random() < 0.25}})
    return out


def bust(p):
    f = p['face']
    sk, hc, su = SKIN[f['skin']], HAIRC[f['hair']], SUIT[f['suit']]
    cg.P.update({'r_skin': sk, 'r_hair': hc, 'r_suit': su, 'r_mask': ("#1E1E26", "#101015", "#3E3E50")})
    w, jaw = f['w'], f['jaw']
    HEAD = Surf([(1.975, 0, -.004, .04 * w, .045), (1.96, 0, -.004, .076 * w, .084), (1.93, 0, -.004, .101 * w, .111), (1.885, 0, -.002, .112 * w, .122),
                 (1.82, 0, 0, .113 * w, .124), (1.77, 0, .004, .106 * w, .12), (1.725, 0, .010, .092 * w * jaw, .11), (1.69, 0, .016, .073 * w * jaw, .094),
                 (1.672, 0, .022, .049 * jaw, .074), (1.66, 0, .026, .02, .045)])
    HAIR = Surf([(1.995, 0, -.008, .05 * w, .055), (1.975, 0, -.008, .09 * w, .1), (1.93, 0, -.008, .118 * w, .128), (1.86, 0, -.008, .122 * w, .132), (1.80, 0, -.012, .118 * w, .128)])
    NECK = Surf([(1.70, 0, -.01, .042, .045), (1.50, 0, -.01, .05, .052)])
    SH = Surf([(1.56, 0, -.01, .07, .06), (1.50, 0, -.01, .20, .11), (1.40, 0, 0, .23, .12), (1.30, 0, 0, .23, .12)])
    v = View(p['id'], f['th'])
    st = f['style']
    if st in ('long', 'bob', 'side'):           # rambut belakang
        L = {'long': 1.50, 'bob': 1.70, 'side': 1.62}[st]
        back = [v.pr(HAIR.pt(1.90, a)) for a in [math.pi / 2 + k * math.pi / 10 for k in range(11)]]
        back = [v.pr((HAIR.ell(1.86)[2] * 1.15, -.02, 1.86))] + [(x, z) for x, z in back[:1]] + \
               [v.pr((HAIR.ell(1.86)[2] * 1.18, 0, L)), v.pr((-HAIR.ell(1.86)[2] * 1.18, 0, L)), v.pr((-HAIR.ell(1.86)[2] * 1.15, -.02, 1.86))]
        v.part(Polygon(back).convex_hull.exterior.coords[:], 'r_hair', k=0.2, dmax=0.02)
    if st == 'bun':
        c = v.pr(HAIR.pt(1.99, math.pi))
        v.part([(c[0] + .05 * math.cos(a), c[1] + .02 + .045 * math.sin(a)) for a in [k * math.pi / 10 for k in range(20)]], 'r_hair', k=.3, dmax=.012)
    v.part(v.silhouette(SH, 1.56, 1.30), 'r_suit', k=0.15, dmax=0.02)
    # kerah + lambang (original, bentuk geometris sederhana)
    v.part(v.band(SH, 1.56, 1.47, -math.pi, math.pi, off=.004, nz=4, nf=30) or [], 'r_suit', k=.35, dmax=.01, sil=False)
    cx, cz = v.pr(SH.pt(1.40, 0.0, .006))
    em, r = f['emblem'], 0.035
    ink = su[2]
    if em == 'ring':
        v.line([(cx + r * math.cos(a), cz + r * math.sin(a)) for a in [k * math.pi / 12 for k in range(25)]], R_PART, ink, cyc=True)
    elif em == 'chevron':
        v.line([(cx - r, cz + r * .5), (cx, cz - r * .4), (cx + r, cz + r * .5)], R_PART * 1.3, ink)
    elif em == 'bar':
        v.fill([(cx - r, cz - .01), (cx + r, cz - .01), (cx + r, cz + .01), (cx - r, cz + .01)], ink)
    elif em == 'triangle':
        v.fill([(cx - r, cz - r * .7), (cx + r, cz - r * .7), (cx, cz + r * .8)], ink)
    elif em == 'dots':
        for dx in (-r * .8, 0, r * .8):
            v.fill([(cx + dx + .009 * math.cos(a), cz + .009 * math.sin(a)) for a in [k * math.pi / 6 for k in range(12)]], ink)
    elif em == 'diamond':
        v.fill([(cx, cz + r), (cx + r * .7, cz), (cx, cz - r), (cx - r * .7, cz)], ink)
    else:
        v.line([(cx - r + 2 * r * k / 12, cz + .012 * math.sin(k * 1.2)) for k in range(13)], R_PART * 1.2, ink)
    v.part(v.silhouette(NECK), 'r_skin', k=.25, dmax=.012)
    v.part(v.silhouette(HEAD, n=30), 'r_skin', k=.12, dmax=.018)
    # mata, alis, hidung, mulut
    for s in (1, -1):
        ec, ez = s * 0.30, 1.795
        if v.nd(HEAD, ez, ec) < 0.15:
            continue
        E = lambda dz, dph: (ez + dz, ec + s * dph)
        wht = v.patch(HEAD, [E(.006, -.15), E(.018, -.06), E(.018, .06), E(.008, .15), E(-.008, .10), E(-.012, 0), E(-.008, -.10)], off=.002)
        if not wht:
            continue
        v.fill(wht, "#FFF8EE")
        ir = v.patch(HEAD, [(ez + .002 + .016 * math.sin(a), ec + .05 * math.cos(a)) for a in [k * math.pi / 8 for k in range(16)]], off=.004)
        if ir:
            for q in polys_of(Polygon(ir).buffer(0).intersection(Polygon(wht).buffer(0))):
                v.fill(list(q.exterior.coords), "#2A1C16")
        for run in v.curve(HEAD, [E(.004, -.17), E(.019, -.07), E(.019, .07), E(.006, .17)], .004):
            v.line(run, R_PART * 1.2, INK, taper=(True, True))
        b = f['brow']
        for run in v.curve(HEAD, [E(.038 + b, -.14), E(.044, 0), E(.040 - b, .15)], .004):
            v.line(run, R_PART, hc[1], taper=(True, True))
    if f['mask']:
        mk = v.band(HEAD, 1.825, 1.772, -math.pi, math.pi, off=.004, nz=4, nf=40)
        if mk:
            m = Polygon(mk).buffer(0)
            for s in (1, -1):
                eh = v.patch(HEAD, [(1.795 + .012 * math.sin(a), s * .30 + .1 * math.cos(a)) for a in [k * math.pi / 8 for k in range(16)]], off=.004)
                if eh:
                    m = m.difference(Polygon(eh).buffer(0))
            for q in polys_of(m):
                v.part(list(q.exterior.coords), 'r_mask', k=.3, dmax=.008, sil=False)
    for run in v.curve(HEAD, [(1.77, .04), (1.748, .06), (1.744, .0)], .005):
        v.line(run, R_DET, cg.P['r_skin'][1])
    sm = f['smile']
    for run in v.curve(HEAD, [(1.712 + sm, -.16), (1.708, -.02), (1.712 + sm, .13)], .003):
        v.line(run, R_DET * 1.1, INK, taper=(True, True))
    # rambut depan
    if st != 'bald':
        top = v.band(HAIR, 1.995, 1.86, -math.pi, math.pi, off=0, nz=10, nf=50)
        cap = Polygon(top).buffer(0) if top else None
        if cap is not None:
            if st in ('crop', 'bun', 'long', 'bob', 'side', 'curly'):
                zig = [(-.4, 1.86)] + [(-.3 + .6 * k / 8, 1.84 - (.02 if k % 2 else 0)) for k in range(9)] + [(.4, 1.86), (.4, 2.2), (-.4, 2.2)]
                cap = cap.intersection(Polygon(zig).buffer(0)) if st != 'side' else cap
            v.part(list(cap.exterior.coords) if cap.geom_type == 'Polygon' else list(max(polys_of(cap), key=lambda g: g.area).exterior.coords), 'r_hair', k=.25, dmax=.02)
        if st == 'curly':
            rr = random.Random(zlib.crc32(p['id'].encode()))   # deterministik antar proses
            for k in range(16):
                a = math.pi * (0.05 + 0.9 * k / 15)
                c = v.pr(HAIR.pt(1.90 + .07 * math.sin(a), (a - math.pi / 2) * 1.7, .01))
                rad = .03 + .01 * rr.random()
                v.part([(c[0] + rad * math.cos(b), c[1] + rad * math.sin(b)) for b in [j * math.pi / 8 for j in range(16)]], 'r_hair', k=.35, dmax=.01)
        if st == 'spiky':
            for k in range(7):
                ph = -1.2 + 2.4 * k / 6
                b3 = HAIR.pt(1.95, ph, -.004)
                t3 = (b3[0] * 1.5, b3[1] + .05, b3[2] + .09 - .03 * abs(ph))
                pts, *_ = leaf(v.pr(b3), v.pr(t3), .06, .01)
                v.part(pts, 'r_hair', k=.3, dmax=.01)
        if st == 'side':
            b3 = HAIR.pt(1.95, -0.6, 0)
            pts, *_ = leaf(v.pr(b3), v.pr((b3[0] + .16, b3[1] + .05, 1.86)), .09, -.02)
            v.part(pts, 'r_hair', k=.3, dmax=.012)
    v.outline()
    return v.ops


def main():
    R = roster()
    json.dump({'portfolio': 'H-9', 'count': len(R), 's11_ids': S11, 'total_usd': sum(p['last_balance_usd'] for p in R),
               'total_rule': 'jumlah 41 saldo = pokok Oliver S05 $999,999,999,999.00 (dikonsolidasi ke STAFF 0417, S07)',
               'note': 'Sumber tunggal S07 (daftar 41 + foto lisensi pudar) dan S11 (beberapa mantan hero membuka surat yang sama).',
               'borrowers': R}, open(HERE / 'out' / 'roster_h9.json', 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    busts = [{'id': p['id'], 'ops': bust(p)} for p in R]
    json.dump({'busts': busts}, open(HERE / 'out' / 'roster_busts.json', 'w', encoding='utf-8', newline='\n'))
    print('roster', len(R), 'S11', S11)


if __name__ == '__main__':
    main()
