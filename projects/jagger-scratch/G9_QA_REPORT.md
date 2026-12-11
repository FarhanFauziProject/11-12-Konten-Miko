# G9: Final Action Readability & Camera Polish (jagger-scratch)

G8 stays the locked visual baseline. Git tag `g8-baseline`, frames in `preview/frames_v2`, `preview/preview_v2_G8.mp4`.
G9 is output separately: frames in `preview/frames_v3`, preview `preview/preview_v3_G9.mp4` (540p, 96.3 s).
No global redesign. The character system, sets, shaders and art direction are untouched, and no camera FOV was widened globally.

## Process
1. P0 and P1 compositions were re-authored. Only those were re-solved; every other composition keeps its stored G8 camera fix.
2. Only the corrected ranges were rendered: 30–118, 400–495, 805–861, 1050–1361, 1625–1808, 1885–1964, 2215–2335, 2415–2500, 2550–2889.
3. **Visual regression against G8** (`tools/g9_regress.py`), all 2890 frames compared. **0 unintended changes: PASS.**
   - The camera path outside the corrected ranges is identical to G8 (`camAt` diff = 0).
   - The G9 arrival face guard had shifted G8 arrivals (f150, 540, 1035, 1590). The regression check caught it, the guard was removed, and those frames were re-rendered.
4. The full preview was built from G9 corrected frames plus bit-identical G8 frames for the rest.

## P0
| Beat | G8 problem | G9 fix | Evidence |
|---|---|---|---|
| F2222–2251 scratch macro | showed the betting felt | The scratch had been modelled *inside* the rim torus. It now sits on the rim top. The camera aims at `scratchRing`'s live world position (world matrix updated first), and the solver may not truck the look off it. | Scratch readable 30/30 frames (≥ 18). Sequence: magnifier (2203) → scratch (2222) → reaction (2252). |
| F2555–2647 victory | the Baron dominated the foreground | Baron and director moved out of the camera corridor. The camera tracks Jagger and his sacks, then pulls back (2600) to the celebrating clerks and the money rain. | `sacks` readable 45/45; `hero_priority` 0 |

## P1 (each beat has a `need` object, checked on every frame)
| Range | Object | Readable run |
|---|---|---|
| 38–110 payment | coin (in flight, the one nearest frame centre) | 23 + 24 f |
| 410–490 wrench | 3D wrench, jaw on the bolt, handle in the hand (`prop_contact` = 0) | 36 + 36 f |
| 814–850 pencil | notebook nbT2 + pencil | 34 f |
| 1080–1115 reading | desk notebook (page flip) | 29 f |
| 1120–1180 uneven wheel | biased wheel macro, lopsided wobble | 52 f |
| 1316–1350 chip on a number | bet stack on the felt | 22 f |
| 1634–1690 champagne | tray of glasses held to the end of "glasses." | 57 f |
| 1716–1800 chips taken | **real** chips (the proxy is fitted to the visible chips) + rake | 41 + 20 f |
| 1891–1964 swap | wheel lifted → carried → set down; the camera follows the *carried* wheel | 18 / 30 / 20 f |
| 2452–2488 dividers | the fret ring slides a pocket per step (soft pulse, no strobe) | 25 f |
| 2806–2889 watcher | insert: pencil writing numbers (notebook moved out from under the keyboard), then the watcher | 32 + 48 f |

Action Readability Gate: **PASS**. 19/19 objects; hero_priority 0, prop_contact 0, prop_detached 0.

## P2
- f1059, 1232–1233, 1695 (1692), 2223 (2224), 2257 (2255), 2286, 2426: these arrivals swept a face across the frame edge. They are now whip-pans with an 8-frame smear and a whoosh in mix.py.
- f1487: the director/croupier2 head overlap remains for 1 transition frame (unchanged G8 frame).
- f2160: clean.
- f530–532 and f815–819: the face stays fully visible (accepted per the brief).
- f2510 and f2528: calendar luma, intentional.

## Gates on the encoded preview
- **qa_motion: PASS.** 100 % moving, 0 dead frames, composition change every 1.50 s, 1 hard cut.
- Camera QA (all 2890 frames): 81 issue frames in total, **7 held**.
  - f71: coin 0.8 occluded for one frame.
  - f1735–1738: a croupier extra cropped at the edge during the chip track.
  - f2510 and f2528: calendar, intentional.
  - Everything else is on arrival or whip transitions.
- Captions: 217 events, timing offset 0.00 s, 0 clipped words.
  - **0 caption–face overlaps.**
  - 2 single frames touch a macro wheel object (f1126 "wheel", f2459 "the") that fills most of the frame.
- Flicker: the strobe in the divider macro was removed (it had added 4 held luma jumps).

## Not done yet (needs Farhan)
- **Background music** (licensed casino jazz/swing): needs a file from the local sound folder, or an OK for ElevenLabs music. The mix is still voice + SFX + beds.
- **History check:**
  - "1873" is the popular date (Snopes and others), but the Fletcher biography cited by Wikipedia says about 1880/81.
  - "Two million francs" matches the reputed figure, but no contemporary newspaper source has been found.
  - Options: keep 1873, or change the mill sign and re-record one line (one ElevenLabs take, about 20 credits).
- The final 1080p render is **not approved** until Farhan reviews the G9 preview. The laptop package (`Claude/RENDER.bat`, NAME `jagger-scratch_v3_G9`, frames folder `frames_v3_G9`) is ready for after approval.
