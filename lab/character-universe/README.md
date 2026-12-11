# Character Lab — Original Character Universe (eksperimen)

Lab ini menguji 10 konsep identitas karakter orisinal di dalam **Ricks Core yang sudah ada**, tanpa mengubah engine.
Bukan engine baru, bukan Character Studio, bukan produksi video. Tidak ada pemenang yang dipilih di sini.

## Batas yang dijaga
- Golden Master: commit `525ce34` (G8b) dan `6e74229` (G9) di branch `claude/new-session-cglb6w`, ditag lokal
  `golden-master-G8` / `golden-master-G9`. Branch itu tidak disentuh. Semua kerja lab ada di `claude/lab-original-character-universe`.
- Satu-satunya perubahan engine: blok tambahan di akhir `projects/jagger-scratch/web/main.js` yang mendefinisikan
  `window.renderLabStill(spec)` dan `window.labCamAt(f)`. `drawFrame()` dan `window.renderFrame()` tidak diubah.
  `renderLabStill` menjalankan urutan pass yang sama (warna → normal/depth → ink + grade → DOF) dengan kartu karakter dari lab.
- Tidak diubah: CLAUDE.md, RULEBOOK.md, set, cahaya, bayangan, shader, tekstur, kamera produksi, animasi, VFX, pipeline,
  karakter Ricks (`characters/rick.js`), paket render Jagger (`projects/jagger-scratch/Claude/`).
- Bukti regresi: `regression.py` (sebelum vs sesudah, dan frame produksi yang dirender setelah lab dipakai di halaman yang sama).

## Isi
| File | Fungsi |
|---|---|
| `rig.js` | Rig 2D bersama untuk kartu karakter (ruang 600×1000 seperti kartu engine): proporsi per usia/tubuh, pose per ekspresi, 4 sudut pandang, kostum, rambut/hijab, topi, aksesori |
| `concepts.js` | 10 DNA visual: bentuk kepala, tekstur, gaya wajah, badan, tungkai, tinta |
| `cast.js` | Roster yang SAMA untuk semua konsep (keluarga, turnaround, ekspresi, kostum, cast per genre, kerumunan) |
| `index.html` + `lab.js` | Halaman lab: memuat `main.js` produksi lalu memanggil `renderLabStill()` |
| `flat.html` | Halaman 2D tanpa engine, hanya untuk lembar siluet |
| `shoot.mjs` | Driver still (cloud: SwiftShader; laptop: `--gpu`) |
| `plans/full.mjs`, `plans/sil.mjs` | Daftar job render |
| `compose.py` | Menyusun lembar konsep, lineup, siluet, preview kostum/keluarga |
| `regression.py` | Lembar dan laporan regresi engine |
| `RENDER_LAB.bat` | Render ulang semua still di laptop (RTX 4050) |

## Panggung
Semua konsep difoto di tempat yang sama: lorong casino di depan TABLE 2 pada dunia jagger-scratch, cahaya `casino`
(frame 1100), ink, grade, vignette dan DOF engine. Kamera memakai rig kamera engine (posisi/look/fov) dengan tiga jarak
tetap (pasangan, trio, wajah) yang sama untuk semua konsep.

## Menjalankan di laptop
Klik dua kali `RENDER_LAB.bat`. Hasil masuk folder baru `laptop_render_XXXX\sheets` (tidak menimpa hasil lama).
