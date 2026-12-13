# G04b — Pemeran pendukung: Victoria, Ledger, June, Nell (draf, MENUNGGU PERSETUJUAN Farhan)

Tanggal: 2026-12-13. Lanjutan G04 (disetujui revisi 3, gaya C). Urutan sesuai keputusan Farhan: G05 dulu, lalu G04b.

## Cara dibuat
- `g04b/cast_geo.py`: satu generator untuk 4 tokoh. **Mengimpor** mesin L01 (`char_geo.py`) dan `g04/oliver_geo.py` (proyeksi kepala 1.5x, shading gaya C, `finish_rim`) — tidak menyalin, tidak mengubah. Validator memeriksa engine & `oliver_geo.py` tidak berubah.
- Proporsi per tokoh lewat skala badan/kepala di proyeksi (`CView.pr`); telapak kaki tidak ikut skala supaya klip IK tetap menapak.
- Semua tokoh punya **22 grup rig yang sama dengan Oliver** → engine L03 `rig_anim.py` menggerakkan mereka tanpa perubahan. Grup gerak sekunder `scarf_tail` dipakai untuk syal (Victoria), dasi (Ledger), tali ID (June), peluit (Nell); `hair_back` untuk ekor kuda Victoria; `coat_back` untuk jubah Victoria.
- Tanpa aset pihak ketiga; lambang HALDEN CROWN fiktif dari naskah.

## Tipe badan (Farhan: "bentuk tubuhnya sama semua ya?" → lembar contoh → pilih)
Versi pertama hanya menarik badan Oliver (lebih lebar/tinggi) — siluet masih sama. Sekarang ada sistem tipe badan sungguhan di `cast_geo.py` (`BODY_TYPES`): lebar bahu, pinggang, pinggul, perut maju, tebal lengan/kaki, panjang kaki, bungkuk. Rig 22 tulang tetap sama.
- Lembar contoh 8 tipe (kepala & baju Oliver, depan + samping): `g04b/review/G04b_contoh_tipe_badan.png`.
- **Pilihan Farhan:** Victoria **atletis**, Ledger **kurus**, June **gendut/montok**, Nell **kekar/gempal**. Oliver tetap sedang.

## Desain (peran diambil persis dari `story/SCRIPT_TIMED_EN.json`)
| Tokoh | Siluet & kostum | Ekspresi kunci |
|---|---|---|
| VICTORIA | pakaian terbang ungu sponsor, chevron + mahkota emas, jubah pendek, ekor kuda tembaga, sarung tangan & bot navy, **gelang tagihan besar** kiri (OP002) | public_smile, smile_falters, exhausted, clipped |
| LEDGER | tertinggi; jas arang, dasi merah anggur, saputangan saku, **manset putih + kancing manset emas** (kebiasaan merapikan manset S04/S08), rambut perak disisir | calm, polite_smile, control_slips, cold |
| JUNE | lebih pendek & berisi; **seragam kebersihan sama dengan Oliver**, uban keriting + bando teal, kacamata baca, blus mustard, **clicker** di sabuk (S10) | knowing, deadpan, singing, counting |
| NELL | kondektur: topi mahkota datar + pita & lencana emas, rompi oranye reflektif, radio bahu, peluit, bintik pipi | alarm, shouting, focused, relief |

Iterasi yang sudah saya perbaiki sendiri sebelum lapor: rambut Victoria/Ledger dulu tampak seperti helm (garis rambut lurus) → garis rambut melengkung; June dulu kain kepala (terbaca seperti topi chef/baseball) → uban keriting + bando; topi Nell terlalu tinggi; jubah Victoria tak terlihat; mulut senyum publik Victoria dulu bentuk "O" → bentuk D bergigi; ujung kaki June & Nell menembus lantai 4.7 px saat jalan → telapak tidak ikut skala badan.

## Bukti
| Bukti | File |
|---|---|
| Lembar desain per tokoh (3 sudut, palet, catatan, ekspresi, uji rig) | `g04b/review/G04b_<tokoh>_lembar_desain.png` |
| Barisan 5 pemeran skala sama (Oliver + 4) | `g04b/review/G04b_barisan_pemeran.png` |
| Contoh 8 tipe badan | `g04b/review/G04b_contoh_tipe_badan.png` |
| Uji gerak: klip `walk_side` Oliver di rig tiap tokoh (engine L03) | `g04b/out/rev_<tokoh>/walk_side.mp4`, `_kontak.png`, `_onion.png`; PNG per gambar di `g04b/out/frames/walk_<tokoh>/` |
| Klip akting khas tokoh (engine L03, rig 40°, on 2s @24): `victoria_public_wave` 60 gbr, `ledger_cuff` 48, `june_count` 56, `nell_shout` 48 | `g04b/review/<klip>.mp4`, `_kontak.png`, `_onion.png`; PNG per gambar `g04b/out/frames/<klip>/`; data klip `g04b/clips/` dari `g04b/make_clips_cast.py` |
| Rig 40°/90°, sudut, ekspresi (JSON) | `g04b/out/<tokoh>_rig_40.json`, `_rig_90.json`, `_views.json`, `_expr.json` |
| Manifest SHA256 | `g04b/ASSET_MANIFEST_G04B.json` |

Pipeline ulang: `bash work/g04b/run_g04b.sh` (maks 2 Blender paralel, RAM 16 GB). Validator: `python work/g04b/validate_g04b.py` → **53 PASS, 0 FAIL** (G00–G05 tak berubah, 8 rig × 22 tulang, jalan: kaki tidak menembus lantai ≤3.7 px, 4 klip akting: semua target kaki & lengan terjangkau + kaki di lantai 2.7 px + MP4/kontak ada, gaya C diwarisi, generator & klip deterministik, engine utuh).

## Klip akting (setelah "lanjut")
| Klip | Adegan | Isi gerak |
|---|---|---|
| `victoria_public_wave` | OP002 "her smile falters" | antisipasi → lambaian publik 2 siklus (tangan tertinggal 1 gambar) → gelang berbunyi (30) → menunduk lihat gelang (38) → bahu turun, helaan napas |
| `ledger_cuff` | S04/S08 "He straightens his cuff" | lirik → tangan dekat angkat manset → dua tarikan pendek (22, 26) → dagu naik, kendali kembali |
| `june_count` | S10 "Forty-three. That's everyone." | clicker diangkat → 6 hitungan (38–43) dengan sentakan ibu jari + angguk → kepala naik "that's everyone" |
| `nell_shout` | S10 "Power's cut. Brakes are on reserve!" | tarik napas ke belakang → condong maju + menunjuk dengan overshoot → teriak dengan getar kecil → napas berat |

Perbaikan yang saya temukan sendiri dari lembar kontak sebelum lapor:
- Di sudut 3/4, lengan **R adalah lengan jauh** (digambar di balik badan). Nell dulu menunjuk dari balik rompi, June memegang clicker di balik perut, Ledger dengan tangan yang salah → aksi utama dipindah ke lengan dekat L.
- Target manset Ledger dulu di luar jangkauan lengan (IK dipaksa diam-diam) → target dipindah, dan `make_clips_cast.py` sekarang mencatat target lengan yang tak sampai (validator menolak).
- Radio Nell ada di bahu kiri, jadi tak bisa diraih tangan kiri sendiri → lengan jauh diganti ayunan penyeimbang ke belakang.
- Ekor kuda Victoria hilang ke balik kepala saat menunduk (pegas L03 menariknya) → gravitasi pegas rambut & jubah diperlemah lewat `spring_override` di data klip. Mesin tidak diubah.

## Batasan (jujur)
- Klip akting baru di sudut 3/4 (40°). Sudut lain dan transisi antarklip belum.
- Pegas L03 (rambut, jubah, dasi) sudah ikut bergerak di klip, tetapi belum disetel per tokoh selain Victoria.
- Wajah di klip tetap netral (ganti ekspresi per gambar = L04, sama seperti Oliver). Mulut Nell belum terbuka saat teriak.
- Tarikan manset Ledger halus; tangan jauhnya sebagian tertutup badan (wajar di 3/4).
- Belum diletakkan di set G05; belum ada suara.
