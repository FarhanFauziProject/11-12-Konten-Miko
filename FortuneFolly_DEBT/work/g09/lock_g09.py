"""G09 (lingkup opening 30 dtk): kunci potongan & timing S01 dari G08.
Keluaran: g09/EDIT_LOCK_S01.json (shot in/out global, timecode, VO/dialog, titik sinkron, cue SFX),
g09/EDIT_LOCK_S01.edl (CMX3600), g09/S01_EN.srt, g09/preview/G09_lock_S01.mp4 (G08 + timecode & teks VO terbakar)."""
import hashlib, json, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
FPS = 24
SL = json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
EV = next(s for s in json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['scenes'] if s['id'] == 'S01')['events']
SRC = KIT / 'work' / 'g08' / 'preview' / 'G08_opening_S01.mp4'
CUES = json.load(open(KIT / 'work' / 'g08' / 'audio' / 'cues.json', encoding='utf-8'))
# titik sinkron (frame lokal) yang dipakai G08: [shot, frame, apa, aturan terhadap naskah]
SYNC = [['OP001', 60, 'kereta berhenti (victoria_brace gambar 30)', 'di dalam VO OP001'],
        ['OP002', 20, 'gelang berbunyi + mock UI biaya muncul', 'sama dengan awal VO OP002'],
        ['OP002', 36, 'senyum Victoria runtuh', 'sesudah awal VO OP002'],
        ['OP004', 32, 'Oliver meraih pel', '—'],
        ['OP005', 56, 'Oliver mulai melangkah ke samping', 'sesudah dialog "Could you move?" selesai'],
        ['OP005', 44, 'senyum tertahan Oliver', 'selama dialog (bereaksi pada kalimat)'],
        ['OP007', 45, 'antre1 bereaksi', 'berurutan'], ['OP007', 55, 'antre2 bereaksi', 'berurutan'],
        ['OP007', 46, 'Oliver ketakutan', '—'],
        ['OP008', 16, 'saldo mock UI muncul', 'sesudah awal VO OP008'],
        ['OP008', 67, 'potong hitam', 'tidak sebelum VO OP008 selesai']]


def tc(f0):  # frame global 0-based -> HH:MM:SS:FF
    s, ff = divmod(f0, FPS); m, s = divmod(s, 60); h, m = divmod(m, 60)
    return f'{h:02d}:{m:02d}:{s:02d}:{ff:02d}'


def main():
    shots, g = [], 0
    for s in SL:
        ev = [e for e in EV if e.get('shot') == s['id']]
        main_ev = next(e for e in ev if e['kind'] in ('action', 'insert'))
        lines = [dict(kind=e['kind'], speaker=e.get('speaker'), line=e['line'], local_in=e['frame_start'] - g, local_out=e['frame_end'] - g,
                      global_in=e['frame_start'], global_out=e['frame_end']) for e in ev if e['kind'] in ('vo', 'dialogue')]
        shots.append(dict(id=s['id'], frames=s['frames'], global_in=g + 1, global_out=g + s['frames'], tc_in=tc(g), tc_out=tc(g + s['frames']),
                          script_in=main_ev['frame_start'], script_out=main_ev['frame_end'], lines=lines,
                          sync=[dict(frame=f, what=w, rule=r) for o, f, w, r in SYNC if o == s['id']],
                          source_blend=f'blender/shots/v002/{s["id"]}.blend'))
        g += s['frames']
    lock = dict(scene='S01', fps=FPS, frames=g, duration_s=g / FPS, source_mp4='work/g08/preview/G08_opening_S01.mp4',
                source_mp4_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(), shots=shots, sfx_cues=CUES['cues'],
                note='Kunci potongan opening (lingkup 30 dtk). Mengubah durasi shot sesudah kunci = buka ulang G09.')
    (HERE / 'EDIT_LOCK_S01.json').write_text(json.dumps(lock, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    edl = ['TITLE: FORTUNEFOLLY_DEBT_S01_OPENING_LOCK', 'FCM: NON-DROP FRAME', '']
    for i, s in enumerate(shots, 1):
        a, b = s['global_in'] - 1, s['global_out']
        edl += [f'{i:03d}  {s["id"]:<8} V     C        00:00:00:00 {tc(s["frames"])} {tc(a)} {tc(b)}', f'* FROM CLIP NAME: {s["id"]}.blend', '']
    (HERE / 'EDIT_LOCK_S01.edl').write_text('\n'.join(edl), encoding='utf-8', newline='\n')
    srt, n = [], 0
    st = lambda f: f'{f // (FPS * 3600):02d}:{f // (FPS * 60) % 60:02d}:{f // FPS % 60:02d},{int(f % FPS * 1000 / FPS):03d}'
    for s in shots:
        for L in s['lines']:
            n += 1; srt += [str(n), f'{st(L["global_in"] - 1)} --> {st(L["global_out"])}', L['line'], '']
    (HERE / 'S01_EN.srt').write_text('\n'.join(srt), encoding='utf-8', newline='\n')
    vf = ("subtitles=S01_EN.srt:force_style='FontName=Arial,FontSize=20,Outline=2,MarginV=24,Alignment=6',"
          "drawtext=fontfile='C\\:/Windows/Fonts/consola.ttf':text='G09 KUNCI  %{eif\\:n+1\\:d}/720  TC %{pts\\:hms}':x=w-tw-12:y=h-th-10:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6")
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(SRC), '-vf', vf, '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', 'preview/G09_lock_S01.mp4'], cwd=HERE, capture_output=True, text=True)
    print(r.stderr[-800:] or 'MP4 OK')
    print(f'LOCK {len(shots)} shot, {g} frame, {n} baris VO/dialog')


main()
