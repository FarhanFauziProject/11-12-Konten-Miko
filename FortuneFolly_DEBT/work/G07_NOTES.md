# G07 — Animatic opening 30 detik (S01, OP001–OP008) (DRAF)

Lanjutan storyboard G06 yang disetujui: setiap shot sekarang **bergerak** (kamera, tokoh, properti) sepanjang frame naskah,
dirender dari file shot asli `blender/shots/<OP>.blend` (dibangun dari master G05, master tidak diubah), lalu disusun 720 frame
dengan VO sementara G06 + chime sintetis.

## Lihat
- `g07/preview/G07_animatic_S01.mp4` — 30,000 s / 720 frame @24 fps, 1280×720, label shot/timecode, mock UI, potong hitam di akhir.
- `g07/preview/G07_kontak_S01.png` — 3 frame per shot.
- Blender Farhan: scene `G07_OP001` (kereta meluncur) dan `G07_OP007` (benda melayang), bisa di-play.

## Animasi per shot (frame lokal)
| Shot | Gerak | Sinkron dengan |
|---|---|---|
| OP001 | kereta meluncur 8 m menuruni dek miring, berhenti f60 (+ hentakan kecil); kamera dorong 24→35 mm ke arah Victoria | event `train_stops` klip victoria_brace (gambar 30) |
| OP002 | Victoria `victoria_public_wave` digeser −40: bunyi gelang f20, lihat gelang f36, bahu turun f52; mock UI muncul f20 | VO "It was borrowed." mulai f20 |
| OP003 | antrean 4 figuran idle; kamera geser lateral 1,5 m | — |
| OP004 | Oliver master `pickup_mop` (ambil f32, tegak f60); koper menempel tangan nasabah, naik saat `lift` f16→f34 | — |
| OP005 | Oliver tegak (aksi master digeser −70), menyingkir 0,7 m ke kanan kamera f56→f74 | sesudah "Could you move?" (selesai f53) |
| OP006 | kamera master dorong 0,12 m ke log transfer | VO "Until one Tuesday morning…" |
| OP007 | kertas naik mulai f4–f19 (berurutan), kunci f26, tetes kopi f44; Oliver `freeze_hands` (membeku f48, lihat tangan f74); kamera miring 0→3° | "heavier objects lag" |
| OP008 | Oliver `freeze_hands` (membeku f10, lihat tangan f36); pel naik keluar frame f10→f60; saldo mock UI f16; hitam f67–72 | VO "…he became the most powerful man alive." |

## Teknis
- `g07/shots.py` → `g07/shots/<OP>.json` (dasar = JSON panel G06 + blok animasi). `g07/build_shot.py` memakai `place_char/add_prop` dari `g05b/place_cast.py` (tidak diubah) + kamera/properti/kereta beranimasi, aksi Oliver master digeser waktunya (rig, pel, bayangan bersama).
- Render review: tiap frame (24 fps) agar kamera, kereta & properti mulus; tokoh tetap on 2s karena klip L03 sudah memegang gambar 2 frame. 50% (960×540), EEVEE 16 sampel; ±20 menit untuk 8 shot. Bukan render master.
  (Versi pertama dirender tiap 2 frame; Farhan: "kaya lag" → kamera ikut tersendat, diganti.)
- `config/opening_jobs.json`: 8 job menunjuk `blender/shots/<OP>.blend`; dependensi luar = tekstur G05 (OP003 billboard & papan nama, OP006 layar log). Shot lain tanpa file luar (dicek: 0 library, 0 gambar hilang).
  Dry run `tools/render_queue.py --profile preview` membaca 8 job dengan benar; **belum dieksekusi** (perlu persetujuan G07).
- Audio: VO G06 yang disetujui tidak diubah + chime sintetis sementara (OP002 ramah, OP006 sumbang, OP008 tunggal). SFX asli (kereta, keramaian) di G11.
- Bangun ulang: `bash g07/run_g07.sh` (opsional `ONLY="OP001"`, `STEP`, `PCT`, `SMP`) → `python g07/post.py` → `python g07/validate_g07.py`.

## Batasan (jujur)
- OP001: Victoria masih kecil di akhir dorongan dan kereta keluar frame atas → staging dipoles di G08.
- Belum ekspresi wajah (senyum runtuh, terkejut); figuran OP007 belum bereaksi berurutan (masih idle); lalu lintas & pintu OP003 belum.
- Oliver OP005 menyingkir dengan geser akar (kaki meluncur, belum klip langkah); pel OP008 kotak sementara.
- Gedung "kardus" & kereta master belum dipoles (revisi G05).
- `.blend` shot & frame render tidak masuk git (biner lokal).
