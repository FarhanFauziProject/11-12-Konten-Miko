"""G05b: tulis JSON shot (posisi tokoh, kamera di depan tokoh pada arah heading, bayangan) untuk place_cast.py.
python work/g05b/make_shots.py  -> work/g05b/<SHOT>.json"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
SRC = (HERE / 'src').as_posix()
BLEND = (HERE / 'blend').as_posix()
VIADUK = dict(scene='G05_viaduk', level=[{'name': 'kereta_01', 'front_y': 107.0, 'floor_z': 19.25, 'x': 0.0}],
              render_method={'aiStandardSurface3SG': 'DITHERED'}, shadow_dir=[0.12, -0.93, -0.35], shadow_opacity=0.55)
LOBI = dict(scene='G05_lobby', shadow_dir=[-0.299, -1.296, -1.0], shadow_opacity=0.5)


def shot(key, base, who, clip, pos, heading, dist, cam_h, lens, frames, note, fstop=2.8, pitch=-2):
    f = (math.cos(math.radians(heading)), math.sin(math.radians(heading)))
    yaw = heading - 90                       # kartu GP menghadap kamera (normal kartu = -arah kamera)
    d = dict(base, clip_blend=f'{SRC}/{clip}.blend', name=who, clip=clip.split('_', 1)[1], pos=pos, yaw_deg=yaw,
             cam=dict(name=f'cam_{key}', pos=[round(pos[0] - dist * f[0], 3), round(pos[1] - dist * f[1], 3), cam_h],
                      yaw_deg=yaw, pitch_deg=pitch, lens=lens, fstop=fstop),
             frames=frames, out=f'{BLEND}/G05b_{key}_{who}_v001.blend', note=note)
    (HERE / f'{key}_{who}.json').write_text(json.dumps(d, indent=1), encoding='utf-8')


shot('OP002', VIADUK, 'victoria', 'victoria_public_wave', [3.0, 104.0, 19.0], 215, 5.2, 20.25, 30, [25, 96],
     'OP002 "her smile falters": setelah menghentikan kereta, melambai ke publik, gelang berbunyi')
shot('S09a', VIADUK, 'nell', 'nell_shout', [3.0, 97.0, 19.0], 215, 5.0, 20.2, 30, [1, 96],
     'S09 371.5 NELL: "Power\'s cut. Brakes are on reserve!" di jalur pejalan samping kereta mogok')
shot('S09b', VIADUK, 'june', 'june_count', [3.2, 88.0, 19.0], 215, 4.6, 20.0, 30, [1, 112],
     'S09 380-396 June menghitung penumpang dengan clicker: "Forty-three. That\'s everyone."')
shot('S08x', LOBI, 'ledger', 'ledger_cuff', [0.5, -22.0, 6.0], 103.75, 4.6, 7.2, 35, [1, 96],
     'SEMENTARA: S08 "Ledger straightens his cuff" seharusnya di kantor eksekutif (belum dibangun); diuji di lobi', fstop=2.0)
print('ok')
