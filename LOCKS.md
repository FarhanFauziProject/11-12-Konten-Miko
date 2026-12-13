# Status Kunci Produksi — Karakter Tes

Aturan: satu bagian hanya boleh dikerjakan setelah bagian sebelumnya **DIKUNCI** (disetujui Farhan).
Perubahan pada bagian yang sudah dikunci = buka kunci resmi + catat alasannya di sini.

| Lock | Bagian | Yang dikunci | Status | Dokumen |
|---|---|---|---|---|
| L00 | Visual Identity | Identitas visual dan referensi | 🔒 DIKUNCI 2026-12-12 | `L00_visual_identity/` |
| L01 | Character Design | Kepala, mata, badan, proporsi, outline | 🔒 DIKUNCI 2026-12-12 (cukup untuk tes) | `L01_character_design/` |
| L02 | Character Rig | Tulang, sendi, pivot, deformasi | 🔒 DIKUNCI 2026-12-12 (struktur kaki dibuka → 22 tulang, 2026-12-13) | `L02_rig/` |
| L03 | Motion | Berjalan, berlari, duduk, interaksi (+ mendarat, dash, pukul) | 🟠 dikerjakan | `L03_motion/` |
| L04 | Facial Animation | Ekspresi, kedipan, lip-sync | ⚪ belum | |
| L05 | 3D Assets | Kualitas, skala, material, lisensi | ⚪ belum | |
| L06 | World | Lingkungan, kedalaman, komposisi | ⚪ belum | |
| L07 | Materials & Lighting | Warna, tekstur, bayangan, cahaya | ⚪ belum | |
| L08 | Camera | Framing, lensa, pergerakan kamera | ⚪ belum | |
| L09 | Integration & FX | Integrasi 2D–3D, partikel, kontak | ⚪ belum | |
| L10 | Rendering | Resolusi, FPS, kualitas, performa | ⚪ belum | |
| L11 | Golden Master | Film percobaan dan standar final | ⚪ belum | |

## Log
- 2026-12-12 — L00 diajukan: riset 5 video Miko (±600 frame + 1.320 frame berurutan 24 fps), spesimen gaya dirender di Blender 5.3.1 Grease Pencil.
- 2026-12-12 — L00 DIKUNCI oleh Farhan ("L00 KUNCI"). Mulai L01.
- 2026-12-12 — L01 diajukan: lembar depan/3/4/samping dirender di Blender 5.3.1 Grease Pencil (16 gumpalan rambut, ≈5.8 kepala).
- 2026-12-12 — L01 DIKUNCI apa adanya sebagai karakter tes (Farhan: yang penting cara kerjanya oke). Mulai L02 + tes animasi end-to-end.
- 2026-12-12 — L02 diajukan: rig cutout 16 tulang + tes pukulan 12 gambar on 2s dengan pegas sekunder (syal, rambut, mantel) → PNG alpha → sprite sheet 4×3 + JSON. Pipeline end-to-end terbukti jalan.
- 2026-12-12 — L02 DIKUNCI oleh Farhan ("L02 kunci"). Mulai L03: pecah kaki, betulkan lengan kiri, animasi mendarat jongkok, berdiri berkibar, dash.
- 2026-12-13 — Koreksi pelanggaran kunci L01 (ditemukan & dilaporkan Claude): saat L03, `char_geo.py` diubah tanpa buka kunci (kaki dipecah + pelindung lutut diperbesar). Dikembalikan: lembar desain kini memakai kode kaki ASLI L01; hasilnya identik dengan `l01_views.json` (semua titik, warna, tebal garis, urutan; beda hanya label grup). Pemecahan kaki hanya dipakai di ekspor rig (`char_geo.py ... rig`).
- 2026-12-13 — MENUNGGU PERSETUJUAN Farhan: rig L03 (`L03_motion/rig_anim.py`, 22 tulang: pinggul sebagai akar, kaki paha/kering/telapak) berbeda struktur dari rig L02 yang dikunci (16 tulang). Perlu buka kunci resmi L02 untuk struktur kaki, atau L03 kembali ke rig L02.
- 2026-12-13 — **Buka kunci resmi L02 (struktur kaki) disetujui Farhan** (jawaban saat mulai G04 FortuneFolly DEBT): rig resmi kini 22 tulang (`hips` sebagai akar; kaki `thigh`/`shin`/`foot` per sisi; nama & hirarki tulang lain tetap seperti L02). Semua karakter DEBT (mulai Oliver di G04) memakai struktur ini lewat `L03_motion/rig_anim.py` tanpa perubahan engine. L03 sendiri belum dikunci.
