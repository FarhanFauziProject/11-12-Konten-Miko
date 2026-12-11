# Laporan teknis netral — Character Lab: Original Character Universe

Tanggal: 11 Desember 2026 · Branch: `claude/lab-original-character-universe` · Status: **eksplorasi selesai, menunggu pilihan Farhan. Tidak ada pemenang yang dipilih.**

## 1. Yang dikerjakan
- 10 konsep DNA visual: PEG, DROP, DOMINO, LANTERN, PIN-PUPPET, BINOCULAR, SOCK, THUMBPRINT, PEBBLE STACK, BRUSHSTROKE.
- Setiap konsep memakai roster yang **sama**: pria dewasa, wanita dewasa, lansia, anak, warga tinggi kurus, warga gemuk; turnaround depan / 3/4 / samping / belakang; 6 ekspresi (Netral, Senang, Marah, Sedih, Kaget, Licik) dengan pose tubuh; 6 kostum (beskap + blangkon, kebaya + sanggul, jas 1900-an, blazer + hijab, kostum bola #10, kaos + jins); 6 pemeran pendukung + 16 warga latar; cast tiga orang untuk 5 genre (sejarah, bisnis, komedi, sepak bola, modern).
- Semua still karakter dirender **di dalam Ricks Core**: set casino jagger-scratch, cahaya `casino` (frame 1100), bayangan, ink pass, grade, vignette, DOF. Tidak ada environment baru. Lembar siluet adalah satu-satunya gambar 2D tanpa engine (alpha karakter yang diisi hitam).

## 2. Perubahan engine (disetujui terbatas)
- Ditambahkan di akhir `projects/jagger-scratch/web/main.js`: `window.renderLabStill(spec)` dan `window.labCamAt(f)`. Murni tambahan; `drawFrame()` dan `window.renderFrame()` tidak diubah satu karakter pun.
- Tidak diubah: CLAUDE.md, RULEBOOK.md, `characters/rick.js`, set, cahaya, shader, tekstur, kamera/animasi/VFX produksi, paket render `projects/jagger-scratch/Claude/`.
- Golden Master: `525ce34` (G8b) dan `6e74229` (G9) di branch `claude/new-session-cglb6w`, tidak disentuh. Tag `golden-master-G8/G9` dibuat lokal, tetapi **push tag ditolak proxy (HTTP 403)**, sehingga tag belum ada di GitHub. Bisa di-push dari laptop: `git push origin golden-master-G8 golden-master-G9`.

## 3. Regresi visual
| Uji | Hasil |
|---|---|
| 12 frame produksi (0–2800, termasuk set mill, casino, malam, rumah, kalender, CCTV) sebelum vs sesudah perubahan | **identik piksel** (max diff 0, 0 piksel berubah) |
| 4 frame produksi yang dirender di halaman yang sama **setelah** `renderLabStill()` dipakai | **identik piksel** dengan render normal |
Bukti: `14_engine_regression_before_after.jpg` + `regression_report.json`. Rollback tidak diperlukan.

## 4. Rendering
- Preview di cloud (SwiftShader, mengikuti CLAUDE.md #6: cloud hanya untuk still/preview): 214 still, sekitar 1,6 s per still.
- **Render final di laptop RTX 4050 belum dijalankan** karena laptop tidak terhubung ke sesi ini. `RENDER_LAB.bat` menjalankan job yang sama dengan `--gpu` (flag sama seperti `render_pc.mjs`) dan menulis ke folder baru, jadi tidak ada yang tertimpa.

## 5. Observasi per konsep (netral: kekuatan dan risiko)
| # | Konsep | Terbaca kuat | Risiko yang terlihat |
|---|---|---|---|
| 01 | PEG | Siluet kaki pasak + cincin leher; khas di siluet | Lengan tipis membatasi gestur/pegangan; kain/rok menutupi kaki pasak |
| 02 | DROP | Ujung kepala memberi watak dan terbaca jauh | Topi tinggi menghilangkan ujung; rambut harus mengikuti ujung |
| 03 | DOMINO | Grafis tegas, cocok humor kering/bisnis | Mata pip membatasi ekspresi halus; paling dekat ke kesan geometris |
| 04 | LANTERN | Hangat, nuansa Asia, cahaya dalam | Rusuk mengecil di shot lebar; bibir lentera terbaca seperti kerah |
| 05 | PIN-PUPPET | Sendi paku kuningan khas, cocok sejarah/folklore | Paku hilang di shot lebar; butuh disiplin animasi sendi |
| 06 | BINOCULAR | Wajah sangat terbaca dari jauh | Mata tabung mirip kacamata; tokoh berkacamata sulit dibedakan |
| 07 | SOCK | Mulut boneka kuat untuk komedi dan sinkron bibir | Mata kancing membatasi ekspresi halus; rajutan hilang di jarak jauh |
| 08 | THUMBPRINT | Paling dekat ke manusia; semua genre dan warna kulit | Sidik jari nyaris tak terlihat di shot lebar |
| 09 | PEBBLE STACK | Komedi keseimbangan; tubuh gemuk/tinggi jelas | Kostum rumit terlihat seperti pakaian di atas telur |
| 10 | BRUSHSTROKE | Paling "lukisan", menonjol | Garis kuas berbeda dari ink set; garis tipis menipis di resolusi kecil |

## 6. Keterbatasan yang jujur
- Brief "Original Character Universe" dan "Additional Art Direction Gate" dari percakapan sebelumnya **tidak ada di repo maupun di sesi ini**. Eksplorasi mengikuti pesan persetujuan ini; aturan Gate yang belum tercakup perlu dicek ulang terhadap brief asli.
- Karakter masih berupa kartu 2D statis (sesuai aturan engine: hanya karakter yang 2D). Belum ada rig animasi, lip-sync, atau uji gerak.
- Kostum dan rambut berasal dari satu library bersama, jadi perbedaan antarkonsep ada di kepala, wajah, badan, tungkai, tekstur dan tinta, bukan di kostum.
- Ekspresi memakai pose lengan; pada beberapa pasangan close-up, tangan yang melambai menyentuh tokoh sebelahnya.
- Kerumunan disusun dari tiga posisi kamera paralel, sehingga ada sambungan kecil di antara ketiga panel.

## 7. Berhenti
Sesuai instruksi: tidak ada video, VO, atau animasi panjang, dan tidak ada pemilihan pemenang. Menunggu persetujuan dan pilihan desain dari Farhan sebelum sistem karakter permanen dikembangkan.
