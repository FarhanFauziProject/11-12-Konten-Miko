# Lessons (read before every video)

Every mistake that has already happened once, so it never happens twice.

## Style
- Characters that don't match the reference kill the whole look. Study close-up frames, use a thick brush outline,
  Ricks-style faces and chunky limbs. **Replicate the reference, never the kit default.**
- Thin outlines and limbs vanish at small sizes (banners, pfps): use `weight: 1.35` for branding.
- Moustache in the nose or mouth, a beard covering the mouth, hats floating above heads, hidden eyebrows: all wrong.
- Keep FX (smoke, sparkles) clear of faces and hats.
- His characters are more expressive than you think (eyes, faces) and have a thicker outline. Push expressiveness.

## Motion and shots
- **Something must move every second.** Characters walk, gesture, change expression, flap mouths and blink, and the background reacts.
  Holding poses while only the camera moves reads as flat and boring.
- Empty shots and slow straight-line camera moves kill retention.
- A frame showing only a hat means the camera is looking too high. Check stills of EVERY shot.
- 9:16 pushes characters out of frame. Keep them close together (two-shots ±0.5–0.7 m). Avoid over-zoomed frames.
- A procedural layer (beat nods, ±0.05 m hops, small gesture swaps) is invisible at 9:16 and isn't acting. Something has to happen
  **every frame**: in the background, in the foreground, on the character, around it, on the set, tied together by seamless camera
  movement. Measured fix: docs/07 (7 motion layers, story action on every clause, transitions as camera moves, composition change
  ≤ 2.2 s) and the `tools/study/qa_motion.py` gate. Never take the easy route of more camera wiggle.
- In all 19 Ricks clips, everything except the characters is 3D (flies, paper, lamps, coins). Flat 2D card FX look cheap.
  Every FX is real 3D geometry with the ink outline.
- Never frame body parts alone (a tilt-up starting on boots). A reveal starts on a named story object, and a face/context is always in frame.
- Sign text can overflow its board: auto-fit sign text.
- A camera that is fitted to "include everyone" can fly backwards through a wall. Clamp every camera key inside the set's walls and ceiling.

## Audio
- Trimming at whisper timestamps (-45 dB) cuts words mid-syllable. Trim on silence only (-58 dB, 90 ms guards).
  The video can be longer; a cut word can't be fixed.
- Music/SFX too loud drowns the narrator. Keep them under the voice like Ricks, or quieter.
- Use real downloaded sounds, never synthesized ones.
- **Never reuse the same music bed.** A different track for every video; keep a music log.
- Time-stretching the voice (even 1.1x) smears it. Write a shorter script instead.
- Long comma-chained sentences make the voice monotone. Short standalone lines, questions and real pauses sound natural.
- Glow must be **visible**: 0.16 opacity is invisible, 0.4 is right.

## Process and usage
- **ElevenLabs: one take only, and state the credit cost first.** Multiple takes burn thousands of credits.
- 192 kbps output needs a paid tier; use mp3_44100_128.
- Render on your own PC. Cloud renders are slow and expensive; use the cloud for checking stills only.
- Freesound's CDN can return 403 from cloud machines and Mixkit rate-limits (429). Keep a local SFX/music folder.
- Keep API keys out of git (`.env`, env var). Rotate a key if it was ever pasted somewhere public.

## The "huge drop in quality" checklist (root causes seen once, never repeat)
- **Choppy motion.** Gesture blends quantised to 0.1 steps (`q(..., 1)`) make arms jump in 10 visible steps. Never quantise motion
  coarser than 0.02. Render a low-res moving proxy of the whole video and pass qa_motion before shipping.
- **Low-quality sets.** Building many sets in one pass and shipping after one round of stills. Every set gets a full detail pass
  (textures, clutter, life, lighting) and a side-by-side comparison with the reference.
- **Bad TTS.** Guessed stock voice IDs that were never auditioned, stacked time-stretches, hard splice gaps. Audition every voice first.
- **Skipping the gate.** "Go" means run the checklist first, then ship.
- **EEVEE "Shadow buffer full".** Too many shadow-casting lamps on a 6 GB GPU. Raise `shadow_pool_size`, halve `shadow_resolution_scale`,
  and let only key lights cast shadows.

## G8 review (jagger-scratch, Dec 2026): visual glitch correction
- A ChatGPT frame review found faces cut off, lenses inside heads, cameras through tables, standing "seated" actors, teleporting extras,
  captions on faces and narration verbs with no action. Root cause: cameras placed by hand and checked on a few stills only.
- The fix lives in the engine (RULEBOOK 52–53):
  - camsafe.js plus camsolve/qa_frames run over every frame; caption_safe.py places captions;
  - real sit poses, `travel()` walks, persistent ids, hand-attached props.
- Learned along the way:
  - a partial solve must not wipe the other corrections (camsolve now merges);
  - a hard-cut composition must not run an arrival spline from the previous set (it flew the camera through the mill);
  - an FOV narrowing faster than the dolly swells faces mid-move;
  - a croupier standing straight behind the hero reads as a two-headed character;
  - push direction decides whether two walkers' paths cross; flip the blocking rather than nudge the camera.

## G9 review (jagger-scratch, Dec 2026): action readability
- The G8 frames passed the camera gate, but the actions could not be read:
  - the scratch macro showed the felt;
  - the victory shot was led by the Baron;
  - the pencil, champagne and divider macros missed their props;
  - the coins were specks;
  - the watcher wrote on a 2D pad.
- Root causes:
  - macro cameras had no object constraint, so the solver trucked them away;
  - the scratch was modelled inside the rim;
  - the aim for the swap used the destination slot, not the carried wheel;
  - an extra stood in the hero's camera corridor;
  - the watcher's notebook sat under a keyboard.
- The fix lives in the engine as RULEBOOK 54: `need` objects, `aim` cameras on live world positions, oriented-box and silhouette occlusion, prop_contact, hero_priority, captions that avoid action objects, and an 18-frame readability hold.
- Keep the locked baseline: re-solve only the compositions you re-authored and restore the stored fixes for the rest. A from-scratch solve drifted shots that had been fine (745).
