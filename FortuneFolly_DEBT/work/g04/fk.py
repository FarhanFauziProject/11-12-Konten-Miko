"""FK/IK 2D yang meniru L03_motion/rig_anim.py (rotasi di bidang layar, satuan karakter, x kanan, z atas).
Dipakai untuk merancang klip (posisi tangan saat memegang prop) dan untuk validator (kaki menapak / tidak meluncur).
Batasan sama dengan engine: rotasi 'hips' dianggap 0 untuk IK kaki (semua klip G04 tidak memutar hips)."""
import math

PARENT = {'hips': None, 'torso': 'hips', 'coat_back': 'torso', 'coat_front': 'torso', 'collar_back': 'torso',
          'collar_front': 'torso', 'head': 'torso', 'hair_back': 'head', 'hair_front': 'head', 'scarf_tail': 'collar_front'}
for X in 'LR':
    PARENT.update({f'arm_{X}_up': 'torso', f'arm_{X}_fore': f'arm_{X}_up', f'arm_{X}_hand': f'arm_{X}_fore',
                   f'leg_{X}_thigh': 'hips', f'leg_{X}_shin': f'leg_{X}_thigh', f'leg_{X}_foot': f'leg_{X}_shin'})


def rot(p, c, deg):
    a = math.radians(deg)
    x, z = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - z * math.sin(a), c[1] + x * math.sin(a) + z * math.cos(a))


def ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def ik_angles(piv, X, hip, foot):
    """Sama dengan blok IK rig_anim.py. Kembalikan (t_rel, s_rel, f_rel, reach_ok, ankle_world)."""
    th, sh, ft = piv[f'leg_{X}_thigh'], piv[f'leg_{X}_shin'], piv[f'leg_{X}_foot']
    L1 = math.dist(th, sh); L2 = math.dist(sh, ft)
    r_th, r_sh = ang((sh[0] - th[0], sh[1] - th[1])), ang((ft[0] - sh[0], ft[1] - sh[1]))
    hp = (th[0] + hip[0], th[1] + hip[1])
    ax_, az_, fa = foot
    an = (ft[0] + ax_, ft[1] + az_)
    v = (an[0] - hp[0], an[1] - hp[1])
    Lv = math.hypot(*v)
    D = max(1e-6, min(Lv, L1 + L2 - 1e-6))
    a1 = math.degrees(math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))))
    thigh_abs = ang(v) + a1
    knee = (hp[0] + L1 * math.cos(math.radians(thigh_abs)), hp[1] + L1 * math.sin(math.radians(thigh_abs)))
    shin_abs = ang((an[0] - knee[0], an[1] - knee[1]))
    t_rel = thigh_abs - r_th
    s_rel = (shin_abs - r_sh) - (thigh_abs - r_th)
    f_rel = fa - (shin_abs - r_sh)
    # posisi pergelangan yang benar-benar dicapai
    reach = Lv <= L1 + L2 + 1e-5
    real = (knee[0] + L2 * math.cos(math.radians(shin_abs)), knee[1] + L2 * math.sin(math.radians(shin_abs)))
    return t_rel, s_rel, f_rel, reach, real


def pose_world(piv, key, d, hip):
    """Posisi dunia (lokal akar) semua pivot + matriks per tulang untuk gambar d."""
    cache = {}

    def M(g):  # kembalikan fungsi transform titik untuk tulang g
        if g in cache:
            return cache[g]
        a = key.get(g, [0] * (d + 1))[d] if g in key else 0.0
        P = piv[g]
        par = PARENT[g]
        if par is None:
            f = lambda p, a=a, P=P: (lambda q: (q[0] + hip[0], q[1] + hip[1]))(rot(p, P, a))
        else:
            pf = M(par)
            f = lambda p, a=a, P=P, pf=pf: pf(rot(p, P, a))
        cache[g] = f
        return f
    return {g: M(g)(piv[g]) for g in piv}, M


def bone_world_angle(key, d, g):
    a, p = 0.0, g
    while p:
        a += key[p][d] if p in key else 0.0
        p = PARENT[p]
    return a


def solve_clip(piv, clip):
    """Isi sudut kaki dari IK (seperti engine). Kembalikan key lengkap + laporan jangkauan."""
    N = clip['n']
    key = {g: list(v) for g, v in clip['key'].items()}
    hip = clip.get('hip', [(0, 0)] * N)
    bad = []
    for X, tgt in clip.get('feet', {}).items():
        tq, sq, fq = [], [], []
        for d in range(N):
            t, s, f, ok, _ = ik_angles(piv, X, hip[d], tgt[d])
            tq.append(t); sq.append(s); fq.append(f)
            if not ok:
                bad.append((X, d))
        key[f'leg_{X}_thigh'], key[f'leg_{X}_shin'], key[f'leg_{X}_foot'] = tq, sq, fq
    return key, bad
