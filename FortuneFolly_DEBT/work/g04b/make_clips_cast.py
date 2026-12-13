"""G04b klip akting per tokoh untuk L03_motion/rig_anim.py (engine tidak diubah). Format sama dengan g04/make_clips.py.
python make_clips_cast.py -> clips/<nama>.py (data literal) + clips/<nama>.json (meta untuk review & validator)
Semua on 2s, rig 3/4 (40°), satuan karakter. Sudut positif = berlawanan jarum jam di layar; tokoh menghadap kanan layar.
Lengan R = lengan dekat kamera, L = lengan jauh (gelang Victoria di L)."""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'g04'))
import fk  # noqa: E402  (G04, hanya dibaca)

import os
OUT = Path(os.environ.get('G04B_CLIPS_OUT', HERE / 'clips'))   # validator menulis ke folder sementara untuk uji determinisme
OUT.mkdir(exist_ok=True)
TH = 40
BODY = ['torso', 'head', 'arm_R_up', 'arm_R_fore', 'arm_R_hand', 'arm_L_up', 'arm_L_fore', 'arm_L_hand']
FEET = {'R': (0.07, 0, 0), 'L': (-0.08, 0, 0)}
CLIPS = {}


def piv_of(k):
    return {g: tuple(v) for g, v in json.load(open(HERE / 'out' / f'{k}_rig_{TH}.json'))['pivots'].items()}


def ease(t):
    return t * t * (3 - 2 * t)


def K(n, keys, fn=ease):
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
                out.append(tuple(a + (b - a) * t for a, b in zip(v0, v1)) if isinstance(v0, tuple) else v0 + (v1 - v0) * t)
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


def arm_ik(piv, key, d, hip, X, target, elbow_back=True):
    """lengan X di gambar d supaya pergelangan tepat di target (lokal akar). Sama dengan g04/make_clips.arm_ik, pivot per tokoh."""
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
    if math.hypot(*v) > L1 + L2 + 0.01:            # target di luar jangkauan lengan -> catat (validator menolak)
        SHORT.append((X, d, round(math.hypot(*v) - L1 - L2, 3)))
    D = max(1e-6, min(math.hypot(*v), L1 + L2 - 1e-4))
    a1 = math.degrees(math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))))
    up_abs = fk.ang(v) + (-a1 if elbow_back else a1)
    el = (S[0] + L1 * math.cos(math.radians(up_abs)), S[1] + L1 * math.sin(math.radians(up_abs)))
    fo_abs = fk.ang((target[0] - el[0], target[1] - el[1]))
    key[f'arm_{X}_up'][d] = up_abs - r_up - tor
    key[f'arm_{X}_fore'][d] = (fo_abs - r_fo) - (up_abs - r_up)


SHORT = []


def blank(n):
    return {g: [0.0] * n for g in BODY}


def breathe(key, d0, d1, amp=1.0, per=8):
    for d in range(d0, d1):
        ph = math.sin(2 * math.pi * (d - d0) / per)
        key['torso'][d] += 0.9 * amp * ph
        key['head'][d] -= 0.6 * amp * ph


def add(name, who, N, hip, key, events, shot_use, frames, spring=None):
    clip = dict(name=name, n=N, loop=False, events=events, hip=hip, root=[(0, 0)] * N,
                feet={X: [v] * N for X, v in FEET.items()}, key=key)
    if spring:                                    # override pegas L03 lewat CLIP (mesin tidak diubah)
        clip['spring_override'] = spring
    CLIPS[name] = dict(who=who, clip=clip,
                       meta=dict(rig=TH, character=who, stance={'R': list(range(N)), 'L': list(range(N))}, repeat=1, root_step=[0, 0],
                                 props=[], shot_use=shot_use, frame_range=[1, frames], arm_short=list(SHORT)))
    SHORT.clear()


# ---------------------------------------------------------------- VICTORIA: lambaian publik -> gelang berbunyi -> senyum runtuh
def victoria_public_wave():
    P, N = piv_of('victoria'), 60
    hip = K(N, [(0, (0, -0.014)), (6, (0, -0.010)), (30, (0, -0.010)), (36, (0, -0.016)), (44, (0, -0.045)), (48, (0, -0.05)), (59, (0, -0.05))])
    key = blank(N)
    # publik: dada membusung, dagu naik. Privat: bahu turun, kepala menunduk ke gelang.
    key['torso'] = K(N, [(0, 0), (4, 3), (8, 5), (30, 5), (33, 6), (36, 2), (42, -10), (46, -13), (50, -11), (59, -12)])
    key['head'] = K(N, [(0, 0), (4, 5), (8, 7), (30, 7), (32, 10), (34, 4), (38, -14), (42, -22), (46, -20), (59, -21)])
    # lengan dekat (R) melambai: antisipasi turun -> naik dengan overshoot -> 2 siklus lambaian -> turun
    key['arm_R_up'] = K(N, [(0, 0), (3, -6), (8, 138), (10, 128), (12, 132), (28, 132), (32, 120), (38, 10), (41, -4), (44, 2), (59, 0)])
    key['arm_R_fore'] = K(N, [(0, 0), (3, 6), (8, 18), (10, 32), (12, 28), (28, 28), (32, 40), (38, 18), (42, 8), (59, 6)])
    key['arm_R_hand'] = K(N, [(0, 0), (8, 10), (12, 0), (28, 0), (34, -20), (40, 10), (44, 0), (59, 0)])
    for d in range(12, 29):                       # lambaian: tangan & lengan bawah berayun, tangan tertinggal 1 gambar
        key['arm_R_fore'][d] += 14 * math.sin(2 * math.pi * (d - 12) / 8)
        key['arm_R_hand'][d] += 22 * math.sin(2 * math.pi * (d - 13) / 8)
    # gelang berbunyi di gambar 30: tersentak kecil; lengan jauh (L, gelang) diangkat ke depan dada untuk dilihat
    key['arm_L_hand'] = K(N, [(0, 0), (30, 0), (38, 30), (44, 38), (59, 36)])
    W = fk.pose_world(P, key, 32, hip[32])[0]['arm_L_hand']
    path = K(N, [(32, W), (38, (0.30, 1.16)), (41, (0.27, 1.20)), (44, (0.28, 1.18)), (59, (0.28, 1.17))])
    for d in range(33, N):
        arm_ik(P, key, d, hip[d], 'L', path[d], elbow_back=True)
    breathe(key, 0, 4, 0.6)
    for d in range(48, N):                        # menghela napas panjang, lelah
        ph = math.sin(2 * math.pi * (d - 48) / 12)
        key['torso'][d] += 2.0 * ph
        key['head'][d] -= 1.4 * ph
    add('victoria_public_wave', 'victoria', N, hip, key, {3: 'anticipation', 8: 'wave_up', 30: 'band_ping', 38: 'look_band', 46: 'slump'},
        'OP002 "her smile falters" + STORY_BIBLE: publik tegak & lambaian rapi, privat lelah, melirik gelang tagihan', 120,
        # gravitasi ekor kuda & jubah diperlemah: saat kepala menunduk, ekor kuda tidak berayun masuk ke balik kepala/leher
        spring={'hair_back': (2.2, 0.30, 1.0, 320, 140, 0.15), 'coat_back': (1.8, 0.50, 0.45, 110, 60, 0.3)})


# ---------------------------------------------------------------- LEDGER: merapikan manset saat kendali goyah
def ledger_cuff():
    P, N = piv_of('ledger'), 48
    hip = K(N, [(0, (0, -0.008)), (47, (0, -0.008))])
    key = blank(N)
    key['torso'] = K(N, [(0, 0), (8, 0), (12, -2), (34, -2), (40, 1), (47, 0)])
    key['head'] = K(N, [(0, 0), (6, 0), (8, 8), (10, 6), (14, -14), (30, -15), (36, -2), (40, 4), (42, 2), (47, 2)])   # lirik, tunduk ke manset, dagu naik
    # lengan R = lengan JAUH di 3/4 (digambar di balik badan); jadi manset diangkat tangan dekat L, tangan jauh R menarik
    WL0 = fk.pose_world(P, key, 9, hip[9])[0]['arm_L_hand']
    WR0 = fk.pose_world(P, key, 10, hip[10])[0]['arm_R_hand']
    cuff = (0.20, 1.29)
    pL = K(N, [(9, WL0), (15, cuff), (32, cuff), (38, WL0)])
    for d in range(10, 38):
        arm_ik(P, key, d, hip[d], 'L', pL[d], elbow_back=True)
    tug = {20: 0.0, 22: -0.035, 24: 0.0, 26: -0.035, 28: 0.0}                 # dua tarikan pendek
    g = (cuff[0] + 0.02, cuff[1] + 0.02)
    pR = K(N, [(10, WR0), (17, g), (20, g)] + [(d, (g[0] + dx, g[1])) for d, dx in tug.items()] + [(31, g), (38, WR0)])
    for d in range(11, 38):
        arm_ik(P, key, d, hip[d], 'R', pR[d], elbow_back=True)
    key['arm_L_hand'] = K(N, [(0, 0), (15, -20), (22, -26), (24, -20), (26, -26), (30, -20), (38, 0), (47, 0)])
    key['arm_R_hand'] = K(N, [(0, 0), (17, 30), (30, 30), (38, 0), (47, 0)])
    breathe(key, 0, 8, 0.5, per=10)
    breathe(key, 40, N, 0.4, per=10)
    add('ledger_cuff', 'ledger', N, hip, key, {8: 'glance', 15: 'cuff_up', 22: 'tug_1', 26: 'tug_2', 40: 'chin_up'},
        'S04/S08 "He straightens his cuff" — gerak hemat, tatapan terkendali', 96)


# ---------------------------------------------------------------- JUNE: menghitung penumpang dengan clicker
def june_count():
    P, N = piv_of('june'), 56
    hip = K(N, [(0, (0, -0.01)), (55, (0, -0.01))])
    key = blank(N)
    for d in range(N):                            # berat badan bergoyang pelan kiri-kanan (3/4: maju-mundur)
        hip[d] = (0.012 * math.sin(2 * math.pi * d / 16), hip[d][1] - 0.008 * abs(math.sin(2 * math.pi * d / 16)))
    key['torso'] = [1.5 * math.sin(2 * math.pi * (d - 2) / 16) for d in range(N)]
    clicks = [10, 16, 22, 28, 34, 40]
    head = [(0, 0), (6, -10)]
    for c in clicks:
        head += [(c - 1, -10), (c + 1, -16), (c + 3, -10)]
    head += [(44, -10), (47, 4), (49, 0), (55, 1)]                           # "That's everyone": kepala naik, angguk puas
    key['head'] = K(N, head)
    W0 = fk.pose_world(P, key, 4, hip[4])[0]['arm_L_hand']   # clicker di tangan DEKAT (L)
    hold = (0.40, 1.10)
    pR = K(N, [(4, W0), (9, hold), (44, hold), (50, W0)])
    for d in range(5, 50):
        t = pR[d]
        if 9 <= d <= 44:
            t = (t[0], t[1] + 0.006 * math.sin(2 * math.pi * d / 16))
        arm_ik(P, key, d, hip[d], 'L', t, elbow_back=True)
    hand = [(0, 0), (9, 20)]
    for c in clicks:                              # tekan ibu jari: tangan menyentak kecil tiap hitungan
        hand += [(c - 1, 20), (c, 32), (c + 2, 20)]
    hand += [(44, 20), (50, 0), (55, 0)]
    key['arm_L_hand'] = K(N, hand)
    key['arm_R_up'] = K(N, [(0, 0), (8, 6), (44, 6), (50, 0)])
    key['arm_R_fore'] = K(N, [(0, 0), (8, 30), (44, 30), (50, 4)])
    add('june_count', 'june', N, hip, key, {9: 'clicker_up', **{c: f'count_{i + 38}' for i, c in enumerate(clicks)}, 47: 'everyone'},
        'S10 "June counts with a clicker" ... "Forty-three. That\'s everyone."', 112)


# ---------------------------------------------------------------- NELL: berteriak memberi aba-aba darurat
def nell_shout():
    P, N = piv_of('nell'), 48
    hip = K(N, [(0, (0, -0.01)), (6, (-0.03, -0.016)), (10, (0.06, -0.07)), (12, (0.075, -0.085)), (15, (0.06, -0.075)), (47, (0.06, -0.075))])
    key = blank(N)
    key['torso'] = K(N, [(0, 0), (6, 7), (10, -14), (12, -17), (15, -12), (40, -11), (47, -10)])    # tarik napas ke belakang -> condong maju
    key['head'] = K(N, [(0, 0), (6, 6), (10, -2), (12, 6), (15, 2), (40, 3), (47, 2)])
    key['arm_L_up'] = K(N, [(0, 0), (6, -12), (10, 92), (12, 100), (15, 88), (40, 86), (47, 84)])     # menunjuk ke depan dengan overshoot
    key['arm_L_fore'] = K(N, [(0, 0), (6, 14), (10, -4), (12, -8), (15, 4), (40, 4), (47, 6)])
    key['arm_L_hand'] = K(N, [(0, 0), (8, 0), (11, -10), (14, 4), (47, 2)])
    # lengan dekat (L) menunjuk; lengan jauh (R) ayun ke belakang sebagai penyeimbang
    key['arm_R_up'] = K(N, [(0, 0), (6, 8), (10, -30), (12, -36), (15, -28), (40, -27), (47, -24)])
    key['arm_R_fore'] = K(N, [(0, 0), (6, 10), (10, 22), (12, 26), (15, 20), (47, 18)])
    key['arm_R_hand'] = K(N, [(0, 0), (10, 8), (47, 6)])
    for d in range(16, 40):                                                # suara keras: badan bergetar kecil
        n = math.sin(d * 2.7) + 0.5 * math.sin(d * 4.9)
        key['torso'][d] += 0.8 * n
        key['head'][d] -= 1.1 * n
        key['arm_L_fore'][d] += 1.5 * n
    breathe(key, 40, N, 1.4, per=6)
    add('nell_shout', 'nell', N, hip, key, {6: 'inhale', 10: 'lunge_point', 12: 'overshoot', 16: 'shout', 40: 'breath'},
        'S10 "NELL: Power\'s cut. Brakes are on reserve!" — aba-aba darurat, menunjuk sambil condong, lengan jauh menyeimbangkan', 96)


victoria_public_wave()
ledger_cuff()
june_count()
nell_shout()


def write():
    for name, c in CLIPS.items():
        clip = c['clip']
        txt = (f"# G04b {c['who']} — {name}. DIBUAT OTOMATIS oleh make_clips_cast.py; jangan edit tangan.\n"
               f"# {c['meta']['shot_use']}\nCLIP = {json.dumps(rnd(clip), indent=None)}\n")
        (OUT / f'{name}.py').write_text(txt.replace('true', 'True').replace('false', 'False'), encoding='utf-8', newline='\n')
        meta = dict(c['meta'], name=name, n=clip['n'], loop=clip['loop'], hip=rnd(clip['hip']), root=rnd(clip['root']),
                    feet=rnd(clip['feet']), key=rnd(clip['key']), events=clip['events'])
        (OUT / f'{name}.json').write_text(json.dumps(meta, indent=1), encoding='utf-8', newline='\n')
        _, bad = fk.solve_clip(piv_of(c['who']), clip)
        print(f'{name:22s} n={clip["n"]:3d}  kaki tak terjangkau: {bad if bad else "tidak ada"}  lengan tak sampai: {c["meta"]["arm_short"] or "tidak ada"}')


if __name__ == '__main__':
    write()
