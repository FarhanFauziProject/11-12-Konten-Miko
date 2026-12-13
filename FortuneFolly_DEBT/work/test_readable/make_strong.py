"""TES KETERBACAAN: klip 'kaget_kuat' = freeze_hands G04 dengan pose kaget diperkuat (gambar 8-20).
Klip G04 tidak diubah; hasil di clips/. python make_strong.py"""
import json, ast
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent / 'g04' / 'clips'
src = (G / 'freeze_hands.py').read_text(encoding='utf-8')
ns = {}
exec(src, ns)
c = ns['CLIP']
c['name'] = 'kaget_kuat'
k = c['key']
for d in range(8, 21):
    w = 1.0 if 9 <= d <= 18 else 0.6
    k['torso'][d] = k['torso'][d] * (1 + 1.6 * w)          # 5 -> 13 derajat condong ke belakang
    k['head'][d] = k['head'][d] * (1 + 0.8 * w)            # 12 -> 22
    for X in 'LR':
        k[f'arm_{X}_up'][d] += 55 * w                      # lengan terangkat ke depan-atas (kaget)
        k[f'arm_{X}_fore'][d] += 30 * w                     # siku menekuk, telapak terbuka
        k[f'arm_{X}_hand'][d] += 25 * w
    hx, hz = c['hip'][d]
    c['hip'][d] = [hx - 0.02 * w, hz - 0.05 * w]            # lutut menekuk: kaget "terlonjak turun"
txt = "# TES KETERBACAAN — kaget_kuat (dibuat make_strong.py dari g04/clips/freeze_hands.py)\nCLIP = " + json.dumps(c) + "\n"
txt = txt.replace('true', 'True').replace('false', 'False')
(HERE / 'clips' / 'kaget_kuat.py').write_text(txt, encoding='utf-8', newline='\n')
meta = json.load(open(G / 'freeze_hands.json', encoding='utf-8'))
meta.update(name='kaget_kuat', key=c['key'], hip=c['hip'])
(HERE / 'clips' / 'kaget_kuat.json').write_text(json.dumps(meta, indent=1), encoding='utf-8', newline='\n')
print('OK')
