# G05b — Pemeran G04b ditempatkan di set G05 (blocking/layout, DRAF)

Tahap ini **penempatan (layout/blocking)**: tokoh, kamera, dan set di posisi yang benar per shot naskah.
Belum polesan dunia (gedung, material, figuran), belum ekspresi wajah, belum grading/suara.

## Cara dibuat
- `g05b/make_shots.py` menulis JSON per shot: posisi tokoh (meter, di lantai set), arah kamera (heading), jarak, lensa, rentang frame.
  Kartu Grease Pencil diputar menghadap kamera (yaw = heading − 90°), skala 0.243 seperti Oliver di lobi G05.
- `g05b/place_cast.py` (dijalankan headless di atas master G05) menambahkan rig + 22 objek GP dari klip L03
  (`g05b/src/<klip>.blend`), bayangan kontak (salinan GP bertint hitam yang direbahkan ke lantai), kamera shot dengan DoF,
  lalu `save_as_mainfile(copy=True)` ke **file shot baru** `g05b/blend/G05b_<shot>_<tokoh>_v001.blend`. **Master G05 tidak diubah.**
- `g05b/run_g05b.sh` membangun semua shot dan merender preview (EEVEE, 1920×1080) + lembar kontak.

## Shot
| Shot | Tokoh | Set | Naskah |
|---|---|---|---|
| OP002 | Victoria `victoria_public_wave` f25–96 | viaduk | "her smile falters": melambai ke publik, gelang berbunyi, senyum runtuh |
| S09a | Nell `nell_shout` | viaduk | 371.5 "Power's cut. Brakes are on reserve!" |
| S09b | June `june_count` | viaduk | 380–396 menghitung penumpang: "Forty-three. That's everyone." |
| S08x | Ledger `ledger_cuff` | lobi (SEMENTARA) | S08 "Ledger straightens his cuff" — kantor eksekutif belum dibangun |

## Penyesuaian set khusus shot (di file shot saja)
- **Kereta melayang**: di master, kereta ditempel ke bentang patah yang miring (pose OP001), sehingga dari dekat ekornya melayang ±1.5 m di atas rel.
  Di shot viaduk kereta diluruskan dan diletakkan rata di rel, berhenti sebelum celah (`level` di JSON).
- **Dinding kereta tembus**: material badan kereta memakai render method BLENDED; EEVEE salah mengurutkan → dinding hilang, kursi terlihat.
  Diganti DITHERED di file shot. Master viaduk (dan OP001) masih punya masalah ini → diperbaiki di revisi master G05 (perlu persetujuan ulang).
- **Bayangan**: arah bayangan sengaja lebih curam dari matahari senja asli (asli: bayangan ±13 m jatuh keluar dek, menggantung di udara).

## Batasan (jujur)
- Gedung latar masih kotak polos (masukan Farhan: "kaya kardus") → polesan G05 revisi.
- S09 di naskah siang/sore; set viaduk masih bercahaya senja → penyesuaian cahaya per adegan di tahap polesan.
- Ledger di lobi hanya uji penempatan; set kantor eksekutif (S04/S08) belum dibangun.
- Wajah netral, layar gelang "$48,000" (shot sisipan) belum, penumpang/kru/Oliver belum ada di S09, belum suara.
