"""G08: spesifikasi shot polesan opening = spesifikasi G07 yang disetujui (g07/shots/<OP>.json) + polesan:
  - tokoh on 1s (tween) di semua shot (uji A/B: preview/G08_AB_OP004_on2s_vs_on1s.mp4); TWEEN=CONSTANT -> kembali on 2s
  - ekspresi (head swap dari expr_heads.py): Victoria senyum publik -> senyum runtuh (OP002), Oliver senyum tertahan (OP005), kaget (OP007/OP008)
  - OP001 staging: akhir dorongan sejajar dek, Victoria & moncong kereta terbaca
  - OP005 Oliver benar-benar melangkah (klip oliver_step_aside, akar 0,32 m f56-f74)
  - OP007 figuran bereaksi berurutan (extra_react: antre1 f58, antre2 f68)
  - OP008 pel GP asli Oliver naik keluar frame (ganti kotak placeholder)
python shots_g08.py -> shots/<OP>.json + shots/jobs.json ; keluaran blender/shots/v002/<OP>.blend (file G07 tidak ditimpa)"""
import json, math, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
G07 = HERE.parent / 'g07'
OUT = HERE / 'shots'; OUT.mkdir(exist_ok=True)
SHOTDIR = (KIT / 'blender' / 'shots' / 'v002').as_posix()
TWEEN = os.environ.get('TWEEN', 'BEZIER')
HEAD = lambda who, ex: (HERE / 'heads' / f'{who}_{ex}' / 'head_still.blend').as_posix()
SRC = lambda tag, clip: (HERE / 'src' / tag / f'{clip}.blend').as_posix()
JOBS7 = {j['id']: j for j in json.load(open(G07 / 'shots' / 'jobs.json', encoding='utf-8'))}


def look(frm, to):
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    return round(math.degrees(math.atan2(dy, dx)) - 90, 2), round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 2)


JOBS = []


def shot(op, polish):
    A = json.load(open(G07 / 'shots' / f'{op}.json', encoding='utf-8'))
    A.update(polish)
    A['tween'] = TWEEN
    A['out'] = f'{SHOTDIR}/{op}.blend'
    (OUT / f'{op}.json').write_text(json.dumps(A, indent=1), encoding='utf-8', newline='\n')
    j = dict(JOBS7[op]); j.update(spec=f'shots/{op}.json', out=A['out']); JOBS.append(j)


# OP001 — awal = bidikan G06/G07 yang disetujui; akhir: kamera naik sejajar dek, Victoria + moncong kereta di frame.
A = json.load(open(G07 / 'shots' / 'OP001.json', encoding='utf-8'))
k0 = A['cam_keys'][0]
pm, tm = [-26.0, 102.0, 12.0], [-1.0, 118.0, 21.0]          # f60: Victoria di celah + kereta di dek miring, keduanya terbaca
pe = [pm[i] + 0.22 * (tm[i] - pm[i]) for i in range(3)]       # akhir: dorong pelan dari komposisi itu
cast = [dict(c, billboard=True) for c in A['cast']]
shot('OP001', dict(cast=cast, cam_keys=[k0, [60, dict(pos=pm, **dict(zip(('yaw_deg', 'pitch_deg'), look(pm, tm))), lens=28)],
                                         [96, dict(pos=pe, **dict(zip(('yaw_deg', 'pitch_deg'), look(pe, tm))), lens=32)]]))

# OP002 — senyum publik, lalu runtuh saat melihat gelang (look_band f36).
shot('OP002', dict(expr=[{'char': 'victoria', 'heads': [[1, HEAD('victoria', 'public_smile')], [36, HEAD('victoria', 'smile_falters')]]}]))

shot('OP003', {})
shot('OP004', {})

# OP005 — senyum tertahan setelah "Could you move?", lalu dua langkah menyingkir.
A = json.load(open(G07 / 'shots' / 'OP005.json', encoding='utf-8'))
shot('OP005', dict(oliver={'offset': A['oliver']['offset'], 'action_from': SRC('oliver_step_aside', 'oliver_step_aside'),
                           'move': [[1, [0, 0, 0]], [56, [0, 0, 0]], [74, [0.32, 0, 0]]]},
                   expr=[{'char': 'OLIVER', 'heads': [[1, None], [44, HEAD('oliver', 'restrained_smile')]]}]))

shot('OP006', {})

# OP007 — Oliver kaget saat membeku (f48); figuran bereaksi berurutan.
A = json.load(open(G07 / 'shots' / 'OP007.json', encoding='utf-8'))
cast = [c for c in A['cast'] if c['name'] != 'antre1']
cast += [dict(name='antre1', clip_blend=SRC('antre1_react', 'extra_react'), clip='react', pos=[-0.4, -21.4, 6.0], yaw_deg=13.98, offset=45),
         dict(name='antre2', clip_blend=SRC('antre2_react', 'extra_react'), clip='react', pos=[0.9, -20.6, 6.0], yaw_deg=13.98, offset=55)]
shot('OP007', dict(cast=cast, expr=[{'char': 'oliver', 'heads': [[1, None], [46, HEAD('oliver', 'frightened')]]}]))

# OP008 — kaget sejak awal; pel GP asli Oliver, tegak di tangan (kepala pel di bawah), naik keluar frame; kotak placeholder dibuang.
A = json.load(open(G07 / 'shots' / 'OP008.json', encoding='utf-8'))
shot('OP008', dict(props=[], prop_keys={}, expr=[{'char': 'oliver', 'heads': [[1, HEAD('oliver', 'frightened')]]}],
                   reuse=[{'name': 'prop_mop', 'pose_frame': 96, 'loc': [-2.78, -24.0, 7.3], 'rot': [0, 84, 0], 'move': [[1, [0, 0, 0]], [10, [0, 0, 0]], [60, [-0.1, 0, 2.6]], [72, [-0.1, 0, 2.6]]],
                           'tilt': [[10, 0.0], [60, 14.0]]}]))

(OUT / 'jobs.json').write_text(json.dumps(JOBS, indent=1), encoding='utf-8', newline='\n')
print(len(JOBS), 'shot, tween', TWEEN)
