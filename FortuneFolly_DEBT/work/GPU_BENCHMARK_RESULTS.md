# Benchmark GPU laptop — hasil (DIAGNOSTIK, bukan visual master)

Tanggal: 2026-12-13. Host: laptop Farhan. Semua angka diukur, bukan perkiraan, kecuali bagian "Proyeksi".
Skrip: `work/bench/bench_scene.py` (dijalankan di Blender), `work/bench/run_bench.py` (driver + polling VRAM).
Data mentah: `work/bench/results.json`; log per kasus: `work/bench/out/<kasus>/log.txt`; PNG: `work/bench/out/<kasus>/v001/`.

## Perangkat (bukti `tools/probe.py` + `nvidia-smi`)
| Hal | Nilai |
|---|---|
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU, 6141 MiB, driver 617.71, CUDA UMD 13.4, power cap 58 W |
| CPU / iGPU | AMD Ryzen 7 7735HS / AMD Radeon 680M (terlihat sebagai perangkat HIP di Cycles, tidak dipakai) |
| Blender | 5.3.0, build 2026-11-10, hash 02f0899d78e3, Windows Release (`C:/Program Files/Blender Foundation/Blender 5.3/blender.exe`) |
| Backend viewport | Vulkan, NVIDIA RTX 4050 (`gpu.platform` di Blender yang terbuka) |
| Cycles | Perangkat OPTIX dan CUDA RTX 4050 terdeteksi; log `GPU_DEVICES` menunjukkan hanya OPTIX/CUDA yang `use=True` |
| ffmpeg | 7.1.1 (`C:/Users/fauzi/ffmpeg-7.1.1-full_build/bin/ffmpeg.exe`) |

## Adegan uji
| Adegan | Isi | Catatan jujur |
|---|---|---|
| gp_closeup | **File engine asli** `L03_motion/frames/punch/punch.blend` (22 objek GP + rig), dibuka read-only, tidak disimpan | Kamera engine dibingkai persegi 768×768. Pada 16:9 kepala & kaki **terpotong** |
| city_stress | Diagnostik buatan skrip: 400 gedung kotak, 100 jendela emisif, 1 matahari + 30 lampu titik, **24 instans karakter engine**, kamera perspektif 28 mm | Bukan dunia DEBT. Hanya beban uji |
| fx_stress | Diagnostik: kabut volume, 20.000 partikel koin emisif, motion blur, 6 lampu, 2 karakter engine, 35 mm | Run pertama partikel tidak tampil (bug skrip saya: `hide_render` pada emitter). Sudah diperbaiki dan dirender ulang. Angka di bawah dari run yang benar |
| seq_dash | File engine `dash.blend`, 28 frame berurutan (≈1,2 dtk @24) | Sekuens kontinu. Diminta 2–3 dtk, klip terpanjang engine cuma 28 frame |

Profil: EEVEE 32 sampel; Cycles 64 sampel + denoise. Resolusi 960×540 / 1920×1080.

## Hasil (detik per frame; frame pertama memuat shader/kernel)
| Kasus | Frame 1 | Rata-rata frame berikutnya | Puncak VRAM total* | Masalah |
|---|---|---|---|---|
| gp_closeup EEVEE 540p | 3.87 | **0.26** | 2602 MiB | – |
| gp_closeup EEVEE 1080p | 1.10 | **0.35** | 2608 MiB | – |
| gp_closeup Cycles OptiX 1080p | 10.83 | **7.50** | 2419 MiB | – |
| gp_closeup Cycles CUDA 1080p | 7.97 | **7.67** | 2402 MiB | – |
| city EEVEE 540p | 3.83 | **0.86** | 2600 MiB | muat adegan 14.9 dtk |
| city EEVEE 1080p | 2.68 | **1.78** | 2919 MiB | **"Shadow buffer full (4046/2048)"**: bayangan bisa hilang |
| city Cycles OptiX 1080p | 12.72 | **11.91** | 2466 MiB | – |
| fx EEVEE 540p | 1.53 | **0.66** | 2610 MiB | – |
| fx EEVEE 1080p | 2.06 | **1.37** | 2987 MiB | **"Shadow buffer full (2611/2048)"** |
| fx Cycles OptiX 1080p | 16.02 | **17.93** | 2666 MiB | – |
| seq_dash EEVEE 1080p (28 f) | 1.00 | **0.37** | 2915 MiB | – |
| seq_dash Cycles OptiX 1080p (28 f) | 8.94 | **7.61** | 3804 MiB | – |

*Total pemakaian GPU, termasuk ±1.4 GB dari aplikasi lain + Blender GUI yang sedang terbuka. Tertinggi 3.8 / 6.1 GB, masih ada ruang.

## Temuan
1. **Untuk adegan GP murni, Cycles tidak menambah apa pun.** EEVEE vs Cycles pada seq_dash: selisih piksel = 0 di frame 1, 14, 28 (GP digambar oleh mesin yang sama, Cycles hanya menelusuri dunia kosong). Biayanya ≈20× lebih lambat.
2. Cycles baru berbeda saat ada dunia 3D (lampu, kabut, partikel). Itu keputusan kreatif nanti, setelah ada dunia DEBT yang nyata (L06/L07).
3. OptiX ≈ CUDA pada adegan GP (7.50 vs 7.67 dtk).
4. EEVEE 1080p dengan banyak lampu bayangan memenuhi shadow pool bawaan (2048) → peringatan bayangan hilang. Perlu dinaikkan (`scene.eevee.shadow_pool_size`) atau lampu dikurangi. Belum diuji.
5. Kamera engine persegi; produksi 16:9 butuh kamera/framing baru (cocok dengan kesenjangan "camera MINIMAL" di G00).
6. Flicker/noise: diperiksa hanya untuk seq_dash (video `work/bench/seq_dash_compare.mp4`, EEVEE kiri vs Cycles kanan). Belum dinilai untuk city/fx dalam gerak.
7. Belum diuji: CPU (perlu izin), Cycles sampel rendah, render panjang (thermal throttling laptop).

## Proyeksi (hitungan, bukan pengukuran)
Film 9 menit. Engine on 2s = gambar unik setengah dari jumlah frame.
| Skenario | Frame dirender | EEVEE 1080p @ 1.8 dtk (beban city) | Cycles OptiX @ 12 dtk |
|---|---|---|---|
| 24 fps on 2s (gaya engine) | 6.480 | ≈3.2 jam | ≈21.6 jam |
| 30 fps penuh (kit) | 16.200 | ≈8.1 jam | ≈54 jam |
Belum termasuk overhead muat adegan per shot (0–15 dtk) dan render ulang.

## Rekomendasi sementara (perlu keputusan Farhan)
EEVEE untuk preview dan kemungkinan besar final. Cycles hanya dipertimbangkan per shot jika dunia 3D-nya jelas lebih bagus, diuji ulang dengan dunia DEBT yang asli.
