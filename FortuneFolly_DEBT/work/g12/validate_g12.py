"""Validator G12 (look & setelan render final, lingkup opening). python work/g12/validate_g12.py"""
import hashlib, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
OK, FAIL, NOTE = [], [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07'):
    bad = [p for p, h in ap[g]['files'].items() if (KIT / p).exists() and sha(KIT / p) != h]
    check(not bad, f'{g}: file yang ada tetap seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))
for p in ('config/render_profiles.json', 'tools/render_in_blender.py', 'tools/common.py', 'tools/render_queue.py'):
    check(ap['G07']['files'].get(p) == sha(KIT / p), f'{p} sama dengan versi yang disetujui di G07 (tidak diubah untuk G12)')
prof = json.load(open(KIT / 'config' / 'render_profiles.json'))['final']
check(prof == dict(engine='EEVEE', width=1920, height=1080, fps=24, samples=64, shadow_pool_size='2048'), f'profil final: {prof}')
src = (HERE / 'render_frames.py').read_text(encoding='utf-8')
check(all(k in src for k in ("taa_render_samples = prof['samples']", "shadow_pool_size = prof['shadow_pool_size']", "prof['height'], 100", "render.fps = prof['fps']")),
      'render_frames.py menerapkan setelan yang sama dengan tools/render_in_blender.py (sampel, pool, resolusi 100%, fps)')
jobs = json.load(open(KIT / 'config' / 'opening_jobs_v002.json'))
check(len(jobs['jobs']) == 8 and all('/v002/' in j['blend'] and j['output'].endswith('/v002') for j in jobs['jobs']) and not jobs['diagnostic'],
      'config/opening_jobs_v002.json: 8 job ke file shot v002, keluaran renders/<OP>/v002, bukan diagnostik')
res = json.load(open(HERE / 'bench' / 'results.json'))['final']
SL = json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
check(set(res) == {s['id'] for s in SL}, 'benchmark final mencakup 8 shot')
check(all(v['shadow_buffer_full'] == 0 and v['errors'] == 0 for v in res.values()), 'tidak ada "Shadow buffer full" dan tidak ada error di 8 shot pada pool 2048')
from PIL import Image  # noqa: E402
fr = sorted((HERE / 'bench' / 'final').glob('OP*/f*.png'))
if not fr:
    NOTE.append('bench'); print('CATATAN frame benchmark tidak ada di clone ini (lokal)')
else:
    check(len(fr) == 24 and all(Image.open(p).size == (1920, 1080) for p in fr), f'{len(fr)} frame benchmark 1920x1080')
est = sum(s['frames'] * res[s['id']]['warm_avg_s'] for s in SL) / 2 / 3600
check(est < 8, f'perkiraan render 720 frame final di laptop: {est:.1f} jam (2 paralel), tidak perlu vast.ai untuk opening')
print(f'\nG12 validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
