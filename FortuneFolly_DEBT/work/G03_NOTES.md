# G03 — Skenario bertimer 9 menit (revisi 2, DISETUJUI Farhan 2026-12-13)

Tanggal: 2026-12-13. File:
- `story/SCRIPT_TIMED_EN.json`: sumber utama (timecode, frame, pembicara, dialog, aksi, teks layar, SFX, plus want/obstacle/turn/setup/payoff/klaim keuangan/end-state per adegan)
- `story/SCREENPLAY_EN.md`: versi baca
- `work/g03/build_script.py`: sumber teks + validator. Edit di sini, lalu jalankan ulang; jangan edit JSON/MD dengan tangan

File yang di-hash G02 (`BEAT_TIMELINE.json`, `STORY_BIBLE.md`, `WORLD_RULES.md`, `TREATMENTS.md`) **tidak diubah**.

## Cek otomatis (lulus)
| Cek | Hasil |
|---|---|
| Durasi | 540 dtk tepat = 12.960 frame @24. 12 adegan bersambung, batas waktunya sama persis dengan BEAT_TIMELINE |
| S01 vs `opening/SHOT_LIST.json` | 8 shot OP001–OP008, waktu & dialog cocok |
| Kata terucap | **519** (plafon 900–1200). Sengaja hemat: film visual, aksi diam diberi ruang |
| Kecepatan bicara | Tidak ada baris > 3 kata/dtk; tidak ada dialog bertumpuk |
| Pembicara | Semua terdaftar di daftar tokoh |

Timing masih perkiraan sebelum rekaman scratch read (sesuai SCREENPLAY_GUIDE).

## Ringkasan per adegan
| # | Waktu | Inti | Klaim G01 |
|---|---|---|---|
| S01 | 0:00–0:30 | Opening apa adanya (720 frame) | C02, C05 |
| S02 | 0:30–1:15 | Apartemen; telepon sengketa "currently unavailable"; flashback tablet "staff records" hal. 212 = Klausul 7.4; Oliver dipilih karena catatannya bersih; gelang kekuatan tiba | C39 |
| S03 | 1:15–2:00 | Pel, kopi, lift; June curiga; tiap pakai: OVER LIMIT — DUE NOW lalu **PAID — INTERNAL** (Oliver tidak sadar) | C05 |
| S04 | 2:00–2:45 | Truk mundur (lisensi daya habis); viral; Ledger: *"He's our largest asset. Polish him."*; billboard diganti wajah Oliver; penutup: Oliver di trotoar depan bank, di bawah billboard (tanpa halte) | C01 |
| S05 | 2:45–3:35 | Victoria memperlihatkan 4 baris ledger (pokok / bunga harian kapitalisasi bulanan / fee due now / paid internal); **covenant $1T ditanam**; jam berdetak: kapitalisasi tanggal 1 = 11 hari | C03, C05–C07 |
| S06 | 3:35–4:25 | Shift wajib; pembayaran Victoria habis ke fee & bunga, pokok tidak turun; Victoria vs pertunjukan keponakannya (Pip); menolak shift = denda jatuh tempo → default; Oliver menggantikan shift Victoria untuk melacak siapa yang membayar | C04 |
| S07 | 4:25–5:10 | Arsip malam (kunci petugas kebersihan); portofolio H-9: 41 pinjaman macet direklasifikasi **lancar**, dipindah ke STAFF 0417, "eligible as collateral, keep current", ditandatangani L.; daftar 41 peminjam asli: ditandai lunas, saldo $0, kekuatan padam, tidak diberi tahu; chime membongkar posisi Oliver; June jadi pengalih | C24, C09 |
| S08 | 5:10–6:05 | Ledger: pinjaman dijaminkan ke pemberi dana bank; default = pendanaan berhenti siang itu; rekening otoritas transit jauh di atas batas dijamin, 9.000 gaji; penabung kecil aman; mulai rush media sosial; dashboard Ledger: penarikan naik, rekening servicing internal turun | C11, C16, C22, C23, C42 |
| S09 | 6:05–6:50 | Viaduk (callback OP001); kereta mati karena "funding review"; evakuasi oleh pekerja biasa; Oliver **Confirm** biaya $2,100,000,000 → PAID — INTERNAL: DECLINED karena rekening servicing internal $0 (terkuras rush S08) → DEFAULT IN 72:00:00 | C22, C23 |
| S10 | 6:50–7:45 | Dewan Resolusi fiktif abstrak; bukti dari arsip; Oliver minta unwind terang-terangan: pemilik rugi duluan, gaji & kereta dilindungi, kontrak berhuruf besar; pemilik "didengar, tanpa veto"; Victoria minta ikut diturunkan | C21, C25, C45 |
| S11 | 7:45–8:30 | Ekuitas pemilik dihapus duluan; H-9: transfer dibatalkan, 41 peminjam asli diberi tahu, pinjaman mereka direstrukturisasi di bawah pengawasan (beberapa mantan hero membuka surat yang sama); Ledger serahkan lencana; kekuatan Oliver turun bertahap (sekali melayang 2 cm saat melewati tier flight); "NOTED ON CREDIT FILE"; Victoria hadir di pertunjukan Pip | C21, C25, C26, C28 |
| S12 | 8:30–9:00 | Pel jatuh, dipungut dengan tangan; Victoria menahan pintu tanpa terbang; "Cash?" "Always."; chime absen; end card disclaimer | – |

## Cara revisi Farhan diterapkan
- **Motif Ledger** (lancar + bisa dijaminkan): reklasifikasi PERFORMING + memo "eligible as collateral" (S07), penjelasan Ledger (S08).
- **Ancaman gagal bayar**: layanan kota beku (S09), pendanaan bank putus (S08), rush media sosial (S08 → reda di S10), simpanan besar bisnis (rekening otoritas transit, S08). Deposan kecil aman (S08, S10, S11).
- **$1T ditanam di S05**; layar "OVER LIMIT" dipakai konsisten (S03, S04, S06, S09).
- Kota fiktif berdolar: kota/bank bernama Halden / Halden Crown. Tidak ada nama lembaga nyata. Pengawas = "Resolution Board" abstrak (siluet di balik kaca buram).

## Penemuan (disetujui Farhan 2026-12-13; nama kondektur diganti menjadi Nell)
1. **PAID — INTERNAL**: Ledger diam-diam membayar tagihan Oliver yang jatuh tempo supaya pinjamannya tetap tampak lancar. Ini mesin misteri S03→S09.
2. **Persetujuan semu**: Klausul 7.4 diterima lewat tombol "acknowledge" di formulir staf (hal. 212). Tetap jelas fiktif dan jadi bukti penyalahgunaan di S10.
3. **Masa tenggang 72 jam** sebelum default (S09). Fiktif, supaya S10 sempat terjadi.
4. **Interpretasi batas $1T**: saldo tidak pernah mencapai $1T; setiap tagihan baru langsung jatuh tempo (`DECISIONS` §G01.3).
5. Akhir Ledger: dicopot dan menyerahkan lencana, tidak ditangkap. Tidak ada penjahat yang meledak.
6. Victoria ikut melepas kekuatannya (S10–S12).
7. Nama baru: Halden / Halden Crown, June, Nell (kondektur), Pip. **Belum dicek bentrok merek dagang.**

## Dampak produksi (perlu diingat untuk G04+)
- Tokoh berbicara: Oliver, Victoria, Ledger, June, Nell, Chair (siluet), plus figuran bersuara (customer, assistant, kid, PR aide, reporter, anchor, bank system, clerk).
- Lokasi: viaduk, eksterior bank, lobby, back office, apartemen, koridor/ruang istirahat/lift/toilet, jalan menanjak, kantor eksekutif, rooftop, ruang loker/gala, arsip, ruang Dewan, auditorium sekolah, tangga gedung. Bisa dikurangi dengan memakai ulang set bank.
- Engine saat ini baru punya 1 karakter (karakter tes) dan belum punya wajah, prop, dunia, maupun kamera bergerak (G00 §3).

## Revisi 2 (2026-12-13, permintaan Farhan)
1. **Nasib 41 hero**: S07 menambah insert `ORIGINAL BORROWERS (41): MARKED SETTLED — BALANCE $0 — POWERS LAPSED — BORROWER NOT INFORMED` (280–284 dtk; insert Klausul 7.4 digeser ke 284–287). S11 sekarang berbunyi `PORTFOLIO H-9: TRANSFER REVERSED — 41 BORROWERS NOTIFIED — LOANS RESTRUCTURED UNDER SUPERVISION`, dan beberapa mantan hero dari daftar S07 terlihat membuka surat yang sama.
2. **Kenapa PAID — INTERNAL ditolak**: S08 menanam dashboard Ledger (`WITHDRAWALS TODAY ↑`, `INTERNAL SERVICING ACCOUNT ↓`) saat rush dimulai. S09 menampilkan `PAID — INTERNAL: DECLINED — INTERNAL SERVICING ACCOUNT: INSUFFICIENT FUNDS`, dan di kantor Ledger `INTERNAL SERVICING ACCOUNT $0.00, drained by the run`.
3. **Nama kondektur kereta (S09) diganti menjadi Nell.**
4. **Halte dihapus**: S04 berakhir dengan Oliver di trotoar depan bank, di bawah billboard.
5. Penemuan 1–7 disetujui; 519 kata disetujui; tidak ada narator penutup (S12 tetap hening).

Semua tambahan berupa teks layar/aksi, jadi jumlah kata terucap tetap 519. Validator lulus ulang.

## Persetujuan G03 (2026-12-13)
Farhan menyetujui revisi 2. Cek konsistensi sebelum dicatat:
- Insert S07 `ORIGINAL BORROWERS (41)` 04:40:00–04:44:00 (frame 6721–6816) dan insert Klausul 7.4 04:44:00–04:47:00 (frame 6817–6888): tidak bertabrakan; tidak ada insert yang tumpang tindih di adegan mana pun.
- `$2,100,000,000` dan `DEFAULT IN 72:00:00` ditulis sama persis di S09 (06:27, 06:39, setup).
- Tidak ada lagi nama lama kondektur maupun "bus stop" di seluruh repo. Belum ada prompt gambar, storyboard atau file VO; saat dibuat di G04+, ikuti skenario ini.

**Catatan kontinuitas untuk G04+**: mantan hero yang membuka surat di S11 harus diambil dari wajah/nama di daftar 41 peminjam S07 (yang dikenali Oliver dari poster lama). Desain daftar S07 dan figuran S11 dibuat bersamaan.
