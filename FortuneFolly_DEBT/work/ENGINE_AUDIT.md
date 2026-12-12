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

## 4. Yang perlu diputuskan Farhan
- Engine untuk DEBT: pakai engine Grease Pencil karakter-tes (perlu dibangun: wajah, prop, dunia, kamera, multi-sudut), atau engine lain?
- FPS: 24 on 2s (gaya engine) atau 30 (kit)?
- Host produksi: sesi cloud (CPU, lambat) atau laptop (GPU)?
- Treatment: A / B / C (lihat `G02_TREATMENT_COMPARE.md`).
