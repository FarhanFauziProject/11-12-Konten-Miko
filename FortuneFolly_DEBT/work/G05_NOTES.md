# G05 — Dunia & aset/lisensi (draf, menunggu persetujuan)

Cakupan sesuai keputusan Farhan: peta dunia semua lokasi (`G05_WORLD_BIBLE.md`), 4 lokasi S01 dibangun dari aset 3D jadi (CC-BY), tes integrasi Oliver 2D di set lobi. Lokasi lain menyusul di G05b; karakter lain di G04b.

## Lokasi S01 (bukti: `g05/preview/`, lembar kontak `g05/preview/_kontak_G05.png`)
| Shot | Lokasi | Aset sumber | Yang dibangun |
|---|---|---|---|
| OP001 | Viaduk | Concrete Girder Beam Bridges (Jotrain), Train (low Poly) (YanaBelaya) | 6 bentang modular (instance), bentang ke-4 dipotong & miring 7°/5°, rel per bentang + ujung rel menjulur, kereta menggantung di tepi patahan, kota latar siluet + jendela menyala (shader prosedural), langit senja |
| OP003 | Eksterior bank | Building facade [01] (Rodrik) | fasad HALDEN CROWN menghadap jalan, papan nama, billboard BORROW YOUR SUPERPOWER (tekstur original), jalan + marka, trotoar, 4 fasad tetangga (instance, variasi warna acak) |
| OP004–008 | Lobby | The Bank Hall (Veterock) | Oliver 2D (klip pickup_mop) di set, bayangan kontak beranimasi, lampu senja belakang + isian lavender, DoF f/1.8, kabut tipis (skill hd-2d-style) |
| OP006 | Back office | office_interior (Cedric_Grimault) | skala inci→meter, 5.198 objek digabung jadi 1, monitor hero + layar log `EMERGENCY TRANSFER — CLAUSE 7.4 — TARGET: STAFF 0417 / OLIVER` (teks persis dari naskah), operator di luar frame |

## Pembaruan: Oliver gaya shading C (ikut G04 revisi 3)
Setelah Farhan mengunci gaya C ("C LOCK"), Oliver di master lobi ditukar dengan versi G04 revisi 3 (`g05/swap_oliver.py`: data GP diganti di tempat, 23/23 objek termasuk salinan bayangan) → **`G05_lobby_master_v003.blend`**. Preview OP004 f001/f045/f075 dan lembar kontak dirender ulang dari v003 (GPU, ±9 dtk/frame). Rim senja oranye di sisi belakang-kanan cocok dengan lampu kunci lobi. Perbandingan A/B/C: `test_shade/banding_ABC.png`.

## Temuan teknis
- **Grease Pencil tidak memberi bayangan di EEVEE**, juga lewat plane berisi PNG alpha (bayangan transparan dari image sequence tidak keluar). Solusi: salinan Oliver (data GP & aksi yang sama) diberi Tint hitam + Opacity 0.6 lalu "direbahkan" ke lantai dengan matriks proyeksi arah lampu (`matrix_parent_inverse`). Bayangan ikut animasi. Syarat: lampu kunci dari depan/belakang (karakter itu kartu datar; lampu dari samping membuat bayangan jadi garis).
- Volume di world membuat render hitam total di set besar (viaduk) → kabut dipindah ke compositing (belum dikerjakan).
- Model SketchUp/Sketchfab datang dalam cm/inci; semua sudah diskalakan ke meter.
- Render preview: headless, EEVEE di **RTX 4050 (Vulkan)**, GPU 100% saat render, 2–11 dtk/frame 1080p. Cycles diset OptiX.
- RAM 16 GB: satu lokasi per file master; sesi Blender hanya memuat lokasi yang sedang dikerjakan.

## Lisensi
- 5 aset Sketchfab, semuanya **CC-BY-4.0** → `g05/CREDITS_CC_BY.md` wajib masuk kredit akhir & deskripsi unggahan.
- Tekstur papan/billboard/layar dibuat dari kode (`g05/make_signs.py`), original. Nama bank fiktif dari naskah (HALDEN CROWN). Bendera AS bawaan The Bank Hall disembunyikan.
- Ditolak: model bank nyata (merek/grafiti), Squid Game control room (IP), "Free Standard", NonCommercial.

## File besar (tidak di-commit)
Zip/glTF Sketchfab (total ±200 MB, satu zip 96 MB) dan master `.blend` (28–113 MB) di-ignore. `ASSET_MANIFEST_G05.json` mencatat URL sumber, penulis, lisensi, SHA256 zip/glTF/bin, dan SHA256 tiap master. Alternatif bila diinginkan: Git LFS (sudah terpasang).

## Yang belum (catatan jujur)
- Eksterior masih terlalu oranye (langit senja mendominasi dari sudut rendah); grade/compositing (bloom, vignette, kabut) belum dibuat.
- Lalu lintas, antrean, pintu berputar OP003 dan kerumunan lobi butuh karakter G04b.
- Back office baru shot monitor; ruangan lebar belum ditata.
- Preview = still per lokasi + 3 frame lobi; belum klip gerak kamera.

## Validator
`python work/g05/validate_g05.py` → cek G00–G03 tak berubah (G04 dibuka ulang untuk revisi 3 → dicatat, bukan gagal), world bible, manifest & lisensi, kredit, reproduksi tekstur byte-per-byte, teks on-screen = naskah, preview 1080p tidak polos, Oliver bergerak di set, hash master (bila ada lokal), gitignore.
