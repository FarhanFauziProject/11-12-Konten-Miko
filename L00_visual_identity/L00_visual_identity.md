# L00 — Visual Identity (diajukan untuk dikunci)

Dasar: riset di `../00_riset/catatan_gaya_miko.md`. Karakter tes ini ORIGINAL: bukan karakter Miko, bukan karakter anime yang sudah ada.

## A. Pilar gaya (5 aturan yang tidak boleh dilanggar)
1. **2D murni di Grease Pencil.** Tidak ada mesh 3D untuk karakter.
2. **Garis tinta hitam ujung bulat.** Garis luar tebal, garis detail dalam tipis.
3. **Cel shading 3 tone keras** (dasar, bayangan, highlight tajam) + rim light. Tanpa gradasi.
4. **Siluet harus terbaca dalam hitam pekat**: rambut runcing, mantel robek, 2 ekor syal.
5. **Semua kain dan rambut punya gerak sekunder** (pembeda dari Miko yang kaku).

## B. Aturan garis (Blender GP, kamera ortho, tinggi karakter = 2,0 unit)
| Jenis garis | Radius GP | Kira-kira di 1080p (karakter setinggi 900 px) | Warna |
|---|---|---|---|
| Garis luar siluet | 0,0110 | ±5 px | #111014 |
| Garis bagian (pisah lengan/kerah/kantong) | 0,0070 | ±3 px | #111014 |
| Detail dalam (lipatan, jahitan, tali) | 0,0040 | ±2 px | #111014 |
| Garis helai rambut | 0,0035 | ±1,5 px | abu-ungu terang (bukan hitam) |
| Ujung garis | bulat, tidak di-taper kecuali ujung rambut & robekan mantel | | |

## C. Aturan shading
- Cahaya utama dari **kiri atas depan**. Bayangan jatuh ke kanan bawah setiap bentuk.
- Tone: **dasar → bayangan (±35% lebih gelap, hue digeser ke ungu) → highlight (goresan tajam, hanya rambut/logam/kulit mengkilap)**.
- Rim light: garis tipis warna dingin di sisi kanan siluet saat di adegan malam.
- Glow mata emas: hanya di pose siap serang; 2 lapis (inti terang + halo transparan).

## D. Palet terkunci
| Bagian | Dasar | Bayangan | Highlight |
|---|---|---|---|
| Rambut perak | #E9E7F2 | #A9A3C4 | #FFFFFF |
| Kulit | #F2D9C4 | #D2A68F | #FFF1E6 |
| Mantel hitam | #22212B | #141319 | #4A4860 |
| Lapisan dalam mantel (merah tua) | #6E1621 | #470C15 | #9A2A36 |
| Rompi abu tempur | #6B6F78 | #474A52 | #9A9EA8 |
| Kaos hitam | #1B1B22 | #101015 | — |
| Celana kargo | #3A3B33 | #26271F | #55574B |
| Sepatu bot | #2B2321 | #1A1514 | #4D403C |
| Syal merah | #C8222E | #8C1520 | #F0555F |
| Logam (gesper, rantai, anting) | #B9B6C2 | #77748A | #FFFFFF |
| Perban | #E8E2D3 | #BDB4A0 | — |
| Mata emas (glow) | #FFC53D | #D98A00 | #FFF6C9 |
| Garis tinta | #111014 | | |

## E. Timing (dikunci di L00, dirinci di L03)
- Animasi karakter **on 2s (12 fps)** di timeline 24 fps. Kamera & FX boleh on 1s.
- Gerak sekunder telat 1 gambar (2 frame) dari gerak utama; overshoot 1 gambar lalu settle 2–3 gambar.

## F. Referensi
- 5 video Miko (lihat catatan riset) — dipakai HANYA untuk tingkat detail, tebal garis, dan cara shading.
- Frame referensi tidak masuk video, tidak dibagikan, tidak ditiru bentuk karakternya.

## G. Yang dilarang
- Meniru bentuk kepala bulat putih Miko, kacamata ala Gojo, atau karakter anime lain.
- Logo atau simbol yang sudah ada (simbol ban lengan dibuat sendiri di L01).
- Gradasi lembut, tekstur foto, garis yang di-taper acak.

## H. Spesimen
`L00_spesimen_gaya.png` — dirender di Blender 5.3.1 Grease Pencil: palet, 4 tebal garis, tes 3 tone pada gumpalan rambut + lipatan kain + glow mata.
