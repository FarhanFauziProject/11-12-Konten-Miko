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
    # pass animasi (revisi 2): naik-turun jelas (down setelah kontak, up di passing), ayunan lengan lebih lebar dan
    # tertinggal 1 gambar dari kaki (overlap), tangan & kepala menyeret di belakang gerak (follow-through)
    bob = [-0.075, -0.115, -0.095, -0.05, -0.04, -0.06]
    hip = [(0.0, bob[d % 6]) for d in range(N)]
    key = blank(N, BODY)
    for d in range(N):
        c = math.cos(2 * math.pi * (d - 1) / N)          # lengan tertinggal 1 gambar
        c2 = math.cos(2 * math.pi * (d - 2) / N)         # tangan tertinggal 2 gambar
        key['arm_R_up'][d] = -30 * c
        key['arm_L_up'][d] = 30 * c
        key['arm_R_fore'][d] = 16 + 16 * max(0, c)
        key['arm_L_fore'][d] = 16 + 16 * max(0, -c)
        key['arm_R_hand'][d] = 10 * c2
        key['arm_L_hand'][d] = -10 * c2
        dn = (bob[d % 6] + 0.04) / -0.075                # 0 di atas, 1 di posisi terendah
        dn1 = (bob[(d - 1) % 6] + 0.04) / -0.075
        key['torso'][d] = -6 - 3 * dn
        key['head'][d] = 4 + 5 * dn1                      # kepala telat mengikuti badan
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
    hip = K(N, [(0, (0, -0.012)), (6, (0.0, -0.035)), (13, (-0.15, -0.625)), (16, (-0.158, -0.622)), (18, (-0.15, -0.625)), (24, (-0.08, -0.36)), (30, (0.0, -0.02)), (34, (0.0, -0.012)), (47, (0.0, -0.015))])
    key = blank(N, BODY)
    key['torso'] = K(N, [(0, 0), (6, 4), (13, -77), (16, -73), (18, -75), (24, -45), (29, -1), (32, 2.5), (36, -0.5), (39, 0.5), (47, 0)])
    key['head'] = K(N, [(0, 0), (3, -14), (6, -12), (13, 34), (16, 28), (18, 31), (24, 22), (29, 4), (33, -6), (37, 3), (40, 0), (44, -4), (47, -3)])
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
    for d in range(36, N):   # napas setelah berdiri (revisi 2)
        ph = math.sin(2 * math.pi * (d - 36) / 8)
        keyk['torso'][d] += 0.9 * ph
        keyk['head'][d] -= 0.6 * ph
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
    # pass animasi (revisi 2): napas -> antisipasi (mengkerut 2 gambar) -> terlonjak dengan overshoot -> settle ke
    # beku yang tetap hidup (gemetar kecil + melorot pelan) -> tangan naik di busur, kepala menunduk dengan overshoot
    # -> telapak dibalik dengan overshoot -> napas.
    th, N = 40, 48
    hip = K(N, [(0, (0, -0.012)), (5, (0, -0.014)), (7, (0.015, -0.075)), (8, (-0.05, -0.02)), (9, (-0.06, -0.012)), (11, (-0.05, -0.045)),
                (18, (-0.045, -0.055)), (21, (-0.03, -0.045)), (28, (0, -0.03)), (47, (0, -0.028))])
    key = blank(N, BODY)
    key['torso'] = K(N, [(0, 0), (5, 0), (7, -6), (8, 15), (9, 18), (11, 12), (18, 10), (21, 6), (27, -7), (30, -9), (33, -6), (47, -6)])
    key['head'] = K(N, [(0, 0), (5, 0), (7, -10), (8, 12), (9, 15), (11, 10), (18, 8), (21, 4), (28, -24), (31, -27), (34, -22), (47, -22)])
    for X in 'LR':
        key[f'arm_{X}_up'] = K(N, [(0, 0), (5, 0), (7, -8), (8, 38), (9, 50), (11, 42), (18, 38), (21, 22)])
        key[f'arm_{X}_fore'] = K(N, [(0, 0), (5, 0), (7, 8), (8, 36), (9, 48), (11, 40), (18, 37), (21, 30)])
    br = [0.9 * math.sin(2 * math.pi * d / 6) for d in range(6)]          # napas sebelum kejadian
    for d in range(6):
        key['torso'][d] += br[d]
        key['head'][d] -= 0.5 * br[d]
    for d in range(11, 19):                                                # beku tapi hidup: gemetar kecil
        sg = 1 if d % 2 else -1
        key['torso'][d] += 0.7 * sg
        key['head'][d] -= 1.0 * sg
        for X in 'LR':
            key[f'arm_{X}_fore'][d] += 1.6 * sg
    # tangan dibawa ke depan dada dengan IK di busur (lewat atas), telapak ke atas, kepala menunduk melihatnya
    W21 = fk.pose_world(PIV[th], key, 21, hip[21])[0]
    pR = K(N, [(21, W21['arm_R_hand']), (25, (0.24, 1.10)), (29, (0.20, 1.20)), (32, (0.21, 1.17)), (47, (0.21, 1.18))])
    pL = K(N, [(22, W21['arm_L_hand']), (26, (0.32, 1.06)), (30, (0.30, 1.16)), (33, (0.31, 1.13)), (47, (0.31, 1.14))])
    for d in range(22, N):
        tR, tL = pR[d], pL[d]
        if d >= 34:                                                        # moving hold: tangan ikut napas
            b = 0.006 * math.sin(2 * math.pi * (d - 34) / 8)
            tR, tL = (tR[0], tR[1] + b), (tL[0], tL[1] + b)
        arm_ik(th, key, d, hip[d], 'R', tR, elbow_back=True)
        arm_ik(th, key, d, hip[d], 'L', tL, elbow_back=True)
    key['arm_R_hand'] = K(N, [(0, 0), (5, 0), (7, -12), (8, 25), (9, 40), (11, 30), (18, 28), (21, 15), (29, 35), (35, 35), (37, 70), (39, 56), (41, 60), (47, 60)])
    key['arm_L_hand'] = K(N, [(0, 0), (5, 0), (7, -12), (8, 25), (9, 40), (11, 30), (18, 28), (22, 15), (30, 30), (36, 30), (38, 64), (40, 52), (42, 55), (47, 55)])
    for d in range(34, N):                                                 # napas setelah tenang
        ph = math.sin(2 * math.pi * (d - 34) / 8)
        key['torso'][d] += 0.8 * ph
        key['head'][d] -= 0.6 * ph
    feet = {'R': [(0.07, 0, 0)] * N, 'L': [(-0.08, 0, 0)] * N}
    CLIPS['freeze_hands'] = dict(clip=dict(name='freeze_hands', n=N, loop=False, events={7: 'anticipation', 9: 'freeze', 22: 'look_hands', 37: 'turn_palms'}, hip=hip,
                                           root=[(0, 0)] * N, feet=feet, key=key),
                                 meta=dict(rig=th, stance={'R': list(range(N)), 'L': list(range(N))}, repeat=1, root_step=[0, 0], props=[],
                                           hold=[11, 18], shot_use='OP007 "Oliver looks up and freezes"; S02 "freezes, then looks at his hand"',
                                           frame_range=[1, 96]))


freeze_hands()


# ---------------------------------------------------------------- menahan beban dengan gravitasi (S09)
def gravity_hold():
    th, N = 40, 60
    # pass animasi (revisi 2): antisipasi (lengan ditarik ke belakang) -> lengan menyambar ke depan dengan overshoot ->
    # BENTURAN beban (badan terdorong mundur, lutut menekuk, kepala tersentak) -> melawan: makin terdorong turun pelan,
    # gemetar tidak beraturan & makin kuat, dua dorongan tenaga -> beban berhenti: badan terlonjak maju (lawan hilang),
    # jeda kaget 2 gambar -> lengan jatuh dengan lengan bawah tertinggal -> lunglai dengan overshoot -> napas terengah.
    hip = K(N, [(0, (0, -0.01)), (4, (0, -0.03)), (8, (0.0, -0.07)), (11, (0.03, -0.08)), (12, (0.03, -0.09)), (14, (-0.03, -0.17)),
                (17, (0.01, -0.12)), (24, (0.025, -0.14)), (30, (0.01, -0.18)), (35, (0.0, -0.205)), (36, (0.04, -0.13)), (38, (0.04, -0.12)),
                (44, (0.0, -0.19)), (47, (0.0, -0.17)), (59, (0.0, -0.17))])
    key = blank(N, BODY)
    feet = {'R': K(N, [(0, (0.07, 0, 0)), (59, (0.07, 0, 0))]),
            'L': K(N, [(0, (-0.08, 0, 0)), (2, (-0.08, 0, 0)), (4, (-0.15, 0.05, -10)), (6, (-0.22, 0, 0)), (59, (-0.22, 0, 0))])}
    stance = {'R': list(range(N)), 'L': [d for d in range(N) if d <= 2 or d >= 6]}
    key['torso'] = K(N, [(0, 0), (4, 2), (8, 6), (11, -8), (12, -10), (14, 4), (17, -6), (24, -12), (30, -18), (35, -21), (36, -26), (38, -20),
                         (40, -16), (44, -30), (47, -24), (59, -24)])
    key['head'] = K(N, [(0, 0), (4, 2), (8, 4), (11, -2), (12, -4), (14, 14), (17, 6), (24, 10), (30, 16), (35, 18), (36, -4), (38, -2),
                        (40, 0), (44, -14), (47, -8), (59, -8)])
    key['arm_R_up'] = K(N, [(0, 0), (4, -6), (8, -20), (11, 95), (12, 98), (14, 78), (17, 88), (30, 84), (35, 82), (36, 92), (38, 90),
                            (40, 70), (44, -4), (47, 8), (59, 8)])
    key['arm_R_fore'] = K(N, [(0, 0), (4, 20), (8, 40), (11, -8), (12, -10), (14, 25), (17, 0), (30, 10), (35, 14), (36, -6), (38, -4),
                              (40, 20), (44, 30), (47, 10), (59, 10)])
    key['arm_R_hand'] = K(N, [(0, 0), (8, -20), (11, 55), (12, 70), (14, 40), (17, 62), (35, 62), (36, 70), (40, 30), (44, -15), (47, 0), (59, 0)])
    key['arm_L_up'] = K(N, [(0, 0), (8, -10), (12, 30), (14, 45), (17, 24), (35, 26), (36, 30), (44, 40), (47, 30), (59, 30)])
    key['arm_L_fore'] = K(N, [(0, 0), (8, 20), (12, 40), (14, 55), (17, 40), (35, 42), (44, 10), (47, 18), (59, 18)])
    # gemetar tidak beraturan, makin kuat 15->35; dua dorongan tenaga (24, 31)
    for d in range(15, 36):
        amp = 1.5 + 5.0 * (d - 15) / 20
        n = math.sin(d * 2.3) + 0.5 * math.sin(d * 5.1 + 1.0)
        key['arm_R_fore'][d] += n * amp
        key['arm_R_hand'][d] -= n * amp * 0.6
        key['torso'][d] += n * amp * 0.3
        key['head'][d] -= n * amp * 0.25
        key['arm_L_fore'][d] += n * amp * 0.5
        for c, dp in ((24, 1.0), (31, 1.0)):
            e = max(0.0, 1 - abs(d - c) / 2)
            key['torso'][d] -= 4 * e * dp
            key['arm_R_up'][d] += 4 * e * dp
    for d in range(45, N):                                                  # napas terengah, makin tenang
        k = 1 - 0.5 * (d - 45) / (N - 45)
        ph = 2 * math.pi * (d - 45) / 5
        key['torso'][d] += 3.5 * k * math.sin(ph)
        key['head'][d] += -2.0 * k * math.sin(ph - 0.8)
        key['arm_R_fore'][d] += 2.0 * k * math.sin(ph - 1.2)
    CLIPS['gravity_hold'] = dict(clip=dict(name='gravity_hold', n=N, loop=False, events={8: 'anticipation', 12: 'raise', 14: 'impact', 36: 'load_stops', 40: 'release'},
                                           hip=hip, root=[(0, 0)] * N, feet=feet, key=key),
                                 meta=dict(rig=th, stance=stance, repeat=1, root_step=[0, 0], props=[],
                                           shot_use='S09 "holds the car with gravity, arm shaking ... then stops", lalu lelah',
                                           frame_range=[1, 120]))


gravity_hold()


# ---------------------------------------------------------------- duduk & berdiri (S08 kursi besar, S05/S10)
def sit_stand():
    th, N = 40, 72
    hip = K(N, [(0, (0, -0.01)), (8, (0, -0.03)), (14, (-0.10, -0.24)), (18, (-0.20, -0.405)), (20, (-0.20, -0.428)), (23, (-0.20, -0.395)), (26, (-0.20, -0.40)),
                (44, (-0.20, -0.40)), (48, (-0.16, -0.38)), (56, (0.0, -0.03)), (60, (0.0, -0.008)), (64, (0, -0.014)), (71, (0, -0.014))])
    key = blank(N, BODY)
    key['torso'] = K(N, [(0, 0), (8, -4), (14, -28), (18, -14), (20, -18), (24, -2), (27, -5), (32, -4), (34, -6), (44, -5), (48, -32), (52, -24), (56, -6), (60, 2), (64, 0), (71, 0)])
    key['head'] = K(N, [(0, 0), (4, -4), (8, -6), (14, 14), (18, 8), (20, 12), (24, 0), (27, 3), (30, 2), (33, 9), (37, 9), (40, 2), (44, 2), (48, 16), (56, 4), (60, -2), (64, 0), (71, 0)])
    feet = {'R': [(0.07, 0, 0)] * N, 'L': [(-0.08, 0, 0)] * N}
    keyk = {g: list(v) for g, v in key.items()}
    # lengan: maju menyeimbangkan saat turun/naik, tangan di paha saat duduk
    keyk['arm_R_up'] = K(N, [(0, 0), (8, -8), (14, 28), (18, 18), (24, 0), (44, 0), (48, 30), (54, 20), (60, -4), (64, 0), (71, 0)])
    keyk['arm_R_fore'] = K(N, [(0, 0), (8, 6), (14, 30), (18, 40), (24, 62), (44, 62), (48, 40), (56, 18), (62, 6), (71, 4)])
    keyk['arm_L_up'] = K(N, [(0, 0), (8, -8), (14, 24), (18, 14), (24, -2), (44, -2), (48, 26), (54, 18), (60, -4), (64, 0), (71, 0)])
    keyk['arm_L_fore'] = K(N, [(0, 0), (8, 6), (14, 26), (18, 36), (24, 58), (44, 58), (48, 36), (56, 16), (62, 6), (71, 4)])
    for d in range(24, 44):   # napas saat duduk
        keyk['torso'][d] += 1.6 * math.sin(2 * math.pi * (d - 24) / 10)
        keyk['head'][d] -= 1.0 * math.sin(2 * math.pi * (d - 24) / 10 - 0.6)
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
