# G06 — Storyboard opening 30 detik (S01, OP001–OP008) + VO sementara (DRAF)

Prioritas Farhan 2026-12-14: opening 30 detik dikerjakan sampai G14 dulu. G06 = **satu gambar kunci per shot**
dari set G05 asli + kamera asli + tokoh asli (engine L03), ditambah VO narator **sementara** (TTS offline Windows),
disusun jadi lembar storyboard dan slideshow 30 detik berwaktu persis naskah.

## Hasil (lihat ini)
- `g06/preview/G06_storyboard_S01.png` — lembar 3×3: 9 panel + aksi + VO.
- `g06/preview/G06_storyboard_S01.mp4` — slideshow 30,000 s / 720 frame @24 fps, tiap panel tampil di rentang frame shot-nya, dengan VO.
- `g06/preview/G06_panel_<panel>.png` — panel 1280×720 berlabel shot/timecode/frame + subtitle VO.
- `g06/preview/sb_<panel>.png` — render mentah 1920×1080 (EEVEE).
- `g06/audio/G06_S01_scratch_vo.wav` + `vo_timing.json`.
- Blender Farhan (live): scene `G06_OP002`, `G06_OP003`, `G06_OP004` + gambar `G06_storyboard_S01`.
  Tidak semua 9 di-append: RAM tersisa ±3 GB dan file lobi 113 MB per shot; file shot lengkap ada di `g06/blend/`.

## Panel
| Panel | Frame naskah | Set / kamera | Isi |
|---|---|---|---|
| OP001a | 1–48 | viaduk, lebar 24 mm | awal dorongan: Victoria (`victoria_brace`) menahan kereta miring di celah |
| OP001b | 49–96 | viaduk, 28 mm | akhir dorongan: Victoria terbaca di samping kereta |
| OP002 | 97–168 | viaduk, close 40 mm | wajah + gelang; layar gelang = **MOCK UI** teks naskah |
| OP003 | 169–264 | eksterior, cam_OP003 dinaikkan 15.5°, 22 mm | antrean 4 figuran di bawah billboard asli BORROW YOUR SUPERPOWER |
| OP004 | 265–360 | lobi, cam_OP004 | nasabah (`nasabah_levitate`) mengangkat koper; Oliver membungkuk ke pel |
| OP005 | 361–456 | lobi, OTS 40 mm | nasabah tampak belakang (rig 200°), Oliver di seberang |
| OP006 | 457–552 | kantor belakang, cam_OP006 | log transfer Clause 7.4 asli dari set G05 (tanpa mock) |
| OP007 | 553–648 | lobi | kertas/kunci/tetes kopi mulai naik, figuran bereaksi |
| OP008 | 649–720 | lobi, close 45 mm | pel naik (placeholder) + layar saldo **MOCK UI** $999,999,999,999 |

## Bahan baru
- `g06/extras.py`: figuran (nasabah + antre1–4) dari palet & bentuk `cast_geo` yang sudah disetujui, didaftarkan saat runtime
  (`cast_geo.py` tidak diubah). Lineup: `preview/G06_figuran.png`.
- `g06/clips_g06.py`: klip `victoria_brace`, `nasabah_levitate`, `extra_idle` lewat `make_clips_cast` (tidak diubah), semua target tangan terjangkau.
- `g05b/place_cast.py` diperluas: banyak tokoh per shot (`cast`), `offset` waktu, `mirror`, properti (`box/plane/sphere`, bisa menempel ke tulang).
  **Dicek ulang:** shot G05b OP002_victoria & S08x_ledger dibangun ulang → transformasi kamera/tokoh/properti di 3 frame identik (0 beda).

## VO sementara
- Teks & frame awal diambil langsung dari `story/SCRIPT_TIMED_EN.json` S01. Narator = Microsoft David, CUSTOMER = Microsoft Zira (SAPI offline, gratis).
- Semua 7 baris muat di jendela naskah **pada kecepatan normal** (mis. OP001 2,93/3,29 s; OP008 2,14/2,71 s) → timing naskah G03 masuk akal.
- Ini hanya pemandu timing; bukan pilihan pengisi suara.

## Cara bangun ulang
`bash g06/run_clips.sh` → `bash g06/run_storyboard.sh` (opsional `ONLY="OP003"`) → `python g06/vo.py` → `python g06/compose.py` → `python g06/validate_g06.py`.

## Batasan (jujur)
- Storyboard = gambar kunci diam; gerak/timing antar-pose baru di G07 (animatic).
- Ekspresi wajah masih netral (senyum runtuh OP002, Oliver membeku OP007/OP008 belum).
- OP005: Oliver belum punya klip "menyingkir"; OP007: Oliver belum mendongak; OP008: pel masih kotak placeholder.
- Mock UI (gelang, saldo) hanya penanda isi teks; desain UI final di tahap berikutnya.
- Gedung "kardus" & kereta master (BLENDED/miring) belum dipoles → revisi master G05, perlu persetujuan ulang.
- File `.blend` shot & src klip tidak masuk git (biner lokal, 1,2 GB).
