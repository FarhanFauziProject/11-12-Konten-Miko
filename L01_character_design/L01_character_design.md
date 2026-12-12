# L01 — Character Design (diajukan untuk dikunci)

Dibuat di atas L00 yang sudah dikunci (palet, tebal garis, shading 3 tone, cahaya kiri atas).

## Cara dibuat
- `char_geo.py`: karakter didefinisikan sebagai penampang elips 3D (kepala, rambut, badan, rompi, mantel, kaki, bot), lalu diputar 0° / 40° / 90° dan diproyeksi jadi bentuk 2D datar. Hasilnya, ketiga sudut konsisten secara otomatis.
- Shading cel dihitung dengan shapely: bayangan = bentuk dikurangi salinannya yang digeser ke arah cahaya. Ditambah bayangan jatuh rambut→wajah dan kepala→leher.
- `tools/gp_from_json.py`: semua bentuk digambar sebagai stroke + fill **Grease Pencil** di Blender 5.3.1, lalu dirender dengan Eevee.

## Proporsi (satuan karakter, tinggi 2.0)
| Ukuran | Nilai |
|---|---|
| Tinggi total (tanpa rambut) | 1.965 |
| Tinggi kepala (dagu–ubun) | 0.343 → **≈5.8 kepala** |
| Lebar bahu | 0.41 (≈2.0 lebar kepala) |
| Pinggang | z 1.06–1.16 |
| Lutut | z 0.52 |
| Ujung mantel | z ≈0.22–0.30 (betis), robekan 0.02–0.10 |
| Puncak bot | z 0.435 |

## Kepala & mata
- Kepala lonjong dengan dagu runcing ke depan.
- Mata almond emas: kelopak atas tebal dengan sapuan di ujung luar, iris tinggi dengan tone gelap di atas, pupil lonjong, 1 titik highlight.
- Alis tipis abu-ungu (warna rambut). Mulut garis tipis netral.
- Mata **kiri** tertutup poni. Di tampak 3/4 dan samping, mata kiri tidak digambar.

## Rambut — 16 gumpalan + 2 antena
- Lapisan belakang: 3 per sisi + 1 tengah sebahu.
- Lapisan depan: pembingkai wajah 2, duri samping 2, poni 4, jambul 1.
- Tiap gumpalan: 3 tone (dasar #E9E7F2 / bayangan #A9A3C4 / highlight putih) + 2 garis helai abu-ungu.

## Kostum (urutan lapisan)
kaos hitam → kalung taring → rompi abu (V-neck, jahitan tengah) → 2 tali silang + cincin logam → sabuk ganda + 2 gesper → 2 kantong (pinggul kiri, belakang kanan) → rantai pendek → celana kargo (kantong paha) → pelindung lutut → bot bertali → mantel (dalam merah tua, kerah balik merah, ujung robek organik) → kerah tinggi → syal merah melilit + simpul + 2 ekor.

## Asimetri (pegangan untuk animator)
| Kanan karakter (kiri layar di tampak depan) | Kiri karakter |
|---|---|
| Lengan mantel penuh + manset gesper | Lengan digulung ke siku |
| Ban lengan merah tua + simbol "gerhana retak" (original) | Perban 5 lilitan di lengan bawah |
| Anting hoop + liontin | Poni menutup mata |

## Garis — koreksi angka
Radius GP sesuai kunci L00 (0.011 / 0.007 / 0.004 / 0.0035). Setelah diukur di render, garis luar ternyata **±10 px di 1080p** (karakter setinggi ±860 px), bukan ±5 px seperti perkiraan di dokumen L00. Radiusnya tidak diubah. Ketebalan ini mendekati garis Miko (±8 px di 1080p).

## Kelemahan yang sudah diketahui (perlu keputusan sebelum dikunci)
1. Puncak rambut masih terlihat seperti "topi" datar di tampak samping dan 3/4.
2. Tampak samping: wajah hampir tertutup rambut, sehingga profil hidung dan dagu kurang terbaca.
3. Rantai dan 2 kantong sabuk nyaris tertutup panel mantel di tampak depan.
4. Ekor syal di tampak depan tersembunyi di belakang badan (terlihat di 3/4 dan samping).

## File
- `L01_lembar_karakter.png` — lembar 4K berlabel (depan / 3/4 / samping + daftar kostum + skala kepala)
- `L01_detail.png` — crop detail kepala, rompi/sabuk, lengan, lutut/bot
- `L01_lembar_karakter_alpha_4k.png` — render GP transparan
- `l01_views.json` — geometri hasil proyeksi (input Blender)
