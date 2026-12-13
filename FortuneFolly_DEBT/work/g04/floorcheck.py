"""Cek tembus lantai: baris piksel terendah (alpha>40) tiap gambar vs garis lantai z=0. Toleransi = tebal garis luar."""
import sys, json
from PIL import Image
OY = 768 / 2 + (4.05 - 0.55) * 768 / 11.52
TOL = 4.0
def check(fdir, name, n):
    out = []
    for d in range(n):
        a = Image.open(f'{fdir}/{name}_{d:02d}.png').getchannel('A').point(lambda v: 255 if v > 40 else 0)
        out.append(round(a.getbbox()[3] - OY, 1))
    return out
if __name__ == '__main__':
    name = sys.argv[1]; n = json.load(open(f'clips/{name}.json'))['n']
    r = check(f'out/frames/{name}', name, n)
    print(name, 'maks px di bawah lantai:', max(r), 'gagal:', [i for i, v in enumerate(r) if v > TOL])
