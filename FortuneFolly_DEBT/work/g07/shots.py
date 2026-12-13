"""G07: spesifikasi shot animatic OP001-OP008 (frame lokal 1..N, sesuai opening/SHOT_LIST.json).
Dasar = JSON panel G06 (posisi tokoh, set, kamera kunci yang sudah disetujui) + blok animasi.
python shots.py -> shots/<OP>.json + shots/jobs.json"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
G06 = HERE.parent / 'g06'
OUT = HERE / 'shots'; OUT.mkdir(exist_ok=True)
SHOTDIR = (KIT / 'blender' / 'shots').as_posix()
OLIVER = (HERE.parent / 'g04' / 'out' / 'frames').as_posix()
PANELS = {p['key']: p for p in json.load(open(G06 / 'sb' / 'panels.json', encoding='utf-8'))}
SL = {s['id']: s for s in json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))}
LOBI_SH = [-0.299, -1.296, -1.0]


def g06(key):
    return json.load(open(G06 / 'sb' / f'{key}.json', encoding='utf-8'))


def look(frm, to):
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    return round(math.degrees(math.atan2(dy, dx)) - 90, 2), round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 2)


def lerp(a, b, t):
    return [round(x + (y - x) * t, 4) for x, y in zip(a, b)]


JOBS = []


def shot(op, panel, spec):
    n = SL[op]['frames']
    spec = dict(spec, frames=[1, n], out=f'{SHOTDIR}/{op}.blend')
    spec.setdefault('shadow_dir', [0, 0, -1])
    (OUT / f'{op}.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    p = PANELS[panel]
    JOBS.append(dict(id=op, master=p['master'], scene=p['scene'], frames=n, spec=f'shots/{op}.json', out=spec['out']))


# OP001 — lebar, dorongan lambat. Kereta (pose miring master) meluncur 8 m menuruni dek, berhenti f60 = event train_stops Victoria (gambar 30).
A = g06('OP001a')
p0 = A['cam']['pos']
to0 = [-3.0, 118.0, 21.5]                                 # bidikan awal = panel G06 OP001a yang disetujui
to = [0.0, 127.0, 20.6]                                   # akhir dorongan: Victoria terbaca
p1 = lerp(p0, to, 0.62)
y0, pi0 = look(p0, to0); y1, pi1 = look(p1, to)
DIR = [0.0, math.cos(math.radians(7)), -math.sin(math.radians(7))]   # dek patah miring 7 derajat ke arah celah (+y)
shot('OP001', 'OP001a', dict(A, slide=[{'name': 'kereta_01', 'dir': DIR, 'keys': [[1, -8.0], [60, 0.0], [64, 0.12], [70, 0.0]]}],
                             cam_keys=[[1, dict(pos=p0, yaw_deg=y0, pitch_deg=pi0, lens=24)],
                                       [96, dict(pos=p1, yaw_deg=y1, pitch_deg=pi1, lens=35)]]))

# OP002 — sisipan gelang. victoria_public_wave: band_ping (gambar 30 = f60 klip) jatuh di f20 shot = awal VO "It was borrowed." (global 116).
A = g06('OP002')
A['cast'][0]['offset'] = -40
c = A['cam']
shot('OP002', 'OP002', dict(A, cam_keys=[[1, dict(c)], [72, dict(c, pos=lerp(c['pos'], [3.0, 104.0, 20.45], 0.12))]]))

# OP003 — eksterior, gerak lateral pendek (1,5 m ke kanan kamera).
A = g06('OP003')
c = A['cam']; yr = math.radians(c['yaw_deg'])
right = [math.cos(yr), math.sin(yr), 0.0]
shot('OP003', 'OP003', dict(A, cam_keys=[[1, dict(c)], [96, dict(c, pos=[c['pos'][i] + 1.5 * right[i] for i in range(3)])]]))

# OP004 — terkunci. Oliver master (pickup_mop: grab f32, upright f60). Koper mengikuti tangan nasabah, naik saat 'lift' (gambar 8 = f16).
A = g06('OP004')
koper = dict(A['props'][0]); koper.pop('attach'); koper['loc'] = [0, 0, 0]
shot('OP004', 'OP004', dict(A, props=[koper],
                             follow=[{'prop': 'koper_melayang', 'char': 'nasabah', 'bone': 'arm_L_hand',
                                      'offset_keys': [[1, [0, 0, 0.02]], [16, [0, 0, 0.02]], [34, [0, 0, 0.34]], [96, [0, 0, 0.40]]]}]))

# OP005 — OTS tahan. Oliver tegak (pickup_mop digeser ke pose upright), menyingkir ke kiri kamera setelah "Could you move?" (lokal 25-53).
A = g06('OP005')
yr = math.radians(A['cam']['yaw_deg']); left = [0.7 * math.cos(yr), 0.7 * math.sin(yr), 0.0]   # ke kanan kamera, menjauh dari punggung nasabah
shot('OP005', 'OP005', dict(A, oliver={'offset': -70, 'move': [[1, [0, 0, 0]], [56, [0, 0, 0]], [74, left]]}))

# OP006 — sisipan log transfer, dorongan lambat 0,35 m (kamera master cam_OP006).
shot('OP006', 'OP006', dict(scene='G05_backoffice', cast=[], use_cam='cam_OP006', cam_push=0.12))

# OP007 — kertas naik dulu, lalu kunci, lalu tetes kopi (benda berat tertinggal). Oliver master diganti freeze_hands:
# anticipation gambar 7 -> f44, freeze gambar 9 -> f48, look_hands gambar 22 -> f74. Kamera miring sedikit (roll 3 derajat).
A = g06('OP007')
FLOOR = 6.02
A['hide'] = ['OLIVER_pickup_mop', 'OLIVER_bayangan']
A['cast'] = [dict(name='oliver', clip_blend=f'{OLIVER}/freeze_hands/freeze_hands_props.blend', clip='freeze_hands',
                  pos=[-3.0, -24.0, 6.0], yaw_deg=0.0, offset=30)] + A['cast']
pk = {}
for i, P in enumerate(p for p in A['props'] if p['name'].startswith('kertas')):
    s = 4 + 5 * i; end = P['loc']; start = [end[0], end[1], FLOOR]
    pk[P['name']] = [[1, start, [0, 0, P['rot'][2]]], [s, start, [0, 0, P['rot'][2]]],
                     [s + 40, lerp(start, end, 0.6), [P['rot'][0] * 0.6, P['rot'][1], P['rot'][2] + 30]],
                     [96, end, [P['rot'][0], P['rot'][1] + 15, P['rot'][2] + 50]]]
K = next(p for p in A['props'] if p['name'] == 'kunci')
pk['kunci'] = [[1, [K['loc'][0], K['loc'][1], FLOOR], [0, 0, 0]], [26, [K['loc'][0], K['loc'][1], FLOOR], [0, 0, 0]], [96, K['loc'], K['rot']]]
T = next(p for p in A['props'] if p['name'] == 'tetes_kopi')
pk['tetes_kopi'] = [[1, lerp(T['loc'], [T['loc'][0], T['loc'][1], FLOOR], 0.9), [0, 0, 0]],
                    [44, lerp(T['loc'], [T['loc'][0], T['loc'][1], FLOOR], 0.9), [0, 0, 0]], [96, T['loc'], [0, 0, 0]]]
c = A['cam']
shot('OP007', 'OP007', dict(A, prop_keys=pk, cam_keys=[[1, dict(c, roll_deg=0)], [96, dict(c, roll_deg=3.0)]]))

# OP008 — close. Oliver freeze_hands (gambar 9 'freeze' -> f10, look_hands -> f36). Pel naik dari tangan keluar frame (f1 -> f60). Hitam di pasca (f67-72).
A = g06('OP008')
A['hide'] = ['OLIVER_pickup_mop', 'OLIVER_bayangan']
A['cast'] = [dict(name='oliver', clip_blend=f'{OLIVER}/freeze_hands/freeze_hands_props.blend', clip='freeze_hands',
                  pos=[-3.0, -24.0, 6.0], yaw_deg=0.0, offset=-8)]
pk = {}
for P in A['props']:
    lo = [P['loc'][0], P['loc'][1], P['loc'][2] - 1.1]; hi = [P['loc'][0] - 0.1, P['loc'][1], P['loc'][2] + 1.9]
    pk[P['name']] = [[1, lo, P['rot']], [10, lo, P['rot']], [60, hi, [P['rot'][0], P['rot'][1] + 14, P['rot'][2]]], [72, hi, P['rot']]]
shot('OP008', 'OP008', dict(A, prop_keys=pk))

(OUT / 'jobs.json').write_text(json.dumps(JOBS, indent=1), encoding='utf-8')
print(len(JOBS), 'shot')
