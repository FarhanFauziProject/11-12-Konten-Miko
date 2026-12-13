# G09 — Kunci potongan & timing opening S01 (DRAF)

Lingkup: G09 di QUALITY_GATES adalah "full animatic" (9 menit). Sesuai keputusan "30 detik dulu", G09 ini hanya mengunci
**opening 30 detik**, memakai potongan G08. Animatic untuk sisa film menyusul setelah opening selesai sampai G14.

## Lihat
- `g09/preview/G09_lock_S01.mp4`: G08 ditambah timecode dan nomor frame (kanan bawah), plus teks VO/dialog EN di atas.
  Teks dipasang di atas karena di bawah tertutup mock UI. Ini teks rujukan, bukan subtitle final (keputusan subtitle ada di G13/G14).
- `g09/EDIT_LOCK_S01.json`: untuk tiap shot berisi:
  - in/out global dan timecode
  - baris VO/dialog beserta frame lokalnya
  - titik sinkron animasi dan aturannya
  - cue SFX
  - hash MP4 sumber
- `g09/EDIT_LOCK_S01.edl`: CMX3600, bisa dibuka di Resolve/Premiere.
- `g09/S01_EN.srt`: 7 baris.

## Yang dikunci
| Shot | Global | TC in | Titik sinkron |
|---|---|---|---|
| OP001 | 1–96 | 00:00:00:00 | Kereta berhenti f60, di dalam VO |
| OP002 | 97–168 | 00:00:04:00 | Gelang + UI biaya f20, tepat saat VO "It was borrowed." mulai. Senyum runtuh f36 |
| OP003 | 169–264 | 00:00:07:00 | — |
| OP004 | 265–360 | 00:00:11:00 | Pel diraih f32 |
| OP005 | 361–456 | 00:00:15:00 | Senyum tertahan f44 selama dialog. Langkah f56, sesudah "Could you move?" selesai (f53) |
| OP006 | 457–552 | 00:00:19:00 | — |
| OP007 | 553–648 | 00:00:23:00 | Antre1 bereaksi f45, Oliver f46, antre2 f55 |
| OP008 | 649–720 | 00:00:27:00 | Saldo f16. Hitam f67, tidak sebelum VO selesai (f67) |

Validator memeriksa:
- in/out tiap shot sama dengan `story/SCRIPT_TIMED_EN.json`, tanpa celah;
- setiap baris muat di dalam shotnya;
- setiap aturan sinkron terpenuhi.

Mengubah durasi shot sesudah kunci ini berarti G09 dibuka ulang.

## Bangun ulang
1. `python g09/lock_g09.py`
2. `python g09/validate_g09.py`
