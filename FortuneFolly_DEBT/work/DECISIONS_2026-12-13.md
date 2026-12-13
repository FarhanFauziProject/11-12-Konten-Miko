# Keputusan Farhan — 2026-12-13

Disalin dari pesan Farhan, lalu dirapikan. Interpretasi Claude ditandai **[interpretasi]**.

## G00 — DISETUJUI
- Tanda "x" di atas kepala karakter tes = 2 helai antena, sesuai desain. Bukan artefak.
- Smoke test `render_queue.py` dijalankan sekali untuk melengkapi catatan (hasil di `ENGINE_AUDIT.md` §3c).

## G01 — DISETUJUI
- 3 klaim yang tidak terverifikasi (C08, C12b, C46) **tidak dipakai**.
- Jawaban pertanyaan terbuka:
  1. Latar: kota fiktif yang memakai dolar, tanpa nama lembaga nyata.
  2. Bunga: dihitung harian, dikapitalisasi bulanan.
  3. Batas aman: **tepat $1T**. Tagihan yang menembus batas langsung jatuh tempo, tidak menambah kekuatan. Ditanam di S05.
     **[interpretasi]** Saldo tidak boleh mencapai $1.000.000.000.000. Tagihan yang akan membuat saldo ≥ $1T tidak dicatat ke pinjaman, tapi menjadi tagihan jatuh tempo seketika. Dengan begitu ambang "reality manipulation" ($1T) tidak pernah tercapai.
  4. Deposan kecil aman.
  5. Pengawas: fiktif dan abstrak.
  6. Layar saat menembus batas cukup bertuliskan "OVER LIMIT".
  7. Sumber Cornell LII + CFPB cukup (eCFR/investor.gov tidak perlu dicoba lagi).

## G02 — Treatment A DIPILIH, dengan revisi
- Motif Ledger: memindahkan pinjaman hero yang macet ke debitur baru, supaya pinjamannya tercatat **lancar** dan tetap bisa **dijaminkan** untuk pendanaan bank.
- Ancaman gagal bayar: layanan kota beku, pendanaan bank putus, rush di media sosial, dan **simpanan besar milik bisnis** berisiko. Deposan kecil tidak terancam.

## Produksi
- FPS: **24, animasi on 2s**. Opening = 720 frame (`opening/SHOT_LIST.json`, `LIVING_EVENTS.json`, `OPENING_30S.md`, `config/opening_jobs.json`).
- Renderer: **EEVEE untuk preview dan final** (`config/render_profiles.json`). `shadow_pool_size` dinaikkan ke 2048 (nilai maksimum di Blender 5.3). Diuji di adegan stres kota 1080p: peringatan "Shadow buffer full" hilang, kecepatan sama (≈1.7 dtk/frame).
- Izin: pasang shapely (terpasang: 2.2.0 di Python sistem), dan perbaiki `L03_motion/rig_anim.py` (path absolut + error keras kalau PNG tidak tersimpan).
- Catat persetujuan dengan `tools/approve.py` + hash, commit, push ke main.
- Berikutnya: G03, skenario lengkap bertimer 9 menit dalam bahasa Inggris. Berhenti di G03.
