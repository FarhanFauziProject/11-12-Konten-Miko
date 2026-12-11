"""Face- and action-aware caption placement (G8 PASS 5, G9 Action Readability Gate).

Usage: python3 tools/caption_safe.py captions.ass qa.json out.ass report.json [--fps 30] [--words work/words.json] [--audio Raw/mix.wav]

qa.json is the per-frame output of tools/qa_frames.mjs (faces in NDC: x, y, rx, ry; y up).
Every caption event is tested against every face of every frame it is on screen. It keeps the
house position (y=1250) when that is clear, otherwise takes the first clear candidate row, and
prefers the previous word's row so captions do not jump around. The report lists, per event,
the chosen row and the remaining caption-face overlap frames (must be 0), the caption overlap with
story-critical objects (the comp's `need` props, from qa.json `props`; must be 0 unless the object
fills most of the frame, as in a macro), and checks caption
timing against the word timings and the audio length.
"""
import json, re, sys, subprocess

a = sys.argv[1:]
src, qa_path, dst, rep_path = a[:4]
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
FPS = float(opt('--fps', 30))
W, H, SIZE, OUTL = 1080, 1920, 104, 9
ROWS = [1250, 1500, 1680, 1380, 1040, 1800, 820, 620, 420]   # house row first
MARGIN = 18

qa = json.load(open(qa_path))
frames = qa if isinstance(qa, list) else qa.get('frames', qa)
faces = {x['f']: x['faces'] for x in frames}
props = {x['f']: [p for p in (x.get('props') or []) if p.get('need') is not None and p.get('box')] for x in frames}

def prop_boxes(f):
    out = []
    for p in props.get(f, []):
        x0, y0, x1, y1 = p['box']
        X0, X1 = max(0, (x0 + 1) / 2 * W), min(W, (x1 + 1) / 2 * W)
        Y0, Y1 = max(0, (1 - y1) / 2 * H), min(H, (1 - y0) / 2 * H)
        if X1 <= X0 or Y1 <= Y0: continue
        if (X1 - X0) * (Y1 - Y0) > 0.6 * W * H: continue   # a frame-filling macro object cannot be dodged; its action is the whole frame
        out.append(('prop:' + p['name'], X0, Y0, X1, Y1))
    return out

def face_boxes(f):
    out = []
    for q in faces.get(f, []):
        if q.get('vis', 1) <= 0.05: continue
        cx, cy = (q['x'] + 1) / 2 * W, (1 - q['y']) / 2 * H
        rx, ry = q['rx'] * W / 2, q['ry'] * H / 2
        out.append((q['id'], cx - rx, cy - ry, cx + rx, cy + ry))
    return out

def cap_box(text, y):
    w = 0.55 * SIZE * len(text) + 2 * OUTL
    h = SIZE * 0.62 + 2 * OUTL   # cap-height of Lilita One + outline
    return (W / 2 - w / 2, y - h / 2, W / 2 + w / 2, y + h / 2)

def hits(text, y, f0, f1):
    bx = cap_box(text, y); n = 0; who = set()
    for f in range(f0, f1):
        hit = False
        for (i, x0, y0, x1, y1) in face_boxes(f) + prop_boxes(f):
            if x0 < bx[2] + MARGIN and x1 > bx[0] - MARGIN and y0 < bx[3] + MARGIN and y1 > bx[1] - MARGIN: hit = True; who.add(i)
        n += hit
    return n, sorted(who)

t2s = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x))(*s.split(':'))
lines = open(src, encoding='utf-8').read().split('\n')
ev_re = re.compile(r'^Dialogue: (\d+),([^,]+),([^,]+),(.*?)\\pos\((\d+),(\d+)\)(.*)\}(.*)$')
report, out, prev_y, total_hit = [], [], 1250, 0
for ln in lines:
    m = ev_re.match(ln)
    if not m: out.append(ln); continue
    layer, s, e, pre, px, py, post, text = m.groups()
    ts, te = t2s(s), t2s(e)
    f0, f1 = int(round(ts * FPS)), max(int(round(ts * FPS)) + 1, int(round(te * FPS)))
    order = [prev_y] + [r for r in ROWS if r != prev_y] if hits(text, prev_y, f0, f1)[0] == 0 else ROWS
    best = None
    for r in [1250] + [x for x in order if x != 1250]:
        n, who = hits(text, r, f0, f1)
        if best is None or n < best[1]: best = (r, n, who)
        if n == 0: break
    y, n, who = best
    total_hit += n; prev_y = y
    report.append({'t0': round(ts, 2), 't1': round(te, 2), 'f0': f0, 'f1': f1, 'text': text, 'y': y, 'moved': y != 1250, 'overlap_frames': n, 'faces': who})
    out.append(f'Dialogue: {layer},{s},{e},{pre}\\pos({px},{y}){post}}}{text}')
open(dst, 'w', encoding='utf-8').write('\n'.join(out))

# timing checks
timing = {}
if opt('--words'):
    import difflib
    words = json.load(open(opt('--words')))
    norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
    A, B = [norm(r['text']) for r in report], [norm(w['w']) for w in words]
    pairs = []
    for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        pairs += [(report[blk.a + k], words[blk.b + k]) for k in range(blk.size)]
    lag = [round(ev['t0'] - w['s'], 3) for ev, w in pairs]
    timing.update({'events': len(report), 'words': len(words), 'matched': len(pairs),
                   'max_onset_offset_s': max(abs(x) for x in lag) if lag else None,
                   'clipped_words': [ev['text'] for ev, w in pairs if ev['t1'] < w['e'] - 0.02]})
if opt('--audio'):
    try:
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', opt('--audio')]).decode().strip())
        timing['audio_s'] = round(d, 2); timing['last_caption_end_s'] = report[-1]['t1'] if report else None
        timing['captions_inside_audio'] = bool(report) and report[-1]['t1'] <= d + 0.05
    except Exception as ex: timing['audio_error'] = str(ex)
prop_hit = sum(1 for r in report for w in r['faces'] if w.startswith('prop:'))
summary = {'events': len(report), 'moved': sum(r['moved'] for r in report), 'caption_face_overlap_frames': total_hit, 'events_touching_action_objects': prop_hit, 'timing': timing}
json.dump({'summary': summary, 'events': report}, open(rep_path, 'w'), indent=1)
print(json.dumps(summary))
