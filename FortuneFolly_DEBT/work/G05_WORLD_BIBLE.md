# G05 — Dunia & aset (draf, MENUNGGU PERSETUJUAN Farhan)

Tanggal: 2026-12-13. Keputusan Farhan di awal G05:
1. **Cakupan G05 = peta dunia semua lokasi + 4 lokasi S01 dibangun penuh** (viaduk, eksterior bank, lobby, back office) + tes integrasi Oliver 2D di set. Lokasi lain menyusul (G05b).
2. **Aset 3D diambil jadi, bukan dibangun dari nol dengan kode** ("mending ambil 3d dari pada kosong dari kode awal"). Kode hanya merakit, menskala, mengganti material.
3. Lisensi **CC0 + CC-BY** (CC-BY masuk kredit akhir). Tanpa pembelian. Sumber: Poly Haven (CC0), Poly Pizza (CC0/CC-BY), Sketchfab (hanya CC-BY / CC0; NonCommercial DITOLAK).
4. Urutan: G05 dulu, karakter lain (G04b) sesudahnya.

## Gaya dunia (mengikuti 00_riset/catatan_gaya_miko.md)
- Karakter 2D Grease Pencil (L00–L02 terkunci) di dunia 3D dengan kamera bergerak.
- Dunia boleh lebih detail dari karakter, tetapi harus **tunduk pada karakter**: saturasi sedang, kontras lokal lebih rendah dari wajah karakter, tidak ada tekstur foto yang ramai di belakang kepala.
- Palet: siang lavender pucat (#b9adc9), navy (#1e2033), malam ungu (#2a2550–#4b3f78), senja oranye; praktikal hangat vs kaca korporat dingin (direction/CAMERA_LIGHTING.md).
- Pasca: bloom lembut, vignette, DOF ringan di latar (wajah & teks tetap terbaca).

## Peta lokasi (semua adegan)
| Lokasi | Adegan | Alasan cerita | G05 |
|---|---|---|---|
| Viaduk kereta + bagian patah | S01 OP001, S09 | Pembukaan "kekuatan dipinjam"; kembali di klimaks evakuasi | **dibangun** |
| Eksterior/fasad bank + iklan BORROW YOUR SUPERPOWER | S01 OP003, S04 | Antrean peminjam; kemudian wajah Oliver mengganti billboard | **dibangun** |
| Lobby bank | S01 OP004–OP008, S03, S08, S12 | Rumah Oliver sebagai petugas kebersihan; awal & akhir film di bingkai yang sama | **dibangun** |
| Back office (log transfer) | S01 OP006 | Klausul 7.4: pemindahan utang, operator tak terlihat | **dibangun** |
| Apartemen Oliver | S02, S11 | Hidup hemat: kotak makan ditambal, lampu praktikal | G05b |
| Koridor servis, ruang istirahat, lift servis, toilet | S02 (kilas balik), S03 | Dunia "di belakang layar" bank, tempat Oliver tak terlihat | G05b |
| Jalan menanjak | S04 | Penyelamatan anak-anak di depan kamera ponsel | G05b |
| Kantor eksekutif (Ledger) | S04, S08 | Ruang kosong, pemandangan kota, kuasa lewat arsitektur | G05b |
| Atap bank | S05 | Victoria menunjukkan kontrak saat senja | G05b |
| Gunting pita / jembatan foto / ruang loker / pintu gala | S06 | Montase tugas hero wajib | G05b |
| Arsip bawah tanah | S07 | Bukti 41 pinjaman dipindahkan | G05b |
| Ruang Resolution Board (abstrak) | S10 | Pengawas independen fiktif | G05b |
| Ruang rapat bank / aula sekolah / kota | S11 | Penguraian utang | G05b |

## Peta kejadian S01 (event map) & zona kerumunan
| Shot | Lokasi | Yang bergerak (latar) | Reaksi terhadap kejadian yang SAMA |
|---|---|---|---|
| OP001 | Viaduk | kereta meluncur, penumpang berpegangan, Victoria menahan | penumpang menahan napas serentak, lalu bersorak |
| OP003 | Eksterior bank | antrean di bawah iklan, lalu lintas lajur, pintu berputar, spanduk tertiup angin | — |
| OP004–005 | Lobby | antrean, teller, satpam, pelanggan mengangkat koper (levitasi) | antrean bergumam; pelanggan menyuruh Oliver minggir |
| OP006 | Back office | layar log, kursor, cahaya monitor | operator tak terlihat |
| OP007–008 | Lobby | kertas naik dulu, lalu kunci, lalu tetes kopi (benda berat telat) | orang terdekat bereaksi berurutan dari Oliver keluar |

Zona kerumunan lobby: (1) antrean (figuran dekat, tugas jelas: menunggu, cek ponsel), (2) meja teller, (3) pintu & satpam, (4) latar jauh (loop murah, stagger deterministik).

## Aset (diisi saat diimpor; lisensi dicatat per model di `g05/ASSET_MANIFEST_G05.json`)
Lihat manifest.
