# G13 — Judul & thumbnail (DRAF)

## Lihat
- `g13/preview/G13_title_card.png` (1920×1080) dan `G13_title_card.mp4` (3 dtk, fade).
  - Isi: "DEBT" / "THE TRILLION-DOLLAR JANITOR" di atas kota OP001 yang diburamkan.
  - Judul diambil dari naskah.
- Dua pilihan thumbnail 1280×720, ukurannya di bawah batas YouTube 2 MB:
  - **A** `G13_thumbnail_A.png`: Oliver ketakutan, pel mulai melayang, tulisan "HIS BALANCE: $999,999,999,999" (OP008).
  - **B** `G13_thumbnail_B.png`: Victoria lelah, tulisan "SHE SAVED THEM. RESCUE FEE: $48K" (OP002).
- `G13_thumb_kecil.png`: kedua thumbnail di ukuran 320×180 (seukuran daftar YouTube di HP). Keduanya masih terbaca.

Semua gambar diambil dari render 1080p profil final (benchmark G12), bukan dari preview 50%.
Teks yang muncul di layar memakai bahasa Inggris (untuk penonton). Angka di thumbnail sama persis dengan yang muncul di film, jadi tidak menyesatkan.

## Keputusan Farhan
1. Pilih thumbnail A atau B, atau minta revisi.
2. Kartu judul diletakkan di mana: sesudah potong hitam OP008 (film jadi 33 dtk) atau di awal S02. Tidak ditempel ke opening 30 dtk, karena timing sudah dikunci di G09.

## Batasan
- Font Arial / Arial Black (font Windows). Ini aman untuk gambar statis. Kalau mau logo khas, perlu desain atau font berlisensi (gratis: OFL Google Fonts).
- Belum ada logo atau tipografi khas. Ini masih kartu judul sederhana.

## Bangun ulang
1. `python g13/title_g13.py`
2. `python g13/validate_g13.py`
