"""G08: klip polesan opening (data literal untuk engine L03; helper make_clips_cast.py hanya dibaca).
  oliver_step_aside : OP005 — badan atas = pose akhir pickup_mop (memegang pel), dua langkah ke kanan kamera.
                      Akar Oliver digeser di file shot (STEP_D meter, f56->f74, smoothstep); kaki di klip mengimbangi
                      geseran itu sehingga telapak yang menapak diam di lantai.
  extra_react       : OP007 — figuran tersentak, condong ke belakang, mendongak ke benda melayang.
python clips_g08.py -> clips/<nama>.py + .json"""
import json, math, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = HERE.parent
os.environ['G04B_CLIPS_OUT'] = str(HERE / 'clips')
sys.path[:0] = [str(W / 'g04b'), str(W / 'g04')]
import make_clips_cast as mc  # noqa: E402
import fk  # noqa: E402

OUT = HERE / 'clips'; OUT.mkdir(exist_ok=True)
RIGS = {'oliver': W / 'g04' / 'out' / 'oliver_rig_40.json', 'antre1': W / 'g06' / 'out' / 'antre1_rig_40.json'}
CL = {}
STEP_D = 0.32                      # meter, geser akar di file shot
S_ROOT, S = 0.243, 3.6
D = STEP_D / (S_ROOT * S)          # satuan karakter
F_A, F_M, F_B = 56, 65, 74         # frame: mulai, kaki pertama mendarat, selesai


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def disp(f):
    return D * ease((f - F_A) / (F_B - F_A))


def piv(k):
    return {g: tuple(v) for g, v in json.load(open(RIGS[k]))['pivots'].items()}


def add(name, who, N, hip, key, events, note, feet, rig=40):
    clip = dict(name=name, n=N, loop=False, events=events, hip=hip, root=[(0, 0)] * N, feet=feet, key=key)
    CL[name] = (who, clip, note, list(mc.SHORT), rig); mc.SHORT.clear()


def oliver_step_aside():
    P = json.load(open(W / 'g04' / 'clips' / 'pickup_mop.json'))
    N = 48
    key = {g: [v[-1]] * N for g, v in P['key'].items()}          # badan atas: pose akhir pickup (memegang pel)
    hip = []
    feet = {'L': [], 'R': []}
    xR, xL = P['feet']['R'][-1][0], P['feet']['L'][-1][0]        # R di depan arah gerak (+x) -> melangkah dulu
    for d in range(N):
        f = 1 + 2 * d
        tA = (f - F_A) / (F_M - F_A); tB = (f - F_M) / (F_B - F_M)
        wR = xR + D * ease(tA); wL = xL + D * ease(tB)             # posisi telapak di dunia (satuan karakter)
        zR = 0.045 * math.sin(math.pi * tA) if 0 < tA < 1 else 0.0
        zL = 0.045 * math.sin(math.pi * tB) if 0 < tB < 1 else 0.0
        feet['R'].append((wR - disp(f), zR, 0)); feet['L'].append((wL - disp(f), zL, 0))
        bob = -0.04 * math.sin(math.pi * ease((f - F_A) / (F_B - F_A))) if F_A < f < F_B else 0.0
        hip.append((P['hip'][-1][0], P['hip'][-1][1] + bob))
    key['torso'] = [key['torso'][0] + (2.0 * math.sin(math.pi * ease((1 + 2 * d - F_A) / (F_B - F_A))) if F_A < 1 + 2 * d < F_B else 0) for d in range(N)]
    add('oliver_step_aside', 'oliver', N, hip, key, {28: 'step_R', 32: 'land_R', 37: 'land_L'},
        f'OP005 "quietly steps aside": 2 langkah, akar digeser {STEP_D} m f{F_A}-f{F_B} di file shot', feet)


def extra_react():
    N, K = 48, mc.K
    hip = K(N, [(0, (0, -0.01)), (6, (0, -0.01)), (9, (-0.03, -0.02)), (14, (-0.04, -0.015)), (47, (-0.04, -0.015))])
    key = mc.blank(N)
    key['torso'] = K(N, [(0, 0), (6, 0), (9, 6), (14, 4), (47, 4)])             # condong ke belakang
    key['head'] = K(N, [(0, 0), (6, 0), (9, 8), (16, 18), (47, 16)])            # mendongak
    key['arm_L_up'] = K(N, [(0, 0), (6, 0), (10, 28), (18, 22), (47, 20)])      # tangan dekat terangkat setengah
    key['arm_L_fore'] = K(N, [(0, 12), (6, 12), (10, 55), (18, 48), (47, 46)])
    key['arm_R_up'] = K(N, [(0, 0), (6, 0), (11, -12), (47, -10)])
    key['arm_R_fore'] = K(N, [(0, 10), (6, 10), (11, 30), (47, 26)])
    mc.breathe(key, 14, N, 0.8, per=8)
    add('extra_react', 'antre1', N, hip, key, {6: 'notice', 9: 'startle', 16: 'look_up'},
        'OP007 "nearby people react in sequence"', {X: [v] * N for X, v in mc.FEET.items()})


oliver_step_aside(); extra_react()
if __name__ == '__main__':
    for name, (who, clip, note, short, rig) in CL.items():
        txt = f"# G08 {who} — {name}. DIBUAT OTOMATIS oleh clips_g08.py.\n# {note}\nCLIP = {json.dumps(mc.rnd(clip))}\n"
        (OUT / f'{name}.py').write_text(txt.replace('true', 'True').replace('false', 'False'), encoding='utf-8', newline='\n')
        meta = dict(name=name, character=who, n=clip['n'], rig=rig, loop=False, hip=mc.rnd(clip['hip']), root=mc.rnd(clip['root']),
                    feet=mc.rnd(clip['feet']), key=mc.rnd(clip['key']), events=clip['events'], note=note, arm_short=short,
                    stance={'R': list(range(clip['n'])), 'L': list(range(clip['n']))}, repeat=1, root_step=[0, 0], props=[],
                    frame_range=[1, 2 * clip['n']], step_d_m=STEP_D if name == 'oliver_step_aside' else None)
        (OUT / f'{name}.json').write_text(json.dumps(meta, indent=1), encoding='utf-8', newline='\n')
        _, bad = fk.solve_clip(piv(who), clip)
        print(f'{name:18s} n={clip["n"]} kaki tak terjangkau: {bad or "tidak ada"}  lengan: {short or "ok"}')
