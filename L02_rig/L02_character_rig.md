# L02 — Character Rig (tes end-to-end)

Tujuan tes: membuktikan **cara kerja pipeline** dari desain → rig → animasi → PNG alpha → sprite sheet + JSON. Bukan memoles karakter.

## Pipeline (semua otomatis, satu perintah per langkah)
1. `L01_character_design/char_geo.py out.json rig` → potong karakter 3/4 (40°) jadi **16 grup** + pivot 2D tiap grup → `rig_34.json`.
2. `blender -b -P L02_rig/rig_punch.py` → buat Armature (1 tulang per grup), objek Grease Pencil per grup di-parent ke tulang, kunci pose, simulasi gerak sekunder, render 12 PNG alpha → `frames/`, simpan `rig_punch.blend`.
3. `python3 tools/make_spritesheet.py L02_rig/frames punch L02_rig/out/punch_sheet 12 259 577 4` → sprite sheet 4×3 + JSON + GIF preview.

## Struktur rig (cutout 2D)
- Hirarki: `torso` (akar) → head → hair_back, hair_front · coat_back, coat_front · collar_back, collar_front → scarf_tail · arm_R_up → arm_R_fore → arm_R_hand · arm_L_up → arm_L_fore → arm_L_hand · legs.
- Urutan lapis (belakang→depan): scarf_tail, hair_back, lengan kiri, coat_back, legs, torso, coat_front, collar_back, head, collar_front, lengan kanan, hair_front.
- Rotasi hanya di bidang layar (sumbu lokal tulang yang searah Y dunia). Pivot sendi = dari geometri L01 (bahu, siku, pergelangan, leher, pangkal kerah/mantel).
- Badan bisa geser horizontal (TX) untuk berat badan saat memukul.

## Animasi tes: pukulan (12 gambar on 2s = 1 detik @24 fps)
- Pose kunci: siap (0) → antisipasi, tinju tarik ke dada (1–2) → lepas (3) → kena, lengan lurus + badan maju (4–6) → tahan/pulih (7–10) → kembali siap (11).
- Interpolasi CONSTANT (tidak ada tween halus — sesuai L00: on 2s).

## Gerak sekunder (wajib) — pegas teredam
`φ'' = −ω²φ − 2ζωφ' − gr·θ_induk'' − gt·x''`, disimulasikan 24 fps lalu diambil tiap 2 frame, dengan batas sudut per grup.

| Grup | Hz | ζ | gr | gt | batas |
|---|---|---|---|---|---|
| scarf_tail | 1.6 | 0.25 | 1.2 | 420 | ±40° |
| hair_back | 2.2 | 0.30 | 1.0 | 320 | ±25° |
| hair_front | 2.8 | 0.35 | 0.8 | 220 | ±14° |
| coat_back | 1.8 | 0.50 | 0.45 | 110 | ±16° |
| coat_front | 2.2 | 0.60 | 0.25 | 45 | ±5° |

Hasil sudut per frame: `frames/secondary.json`.

## Output
- `frames/punch_00..11.png` — 640×640 RGBA (alpha).
- `out/punch_sheet.png` — 1276×1584, grid 4×3, frame 319×528.
- `out/punch_sheet.json` — rect tiap frame, fps 12, 83 ms/frame, anchor kaki (x 148, y 522 di dalam frame).
- `out/punch_sheet_preview.gif` — cek cepat.

## Kelemahan yang diketahui (sengaja TIDAK dipoles di tes ini)
- Rig cutout 1 sudut (3/4). Belum ada ganti gambar antar sudut (depan/samping) — untuk dash/berbalik perlu swap gambar per sudut.
- Lengan kiri (belakang) di frame kena ikut terdorong ke depan sehingga 2 lengan terlihat menjulur; perlu kunci pose lengan kiri ditekuk ke pinggang.
- Sendi siku/bahu tanpa deformasi (potongan kaku); sambungan bisa terlihat saat sudut ekstrem.
- Mantel ikut berayun sebagai satu panel, belum ada lipatan yang berganti gambar.
- Kaki belum di-rig terpisah (1 grup) — wajib dipecah untuk L03 (mendarat jongkok, dash).
