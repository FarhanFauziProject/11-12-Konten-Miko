# G11 — Suara/VO opening S01 (DRAF)

Lingkup: opening 30 dtk. Mix-nya sama dengan G08: VO, SFX rekaman CC0, dan chime. Di G11 mix itu dipecah jadi stem dan dibuat master loudness.

## Lihat / dengar
- `g11/preview/G11_S01_audio.mp4`: gambar kunci G09 dengan audio master. Paling enak didengar pakai headphone, lalu cek juga di speaker HP.
- `g11/S01_master.wav`: 48 kHz, stereo, 24-bit.
- `g11/stems/S01_vo.wav` (VO) dan `g11/stems/S01_sfx.wav` (SFX + chime + swell). Kalau dijumlahkan, hasilnya persis sama dengan mix G08.
- `g11/loudness.json`.

## Hasil ukur
- Loudness terintegrasi **−14,2 LUFS** (target −14 dari `direction/SOUND_EDIT.md`).
- True peak **−2,0 dBTP**.
- LRA 7,3 LU.
- Level per 3 dtk masih dalam 5 dB dari rata-rata.
- Kiri = kanan, jadi aman diputar mono.
- Rantai proses: kompresor ringan 3:1 (supaya VO SAPI yang naik-turun lebih rata) → gain +13,4 dB → limiter puncak −2 dB dengan oversampling 4×.

## Belum (jujur)
- **VO masih scratch SAPI** (David/Zira). VO asli butuh keputusan Farhan:
  - rekam suara sendiri atau pengisi suara (gratis);
  - atau ElevenLabs (pakai kredit, harus izin).
  Begitu VO diganti, G11 dibuka ulang. Timing sudah dikunci di G09.
- Stem baru 2 (VO dan SFX). Bible meminta stem terpisah untuk dialog, Foley, ambience, SFX dan musik; pemecahan lebih lanjut dikerjakan saat VO asli masuk.
- Tanpa musik. Tema Victoria (dari menang ke lelah) belum ada, karena musik berlisensi atau komposisi sendiri perlu keputusan.

## Bangun ulang
1. `python g11/mix_g11.py`
2. `python g11/validate_g11.py`
