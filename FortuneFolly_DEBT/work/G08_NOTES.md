# G08 — Polesan animasi opening 30 detik (S01, OP001–OP008) (DRAF)

Lanjutan animatic G07 yang disetujui ("oke g08 gas dulu"). Hal yang ditandai "Batasan" di G07 dipoles. File shot baru ada di
`blender/shots/v002/<OP>.blend`. Shot G07 v001, master G05, engine dan klip yang disetujui tidak diubah.

## Lihat
- `g08/preview/G08_opening_S01.mp4`: 30,000 s, 720 frame @24 fps, 1280×720, VO G06 + SFX rekaman asli.
- `g08/preview/G08_kontak_S01.png`: 3 frame per shot.
- `g08/preview/G08_AB_OP004_on2s_vs_on1s.mp4` (+ `_lambat`): perbandingan A/B on 2s vs on 1s, berdampingan.
- `g08/preview/clip_*`: lembar tinjau untuk klip baru (Oliver melangkah, reaksi figuran).

## Keputusan A/B: on 1s
Farhan bertanya apakah animasinya on 2s atau on 1s. G07 dibuat on 2s (pose ditahan 2 frame). Di G08 kunci pose klip
disambung halus (BEZIER), dan ini hanya diterapkan di file shot. Hasilnya tiap frame berbeda dan pel tetap menempel di tangan.
Jadi **kandidat G08 = on 1s**. Untuk kembali ke on 2s cukup `TWEEN=CONSTANT bash g08/run_g08.sh`. Pilihan akhir ada di Farhan.

## Polesan per shot
| Shot | G07 | G08 |
|---|---|---|
| OP001 | Kereta keluar frame atas, Victoria kecil | Kamera turun ke komposisi dek + celah (f60), lalu dorong pelan 28→32 mm. Kartu Victoria selalu menghadap kamera |
| OP002 | Wajah tetap | Ekspresi Victoria: senyum publik → senyum runtuh di f36 (saat melihat gelang) |
| OP003, OP004, OP006 | — | On 1s |
| OP005 | Oliver meluncur (kaki tergelincir) | Klip baru `oliver_step_aside`: langkah kanan f28→f32, kiri mendarat f37, kaki menapak. Senyum tertahan mulai f44 |
| OP007 | Figuran diam | Klip baru `extra_react` (sadar → kaget → menengadah). Antre1 mulai di f45, antre2 di f55, jadi bereaksi berurutan. Oliver ketakutan mulai f46 |
| OP008 | Pel = kotak sementara | Pel master (`prop_mop`) dipakai ulang, naik tegak 2,6 m dan miring 0→14°. Oliver ketakutan sejak f1 |

Ekspresi dibuat dengan tukar kepala: `g08/expr_heads.py` hanya mengubah grup `head` pada rig yang disetujui (validator
memastikan pivot dan badan identik). Kepala dirender engine L03 dan ditempel ke tulang `head`.

## Audio
- VO G06 (scratch SAPI) tidak diubah, chime sintetis sama seperti G07.
- SFX rekaman asli **CC0 BigSoundBank** (`g08/audio/sfx/INDEX.json`, berisi URL dan lisensi): rem kereta, tepuk tangan, jalan kota,
  langkah sepatu, pel+ember, gumam lobi, keyboard, kertas. Semua diegetik, dan semua diredam −8 dB saat VO bicara.
- Ada swell rendah sintetis 4 dtk di OP007.
- Level per 3 dtk: −19,9 … −26,7 dB (rata-rata −23,3). Tidak ada lonjakan lebih dari 5 dB.
- Tidak ada biaya (tanpa ElevenLabs/Meshy).

## Teknis
- `g08/shots_g08.py` membaca spec G07, menambah polesan, lalu menulis `g08/shots/<OP>.json`.
- `g08/build_shot.py` adalah salinan builder G07 ditambah `tween`, `expr`, `oliver.action_from/move`, `reuse` dan `billboard`.
  File G07 tetap seperti saat disetujui.
- Render review: tiap frame, 50% (960×540), EEVEE 16 sampel. **Bukan render master.**
- Bangun ulang dengan urutan:
  1. `python g08/expr_heads.py`
  2. `python g08/clips_g08.py`
  3. `bash g08/run_g08.sh`
  4. `python g08/post.py`
  5. `python g08/validate_g08.py`

## Batasan (jujur)
- Victoria di OP001 masih kecil, tetapi sudah terbaca di celah dek.
- Gedung "kardus" dan kereta master belum dipoles, karena butuh revisi master G05 dan persetujuan ulang.
- Wajah berganti per gambar (tukar kepala). Belum ada sinkron bibir; VO masih narator dan scratch.
- `.blend` shot, frame render, sumber klip dan kepala tidak masuk git (biner lokal). Validator di clone akan memberi CATATAN.
