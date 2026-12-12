# Jalankan pipeline karakter-tes di laptop

Butuh: Blender 5.3 (atau 5.x), Python 3 dengan `pip install shapely pillow`.
Ganti `BLENDER` dengan path blender.exe kamu, misal `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`.
Jalankan semua perintah dari folder `karakter-tes`.

1. Desain karakter → data rig (Python biasa):
   python L01_character_design/char_geo.py L03_motion/rig_34_v2.json rig
2. Rig + animasi + render PNG alpha (Blender, tanpa layar). Ganti `land` dengan `dash` atau `punch`:
   BLENDER -b --factory-startup --python L03_motion/rig_anim.py -- L03_motion/rig_34_v2.json L03_motion/clips/land.py L03_motion/frames/land
   → hasil: frames/land/land_00..15.png, land_meta.json (root motion, event, sudut sekunder), land.blend
3. Sprite sheet + JSON + GIF:
   python tools/make_spritesheet.py L03_motion/frames/land land L03_motion/out/land_sheet 12 <anchor_x> <anchor_y> 4
   (anchor = titik kaki di lantai pada PNG, piksel)
4. Buka `L03_motion/frames/land/land.blend` di Blender kalau mau lihat/edit rig dan pose secara visual.

Bikin gerakan baru = salin salah satu file di `L03_motion/clips/`, ubah angka derajat per gambar / posisi kaki, lalu jalankan langkah 2–3.

Status: L00, L01, L02 dikunci. L03 dikerjakan; bug yang diketahui: batang hitam tipis lepas di depan kaki saat jongkok (klip land) — belum dibetulkan.
