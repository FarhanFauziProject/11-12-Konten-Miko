# Driver: runs each benchmark case in background Blender, polls nvidia-smi for VRAM,
# writes results.json. Diagnostic only.
import json, re, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # repo root
cfg = json.loads((HERE.parents[1] / 'config/local.json').read_text(encoding='utf-8'))
BLENDER = cfg['blender_executable']
ENGINE_BLEND = ROOT / 'L03_motion/frames/punch/punch.blend'
DASH_BLEND = ROOT / 'L03_motion/frames/dash/dash.blend'

CASES = [
    # (id, blend or None, scene, profile, frames)
    ('gp_closeup_eevee540', ENGINE_BLEND, 'gp_closeup', 'eevee540', '1,7,13'),
    ('gp_closeup_eevee1080', ENGINE_BLEND, 'gp_closeup', 'eevee1080', '1,7,13'),
    ('gp_closeup_optix1080', ENGINE_BLEND, 'gp_closeup', 'cycles_optix1080', '1,7,13'),
    ('gp_closeup_cuda1080', ENGINE_BLEND, 'gp_closeup', 'cycles_cuda1080', '1,7,13'),
    ('city_eevee540', None, 'city_stress', 'eevee540', '1,12,24'),
    ('city_eevee1080', None, 'city_stress', 'eevee1080', '1,12,24'),
    ('city_optix1080', None, 'city_stress', 'cycles_optix1080', '1,12,24'),
    ('fx_eevee540', None, 'fx_stress', 'eevee540', '3,12,24'),
    ('fx_eevee1080', None, 'fx_stress', 'eevee1080', '3,12,24'),
    ('fx_optix1080', None, 'fx_stress', 'cycles_optix1080', '3,12,24'),
    ('seq_dash_eevee1080', DASH_BLEND, 'gp_closeup', 'eevee1080', '1-28'),
    ('seq_dash_optix1080', DASH_BLEND, 'gp_closeup', 'cycles_optix1080', '1-28'),
]
only = sys.argv[1:]

def vram():
    r = subprocess.run(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'],
                       capture_output=True, text=True)
    return int(r.stdout.strip().splitlines()[0])

results_path = HERE / 'results.json'
results = json.loads(results_path.read_text()) if results_path.exists() else {}
for cid, blend, scene, profile, frames in CASES:
    if only and cid not in only:
        continue
    out = HERE / 'out' / cid / 'v001'
    cmd = [BLENDER, '-b'] + ([str(blend)] if blend else []) + \
          ['--python-exit-code', '1', '-P', str(HERE / 'bench_scene.py'), '--', scene, profile, str(out), frames]
    base = vram(); peak = [base]; stop = False
    def poll():
        while not stop:
            peak[0] = max(peak[0], vram()); time.sleep(0.5)
    th = threading.Thread(target=poll); th.start()
    t0 = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    wall = time.monotonic() - t0; stop = True; th.join()
    log = p.stdout + p.stderr
    (HERE / 'out' / cid).mkdir(parents=True, exist_ok=True)
    (HERE / 'out' / cid / 'log.txt').write_text(log, encoding='utf-8')
    fr = [(int(a), float(b)) for a, b in re.findall(r'FRAME (\d+) SECONDS ([\d.]+)', log)]
    load = re.search(r'LOAD_SECONDS ([\d.]+)', log)
    gpus = re.search(r'GPU_DEVICES (.*)', log)
    errs = [l for l in log.splitlines() if re.search(r'Error|NO_DEVICE|Traceback|not available', l)][:5]
    res = dict(returncode=p.returncode, wall_s=round(wall, 1), load_s=float(load.group(1)) if load else None,
               frames=fr, mean_s_per_frame=round(sum(b for _, b in fr) / len(fr), 3) if fr else None,
               vram_base_mib=base, vram_peak_mib=peak[0], vram_delta_mib=peak[0] - base,
               gpu_devices=gpus.group(1) if gpus else None, errors=errs)
    results[cid] = res
    results_path.write_text(json.dumps(results, indent=2))
    print(cid, json.dumps({k: res[k] for k in ('returncode', 'mean_s_per_frame', 'load_s', 'vram_delta_mib', 'errors')}), flush=True)
