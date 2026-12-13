"""G06: klip pose/akting pembuka (data literal untuk engine L03 rig_anim.py). Memakai helper make_clips_cast.py (G04b, hanya dibaca).
python clips_g06.py -> clips/<nama>.py + .json"""
import json, math, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ['G04B_CLIPS_OUT'] = str(HERE / 'clips')        # helper G04b menulis ke sini bila dipanggil (tidak dipakai)
sys.path.insert(0, str(HERE.parent / 'g04b')); sys.path.insert(0, str(HERE.parent / 'g04'))
import make_clips_cast as mc  # noqa: E402
import fk  # noqa: E402

RIGS = {'victoria': HERE.parent / 'g04b' / 'out' / 'victoria_rig_40.json'}
for k in ('nasabah', 'antre1'):
    RIGS[k] = HERE / 'out' / f'{k}_rig_40.json'
OUT = HERE / 'clips'
OUT.mkdir(exist_ok=True)
CL = {}


def piv(k):
    return {g: tuple(v) for g, v in json.load(open(RIGS[k]))['pivots'].items()}


def add(name, who, N, hip, key, events, note, feet=None, spring=None):
    clip = dict(name=name, n=N, loop=False, events=events, hip=hip, root=[(0, 0)] * N,
                feet=feet or {X: [v] * N for X, v in mc.FEET.items()}, key=key)
    if spring:
        clip['spring_override'] = spring
    CL[name] = (who, clip, note, list(mc.SHORT)); mc.SHORT.clear()


def victoria_brace():
    """OP001: melayang di depan celah, dua tangan ke depan menahan kereta; tegang & bergetar, lalu kereta berhenti -> lega."""
    N, K = 48, mc.K
    hip = K(N, [(0, (0, -0.02)), (47, (0, -0.02))])
    key = mc.blank(N)
    key['torso'] = K(N, [(0, -6), (20, -10), (30, -12), (36, -4), (47, -2)])
    key['head'] = K(N, [(0, 4), (20, 2), (30, 0), (36, 6), (47, 4)])
    key['arm_L_up'] = K(N, [(0, 84), (30, 88), (36, 70), (47, 64)])   # lengan dekat lurus ke depan
    key['arm_L_fore'] = K(N, [(0, 6), (30, 2), (36, 18), (47, 22)])
    key['arm_L_hand'] = K(N, [(0, 62), (30, 66), (36, 30), (47, 20)])  # telapak menahan
    key['arm_R_up'] = K(N, [(0, 74), (30, 80), (36, 58), (47, 52)])
    key['arm_R_fore'] = K(N, [(0, 10), (30, 6), (36, 22), (47, 26)])
    key['arm_R_hand'] = K(N, [(0, 58), (30, 62), (36, 26), (47, 18)])
    for d in range(4, 32):                                             # tenaga penuh: getar kecil
        n = math.sin(d * 3.1) + 0.5 * math.sin(d * 5.3)
        key['torso'][d] += 0.6 * n; key['arm_L_fore'][d] += 1.2 * n; key['arm_R_fore'][d] -= 1.0 * n
    mc.breathe(key, 36, N, 1.2, per=8)
    feet = {'R': [(0.0, 0.10, -28)] * N, 'L': [(-0.10, 0.22, -40)] * N}  # kaki menggantung (melayang), ujung menunjuk ke bawah
    add('victoria_brace', 'victoria', N, hip, key, {0: 'push', 30: 'train_stops', 36: 'relief'},
        'OP001 "VICTORIA stops a train sliding toward a broken section": melayang, menahan, lega', feet=feet,
        spring={'hair_back': (2.2, 0.30, 1.0, 320, 140, 0.15), 'coat_back': (1.8, 0.50, 0.45, 110, 60, 0.3)})


def nasabah_levitate():
    """OP004: nasabah santai mengangkat koper dengan kekuatan: tangan dekat terbuka ke atas, koper melayang di atasnya."""
    N, K = 48, mc.K
    hip = K(N, [(0, (0, -0.01)), (47, (0, -0.01))])
    key = mc.blank(N)
    key['torso'] = K(N, [(0, 3), (47, 3)])
    key['head'] = K(N, [(0, 0), (8, 10), (40, 10), (47, 8)])          # melirik koper dengan bangga
    key['arm_L_up'] = K(N, [(0, 10), (8, 52), (47, 56)])
    key['arm_L_fore'] = K(N, [(0, 10), (8, 48), (47, 50)])
    key['arm_L_hand'] = K(N, [(0, 0), (8, 40), (47, 44)])              # telapak menghadap atas
    key['arm_R_up'] = K(N, [(0, 0), (47, -4)])
    key['arm_R_fore'] = K(N, [(0, 8), (47, 10)])
    mc.breathe(key, 0, N, 0.6, per=12)
    add('nasabah_levitate', 'nasabah', N, hip, key, {8: 'lift'}, 'OP004 "A customer levitates a briefcase"')


def extra_idle():
    """figuran antre / berdiri: napas + geser berat badan pelan."""
    N, K = 48, mc.K
    hip = [(0.006 * math.sin(2 * math.pi * d / 24), -0.01) for d in range(N)]
    key = mc.blank(N)
    key['torso'] = [0.8 * math.sin(2 * math.pi * (d - 3) / 24) for d in range(N)]
    key['head'] = [1.5 * math.sin(2 * math.pi * (d - 6) / 24) for d in range(N)]
    key['arm_L_fore'] = [12.0] * N; key['arm_R_fore'] = [10.0] * N
    mc.breathe(key, 0, N, 0.5, per=12)
    add('extra_idle', 'antre1', N, hip, key, {}, 'figuran: antre (OP003), berdiri (OP004/OP005)')


victoria_brace(); nasabah_levitate(); extra_idle()
if __name__ == '__main__':
    for name, (who, clip, note, short) in CL.items():
        txt = f"# G06 {who} — {name}. DIBUAT OTOMATIS oleh clips_g06.py.\n# {note}\nCLIP = {json.dumps(mc.rnd(clip))}\n"
        (OUT / f'{name}.py').write_text(txt.replace('true', 'True').replace('false', 'False'), encoding='utf-8', newline='\n')
        meta = dict(name=name, character=who, n=clip['n'], rig=40, loop=False, hip=mc.rnd(clip['hip']), root=mc.rnd(clip['root']),
                    feet=mc.rnd(clip['feet']), key=mc.rnd(clip['key']), events=clip['events'], note=note, arm_short=short,
                    stance={'R': list(range(clip['n'])), 'L': list(range(clip['n']))}, repeat=1, root_step=[0, 0], props=[],
                    frame_range=[1, 2 * clip['n']])
        (OUT / f'{name}.json').write_text(json.dumps(meta, indent=1), encoding='utf-8', newline='\n')
        _, bad = fk.solve_clip(piv(who), clip)
        print(f'{name:18s} n={clip["n"]} kaki tak terjangkau: {bad or "tidak ada"}  lengan: {short or "ok"}')
