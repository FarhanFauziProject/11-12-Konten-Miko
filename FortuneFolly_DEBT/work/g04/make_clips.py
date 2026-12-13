"""G04 motion lab Oliver: menghasilkan file klip untuk L03_motion/rig_anim.py (engine tidak diubah).
python make_clips.py   -> clips/<nama>.py (data literal) + clips/<nama>.json (meta untuk validator & post-proses)
Semua klip on 2s (12 gambar/detik di timeline 24 fps). Satuan karakter (tinggi 2.0). x kanan, z atas.
Konvensi sudut: positif = berlawanan jarum jam di layar. Karakter menghadap kanan layar (3/4 = 40°, samping = 90°)."""
import json, math
from pathlib import Path
import fk

HERE = Path(__file__).resolve().parent
OUT = HERE / 'clips'
OUT.mkdir(exist_ok=True)
RIG = {40: json.load(open(HERE / 'out' / 'oliver_rig_40.json')), 90: json.load(open(HERE / 'out' / 'oliver_rig_90.json'))}
PIV = {th: {k: tuple(v) for k, v in r['pivots'].items()} for th, r in RIG.items()}


def ease(t):
    return t * t * (3 - 2 * t)


def K(n, keys, fn=ease):
    """keys = [(gambar, nilai)], pose-ke-pose dengan slow-in/slow-out. Nilai boleh tuple."""
    keys = sorted(keys)
    out = []
    for d in range(n):
        if d <= keys[0][0]:
            out.append(keys[0][1]); continue
        if d >= keys[-1][0]:
            out.append(keys[-1][1]); continue
        for (d0, v0), (d1, v1) in zip(keys, keys[1:]):
            if d0 <= d <= d1:
                t = fn((d - d0) / (d1 - d0)) if d1 > d0 else 1.0
                if isinstance(v0, tuple):
                    out.append(tuple(a + (b - a) * t for a, b in zip(v0, v1)))
                else:
                    out.append(v0 + (v1 - v0) * t)
                break
    return out


def rnd(x, k=4):
    if isinstance(x, dict):
        return {a: rnd(b, k) for a, b in x.items()}
    if isinstance(x, str):
        return x
    if isinstance(x, (list, tuple)):
        return type(x)(rnd(i, k) for i in x) if isinstance(x, tuple) else [rnd(i, k) for i in x]
    return round(x, k)


def arm_ik(th, key, d, hip, X, target, elbow_back=True):
    """Set arm_X_up/fore di gambar d agar pergelangan (pivot tangan) di target (lokal akar)."""
    piv = PIV[th]
    up, fo, wr = piv[f'arm_{X}_up'], piv[f'arm_{X}_fore'], piv[f'arm_{X}_hand']
    L1, L2 = math.dist(up, fo), math.dist(fo, wr)
    r_up, r_fo = fk.ang((fo[0] - up[0], fo[1] - up[1])), fk.ang((wr[0] - fo[0], wr[1] - fo[1]))
    k0 = {g: list(v) for g, v in key.items()}
    for g in (f'arm_{X}_up', f'arm_{X}_fore'):
        k0.setdefault(g, [0.0] * (d + 1))[d] = 0.0
    W, _ = fk.pose_world(piv, k0, d, hip)
    S = W[f'arm_{X}_up']
    tor = fk.bone_world_angle(key, d, 'torso')
    v = (target[0] - S[0], target[1] - S[1])
    D = max(1e-6, min(math.hypot(*v), L1 + L2 - 1e-4))
    a1 = math.degrees(math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))))
    up_abs = fk.ang(v) + (-a1 if elbow_back else a1)
    el = (S[0] + L1 * math.cos(math.radians(up_abs)), S[1] + L1 * math.sin(math.radians(up_abs)))
    fo_abs = fk.ang((target[0] - el[0], target[1] - el[1]))
    key[f'arm_{X}_up'][d] = up_abs - r_up - tor
    key[f'arm_{X}_fore'][d] = (fo_abs - r_fo) - (up_abs - r_up)


def blank(n, names):
    return {g: [0.0] * n for g in names}


# Jas selutut saat badan membungkuk dalam: gravitasi pegas jas diturunkan (jas mengikuti punggung, tidak menembus lantai).
COAT_BEND = {'coat_back': (1.8, 0.50, 0.45, 110, 60, 0.0), 'coat_front': (2.2, 0.60, 0.25, 45, 25, 0.05)}
BODY = ['torso', 'head', 'arm_R_up', 'arm_R_fore', 'arm_R_hand', 'arm_L_up', 'arm_L_fore', 'arm_L_hand']
CLIPS = {}


# ---------------------------------------------------------------- walk (samping & 3/4)
def walk(name, th, proj):
    N, L = 12, 0.50
    v = L / 6                                # per gambar -> 1.0 satuan/dtk (0.88 m/dtk, jalan pelan Oliver)
    swing_z = [0.035, 0.075, 0.085, 0.060, 0.025]
    swing_a = [-25, -10, 0, 8, 12]
    def lift(a):  # tinggi pergelangan agar titik terendah sepatu (tumit/ujung) tepat di lantai saat telapak miring a derajat
        r = math.radians(a)
        low = min(x * math.sin(r) - 0.10 * math.cos(r) for x in (-0.065, 0.165))  # rotasi CCW: z = x sin + z cos
        return -0.10 - low

    def foot(p):
        x, z, a = foot0(p)
        return (x, max(z, lift(a)), a)

    def foot0(p):
        if p == 0:
            return (L / 2, 0.012, 8.0)
        if p <= 5:
            return (L / 2 - L * p / 6, 0.0, 0.0)
        if p == 6:
            return (-L / 2, 0.025, -18.0)
        u = (p - 6) / 6
        return (-L / 2 + L * ease(u), swing_z[p - 7], swing_a[p - 7])
    base = {'R': (0.06 if th == 40 else 0.0), 'L': (-0.06 if th == 40 else 0.0)}
    feet, stance = {}, {}
    for X, off in (('R', 0), ('L', 6)):
        seq = []
        for d in range(N):
            x, z, a = foot((d + off) % N)
            seq.append((base[X] + x * proj, z, a))
        feet[X] = seq
        stance[X] = [d for d in range(N) if 1 <= (d + off) % N <= 5]
    bob = [-0.075, -0.085, -0.07, -0.05, -0.045, -0.055]
    hip = [(0.0, bob[d % 6]) for d in range(N)]
    key = blank(N, BODY)
    for d in range(N):
        c = math.cos(2 * math.pi * d / N)
        key['arm_R_up'][d] = -16 * c
        key['arm_L_up'][d] = 16 * c
        key['arm_R_fore'][d] = 14 + 8 * max(0, c)
        key['arm_L_fore'][d] = 14 + 8 * max(0, -c)
        key['torso'][d] = -4 + 1.0 * math.cos(4 * math.pi * d / N)
        key['head'][d] = 3 - 1.0 * math.cos(4 * math.pi * d / N)
    root = [(v * proj * d, 0.0) for d in range(N)]
    # Akar TIDAK dimasukkan ke klip engine: rig_anim.py membaca akar secara melingkar pada klip loop, sehingga lompatan
    # akar di sambungan siklus melempar pegas (jas/tali ID). Klip dirender di tempat; akar dipakai di review & meta G04.
    CLIPS[name] = dict(root_meta=root, clip=dict(name=name, n=N, loop=True, events={0: 'contact_R', 6: 'contact_L'}, hip=hip, root=[(0.0, 0.0)] * N,
                                 feet=feet, key=key),
                       meta=dict(rig=th, stance=stance, repeat=4, root_step=[v * proj * N, 0.0], props=[],
                                 shot_use='S01 OP004/S12 masuk-keluar frame, S03 lorong, S08 lobby; tempo 1 langkah/0.5 dtk',
                                 frame_range=[1, 24 * 4]))


walk('walk_side', 90, 1.0)
walk('walk_3q', 40, math.sin(math.radians(40)))


# ---------------------------------------------------------------- pungut pel dengan tangan (OP004 / S12)
def pickup_mop():
    th, N = 40, 48
    hip = K(N, [(0, (0, -0.012)), (6, (0.0, -0.02)), (14, (-0.15, -0.62)), (18, (-0.15, -0.625)), (24, (-0.08, -0.36)), (30, (0.0, -0.02)), (34, (0.0, -0.012)), (47, (0.0, -0.015))])
    key = blank(N, BODY)
    key['torso'] = K(N, [(0, 0), (6, 3), (14, -75), (18, -75), (24, -45), (30, -2), (34, 2), (38, 0), (47, 0)])
    key['head'] = K(N, [(0, 0), (4, -12), (6, -10), (14, 32), (18, 32), (24, 20), (30, 0), (34, -2), (40, 2), (47, 0)])
    # tangan kiri (jauh) menyeimbangkan
    key['arm_L_up'] = K(N, [(0, 0), (6, -4), (14, 40), (18, 40), (30, 0), (47, 0)])
    key['arm_L_fore'] = K(N, [(0, 0), (14, 25), (18, 25), (30, 6), (47, 4)])
    feet = {'R': [(0.07, 0, 0)] * N, 'L': [(-0.08, 0, 0)] * N}
    hipz = hip
    # tangan kanan: IK ke titik di lantai (pegangan pel), lalu naik memegang pel tegak
    grab_d = 16
    keyk = {g: list(v) for g, v in key.items()}
    keyk.setdefault('arm_R_up', [0.0] * N)
    keyk.setdefault('arm_R_fore', [0.0] * N)
    W0, _ = fk.pose_world(PIV[th], keyk, 0, hipz[0])
    rest = W0['arm_R_hand']
    floor_pt = (0.34, 0.215)   # revisi keterbacaan: tangan lebih panjang 0.05
    hold_pt = (0.30, 0.93)
    path = K(N, [(0, rest), (6, (rest[0] - 0.02, rest[1] + 0.02)), (14, floor_pt), (18, floor_pt), (24, (0.38, 0.47)), (30, hold_pt), (34, (0.30, 0.95)), (47, hold_pt)])
    for d in range(N):
        if d <= 6 or d >= 0:
            arm_ik(th, keyk, d, hipz[d], 'R', path[d], elbow_back=True)
    for d in range(0, 7):   # sebelum meraih: lengan menggantung alami (tanpa IK)
        keyk['arm_R_up'][d] = K(7, [(0, 0), (6, -4)])[d]
        keyk['arm_R_fore'][d] = K(7, [(0, 0), (6, 4)])[d]
    keyk['arm_R_hand'] = K(N, [(0, 0), (14, -10), (18, -12), (30, 20), (47, 18)])
    # tangan kiri (jauh) bertumpu di lutut selama jongkok (tidak menggantung menembus lantai)
    knee_pt = (0.14, 0.44)
    WL = [fk.pose_world(PIV[th], keyk, d, hipz[d])[0]['arm_L_hand'] for d in (8, 26)]
    pathL = K(N, [(8, WL[0]), (13, knee_pt), (20, knee_pt), (26, WL[1])])
    for d in range(9, 26):
        arm_ik(th, keyk, d, hipz[d], 'L', pathL[d], elbow_back=True)
    CLIPS['pickup_mop'] = dict(clip=dict(name='pickup_mop', n=N, loop=False, spring_override=COAT_BEND, events={grab_d: 'grab', 30: 'upright'}, hip=hip,
                                         root=[(0, 0)] * N, feet=feet, key=keyk),
                               meta=dict(rig=th, stance={'R': list(range(N)), 'L': list(range(N))}, repeat=1, root_step=[0, 0],
                                         props=[dict(id='mop', type='mop', bone='arm_R_hand', grab=grab_d, length=1.25, grip_from_top=0.36,
                                                     floor_z=0.03, rule='pivot di genggaman; kepala pel tetap di lantai sampai tegak')],
                                         shot_use='OP004 "Oliver bends to pick up his dropped mop by hand"; S12 gag akhir',
                                         frame_range=[1, 96]))


pickup_mop()


# ---------------------------------------------------------------- membeku lalu melihat tangan (OP007/S02)
def freeze_hands():
    th, N = 40, 48
    hip = K(N, [(0, (0, -0.012)), (7, (0, -0.016)), (8, (-0.03, -0.012)), (20, (-0.03, -0.012)), (28, (0, -0.02)), (47, (0, -0.02))])
    key = blank(N, BODY)
    br = [0.8 * math.sin(2 * math.pi * d / 8) for d in range(8)]          # napas kecil sebelum kejadian
    key['torso'] = [br[d] if d < 8 else 0 for d in range(N)]
    key['torso'] = [key['torso'][d] if d < 8 else v for d, v in enumerate(K(N, [(8, 5), (20, 5), (28, -5), (47, -5)], fn=lambda t: t))]
    key['torso'][8] = 5
    key['head'] = K(N, [(0, 0), (7, 0), (8, 12), (20, 12), (30, -20), (34, -22), (47, -22)])
    for g, v in (('arm_R_up', -9), ('arm_L_up', -9)):
        key[g] = K(N, [(0, 0), (7, 0), (8, v), (20, v), (21, v)])
    key['arm_R_fore'] = K(N, [(0, 0), (7, 0), (8, 14), (20, 14), (21, 14)])
    key['arm_L_fore'] = K(N, [(0, 0), (7, 0), (8, 14), (20, 14), (21, 14)])
    # tangan dibawa ke depan dada dengan IK, telapak ke atas, kepala menunduk melihatnya
    W20 = fk.pose_world(PIV[th], key, 20, hip[20])[0]
    pR = K(N, [(20, W20['arm_R_hand']), (30, (0.20, 1.17)), (33, (0.21, 1.18)), (47, (0.21, 1.18))])
    pL = K(N, [(21, W20['arm_L_hand']), (31, (0.30, 1.13)), (34, (0.31, 1.14)), (47, (0.31, 1.14))])
    for d in range(21, N):
        arm_ik(th, key, d, hip[d], 'R', pR[d], elbow_back=True)
        arm_ik(th, key, d, hip[d], 'L', pL[d], elbow_back=True)
    key['arm_R_hand'] = K(N, [(0, 0), (20, 0), (30, 35), (34, 35), (36, 60), (47, 60)])
    key['arm_L_hand'] = K(N, [(0, 0), (21, 0), (31, 30), (36, 30), (38, 55), (47, 55)])
    # revisi keterbacaan: pose kaget diperkuat (badan terlonjak ke belakang, lengan terangkat ke depan, lutut menekuk)
    for d in range(8, 21):
        w = {8: 0.6, 17: 0.8, 18: 0.55, 19: 0.3, 20: 0.1}.get(d, 1.0)   # reda ke pose IK di gambar 21 (tanpa loncatan)
        key['torso'][d] *= 1 + 1.6 * w
        key['head'][d] *= 1 + 0.8 * w
        for X in 'LR':
            key[f'arm_{X}_up'][d] += 55 * w
            key[f'arm_{X}_fore'][d] += 30 * w
            key[f'arm_{X}_hand'][d] += 25 * w
        hip[d] = (hip[d][0] - 0.02 * w, hip[d][1] - 0.05 * w)
    feet = {'R': [(0.07, 0, 0)] * N, 'L': [(-0.08, 0, 0)] * N}
    CLIPS['freeze_hands'] = dict(clip=dict(name='freeze_hands', n=N, loop=False, events={8: 'freeze', 21: 'look_hands', 36: 'turn_palms'}, hip=hip,
                                           root=[(0, 0)] * N, feet=feet, key=key),
                                 meta=dict(rig=th, stance={'R': list(range(N)), 'L': list(range(N))}, repeat=1, root_step=[0, 0], props=[],
                                           hold=[8, 20], shot_use='OP007 "Oliver looks up and freezes"; S02 "freezes, then looks at his hand"',
                                           frame_range=[1, 96]))


freeze_hands()


# ---------------------------------------------------------------- menahan beban dengan gravitasi (S09)
def gravity_hold():
    th, N = 40, 60
    hip = K(N, [(0, (0, -0.01)), (4, (0, -0.03)), (12, (0.02, -0.10)), (30, (0.03, -0.13)), (36, (0.03, -0.13)), (44, (0.0, -0.17)), (59, (0.0, -0.17))])
    key = blank(N, BODY)
    feet = {'R': K(N, [(0, (0.07, 0, 0)), (59, (0.07, 0, 0))]),
            'L': K(N, [(0, (-0.08, 0, 0)), (2, (-0.08, 0, 0)), (4, (-0.15, 0.05, -10)), (6, (-0.22, 0, 0)), (59, (-0.22, 0, 0))])}
    stance = {'R': list(range(N)), 'L': [d for d in range(N) if d <= 2 or d >= 6]}
    key['torso'] = K(N, [(0, 0), (4, 2), (12, -6), (36, -8), (40, -6), (44, -22), (59, -22)])
    key['head'] = K(N, [(0, 0), (4, 2), (12, 4), (36, 6), (44, -6), (59, -6)])
    key['arm_R_up'] = K(N, [(0, 0), (4, -6), (12, 86), (36, 88), (38, 88), (44, 8), (59, 8)])
    key['arm_R_fore'] = K(N, [(0, 0), (4, 20), (12, -4), (36, -4), (44, 10), (59, 10)])
    key['arm_R_hand'] = K(N, [(0, 0), (12, 62), (36, 62), (40, 40), (44, 0), (59, 0)])
    key['arm_L_up'] = K(N, [(0, 0), (12, 22), (36, 22), (44, 34), (59, 34)])
    key['arm_L_fore'] = K(N, [(0, 0), (12, 40), (36, 40), (44, 18), (59, 18)])
    # gemetar: makin kuat 12->36, berhenti saat beban berhenti (36), lalu napas terengah
    for d in range(12, 36):
        amp = 1.5 + 4.0 * (d - 12) / 24
        sg = 1 if d % 2 == 0 else -1
        key['arm_R_fore'][d] += sg * amp
        key['arm_R_hand'][d] -= sg * amp * 0.6
        key['torso'][d] += sg * amp * 0.25
        key['head'][d] += -sg * amp * 0.2
    for d in range(44, N):
        ph = 2 * math.pi * (d - 44) / 6
        key['torso'][d] += 2.5 * math.sin(ph)
        key['head'][d] += -1.5 * math.sin(ph)
    CLIPS['gravity_hold'] = dict(clip=dict(name='gravity_hold', n=N, loop=False, events={12: 'raise', 36: 'load_stops', 40: 'release'},
                                           hip=hip, root=[(0, 0)] * N, feet=feet, key=key),
                                 meta=dict(rig=th, stance=stance, repeat=1, root_step=[0, 0], props=[],
                                           shot_use='S09 "holds the car with gravity, arm shaking ... then stops", lalu lelah',
                                           frame_range=[1, 120]))


gravity_hold()


# ---------------------------------------------------------------- duduk & berdiri (S08 kursi besar, S05/S10)
def sit_stand():
    th, N = 40, 72
    hip = K(N, [(0, (0, -0.01)), (8, (0, -0.03)), (14, (-0.10, -0.24)), (18, (-0.20, -0.405)), (20, (-0.20, -0.415)), (24, (-0.20, -0.40)),
                (44, (-0.20, -0.40)), (48, (-0.16, -0.38)), (56, (0.0, -0.03)), (60, (0.0, -0.008)), (64, (0, -0.014)), (71, (0, -0.014))])
    key = blank(N, BODY)
    key['torso'] = K(N, [(0, 0), (8, -4), (14, -28), (18, -14), (24, -4), (32, -4), (34, -6), (44, -5), (48, -32), (52, -24), (56, -6), (60, 2), (64, 0), (71, 0)])
    key['head'] = K(N, [(0, 0), (8, -6), (14, 14), (18, 8), (24, 2), (44, 2), (48, 16), (56, 4), (60, -2), (64, 0), (71, 0)])
    feet = {'R': [(0.07, 0, 0)] * N, 'L': [(-0.08, 0, 0)] * N}
    keyk = {g: list(v) for g, v in key.items()}
    # lengan: maju menyeimbangkan saat turun/naik, tangan di paha saat duduk
    keyk['arm_R_up'] = K(N, [(0, 0), (8, -8), (14, 28), (18, 18), (24, 0), (44, 0), (48, 30), (54, 20), (60, -4), (64, 0), (71, 0)])
    keyk['arm_R_fore'] = K(N, [(0, 0), (8, 6), (14, 30), (18, 40), (24, 62), (44, 62), (48, 40), (56, 18), (62, 6), (71, 4)])
    keyk['arm_L_up'] = K(N, [(0, 0), (8, -8), (14, 24), (18, 14), (24, -2), (44, -2), (48, 26), (54, 18), (60, -4), (64, 0), (71, 0)])
    keyk['arm_L_fore'] = K(N, [(0, 0), (8, 6), (14, 26), (18, 36), (24, 58), (44, 58), (48, 36), (56, 16), (62, 6), (71, 4)])
    for d in range(24, 44):   # napas saat duduk
        keyk['torso'][d] += 0.8 * math.sin(2 * math.pi * (d - 24) / 10)
    CLIPS['sit_stand'] = dict(clip=dict(name='sit_stand', n=N, loop=False, spring_override=COAT_BEND, events={18: 'seat_contact', 48: 'rise'}, hip=hip,
                                        root=[(0, 0)] * N, feet=feet, key=keyk),
                              meta=dict(rig=th, stance={'R': list(range(N)), 'L': list(range(N))}, repeat=1, root_step=[0, 0],
                                        props=[dict(id='chair', type='chair', seat_z=0.47, seat_x=-0.22, rule='kursi statis di belakang; pinggul menyentuh dudukan di gambar 18')],
                                        shot_use='S08 "Oliver small in a big chair"; S10 meja Dewan', frame_range=[1, 144]))


sit_stand()


def write():
    for name, c in CLIPS.items():
        clip = c['clip']
        txt = (f"# G04 Oliver — {name}. DIBUAT OTOMATIS oleh make_clips.py; jangan edit tangan.\n"
               f"# {c['meta']['shot_use']}\nCLIP = {json.dumps(rnd(clip), indent=None)}\n")
        txt = txt.replace('true', 'True').replace('false', 'False')
        (OUT / f'{name}.py').write_text(txt, encoding='utf-8', newline='\n')
        meta = dict(c['meta'], name=name, n=clip['n'], loop=clip['loop'], hip=rnd(clip['hip']), root=rnd(c.get('root_meta', clip['root'])),
                    feet=rnd(clip['feet']), key=rnd(clip['key']), events=clip['events'])
        (OUT / f'{name}.json').write_text(json.dumps(meta, indent=1), encoding='utf-8', newline='\n')
        key, bad = fk.solve_clip(PIV[c['meta']['rig']], clip)
        print(f'{name:14s} n={clip["n"]:3d} rig={c["meta"]["rig"]}  kaki tak terjangkau: {bad if bad else "tidak ada"}')


if __name__ == '__main__':
    write()
