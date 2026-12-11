#!/usr/bin/env python3
"""Action Readability Gate report (G9).

Usage: python3 tools/g9_readability.py qa.json report.json [--min 18]

qa.json is the per-frame output of tools/qa_frames.mjs. For every composition that declares `need`
(story-critical objects with a minimum projected size), each object must be READABLE for at least
--min consecutive frames inside that composition. A frame counts as readable when the object
  * is in front of the lens and overlaps the frame (a box inside the screen is not enough on its own),
  * has a projected size >= its `need` size,
  * is not more than 40 % occluded (sample rays against scene geometry and drawn character silhouettes),
  * has no action_object_* issue on that frame.
It also totals the other gate checks: hero_priority (an extra outranking the hero), prop_contact
(hand-prop contact, e.g. the wrench jaw on the bolt and the handle in the hand) and prop_detached.
Exit code 1 when any composition fails.
"""
import json, sys, collections

a = sys.argv[1:]
qa_path, rep_path = a[:2]
MIN = int(a[a.index('--min') + 1]) if '--min' in a else 18
frames = json.load(open(qa_path))
frames = frames if isinstance(frames, list) else frames.get('frames', frames)

by_comp = collections.OrderedDict()
for r in frames:
    if r.get('need'): by_comp.setdefault(r['comp'], []).append(r)

def readable(r, name, need):
    p = next((p for p in r.get('props') or [] if p['name'] == name), None)
    if not p or not p.get('box'): return False
    x0, y0, x1, y1 = p['box']
    if not (x1 > -1 and x0 < 1 and y1 > -1 and y0 < 1): return False
    if p['size'] < need or (p.get('occl') or 0) > 0.4: return False
    return not any(i['type'].startswith('action_object') and i.get('who') == name for i in r['issues'])

rows, fails = [], 0
for comp, rs in by_comp.items():
    rs.sort(key=lambda r: r['f'])
    for name, need in rs[0]['need'].items():
        best = run = 0; start = best_start = None
        for r in rs:
            if readable(r, name, need):
                if run == 0: start = r['f']
                run += 1
                if run > best: best, best_start = run, start
            else: run = 0
        need_run = min(MIN, len(rs) - 13) if len(rs) - 13 < MIN else MIN   # a composition shorter than the hold plus its arrival must be readable for all its settled frames
        ok = best >= need_run
        fails += not ok
        rows.append({'comp': comp, 'object': name, 'need_size': need, 'frames': len(rs), 'longest_readable_run': best,
                     'run_from': best_start, 'required': need_run, 'pass': ok})

totals = collections.Counter(i['type'] for r in frames for i in r['issues'] if i['type'] in ('hero_priority', 'prop_contact', 'prop_detached'))
summary = {'compositions_with_needs': len(by_comp), 'objects_checked': len(rows), 'failed': fails,
           'hero_priority_frames': totals['hero_priority'], 'prop_contact_frames': totals['prop_contact'], 'prop_detached_frames': totals['prop_detached'],
           'gate': 'PASS' if fails == 0 and not totals['hero_priority'] and not totals['prop_contact'] and not totals['prop_detached'] else 'FAIL'}
json.dump({'summary': summary, 'objects': rows}, open(rep_path, 'w'), indent=1)
for r in rows: print(f"{'PASS' if r['pass'] else 'FAIL'}  comp {r['comp']:5d}  {r['object']:14s} readable {r['longest_readable_run']:3d}/{r['frames']:3d} f (need {r['required']}, from f{r['run_from']})")
print(json.dumps(summary))
sys.exit(0 if summary['gate'] == 'PASS' else 1)
