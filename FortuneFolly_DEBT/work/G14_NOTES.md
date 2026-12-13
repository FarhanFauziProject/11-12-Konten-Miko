# G14 — Master final (KANDIDAT) — BELUM SELESAI

Rencananya, opening 30 dtk dirender di 1920×1080 dengan profil final G12:
- 8 file shot v002, lewat `g14/render_g14.sh` (memakai `g12/render_frames.py`, setelannya sama dengan pekerja antrean);
- frame dirangkai dengan `g14/post_g14.py` bersama mock UI G06, potong hitam G09 dan audio master G11;
- hasilnya `g14/preview/G14_KANDIDAT_S01_1080p.mp4`.

Antrean final resmi (`tools/render_queue.py --execute`) baru boleh dijalankan sesudah G10 dan G12 disetujui.

## Status (jujur)
- Render kandidat **dihentikan otomatis oleh sistem karena RAM laptop hampir habis**. Ada 3 Blender terbuka (2 render + Blender Farhan) di RAM 16 GB.
- Frame yang sempat jadi: OP005 12/96, OP006 3/96 (di `g14/frames/`, tidak di git).
- Tidak saya jalankan ulang tanpa izin.
- Perkiraan waktu dari benchmark G12: ±3,1 jam dengan 2 Blender paralel. Kalau aman RAM-nya (1 Blender, Blender Farhan ditutup), ±6 jam.

## Cara melanjutkan (sesudah Farhan setuju)
1. `ONLY="OP005 OP006 ..." bash g14/render_g14.sh`
   - Skripnya menghapus frame lama per shot; satu shot per jalan juga boleh.
2. `python g14/post_g14.py`
3. Atau, sesudah G10 dan G12 disetujui, pakai antrean resmi:
   `python tools/render_queue.py --jobs config/opening_jobs_v002.json --profile final --execute`
   - Keluarannya `renders/<OP>/v002/final`, dengan sidik input.
