# G04 — Karakter & gerak: Oliver + roster H-9 (revisi 3 gaya C, DISETUJUI Farhan 2026-12-13)

Tanggal: 2026-12-13. Host: laptop Farhan, Blender 5.3.0, EEVEE. Semua dibuat dengan engine Grease Pencil yang ada; **engine tidak diubah** (`char_geo.py`, `rig_anim.py`, `gp_lib.py`, dicek validator).

## REVISI 3 — shading gaya C: cel shade lebar + rim light senja (2026-12-13, Farhan: "characternya kurang apa ya, bersinar atau shade gitu kaya miko if" → tes A/B/C → "C LOCK")
Bukti tes: `test_shade/banding_ABC.png` (Oliver di set lobi G05, kamera OP004, gambar 1/45/75; A flat, B cel+rim tipis, C backlight senja).
- `oliver_geo.py` meng-override `part()` (L01 `char_geo.py` tetap tidak diubah): bayangan bentuk = poligon dikurangi salinannya yang digeser ke arah lampu (lebar 0.24, batas 0.7× ukuran bagian), rim = irisan 0.04 di sisi lampu, warna `#FFB46A` 90%.
- Rim hanya di siluet luar (`finish_rim`): dibuang bila tepat di luar tepinya (ke arah lampu) ada bagian lain — tidak ada lagi garis oranye di tengah kaki/lipatan jas.
- Arah lampu default (0.85, 0.55) = belakang-kanan atas (lobi & viaduk senja). Per lokasi: `OLIVER_LIGHT="lx,lz" python oliver_geo.py rig ...`.
- Semua klip, lembar desain, ekspresi dirender ulang dengan `run_g04.sh`; gerak (klip) tidak berubah.
- Konsekuensi: G04 dibuka ulang; preview lobi G05 dirender ulang dengan Oliver gaya C.

## REVISI 2 — pass prinsip animasi + rambut (2026-12-13, Farhan: "masih jelekk animasinya" -> "Semuanya, perbaiki semua"; contoh kaget+jalan disetujui "ok")
Diagnosis dari lembar kontak: pose banyak yang beku kaku (gravity_hold gambar 12–39 hampir identik), tanpa antisipasi/overshoot/settle, jalan datar.

| Klip | Sebelum | Sesudah |
|---|---|---|
| `walk_side`, `walk_3q` | naik-turun 0.04, lengan ±16°, kepala kaku | naik-turun 0.075 (turun setelah kontak, naik di passing), lengan ±30° tertinggal 1 gambar, tangan 2 gambar, kepala telat mengikuti |
| `freeze_hands` | loncat ke pose kaget lalu beku 10 gambar | napas → antisipasi mengkerut → terlonjak dengan overshoot → beku yang tetap hidup (gemetar, melorot) → tangan naik di busur, kepala menunduk dengan overshoot → telapak dibalik dengan overshoot → napas |
| `gravity_hold` | pose tahan identik 2 dtk, gemetar kecil teratur | antisipasi (lengan ditarik) → sambar dengan overshoot → benturan (terdorong mundur, kepala tersentak) → makin terdorong turun, gemetar tak beraturan makin kuat, 2 dorongan tenaga → beban berhenti: terlonjak maju, jeda → lengan jatuh dengan follow-through → lunglai overshoot → napas terengah yang mereda |
| `pickup_mop` | tahan beku di bawah | kepala memimpin, moving hold saat meraih, overshoot saat tegak, napas di akhir |
| `sit_stand` | duduk langsung diam | pantulan saat pantat menyentuh kursi, napas duduk lebih jelas, menoleh sebentar |

Rambut (Farhan: "rambutnya keluar dari topi"): poni dulu tergambar DI ATAS pita/lidah topi; sekarang dipotong topi+lidah dan hanya ujungnya mengintip di bawah lidah. Rambut belakang dulu hanya di belakang kepala (dari samping tampak botak, dari 3/4 menempel di luar); sekarang di permukaan kepala, mulai tepat di bawah topi.
Validator tetap 54 PASS, 0 FAIL (pel: tembus lantai maks 3.7 px; overshoot badan saat tegak dikecilkan agar kepala pel tidak masuk lantai).

## REVISI 1 — keterbacaan badan & ekspresi (2026-12-13, arah disetujui Farhan: "oke gas" / "ok")
Masukan Farhan: "badannya dan ekspresinya kurang kebaca". Gaya tetap Mikoif (karakter 2D di Grease Pencil, dunia 3D; lihat `DECISIONS`/memori), tidak ada kunci yang dibuka: proporsi Oliver adalah desain draf G04, bukan L01. Engine tetap tidak diubah.

| Perubahan | Sebelum | Sesudah |
|---|---|---|
| Kepala (warp di `View.pr`, hanya di atas leher) | ±6,4 kepala tinggi badan | ±4 kepala (kepala 1,5x, leher -0,035) |
| Topi | menutupi alis | dinaikkan 0,037, alis kelihatan |
| Mata | kecil | 1,5x tinggi, 1,25x lebar, pupil & kilau lebih besar; mata profil 1,45x |
| Alis & mulut | gerak kecil, ekspresi mirip-mirip | alis 1,7x, mulut 3x, mulut kaget bentuk O |
| Jas | selutut (siluet menyatu dengan kaki) | lebih pendek (keliman 0,68), kaki terbaca |
| Tangan | kecil | 1,65x panjang, lebih lebar |
| `freeze_hands` | kaget lemah | kaget diperkuat (badan & kepala condong, kedua lengan terangkat, pinggul turun), reda tanpa loncatan ke pose akhir |
| `pickup_mop` | titik raih lantai z 0,165, genggam 0,11 | z 0,215 dan genggam 0,15 (tangan lebih besar tidak lagi menembus lantai) |

Bukti: `test_readable/TES_TERBACA_banding.png` (lama vs baru: desain, 4 ekspresi, tes siluet hitam) + semua file review G04 di atas dirender ulang. Keenam scene `G04_Oliver_<klip>` di Blender Farhan sudah diganti versi revisi (kamera tampilan langsung saja diperlebar ±12% supaya topi tidak terpotong; render tidak berubah).
Asal perubahan: `test_readable/make_variant.py` (33 penggantian teks yang diterapkan pada `oliver_geo.py` versi commit 0518479; jangan dijalankan ulang di atas versi revisi) dan `test_readable/make_strong.py` (uji pose kaget, kemudian dipindah ke `make_clips.py`).

Batasan revisi ini: wajah di klip tetap netral (ganti ekspresi per gambar = L04, belum ada); hanya pose kaget yang diperkuat, klip lain hanya ikut desain baru.

## Keputusan Farhan di awal G04
1. **Buka kunci L02 (struktur kaki) → rig 22 tulang** (pinggul sebagai akar, kaki paha/kering/telapak). Dicatat di `../../LOCKS.md`.
2. **Cakupan G04 = Oliver penuh + roster 41 peminjam (S07) + figuran S11.** Victoria, Ledger, June, Nell menyusul di G04b.

## Hasil (bukti visual)
| Bukti | File |
|---|---|
| Lembar desain Oliver: depan / 3/4 / samping, palet, kostum, teks layar gelang | `g04/review/G04_oliver_lembar_desain.png` |
| 7 target ekspresi (statis, referensi L04) | `g04/review/G04_oliver_ekspresi.png` |
| Roster PORTFOLIO H-9, 41 foto lisensi + nama + tier | `g04/review/G04_roster_H9_41.png`, data `g04/out/roster_h9.json` |
| Kartu figuran S11 (diambil dari roster yang sama) | `g04/review/G04_figuran_S11.png` |
| 6 klip motion lab (MP4 24 fps, 3–8 dtk) + lembar kontak + onion skin | `g04/review/<klip>.mp4`, `_kontak.png`, `_onion.png` |
| PNG alpha per gambar + .blend tiap klip (bisa dibuka di Blender) | `g04/out/frames/<klip>/` (`<klip>_props.blend`) |
| Manifest gerak & aset | `g04/MOTION_MANIFEST_G04.json`, `g04/ASSET_MANIFEST_G04.json` |

Keenam klip juga dimuat sebagai scene `G04_Oliver_<klip>` di Blender Farhan lewat MCP (tidak disimpan ke file mana pun).

### Klip motion lab (semua Oliver, on 2s, kamera ortho statis)
| Klip | Frame @24 | Dipakai di | Isi |
|---|---|---|---|
| `walk_side` | 1–96 (siklus 24 × 4) | S03, S08, masuk/keluar frame | jalan pelan 1 langkah/0.5 dtk, tumit-ujung kaki benar |
| `walk_3q` | 1–96 | sama, sudut 3/4 | idem, langkah diproyeksikan 40° |
| `pickup_mop` | 1–96 | OP004, S12 | jongkok, tangan kiri di lutut, genggam gagang di lantai (frame 33), angkat, kepala pel menyeret lantai sampai tegak (frame 61) |
| `freeze_hands` | 1–96 | OP007, S02 | kaget → membeku diam 1 dtk → kedua tangan ke depan dada, kepala menunduk melihat telapak |
| `gravity_hold` | 1–120 | S09 | langkah lebar, lengan terangkat menahan, gemetar makin kuat, beban berhenti, lepas, membungkuk lelah |
| `sit_stand` | 1–144 | S08, S10 | duduk ke kursi (kontak frame 37), napas, condong, berdiri |

## Cara menjalankan
`bash work/g04/run_g04.sh` (dari mana saja): geometri → rig → klip → render engine → pass prop → MP4 review → lembar → validator. ±3,5 menit. Satu klip saja: `bash work/g04/run_g04.sh pickup_mop`.
Validator saja (tanpa Blender): `python work/g04/validate_g04.py`.

## Validator (`g04/validate_g04.py`): 54 PASS, 0 FAIL
- G00–G03: semua file yang disetujui masih cocok hash-nya.
- Rig Oliver = 22 tulang engine, semua bergambar (sudut 40° dan 90°).
- Tiap klip: durasi 3–8 dtk; target kaki terjangkau IK di setiap gambar; kaki menapak tidak meluncur (0.00 px); akar loop rata; **tidak ada yang menembus lantai** di PNG render (maks 3.7 px = tebal garis).
- Pel: tidak menembus lantai, lompatan saat digenggam 12.7 px (batas 14.4 px), menempel di tangan sesudahnya.
- Kontinuitas G03: lihat bagian berikut.
- Generator deterministik: dijalankan ulang di folder sementara → hasil identik byte.

## Kontinuitas dengan G03 (catatan G03 untuk G04+)
- **Roster S07 dan figuran S11 dibuat bersamaan dari satu file data** (`roster_h9.json`). Figuran S11 = **H9-07, H9-15, H9-26, H9-38**, yaitu orang yang sama yang dikenali Oliver dari poster lama di S07.
- Status di roster = teks layar S07 persis; teks surat S11 = teks G03 persis.
- **Jumlah 41 saldo = pokok Oliver di S05 `$999,999,999,999.00`** (41 pinjaman itu yang dikonsolidasi ke STAFF 0417). Tier tiap hero dihitung dari ambang WORLD_RULES.
- Teks layar gelang diambil otomatis dari `SCRIPT_TIMED_EN.json`, bukan diketik ulang. `$2,100,000,000` dan `DEFAULT IN 72:00:00` sama persis dengan S09; validator juga menolak penulisan lain dari kedua angka itu di file G04.
- Gelang di pergelangan **kiri**, hanya mulai S02. Ring 40 kunci di pinggul kanan (S07). Topi (S04).

## Temuan teknis (dilaporkan, engine tidak diubah)
1. **Bug engine `rig_anim.py`: klip loop + root motion.** Pegas membaca posisi akar secara melingkar; di sambungan siklus akar melompat mundur dan melempar jas/tali ID. Solusi G04: klip jalan dirender di tempat, akar diterapkan saat compositing review (`root` tetap ada di `clips/<klip>.json`). Perbaikan engine perlu izin.
2. **Skala mantel otomatis engine** (mantel memendek saat pinggul turun) dibuat untuk mantel panjang karakter tes. Pada jas selutut Oliver, efek ini membuka kemeja di punggung. Pass G04 (`g04_props.py`) mengembalikan skala ke 1.
3. **Gravitasi pegas jas** saat membungkuk dalam membuat jas tergantung tegak dan menembus lantai. Klip `pickup_mop`/`sit_stand` memakai `spring_override` (fitur engine yang sudah ada).
4. Klip mendapat helper FK/IK 2D (`fk.py`, meniru engine) untuk merancang pose dan memeriksa kaki/tangan/prop sebelum render.

## Batasan yang diketahui (jujur)
- **Wajah belum bisa dianimasikan**: engine belum punya facial rig (L04). Ekspresi baru berupa gambar statis; reaksi di klip hanya dari badan dan kepala. Talk/listen/lip-sync belum ada.
- Rig cutout: 1 sudut per klip (3/4 atau samping). Berbalik (stop_turn) belum bisa.
- Saat membungkuk dalam, jas tampak seperti satu panel kaku (rig punya 1 panel jas depan + 1 belakang).
- `gravity_hold`: pose menahan beban masih sopan; perlu masukan Farhan seberapa besar ketegangannya.
- Kursi di `sit_stand` hanya kursi tes; kursi/set sebenarnya di G05.
- Kartu figuran S11 diperbesar dari render roster (agak lembut); untuk shot S11 sebenarnya, wajah dirender ulang di resolusi shot.
- Nama 41 peminjam fiktif, belum dicek bentrok dengan orang atau tokoh terkenal.
- Run, door contact, percakapan dua orang: belum dibuat (lihat `MOTION_MANIFEST_G04.json`).

## Pertanyaan untuk Farhan
1. **Distribusi utang H-9**: agar jumlahnya persis pokok Oliver, satu peminjam (**H9-08 Felix Okafor**) memegang ±96% ($963,332,453,761, tier GRAVITY). Ini cocok dengan revisi G02 ("move **a failing hero's** loan"), tapi menciptakan satu hero besar. Mau dipertahankan (mungkin dimunculkan di S07/S11), atau dibagi lebih rata (akibatnya kebanyakan hero bertier GRAVITY)?
2. Desain Oliver (topi kerja, jas kerja abu-biru selutut, tali ID teal, gelang kiri): oke, atau ada yang diubah?
3. Klip mana yang perlu direvisi sebelum G04 dikunci?
