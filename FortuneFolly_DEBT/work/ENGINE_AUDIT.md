# G00 — Audit Engine (draf, menunggu persetujuan Farhan)

Tanggal: 2026-12-12. Diaudit read-only; tidak ada file engine yang diubah.
Host audit: sesi cloud Claude Code (Linux, CPU, tanpa GPU). Laptop (RTX 4050) belum diaudit.

## 1. Engine yang ada
| Hal | Temuan | Bukti |
|---|---|---|
| Root engine | Repo `11-12-konten-miko`, branch `main` (proyek karakter-tes) | `../LOCKS.md`, `../README.md` |
| Blender | 5.3.1 (Linux, build 2026-12-08) | `tools/probe.py` → returncode 0 |
| GPU | Tidak ada di host cloud; `nvidia-smi` tidak ada | probe |
| ffmpeg | Ada | probe |
| Grease Pencil | GP v3 (API `bpy.data.grease_pencils`, layers → frames → drawing.add_strokes). Fill butuh `fill_id != 0` + `hide_stroke`; warna cel butuh `layer.use_lights=False` | `../tools/gp_lib.py` |
| Cara gambar karakter | Geometri karakter ditulis sebagai kode (penampang elips 3D → proyeksi 2D + shading shapely), BUKAN digambar tangan di viewport | `../L01_character_design/char_geo.py` |
| Rig | Cutout: 1 Armature `rig`, 22 tulang (hips akar → torso, head, rambut, kerah, mantel, lengan 3 segmen, kaki paha/kering/telapak). Tiap potongan = objek GP di-parent ke tulang | `../L03_motion/rig_anim.py`, `rig_34_v2.json` |
| Kontrol rig | Rotasi di bidang layar per tulang (derajat), geser pinggul (hip), gerak akar tidak dirender (root, diekspor), IK kaki 2 tulang (feet), skala mantel otomatis, event per gambar | `../L03_motion/clips/*.py` |
| Gerak sekunder | Pegas teredam otomatis (rambut, syal, mantel) dari percepatan induk + pinggul + gravitasi + hambatan angin | `rig_anim.py` (SPR, DRAG) |
| Koordinat & skala | Satuan karakter: tinggi 2.0; dunia = ×3.6; kaki di z −4.05; kamera ortho menghadap +Y, x kanan; urutan lapis via offset y −0.02 | `rig_anim.py` |
| FPS | Timeline 24 fps, animasi on 2s (12 gambar/detik), interpolasi CONSTANT | `../L00_visual_identity/L00_visual_identity.md` |
| Renderer | Eevee, view transform Standard, film transparan → PNG RGBA | `gp_lib.setup_scene` |
| Output | PNG alpha per gambar, `*_meta.json` (root motion, event, sudut sekunder), `.blend` per klip, sprite sheet + JSON + GIF | `../tools/make_spritesheet.py` |
| Sistem kunci | L00–L02 DIKUNCI, L03 dikerjakan | `../LOCKS.md` |
| Lisensi aset | Tidak ada aset pihak ketiga; semua geometri dibuat dari kode. Referensi Miko hanya catatan teks, tidak ada frame di repo | `../00_riset/catatan_gaya_miko.md` |

Engine lain di repo: branch lama `claude/new-session-cglb6w` berisi Ricks Clips Style Kit (three.js toon + `blender/build.py`). Bukan Grease Pencil, bukan gaya Miko, tidak dipakai untuk DEBT kecuali Farhan minta.

## 2. Pemetaan ke kontrak ENGINE_ADAPTER
| Konsep kit | Status | Catatan |
|---|---|---|
| load_character | SEBAGIAN | `char_geo.py ... rig` → JSON → `rig_anim.py` membangun rig. Hanya 1 karakter, 1 sudut (3/4) |
| set_pose / play_motion | ADA | file klip python: derajat per gambar + hip/root/feet |
| facial_action | TIDAK ADA | L04 belum; tidak ada mulut/mata/alis yang bisa dianimasikan, tidak ada lip-sync |
| prop_attach | TIDAK ADA | belum ada sistem prop (mop, lunchbox, briefcase) |
| load_world | TIDAK ADA | L06 belum; render masih latar transparan |
| camera | MINIMAL | kamera ortho statis per skrip; belum ada gerak kamera/lensa (28/50/70mm di shot list tidak bisa) |
| render_preview | ADA | PNG alpha + GIF/sprite sheet |
| save_shot | SEBAGIAN | `.blend` per klip; belum ada struktur shot/file master terpisah |

## 3. Kesenjangan vs kebutuhan DEBT (opening 30 detik)
1. **Karakter:** Oliver, Victoria, Ledger, nasabah, operator BELUM ADA. Karakter yang ada (karakter-tes rambut perak) bukan pemeran DEBT. Tiap karakter baru = desain + geometri kode baru (estimasi besar per karakter).
2. **Sudut pandang:** rig hanya 3/4. Shot OTS, close-up, insert butuh set gambar depan/samping/close-up.
3. **Wajah:** tidak ada facial rig → reaksi Oliver (freeze, lihat tangan) dan dialog tidak bisa.
4. **Dunia:** viaduk kereta, eksterior bank, lobby, back office belum ada. Kit memakai kamera perspektif 28–70mm; engine kita ortho 2D.
5. **FPS bentrok:** kit 30 fps (900 frame), engine kita 24 fps on 2s. Perlu keputusan.
6. **Render:** profil kit 960×540 Eevee / 1920×1080 Cycles OptiX. Host cloud tanpa GPU → Cycles OptiX tidak bisa di sini; benchmark GPU harus di laptop.
7. **Tool kit:** `render_queue.py` harus dijalankan tanpa `python -I` (impor `common` dari folder skrip). Smoke scene berhasil dibuat di Blender 5.3.1; render smoke dihentikan atas permintaan Farhan sebelum selesai → belum ada bukti PNG.
8. **Bug terbuka engine:** batang hitam tipis lepas di depan kaki saat jongkok (klip land, L03).

## 3b. Bukti dari laptop (2026-12-13)
Host: laptop Farhan, Windows 11, Blender 5.3.0 (build 2026-11-10, hash 02f0899d78e3) di `C:/Program Files/Blender Foundation/Blender 5.3/blender.exe`, terhubung lewat Blender MCP. `config/local.json` sudah diarahkan ke sini.
| Hal | Temuan laptop | Bukti |
|---|---|---|
| Versi Blender | **5.3.0** (cloud: 5.3.1). Beda patch | `tools/probe.py` rc 0 |
| GPU | RTX 4050 Laptop 6 GB, driver 617.71; viewport Vulkan di RTX 4050; Cycles melihat OPTIX + CUDA | probe, `nvidia-smi`, `gpu.platform`, log `GPU_DEVICES` |
| Grease Pencil | GP v3 (`bpy.data.grease_pencils`, tipe objek `GREASEPENCIL`) | MCP |
| Engine jalan di laptop | `rig_anim.py rig_34_v2.json clips/punch.py` → rc 0, 8.3 dtk, 12 PNG + .blend + meta. `punch_meta.json` **identik**; PNG tidak byte-identik tapi selisih piksel <0.02% (hanya tepi anti-alias, maks 56/255) | `work/bench/engine_repro/punch_abs/`, `work/bench/pixdiff.py` |
| Rig di file engine (dibuka via MCP, salinan laptop) | Armature `rig` 22 tulang (`hips`, 3 segmen per kaki, `torso`, 3 segmen per lengan, `coat_back/front`, `collar_back/front`, `head`, `hair_back/front`, `scarf_tail`); 22 objek GP, semua parent ke tulang; layer `use_lights=False`; action berslot (`rigAction`); 24 fps, EEVEE, Standard, film transparan | MCP + `look` (kamera & 6 frame gerak) |
| Dependensi Python | Blender Python 3.13.13: numpy ada, **shapely & PIL tidak ada**. Python sistem: PIL + numpy ada, **shapely tidak ada** → `L01_character_design/char_geo.py` (generator karakter) **tidak bisa jalan di laptop** sampai shapely dipasang. Rig/animasi/render tidak butuh shapely | MCP, `python -c` |
| Bug baru | `rig_anim.py` dengan `out_dir` **relatif** di Windows: .blend + meta tersimpan, tapi **12 PNG tidak tertulis** dan tanpa error (path render relatif ditafsirkan Blender beda dari `os.path`). Dengan path absolut, normal. Engine tidak diubah. Solusi: selalu pakai path absolut, atau perbaikan kecil di engine dengan izin | `work/bench/engine_repro/log.txt` vs `log_abs.txt` |
| Kamera engine | Ortho persegi 768×768. Dirender 16:9 → kepala & kaki terpotong | `work/bench/out/gp_closeup_optix1080/` |
| Hal untuk dicek Farhan | Tanda putih kecil berbentuk "x" di atas kepala karakter, terlihat di semua render. Desain atau artefak? | render bench & `look` |
| Benchmark GPU | Lihat `GPU_BENCHMARK_RESULTS.md`. Ringkas: EEVEE 1080p 0.35 dtk/frame (GP) – 1.8 dtk (stres kota); Cycles OptiX 7.5–18 dtk; untuk GP murni EEVEE = Cycles piksel per piksel | `work/bench/results.json` |

Status kesenjangan §3 poin 6–7 diperbarui: GPU kini terverifikasi; benchmark EEVEE/Cycles sudah ada (diagnostik). Smoke render kit (`render_queue.py`) masih belum dijalankan; benchmark memakai skrip sendiri dengan logika setara `render_in_blender.py`.

## 3c. Smoke test kit + perbaikan setelah keputusan (2026-12-13)
| Hal | Hasil | Bukti |
|---|---|---|
| `tools/smoke_scene.py` | rc 0, `work/smoke.blend` dibuat | `work/smoke_scene.log` |
| `render_queue.py --profile preview` (dry run) | rc 0 | – |
| `render_queue.py ... --execute` | **COMPLETE SMOKE**: 3 PNG 960×540 valid (frame 1.40 / 0.34 / 0.33 dtk), total 7.5 dtk, `SHADOW_POOL 2048` diterapkan. Dijalankan dengan `python` biasa (bukan `python -I`) | `work/smoke_render/v001/preview/` (`render.log`, `inputs.json`) |
| `render_profiles.json` | preview & final = EEVEE 24 fps, shadow_pool_size 2048; worker `render_in_blender.py` menerapkan `shadow_pool_size` bila ada di profil | – |
| shapely | 2.2.0 terpasang di Python sistem → `char_geo.py` kini bisa jalan di laptop | `python -c "import shapely"` |
| `rig_anim.py` diperbaiki | Semua path argumen di-`abspath`; setelah tiap render, file PNG dicek dan `RuntimeError` kalau tidak ada/kosong. Tes dengan `out_dir` relatif: 12 PNG tersimpan, piksel identik (selisih 0) dengan run path absolut sebelumnya | `work/bench/engine_repro/punch_fix_rel/` |
| Tanda "x" di kepala | Dikonfirmasi Farhan: 2 helai antena, sesuai desain | `DECISIONS_2026-12-13.md` |

Status: **G00 DISETUJUI Farhan 2026-12-13.** Keputusan di `DECISIONS_2026-12-13.md`.

## 4. Yang perlu diputuskan Farhan (sudah diputuskan 2026-12-13, lihat DECISIONS)
- Engine untuk DEBT: pakai engine Grease Pencil karakter-tes (perlu dibangun: wajah, prop, dunia, kamera, multi-sudut), atau engine lain?
- FPS: 24 on 2s (gaya engine) atau 30 (kit)?
- Host produksi: sesi cloud (CPU, lambat) atau laptop (GPU)?
- Treatment: A / B / C (lihat `G02_TREATMENT_COMPARE.md`).
