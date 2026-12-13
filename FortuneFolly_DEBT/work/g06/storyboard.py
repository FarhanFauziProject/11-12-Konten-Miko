"""G06: spesifikasi panel storyboard pembuka (OP001–OP008) -> JSON untuk g05b/place_cast.py + daftar render.
Set = master G05 (tidak diubah), tokoh = klip L03 (G04/G04b/G06). python storyboard.py -> sb/<panel>.json + sb/panels.json"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
SB = HERE / 'sb'; SB.mkdir(exist_ok=True)
SRC, G05B, BL = (HERE / 'src').as_posix(), (HERE.parent / 'g05b' / 'src').as_posix(), (HERE / 'blend').as_posix()
VIADUK_FIX = dict(render_method={'aiStandardSurface3SG': 'DITHERED'})
LEVEL = [{'name': 'kereta_01', 'front_y': 107.0, 'floor_z': 19.25, 'x': 0.0}]
SH = {'viaduk': [0.12, -0.93, -0.35], 'lobi': [-0.299, -1.296, -1.0], 'eksterior': [0.6, 0.25, -0.75]}
PANELS = []


def look(frm, to):
    """yaw/pitch kamera dari titik frm ke titik to (derajat, konvensi place_cast)."""
    dx, dy, dz = (to[i] - frm[i] for i in range(3))
    head = math.degrees(math.atan2(dy, dx))
    return round(head - 90, 2), round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 2)


def cam(name, pos, to, lens, fstop=2.8, focus=None):
    yaw, pitch = look(pos, to)
    return dict(name=name, pos=pos, yaw_deg=yaw, pitch_deg=pitch, lens=lens, fstop=fstop, focus=focus)


def ch(name, clip_blend, clip, pos, yaw, **kw):
    return dict(dict(name=name, clip_blend=clip_blend, clip=clip, pos=pos, yaw_deg=yaw), **kw)


def panel(key, master, scene, frame, spec, shot, tc, action, vo='', note=''):
    if spec is not None:
        spec = dict(spec, scene=scene, frames=[1, 120], out=f'{BL}/G06_{key}.blend', shadow_dir=spec.get('shadow_dir', [0, 0, -1]))
        (SB / f'{key}.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    PANELS.append(dict(key=key, master=master, scene=scene, frame=frame, cam=(spec['cam']['name'] if spec else 'cam_OP006'),
                       blend=(spec['out'] if spec else None), shot=shot, tc=tc, action=action, vo=vo, note=note))


# OP001 — viaduk lebar, dorongan lambat; Victoria melayang menahan kereta di depan celah (kereta pakai pose miring master)
V_OP1 = (0.0, 127.8, 20.6)
c0 = cam('cam_OP001a', [-40.0, 90.0, 3.0], [-3.0, 118.0, 21.5], 24, 8.0)
panel('OP001a', 'G05_viaduk_master_v001.blend', 'G05_viaduk', 12,
      dict(VIADUK_FIX, shadow_dir=SH['viaduk'], cam=c0,
           cast=[ch('victoria', f'{SRC}/victoria_brace.blend', 'brace', [0.0, 127.8, 19.3], c0['yaw_deg'], shadow=False)]),
      'OP001', '00:00–00:04', 'Lebar, dorongan lambat. Victoria melayang menahan kereta yang meluncur ke celah viaduk; penumpang bersiap.',
      'NARRATOR: In this world, power wasn\'t earned through training.', 'awal dorongan kamera')
c1 = cam('cam_OP001b', [-13.0, 112.0, 22.5], [0.0, 123.5, 21.2], 28, 4.0, focus='victoria')
panel('OP001b', 'G05_viaduk_master_v001.blend', 'G05_viaduk', 72,
      dict(VIADUK_FIX, shadow_dir=SH['viaduk'], cam=c1,
           cast=[ch('victoria', f'{SRC}/victoria_brace.blend', 'brace', [0.0, 127.8, 19.3], c1['yaw_deg'], shadow=False)]),
      'OP001', '00:00–00:04', 'Akhir dorongan: kereta berhenti di tepi celah, Victoria lega.', '', 'akhir dorongan kamera')
# OP002 — sisipan: layar gelang, senyum runtuh (kereta diluruskan: sudah berhenti)
c2 = cam('cam_OP002', [3.0 + 2.3 * 0.819, 104.0 + 2.3 * 0.574, 20.5], [3.0, 104.0, 20.45], 40, 2.0, focus='victoria')
panel('OP002', 'G05_viaduk_master_v001.blend', 'G05_viaduk', 77,
      dict(VIADUK_FIX, level=LEVEL, shadow_dir=SH['viaduk'], cam=c2,
           cast=[ch('victoria', f'{G05B}/victoria_public_wave.blend', 'public_wave', [3.0, 104.0, 19.0], c2['yaw_deg'])]),
      'OP002', '00:04–00:07', 'Sisipan layar gelang Victoria: RESCUE USAGE FEE $48,000 — ADDED TO BALANCE. Senyumnya runtuh.',
      'NARRATOR: It was borrowed.', 'layar gelang = mock UI (dibuat di G08)')
# OP003 — eksterior bank, antrean di bawah iklan
c3 = dict(name='cam_OP003', pos=[14.0, -25.0, 2.2], yaw_deg=35.75, pitch_deg=15.5, lens=22, fstop=8.0)
Q = [(-1.2, 'antre1', 0), (0.15, 'antre2', -7), (1.35, 'antre3', -13), (2.5, 'antre4', -19)]
panel('OP003', 'G05_eksterior_master_v001.blend', 'G05_eksterior', 24,
      dict(shadow_dir=SH['eksterior'], cam=c3,
           cast=[ch(n, f'{SRC}/{n}_idle.blend' if n != 'nasabah' else f'{SRC}/nasabah_levitate.blend', 'idle', [x, 0.2, 0.12], 35.75,
                    mirror=True, offset=o) for x, n, o in Q]),
      'OP003', '00:07–00:11', 'Eksterior bank. Antrean di bawah iklan BORROW YOUR SUPERPOWER; lalu lintas & pintu berputar.',
      'NARRATOR: The more you owed, the stronger you became.', 'figuran menghadap pintu (dicermin)')
# OP004 — lobi: nasabah mengangkat koper dengan kekuatan; Oliver memungut pel dengan tangan
c4 = dict(name='cam_OP004', pos=[-1.6, -29.5, 7.15], yaw_deg=13.98, pitch_deg=-4.0, lens=35, fstop=2.8)
panel('OP004', 'G05_lobby_master_v003.blend', 'G05_lobby', 45,
      dict(shadow_dir=SH['lobi'], shadow_opacity=0.5, cam=dict(c4, focus='OLIVER_root'),
           cast=[ch('nasabah', f'{SRC}/nasabah_levitate.blend', 'levitate', [-1.0, -22.6, 6.0], 13.98)],
           props=[dict(kind='box', name='koper_melayang', size=[0.46, 0.13, 0.33], color='#5A3A22',
                       attach=dict(char='nasabah', bone='arm_L_hand', frame=45, offset=[0.0, 0.0, 0.34]))]),
      'OP004', '00:11–00:15', 'Lobi. Nasabah mengangkat koper dengan kekuatan; Oliver membungkuk memungut pelnya dengan tangan.',
      'NARRATOR: Oliver owed nothing.')
# OP005 — over the shoulder: "Could you move?" Oliver menyingkir
NB = (-1.7, -26.6)
f5 = (-0.448, 0.894); r5 = (0.894, 0.448)
p5 = [round(NB[0] - 1.5 * f5[0] + 0.45 * r5[0], 3), round(NB[1] - 1.5 * f5[1] + 0.45 * r5[1], 3), 7.55]
c5 = cam('cam_OP005', p5, [-3.0, -24.0, 7.2], 40, 2.0, focus='OLIVER_root')
panel('OP005', 'G05_lobby_master_v003.blend', 'G05_lobby', 90,
      dict(shadow_dir=SH['lobi'], shadow_opacity=0.5, cam=c5,
           cast=[ch('nasabah', f'{SRC}/nasabah_punggung.blend', 'punggung', [NB[0], NB[1], 6.0], c5['yaw_deg'])]),
      'OP005', '00:15–00:19', 'Over the shoulder nasabah. Ia nyaris tak melihat Oliver, yang diam-diam menyingkir.',
      'CUSTOMER: Could you move?')
# OP006 — kantor belakang: log transfer (master apa adanya)
panel('OP006', 'G05_backoffice_master_v002.blend', 'G05_backoffice', 1, None,
      'OP006', '00:19–00:23', 'Kantor belakang. Log transfer Clause 7.4; operator di luar frame.', 'NARRATOR: Until one Tuesday morning…')
# OP007 — lobi: kertas, kunci, tetes kopi terangkat; Oliver membeku
PAPER = [dict(kind='plane', name=f'kertas_{i}', size=[0.21, 0.297, 1], color='#F2EEE4', loc=l, rot=r)
         for i, (l, r) in enumerate([([-2.2, -23.2, 7.6], [70, 10, 20]), ([-3.9, -23.0, 8.1], [60, -25, -10]),
                                     ([-1.4, -22.6, 8.6], [80, 30, 45]), ([-4.4, -22.4, 7.3], [50, 5, 70])])]
KEYS = [dict(kind='box', name='kunci', size=[0.09, 0.02, 0.05], color='#E1B850', loc=[-2.6, -23.6, 7.05], rot=[0, 30, 15], emit=0.3)]
BEAD = [dict(kind='sphere', name='tetes_kopi', size=[0.035], color='#4A2E1E', loc=[-3.6, -23.7, 7.25])]
panel('OP007', 'G05_lobby_master_v003.blend', 'G05_lobby', 90,
      dict(shadow_dir=SH['lobi'], shadow_opacity=0.5, cam=dict(c4, name='cam_OP007', focus='OLIVER_root'),
           cast=[ch('antre1', f'{SRC}/antre1_idle.blend', 'idle', [-0.4, -21.4, 6.0], 13.98, offset=-5)], props=PAPER + KEYS + BEAD),
      'OP007', '00:23–00:27', 'Lobi. Kertas terangkat dulu, lalu kunci, lalu setetes kopi. Oliver mendongak dan membeku; orang sekitar bereaksi berurutan.',
      '', 'urutan berat: kertas → kunci → kopi (benda berat tertinggal)')
# OP008 — pel naik di luar jangkauan; layar utang; potong ke hitam
c8 = cam('cam_OP008', [-2.35, -26.6, 7.3], [-3.0, -24.0, 7.75], 45, 2.0, focus='OLIVER_root')
panel('OP008', 'G05_lobby_master_v003.blend', 'G05_lobby', 90,
      dict(shadow_dir=SH['lobi'], shadow_opacity=0.5, cam=c8, cast=[],
           props=[dict(kind='box', name='pel_tongkat', size=[0.035, 0.035, 1.35], color='#C9A26A', loc=[-3.15, -23.9, 8.55], rot=[0, 28, 0]),
                  dict(kind='box', name='pel_kepala', size=[0.34, 0.12, 0.14], color='#D9D6CC', loc=[-3.46, -23.9, 7.97], rot=[0, 28, 0])]),
      'OP008', '00:27–00:30', 'Pel Oliver naik di luar jangkauan. Dekat ke layar utang. Potong pada reaksinya, lalu hitam.',
      'NARRATOR: …he became the most powerful man alive.', 'layar utang = mock UI (dibuat di G08)')
(SB / 'panels.json').write_text(json.dumps(PANELS, indent=1, ensure_ascii=False), encoding='utf-8')
print(len(PANELS), 'panel')
