#!/usr/bin/env python3
"""Mix for jagger-scratch: compressed voice + real CC0 SFX (BigSoundBank) + per-set ambience beds.
Levels per RULEBOOK C: SFX hits ~12 dB under the voice, beds ~22 dB under, master -14 LUFS / -2 dBTP, end ~0.3 s after the last word.
Usage: python3 mix.py   ->  Raw/mix.wav  (needs Raw/voice_tight.wav and Raw/sfx/*.mp3)
"""
import os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "Raw"); TMP = os.path.join(RAW, "sfx_norm")
F = lambda f: f / 30.0
END = 96.6
# (time s, sound, gain dB relative to a -20 LUFS clip, duration s or None for one-shot, offset s)
BEDS = [  # ambience beds: (start, end, sound, gain)
    (0, F(306), "barroom", -10), (F(306), F(644), "press", -12), (F(644), F(690), "fountain", -10),
    (F(690), F(1965), "barroom", -11), (F(1965), F(2152), "fireplace", -9), (F(1965), F(2152), "grandclock", -14),
    (F(2152), F(2555), "barroom", -11), (F(2555), F(2648), "fountain", -11), (F(2555), F(2648), "birds", -16), (F(2648), END, "office", -13),
    (0, F(201), "wheelspin", -16), (F(690), F(1026), "wheelspin", -18),
]
HITS = [
    (0, "whoosh2", -8), (F(12), "pencil", -10), (F(36), "whoosh8", -9), (F(60), "pencil", -11), (F(74), "whoosh3", -9), (F(107), "chips", -8), (F(140), "chips2", -12),
    (F(150), "coinspin", -9), (F(167), "coins", -9),
    (F(202), "whoosh4", -6), (F(215), "chips2", -8), (F(249), "coins", -6), (F(252), "applause", -10, 2.2), (F(257), "chimes", -9), (F(275), "coins2", -9),
    (F(306), "whoosh3", -10), (F(334), "smallbell", -12), (F(362), "whoosh8", -10), (F(410), "ratchet", -9), (F(415), "whoosh2", -10), (F(470), "whoosh3", -11),
    (F(497), "steps_wood", -12, 0.8), (F(530), "whoosh8", -10), (F(546), "ratchet", -8), (F(570), "whoosh2", -10),
    (F(602), "steps_wood", -9, 1.4), (F(630), "door", -10), (F(644), "whoosh4", -7), (F(650), "steps_stone", -10, 1.3),
    (F(690), "whoosh3", -9), (F(726), "whoosh8", -10), (F(730), "wheelspin", -9, 1.5), (F(749), "pencil", -9), (F(775), "coinspin", -12), (F(785), "chips", -12),
    (F(814), "whoosh2", -11), (F(824), "pencil", -10), (F(850), "whoosh3", -10), (F(852), "clock", -8, 1.8),
    (F(891), "crowd", -9, 2.0), (F(907), "glass", -12), (F(940), "whoosh8", -11), (F(984), "whoosh2", -11), (F(1001), "pencil", -9),
    (F(1026), "pages", -7, 1.6), (F(1058), "whoosh3", -11), (F(1087), "page", -9), (F(1112), "whoosh4", -9), (F(1124), "wheelspin", -10, 1.6),
    (F(1180), "whoosh8", -11), (F(1187), "chimes", -8), (F(1230), "whoosh2", -10),
    (F(1276), "chair", -10), (F(1316), "whoosh3", -11), (F(1318), "chips", -7), (F(1350), "whoosh8", -10), (F(1354), "coins", -7), (F(1356), "chimes", -12),
    (F(1390), "whoosh2", -11), (F(1392), "coins2", -8), (F(1422), "whoosh4", -10), (F(1427), "chips2", -7), (F(1430), "coins", -9),
    (F(1454), "whoosh3", -9), (F(1458), "crowd", -11, 2.2), (F(1490), "whoosh8", -10), (F(1491), "applause", -9, 2.0), (F(1495), "chimes", -9), (F(1545), "whoosh2", -11),
    (F(1578), "whoosh3", -12), (F(1590), "drops", -9, 1.6), (F(1634), "whoosh8", -12), (F(1646), "glass", -9),
    (F(1691), "whoosh2", -9), (F(1716), "whoosh3", -11), (F(1723), "chips", -8), (F(1757), "whoosh8", -11), (F(1761), "chips2", -8), (F(1797), "whoosh2", -10), (F(1825), "smallbell", -13),
    (F(1860), "whoosh4", -6), (F(1899), "steps_wood", -9, 1.6), (F(1905), "whoosh3", -10), (F(1926), "ratchet", -12),
    (F(1965), "whoosh2", -12), (F(2005), "whoosh8", -11), (F(2046), "whoosh3", -11), (F(2057), "chair", -6), (F(2060), "floorsqueak", -9, 1.0), (F(2087), "floorsqueak", -8, 1.2), (F(2120), "whoosh2", -12),
    (F(2152), "whoosh4", -9), (F(2156), "steps_wood", -10, 1.9), (F(2200), "whoosh3", -10), (F(2222), "whoosh8", -11), (F(2252), "whoosh4", -11), (F(2225), "chimes", -8), (F(2284), "whoosh2", -11), (F(2298), "smallbell", -10),
    (F(2325), "whoosh4", -8), (F(2330), "coins", -6), (F(2332), "chips2", -9), (F(2334), "applause", -12, 1.8), (F(2372), "whoosh3", -10), (F(2390), "ratchet", -10), (F(2420), "whoosh2", -11),
    (F(2452), "whoosh8", -11), (F(2459), "ratchet", -8), (F(2475), "ratchet", -11), (F(2488), "whoosh3", -11), (F(2490), "pages", -8, 1.6),
    (F(2555), "door", -8), (F(2558), "whoosh4", -8), (F(2564), "steps_stone", -10, 1.6), (F(2588), "applause", -7, 2.0), (F(2597), "coins", -7), (F(2600), "whoosh2", -10), (F(2604), "fireworks", -8, 1.4),
    (F(2648), "whoosh4", -8), (F(2706), "whoosh3", -11), (F(2710), "keyboard", -12, 1.4), (F(2760), "whoosh8", -11), (F(2806), "whoosh2", -11), (F(2842), "whoosh3", -12), (F(2868), "smallbell", -9),
]

KEEP_WHOOSH = {0, 74, 202, 306, 415, 644, 690, 850, 1026, 1058, 1112, 1230, 1276, 1316, 1350, 1454, 1634, 1691, 1716, 1757, 1797, 1860, 1965, 2152, 2222, 2252, 2284, 2325, 2420, 2452, 2555, 2648, 2806, 2842}
HITS = [h for h in HITS if not h[1].startswith("whoosh") or round(h[0] * 30) in KEEP_WHOOSH]

def norm(name):
    os.makedirs(TMP, exist_ok=True); out = os.path.join(TMP, name + ".wav")
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(RAW, "sfx", name + ".mp3"), "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-20:TP=-3:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
    return out

def build():
    ins, filt, labels = ["-i", os.path.join(RAW, "voice_tight.wav")], [], []
    filt.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-16:TP=-3:LRA=6,apad=whole_dur="+str(END)+"[v]")
    k = 1
    def cue(t, name, gain, dur=None, bed=False):
        nonlocal k
        ins.extend((["-stream_loop", "-1"] if bed else []) + ["-i", norm(name)])
        d = dur if dur else 2.5
        chain = f"[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={0.6 if bed else 0.01},afade=t=out:st={max(0.05, d - (0.8 if bed else 0.4)):.3f}:d={0.8 if bed else 0.4},volume={gain}dB,adelay={int(t * 1000)}|{int(t * 1000)}[c{k}]"
        filt.append(chain); labels.append(f"[c{k}]"); k += 1
    for a, b, n, g in BEDS: cue(a, n, g, b - a, bed=True)
    for h in HITS: cue(h[0], h[1], h[2], h[3] if len(h) > 3 else None)
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,apad=whole_dur=" + str(END) + "[fx]")
    # duck the effects under the voice a little (sidechain) so every word stays on top
    filt.append("[v]asplit[v1][vk];[fx][vk]sidechaincompress=threshold=0.05:ratio=4:attack=10:release=250[fxd]")
    filt.append(f"[v1][fxd]amix=inputs=2:normalize=0:duration=first,atrim=0:{END},loudnorm=I=-14:TP=-2:LRA=9,aresample=48000[out]")
    out = os.path.join(RAW, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000", out], check=True)
    print("wrote", out, len(HITS), "hits", f"({len(HITS) / END * 10:.1f} per 10 s)")

if __name__ == "__main__":
    build()
