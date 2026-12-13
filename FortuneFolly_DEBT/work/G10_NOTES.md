# G10 — Shot master animasi (lingkup opening S01) (DRAF)

Lingkup: opening 30 detik. Yang diusulkan sebagai shot master untuk antrean final adalah 8 file shot G08:
`blender/shots/v002/OP001–OP008.blend`. Tidak ada animasi baru di G10; G10 mengunci file yang akan dirender final.

## Isi
- `g10/ASSET_MANIFEST_G10.json`: SHA256 tiap file shot v002. File biner ini lokal dan tidak masuk git.
- `config/opening_jobs_v002.json`: 8 job, frame 1–akhir sesuai kunci G09. Dependensinya hanya tekstur G05 yang sudah disetujui:
  - OP003: billboard dan papan nama
  - OP006: layar log
- `g10/inspect/<OP>.json`: hasil periksa tiap file di Blender (baca saja, tidak disimpan):
  - kamera, rentang frame, fps 24
  - 0 pustaka tertaut
  - gambar luar ada dan tercantum di job
  - jumlah objek GP dan objek beranimasi
- Antrean final `tools/render_queue.py --execute --profile final` akan **menolak** sampai G10 (file shot dan dependensi) dan G12 disetujui.

## Validator
`python g10/validate_g10.py`: 60 PASS. Di clone akan muncul CATATAN untuk `.blend` yang tidak ada; hash-nya tetap tercatat.

## Catatan
- OP006 tidak berisi tokoh (insert layar). Yang beranimasi hanya kamera.
- Kalau G08 diminta diubah, file v002 berubah. Akibatnya G10 dan render dibuka ulang, lalu file shot baru dibuat sebagai v003 (v002 tidak ditimpa).
