"""G8 visual QA report: merges the per-frame camera/body QA with checks on the rendered frames.

Usage: python3 tools/g8_report.py <frames_dir> <qa.json> <capqa.json> <out.json> [--web web] [--fps 30] [--motion qa_motion.txt]

Adds, from the rendered frames:
  lighting_discontinuity: mean-luma or colour jump > 9/255 between consecutive frames that is not on a cut, a whip or a shot's own light change
  flicker:                one-frame pops (frame differs from both neighbours while the neighbours match)
and, from the QA json:
  empty_composition:      runs of frames with no readable face outside macro/wide inserts (longest run must stay <= 0.7 s)
Every issue is classed 'held' (inside a composition's hold) or 'transition' (first 13 frames of a move or a whip window).
"""
import json, sys, subprocess, os
import numpy as np
from PIL import Image

a = sys.argv[1:]
fdir, qa_path, cap_path, out_path = a[:4]
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
FPS = float(opt('--fps', 30)); web = opt('--web', 'web')

story = json.loads(subprocess.check_output(['node', '-e', f"""
import('{os.path.abspath(web)}/story.js').then(S=>{{
  console.log(JSON.stringify({{whips:S.WHIPS, comps:S.COMPS.map(c=>({{f:c.f,macro:!!c.macro,wide:!!c.wide}})), shots:S.SHOTS.map(s=>({{id:s.id,a:s.a,b:s.b,light:s.light}}))}}));
}})"""]).decode())
qa = json.load(open(qa_path)); frames = qa if isinstance(qa, list) else qa.get('frames', qa)
N = len(frames)
comp_starts = [c['f'] for c in story['comps']]
whips = set(story['whips'])
shot_light_change = {s['a'] for i, s in enumerate(story['shots']) if i and story['shots'][i - 1]['light'] != s['light']}
def phase(f):
    c = max(x for x in comp_starts if x <= f)
    if any(-4 <= f - w < 9 for w in whips): return 'transition'
    return 'transition' if f - c < 13 and c != 0 else 'held'

# ---- rendered-frame checks
def img(f): return np.asarray(Image.open(f'{fdir}/f{f:04d}.jpg').convert('RGB').resize((54, 96)), np.float32)
lum, col = [], []
light_issues, flicker = [], []
for f in range(N):
    x = img(f); m = x.mean(axis=(0, 1)); lum.append(float(m.mean())); col.append(m.tolist())
for f in range(1, N):
    dl = abs(lum[f] - lum[f - 1]); dc = max(abs(col[f][k] - col[f - 1][k]) for k in range(3))
    near_cut = any(abs(f - c) <= 1 for c in comp_starts if c not in whips and c in shot_light_change) or any(-5 <= f - w < 10 for w in whips)
    if (dl > 9 or dc > 12) and not near_cut and f not in shot_light_change:
        light_issues.append({'f': f, 'dluma': round(dl, 1), 'dcolour': round(dc, 1), 'phase': phase(f)})
prevI, curI = img(0), img(1)
for f in range(1, N - 1):
    nx = img(f + 1)
    p, q, r = np.abs(curI - prevI).mean(), np.abs(curI - nx).mean(), np.abs(prevI - nx).mean()
    if min(p, q) > 12 and r < 0.5 * min(p, q): flicker.append({'f': f, 'phase': phase(f)})
    prevI, curI = curI, nx

# ---- empty compositions (no readable face outside inserts)
cflag = {c['f']: c for c in story['comps']}
empty_runs, run = [], None
for x in frames:
    c = cflag[x['comp']]; insert = c['macro'] or c['wide']
    readable = any(q['vis'] > 0.5 and q['size'] > 0.012 for q in x['faces'])
    if not readable and not insert:
        run = run or [x['f'], x['f']]; run[1] = x['f']
    elif run: empty_runs.append(run); run = None
if run: empty_runs.append(run)
empty = [{'f0': r[0], 'f1': r[1], 'seconds': round((r[1] - r[0] + 1) / FPS, 2)} for r in empty_runs]

# ---- merge
issues = []
for x in frames:
    for i in x['issues']: issues.append({'f': x['f'], 'shot': x['shot'], 'comp': x['comp'], 'phase': phase(x['f']), **i})
for i in light_issues: issues.append({**i, 'type': 'lighting_discontinuity'})
for i in flicker: issues.append({**i, 'type': 'flicker'})
for e in empty:
    if e['seconds'] > 0.7: issues.append({'f': e['f0'], 'type': 'empty_composition', 'detail': e['seconds'], 'phase': phase(e['f0'])})
cap = json.load(open(cap_path))
for e in cap['events']:
    if e['overlap_frames']: issues.append({'f': e['f0'], 'type': 'caption_face_overlap', 'detail': e['text'], 'phase': phase(e['f0'])})
by = {}
for i in issues: by.setdefault(i['type'], {'held': 0, 'transition': 0}); by[i['type']][i['phase']] += 1
held = [i for i in issues if i['phase'] == 'held']
report = {
  'frames': N, 'issue_frames_total': len({i['f'] for i in issues}), 'issue_frames_held': len({i['f'] for i in held}),
  'by_type': by, 'empty_longest_s': max([e['seconds'] for e in empty], default=0),
  'caption': cap['summary'], 'motion_qa': open(opt('--motion')).read() if opt('--motion') and os.path.exists(opt('--motion')) else None,
  'issues': issues,
  'per_frame': [{'f': x['f'], 'shot': x['shot'], 'comp': x['comp'], 'phase': phase(x['f']), 'principals': x.get('principals'),
                 'faces': x['faces'], 'cam': x['cam'], 'luma': round(lum[x['f']], 1), 'issues': [i['type'] for i in x['issues']]} for x in frames],
}
json.dump(report, open(out_path, 'w'), indent=0)
print(json.dumps({k: report[k] for k in ['frames', 'issue_frames_total', 'issue_frames_held', 'by_type', 'empty_longest_s']}, indent=1))
