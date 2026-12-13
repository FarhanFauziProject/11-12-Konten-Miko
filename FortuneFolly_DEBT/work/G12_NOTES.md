# G12 — Look & setelan render final (lingkup opening S01) (DRAF)

## Keputusan yang diusulkan
Profil `final` di `config/render_profiles.json` **dipakai tanpa diubah**. File ini sama dengan yang disetujui di G07, jadi G07 tidak perlu dibuka ulang.

| Setelan | Nilai |
|---|---|
| Engine | EEVEE |
| Resolusi | 1920×1080 |
| Frame rate | 24 fps |
| Sampel | 64 |
| Shadow pool | 2048 |

- Pekerja render: `tools/render_in_blender.py` (tidak diubah).
- Daftar job: `config/opening_jobs_v002.json` (baru), berisi 8 job ke file shot v002, keluaran `renders/<OP>/v002/final`.
- Dry run `tools/render_queue.py --jobs config/opening_jobs_v002.json --profile final` membaca 8 job dengan benar.
- `--execute` belum dijalankan. Antrean memang menolak tanpa persetujuan G10 dan G12.

## Bukti benchmark (diukur di laptop, RTX 4050, 2 Blender paralel)
- Frame 1, 48 dan frame terakhir dari tiap shot.
- Hasil: `g12/bench/results.json`.
- Lembar kontak: `g12/preview/G12_look_1080p_kontak.png`.

| Shot | dtk/frame (hangat) |
|---|---|
| OP001 | 4,5 |
| OP002 | 33,4 |
| OP003 | 21,3 |
| OP004 | 5,4 |
| OP005 | 52,7 |
| OP006 | 54,8 |
| OP007 | 40,5 |
| OP008 | 33,0 |

- Perkiraan 720 frame: **±3,1 jam** waktu dinding. Untuk opening tidak perlu vast.ai. Untuk film 9 menit perkiraannya ±55 jam di laptop, jadi keputusan vast.ai dibuat nanti dengan angka ini.
- **Tidak ada "Shadow buffer full"** pada pool 2048 di semua shot. Di benchmark G00, adegan buatan dengan banyak lampu sempat penuh; dunia DEBT tidak.
- Profil pool 4096 dan 32 sampel dihentikan lebih awal, karena pool 2048 sudah bersih. Uji 32 sampel tidak sempat selesai.
- `g12/preview/G12_crop_50vs100.png`: detail wajah Oliver. Di versi review 50% / 16 sampel, latar blur masih berbintik. Di final 64 sampel bersih, dan garis tokoh tajam.

## Batasan
- Look dunia tetap dari master G05: gedung "kardus" dan kereta belum dipoles. Merevisi master berarti membuka ulang G05 dan merender ulang.
- Belum diuji Cycles. Di G00, Cycles ±20× lebih lambat dan tidak mengubah GP.

## Bangun ulang
1. `bash g12/bench_g12.sh` (opsional `PROFS="final"`)
2. `python g12/report_g12.py`
3. `python g12/validate_g12.py`
