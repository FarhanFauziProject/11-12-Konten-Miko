# Normalisasi LF dan catat ulang hash G00/G02 (2026-12-13)

Masalah: 10 dari 17 hash di `locks/approvals.json` dihitung saat working copy laptop masih CRLF (`core.autocrlf=true`, sebelum `.gitattributes`). Di clone baru file keluar sebagai LF, jadi hash tidak cocok.

Langkah: `git add --renormalize .` (index sudah LF, tidak ada perubahan isi), file CRLF di working copy dihapus lalu di-checkout ulang (sekarang LF), salinan CRLF lama disimpan di luar repo untuk pembuktian.

Bukti per file (salinan CRLF lama vs file baru):

| Gate | File | Recorded hash = old CRLF copy | Old with CRLF→LF = new file | New = git HEAD | Lone CR | New SHA256 |
|---|---|---|---|---|---|---|
| G00 | work/ENGINE_AUDIT.md | True | True | True | 0 | 4affa0f8cabeecf5… |
| G00 | work/GPU_BENCHMARK_RESULTS.md | True | True | True | 0 | 67b955d879aea956… |
| G00 | work/bench/results.json | True | True | True | 0 | 8815ccc1dad9f197… |
| G00 | work/DECISIONS_2026-12-13.md | True | True | True | 0 | 100f68ef6ecca094… |
| G00 | config/local.json | True | True | True | 0 | 2dbb3ffd745eecff… |
| G00 | config/render_profiles.json | True | True | True | 0 | 337e709645c32145… |
| G00 | tools/render_in_blender.py | True | True | True | 0 | 0997d056dda687b2… |
| G00 | work/smoke_render/v001/preview/render.log | True | True | True | 0 | 84e42cabe63ac474… |
| G00 | work/smoke_render/v001/preview/inputs.json | True | True | True | 0 | 398db254cc805a6d… |
| G01 | work/G01_FINANCE_RESEARCH.md | True | True | True | 0 | c30e0acb9653b743… |
| G01 | work/DECISIONS_2026-12-13.md | True | True | True | 0 | 100f68ef6ecca094… |
| G02 | work/G02_TREATMENT_COMPARE.md | True | True | True | 0 | 7c4a109d3d21f8f8… |
| G02 | work/DECISIONS_2026-12-13.md | True | True | True | 0 | 100f68ef6ecca094… |
| G02 | story/TREATMENTS.md | True | True | True | 0 | c7acc078dca2bc94… |
| G02 | story/STORY_BIBLE.md | True | True | True | 0 | 37cdbcbf76e61c30… |
| G02 | story/WORLD_RULES.md | True | True | True | 0 | 3d9d8b72d3f3487f… |
| G02 | story/BEAT_TIMELINE.json | True | True | True | 0 | 578aa5d1edb3561b… |
ALL OK

"Lone CR" = jumlah karakter CR yang bukan bagian dari CRLF (0 = tidak ada perubahan selain akhir baris).

Farhan mengonfirmasi isinya tetap yang sudah disetujui. G00 dan G02 dicatat ulang dengan `tools/approve.py` (daftar file sama). G01 tidak perlu dicatat ulang: semua filenya sudah LF dan hash-nya cocok. Cek akhir: 17 entri, stale: none.
