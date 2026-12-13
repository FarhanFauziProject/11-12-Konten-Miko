"""Validator G13 (judul & thumbnail). python work/g13/validate_g13.py"""
import hashlib, json, subprocess, sys
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]; P = HERE / 'preview'
OK, FAIL = [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07'):
    bad = [p for p, h in ap[g]['files'].items() if (KIT / p).exists() and sha(KIT / p) != h]
    check(not bad, f'{g}: file yang ada tetap seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))
title = json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['title']
src = (HERE / 'title_g13.py').read_text(encoding='utf-8')
check('DEBT' in title and 'Trillion-Dollar Janitor' in title and "'THE TRILLION-DOLLAR JANITOR'" in src, f'teks judul sesuai naskah: {title}')
check(Image.open(P / 'G13_title_card.png').size == (1920, 1080), 'kartu judul 1920x1080')
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames,r_frame_rate', '-of', 'json',
                               str(P / 'G13_title_card.mp4')], capture_output=True, text=True).stdout)['streams'][0]
check(j['nb_read_frames'] == '72' and j['r_frame_rate'] == '24/1', 'kartu judul animasi 72 frame = 3 dtk @24 fps (fade in/out)')
for n in ('A', 'B'):
    p = P / f'G13_thumbnail_{n}.png'
    check(Image.open(p).size == (1280, 720) and p.stat().st_size < 2 * 1024 * 1024, f'thumbnail {n}: 1280x720, {p.stat().st_size // 1024} KB (< 2 MB, batas YouTube)')
check(Image.open(P / 'G13_thumb_kecil.png').size == (660, 190), 'uji ukuran kecil (320x180) tersedia')
check("W / 'g14' / 'frames'" in src and "'final'" in src, 'gambar thumbnail diambil dari render 1080p (kandidat G14 / benchmark G12), bukan dari preview 50%')
print(f'\nG13 validator: {len(OK)} PASS, {len(FAIL)} FAIL')
sys.exit(1 if FAIL else 0)
