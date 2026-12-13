"""Validator G09 (kunci potongan opening). python work/g09/validate_g09.py"""
import hashlib, json, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
OK, FAIL = [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07'):
    bad = [p for p, h in ap[g]['files'].items() if (KIT / p).exists() and sha(KIT / p) != h]
    check(not bad, f'{g}: file yang ada tetap seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))
L = json.load(open(HERE / 'EDIT_LOCK_S01.json', encoding='utf-8'))
before = {p: (HERE / p).read_bytes() for p in ('EDIT_LOCK_S01.json', 'EDIT_LOCK_S01.edl', 'S01_EN.srt')}
r = subprocess.run([sys.executable, str(HERE / 'lock_g09.py')], capture_output=True, text=True, cwd=HERE)
check(r.returncode == 0 and all((HERE / p).read_bytes() == b for p, b in before.items()), 'lock_g09.py deterministik (JSON, EDL, SRT identik saat dibuat ulang)')
check(L['frames'] == 720 and L['fps'] == 24 and L['duration_s'] == 30, 'kunci: 720 frame @24 fps = 30 dtk')
g = 1
for s in L['shots']:
    check(s['global_in'] == g == s['script_in'] and s['global_out'] == s['script_out'], f'{s["id"]}: in/out {s["global_in"]}-{s["global_out"]} sama dengan naskah bertimer, tanpa celah')
    for ln in s['lines']:
        check(1 <= ln['local_in'] and ln['local_out'] <= s['frames'], f'{s["id"]}: "{ln["line"][:40]}" muat di dalam shot ({ln["local_in"]}-{ln["local_out"]})')
    vo = [ln for ln in s['lines'] if ln['kind'] == 'vo']
    for sp in s['sync']:
        rule, f = sp['rule'], sp['frame']
        ok = True
        if rule.startswith('sama dengan awal VO'): ok = f == vo[0]['local_in']
        elif rule.startswith('sesudah awal VO'): ok = f >= vo[0]['local_in']
        elif rule.startswith('di dalam VO'): ok = vo[0]['local_in'] <= f <= vo[0]['local_out']
        elif rule.startswith('sesudah dialog'): ok = f > max(x['local_out'] for x in s['lines'] if x['kind'] == 'dialogue')
        elif rule.startswith('tidak sebelum VO'): ok = f >= vo[-1]['local_out']
        check(ok, f'{s["id"]} f{f}: {sp["what"]} ({rule})')
    g = s['global_out'] + 1
src = KIT / L['source_mp4']
check(src.exists() and sha(src) == L['source_mp4_sha256'], 'sumber kunci = MP4 G08 yang sama (hash cocok)')
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,nb_read_frames', '-of', 'json',
                               str(HERE / 'preview' / 'G09_lock_S01.mp4')], capture_output=True, text=True).stdout)
v = [x for x in j['streams'] if x['codec_type'] == 'video']
check(v and int(v[0]['nb_read_frames']) == 720 and any(x['codec_type'] == 'audio' for x in j['streams']), 'MP4 kunci: 720 frame + audio')
print(f'\nG09 validator: {len(OK)} PASS, {len(FAIL)} FAIL')
sys.exit(1 if FAIL else 0)
