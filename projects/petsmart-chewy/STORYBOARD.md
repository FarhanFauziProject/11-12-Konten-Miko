# PetSmart × Chewy — World + Storyboard (tahap pra-render)

Status: cast **dibekukan** (`golden-cast-petsmart`, `petsmart-chewy_cast.js` + `cast_sheet.jpg`). Tahap ini hanya membangun
environment + props dan storyboard penuh. **Belum ada scene video yang dirender.**

Format: **16:9, 1920×1080** (long-form YouTube), 30 fps. Engine dan pipeline Ricks yang sama (tinta, DOF, kartu karakter 2D,
dunia 3D toon). `web/main.js` = infrastruktur engine dari template + dunia baru (`web/world.js`).

## 7 set (semua geometri 3D bertinta; hanya karakter yang kartu 2D)
| Set | x | Isi utama | Dipakai di |
|---|---|---|---|
| APT — apartemen Cohen 2011 | −156…−132 | meja + laptop, kasur poodle, rak buku, **dinding 104 surat "NO"** (bertambah per adegan), tumpukan kardus, pintu | Bab 1, penutup |
| WH — gudang situs | −130…−86 | rak palet (kardus + karung), **konveyor bergerak**, meja kemas + **stasiun bunga & lukisan kucing**, papan **BOXES SHIPPED TODAY** (angka hidup), forklift, palet yang tumbuh, pintu gulung bercahaya | Bab 1, 2, 3, 4 |
| STORE — toko raksasa | −72…−30 | lorong DOG/CAT/BIRD/SMALL PETS penuh karung, **dinding akuarium dengan ikan 3D berenang**, piramida biji burung, kasir, troli | Bab 1, 2, 4 |
| LOT — parkiran | −30…14 | fasad bata merah "PET SUPERSTORE" + papan **EST. 1986 · PHOENIX / formerly PetFood Warehouse**, mobil (mode ramai/sepi), **tumbleweed 3D**, tiang lampu, kaktus + bukit gurun | Bab 1, 2, 4 |
| BOARD — ruang rapat | 28…54 | meja panjang, layar grafik (STORE vs WEBSITE, hidup), **tumpukan map LOAN yang tumbuh (0–40) + tangga**, **pintu jebakan "UNRESTRICTED SUBSIDIARY"** (buka/tutup), **peti PET WEBSITE yang terbelah 63,5% / 20% / 16,5%**, skyline kota | Hook, Bab 1–4 |
| EXCH — lantai bursa | 66…114 | balkon + **bel**, 2 layar raksasa (**▲ +59%** hidup), pita ticker berjalan, 5 kios trader + monitor, **160 pita kertas 3D yang jatuh** | Bab 3, 4 |
| STREET — jalan malam (analogi) | 128…172 | 2 rumah, **garasi sepupu** (pintu naik), **mobil merah yang masuk garasi**, **truk derek** yang datang, lampu jalan, bulan; versi siang untuk rumah pelanggan | Bab 1, 2, 3 |

Papan/label dalam dunia (pembawa lelucon/fakta): INVESTORS WHO SAID NO · HANDWRITTEN CARD WITH EVERY BOX · DAYS WITHOUT A LOOSE
HAMSTER: 212 · FISH TANKS TALLER THAN YOUR CAR · EST. 1986 PHOENIX · PARKING — PLENTY OF IT · DEBT · MEETING IN PROGRESS — PLEASE DO
NOT MENTION THE DEBT · UNRESTRICTED SUBSIDIARY · COUSIN'S GARAGE · TOW · ALL TRADES FINAL — NO REFUNDS ON REGRET · TODAY: PET WEBSITE IPO.
Tanpa logo merek asli.

## Storyboard
- `web/storyboard.js` = **112 panel** (satu panel = satu komposisi), ±4,2 menit. Tiap panel: teks VO, aksi cerita, gerak kamera /
  transisi, posisi aktor, keadaan dunia.
- Lembar: `storyboard/storyboard_01..10.jpg` (12 panel per halaman). Still tiap panel: `storyboard/panels/`.
- **Timing masih perkiraan** (3,7 kata/detik). Setelah VO dibuat: `tools/timing.py` → words.json → awal tiap panel disinkron ke kata.
- Cek framing otomatis tiap panel (`node board_shoot.mjs <dir> all --check`): wajah di dalam frame, tidak tertutup objek, ukuran
  wajah, kamera di dalam set. Panel lebar/makro yang disengaja ditandai `wide` / `macro`.

## Belum (sengaja, tahap berikut)
- VO ElevenLabs (menunggu kuota reset, suara Alex — perlu OK).
- story.js produksi (gerak per frame, ≥4 lapis gerak, kamera bergerak terus) dari panel ini + timing VO; lalu camsolve/qa_frames,
  qa_motion, readability gate, musik/SFX, render di PC.
- Detail pass set vs referensi Celyxi/Ricks (RULEBOOK §49) sebelum render: kepadatan clutter, hewan hidup di toko (burung,
  hamster), kerumunan pembeli/trader yang lebih padat.
- Props FX 3D yang disebut di panel tapi belum dimodelkan: semburan kopi, tetes keringat, ngengat dari saku, amplop terbang,
  aliran uang naik, lampu ide, stempel APPROVED, timbangan miring, tiga peti "×3" di bursa.
